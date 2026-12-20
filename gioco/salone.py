from arte import R, T, E, L, pg, s, sin, cos
from modelli import models, mid, full
from livrea import car
from functools import lru_cache


@lru_cache(1)
def room():
    R(0, 0, 480, 270, 0)
    for y in range(25, 172):
        R(0, y, 480, 1, 224 + min(15, int((y - 25) / 10)))
    for i in range(-1, 13):
        x = i * 44
        R(x, 32, 2, 132, 4)
        R(x + 1, 32, 1, 132, 6)
        for j in range(7):
            R(x + 6, 115 + j * 6, 32, 1, 2)
    for i in range(3):
        R(44 + 140 * i, 32, 110, 4, 51)
        R(45 + 140 * i, 32, 108, 2, 56)
    R(0, 154, 480, 1, 55)
    R(0, 155, 480, 2, 50)
    R(0, 158, 480, 52, 2)
    for i in range(-12, 13):
        L(240 + 20 * i, 158, 240 + 63 * i, 209, 4)
    for y in (162, 169, 180, 197):
        R(0, y, 480, 1, 4)
    E(11, 159, 458, 50, 5)
    E(11, 156, 458, 50, 1)
    E(14, 157, 452, 46, 3)
    for i in range(86):
        a = i * 6.283 / 86
        R(239 + 220 * cos(a), 179 + 20 * sin(a), 3, 1, 8)
    return s.copy()


def show(v, n, t, state):
    s.blit(room(), (0, 0))
    m = models[n]
    T("OCTANE   /   COLLEZIONE", 13, 9, 55)
    T(
        "OCTANE   /   EXTRA"
        if n >= 48
        else "SR%d   /   LIB2  %03d" % (int(m["game"][-1]), m["sprite"]),
        255,
        9,
        8,
    )
    T("%02d / %02d" % (n + 1, len(models)), 416, 9, 25)
    T(m["name"], 240, 41, 11, 1.5, True)
    car(
        v,
        97,
        186,
        t,
        door=state["door"],
        hood=state["hood"],
        window=state["window"],
        lights=state["beam"],
        zoom=1.48,
        spin=state["spin"],
        brake=state["brake"],
    )
    R(0, 210, 480, 1, 7)
    T("<    PRECEDENTE", 12, 218, 8)
    T("SUCCESSIVA    >", 385, 218, 8)
    T(
        "NUOVA SERIE"
        if n >= 48
        else "PREZZO DOS  $%d" % m["price"]
        if m["price"]
        else "SPECIALE",
        240,
        218,
        26,
        1,
        True,
    )
    T(
        "F4 VISTA  H COFANO  P PORTA  V VETRI  F FARI  B FRENO  R RUOTE  C COLORE",
        240,
        236,
        55,
        1,
        True,
    )
    T(
        "T KIT  %s  E MOTORE  Z CARROZZ.  W GOMME  I CAMBIO  O ASSETTO  INVIO  ESC"
        % ["BASE", "STRADA", "DRAG", "PIOGGIA"][v.get("preset", 0)],
        240,
        255,
        11,
        1,
        True,
    )
