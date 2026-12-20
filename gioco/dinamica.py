"""Parametri di gioco condivisi. Massa ruota in kg e ventilazione relativa."""

import scocca

# Il peso nominale comprende le quattro ruote base e 10 litri.
rims = (
    (10, 1),
    (9, 1.08),
    (11, 0.96),
    (12, 0.85),
    (8.5, 1.14),
    (10.5, 1.03),
    (11.5, 0.9),
    (8, 1.18),
    (9.5, 1.11),
)


def mass(v):
    return v["mass"] + 4 * (rims[v["rim"]][0] - 10) + 0.74 * (v["fuel"] - 10)


def inertia(v):
    # Delta I/r² rispetto alle ruote base. Raggio efficace del cerchio ~0,20 m.
    return mass(v) + 4 * (rims[v["rim"]][0] - 10) * (0.20 / 0.32) ** 2


def drag(v, drop):
    return (
        0.47
        + scocca.drag(v)
        + 0.0015 * v["nose"]
        + 0.0008 * v["tail"]
        + 0.00035 * (v["left"] + v["right"])
        + 0.009 * v["scoop"]
        - 0.035 * drop / 30
    )


def lateral(a):
    v = a.v
    damping = sum(a.susp.c) / 200
    # Lo smorzamento effettivamente montato prevale sul nome del ricambio.
    tuning = (damping - 22) * (-0.006 if a.wet and damping > 22 else 0.005)
    return (
        a.grip
        * a.susp.corner(a.wet)
        * (1 + tuning)
        * (1 - v["shock"] * 0.004)
        / (1 + v["alignment"] * 0.009)
    )


def brakes(a):
    v = a.v
    grip = (0.69 * a.front + 0.31 * a.rear) * a.susp.contact
    return (
        grip
        * (8 + 1.6 * v["brakes"])
        * a.fade
        * (1 - v["pads"] * 0.005)
        * [1, 1.06, 1.14 if a.rotor > 70 else 0.94][v["lining"]]
        * v["mass"]
        / inertia(v)
    )


def traction(a):
    # Trasferimento di carico filtrato dalla compressione del retrotreno.
    transfer = max(-0.07, min(0.045, 0.0014 * a.susp.stroke[1]))
    return mass(a.v) * 5.4 * a.rear * a.susp.contact * (1 + transfer)
