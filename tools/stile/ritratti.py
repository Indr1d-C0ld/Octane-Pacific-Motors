#!/usr/bin/env python3
"""I ritratti dei piloti: busti di 168 × 164 pixel, girati di poco verso il sole che tramonta a destra.

  python3 tools/stile/ritratti.py                              rifà data/sprite/piloti.png e .fgl
  python3 tools/stile/ritratti.py --prova file.png [umore [nomi]]  una tavola ingrandita, per guardare la mano
  python3 tools/stile/ritratti.py --uno milo file.png          i cinque umori di uno solo

Ogni pilota ha cinque disegni: serio, ride, storto (quando perde), chiude gli occhi, parla. Le facce sono inventate.
Ai tredici di sfondi.py si aggiungono i dodici che vendono l'usato e gli altri rivali: i loro luoghi, da dipingere dietro, sono qui sotto (SFONDI).
La variabile PROCESSI dice quanti ritratti dipingere insieme (7 se manca): su una macchina carica, PROCESSI=2.
Si dipinge come un'illustrazione, dal fondo verso chi guarda: capelli dietro, collo, giacca, viso, occhi, bocca, capelli davanti, accessori.
Il viso è un rilievo illuminato (fronte, zigomi, naso, labbra, mento), i capelli sono ciocche; pennello.py li porta a pixel nelle rampe della tavolozza.
"""
import os
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image

from paesaggio import ASFALTO, CIELO, CIPRESSO, CROMO, LUCI, MARE, NEUTRO, NUVOLE, PAGLIA, PAL, SISTEMA, TERRA, USCITA, VERDE, VETRO, c
from pennello import K, Tela, campana, sfuma
from sfondi import MATERIE as LUOGHI, TRAMA as GRANA_LUOGHI, neon, palma, rett, scritta, sfondo

W, H = 168, 164


def rampa(*q):
    return [c(*v) for v in q]


CHIARA = rampa((TERRA, 2), (TERRA, 3), (TERRA, 5), (NUVOLE, 7), (NUVOLE, 8), (NUVOLE, 10), (NUVOLE, 11), (NUVOLE, 12), (NUVOLE, 13), (NUVOLE, 14), (NUVOLE, 15))
DORATA = rampa((TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 6), (NUVOLE, 8), (CIELO, 9), (CIELO, 10), (CIELO, 11), (CIELO, 12), (CIELO, 13), (CIELO, 14))
SCURA = rampa((TERRA, 0), (TERRA, 1), (TERRA, 2), (TERRA, 3), (TERRA, 4), (TERRA, 5), (TERRA, 6), (LUCI, 6), (LUCI, 7), (LUCI, 8), (PAGLIA, 12))
NERI = rampa((SISTEMA, 6), (ASFALTO, 0), (ASFALTO, 2), (ASFALTO, 5), (ASFALTO, 8), (ASFALTO, 10), (ASFALTO, 12), (CROMO, 9), (CROMO, 11))
BRUNI = rampa((TERRA, 0), (TERRA, 1), (TERRA, 2), (TERRA, 3), (TERRA, 4), (TERRA, 5), (TERRA, 6), (TERRA, 7), (TERRA, 9), (TERRA, 11))
ROSSI = rampa((TERRA, 0), (TERRA, 2), (TERRA, 4), (TERRA, 6), (TERRA, 7), (TERRA, 8), (TERRA, 10), (TERRA, 12), (PAGLIA, 12))
BIONDI = rampa((TERRA, 1), (TERRA, 4), (PAGLIA, 4), (PAGLIA, 6), (PAGLIA, 8), (PAGLIA, 9), (PAGLIA, 11), (PAGLIA, 13), (PAGLIA, 15))
BIANCO = rampa((ASFALTO, 10), (NEUTRO, 7), (NEUTRO, 8), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12), (NEUTRO, 13), (NEUTRO, 15))
NERO = rampa((SISTEMA, 6), (ASFALTO, 0), (ASFALTO, 2), (ASFALTO, 4), (ASFALTO, 7), (ASFALTO, 10))
ORO = rampa((PAGLIA, 1), (PAGLIA, 4), (PAGLIA, 7), (PAGLIA, 9), (PAGLIA, 11), (PAGLIA, 13), (PAGLIA, 15))
CROMATO = rampa((CROMO, 1), (CROMO, 4), (CROMO, 6), (CROMO, 8), (CROMO, 10), (CROMO, 12), (CROMO, 15))
ROSSO = rampa((LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 3), (SISTEMA, 7), (LUCI, 4), (LUCI, 5))
BOCCA = rampa((TERRA, 0), (LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 4))
SCHIARITI = rampa((TERRA, 3), (PAGLIA, 5), (PAGLIA, 7), (PAGLIA, 9), (PAGLIA, 11), (PAGLIA, 13), (PAGLIA, 14), (NEUTRO, 14), (NEUTRO, 15))
GRIGI = rampa((ASFALTO, 1), (ASFALTO, 4), (ASFALTO, 7), (ASFALTO, 10), (ASFALTO, 12), (NEUTRO, 8), (NEUTRO, 10), (NEUTRO, 12), (NEUTRO, 14))
CASTANI = rampa((SISTEMA, 6), (TERRA, 0), (TERRA, 1), (TERRA, 2), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 9), (PAGLIA, 11))
TURCHESE = rampa((MARE, 2), (MARE, 4), (MARE, 6), (SISTEMA, 12), (SISTEMA, 10), (MARE, 13))
# le carnagioni e i capelli arrivati con chi vende l'usato
PALLIDA = rampa((TERRA, 3), (TERRA, 5), (TERRA, 6), (TERRA, 7), (LUCI, 10), (LUCI, 11), (LUCI, 12), (NUVOLE, 14), (LUCI, 13), (NUVOLE, 15), (LUCI, 14))
RUBIZZA = rampa((TERRA, 2), (TERRA, 4), (TERRA, 5), (TERRA, 6), (NUVOLE, 8), (NUVOLE, 9), (NUVOLE, 10), (NUVOLE, 11), (NUVOLE, 12), (NUVOLE, 13), (NUVOLE, 14))
COTTA = rampa((TERRA, 1), (TERRA, 2), (TERRA, 4), (TERRA, 6), (TERRA, 7), (TERRA, 8), (LUCI, 7), (LUCI, 8), (CIELO, 11), (TERRA, 13), (TERRA, 14))
BRONZO = rampa((TERRA, 1), (TERRA, 2), (TERRA, 4), (TERRA, 6), (TERRA, 7), (LUCI, 6), (PAGLIA, 6), (LUCI, 7), (LUCI, 8), (TERRA, 12), (TERRA, 13))
AMBRATA = rampa((TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 6), (TERRA, 7), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (NUVOLE, 14), (NUVOLE, 15))
NOCCIOLA = rampa((TERRA, 1), (TERRA, 3), (TERRA, 5), (PAGLIA, 5), (LUCI, 6), (PAGLIA, 7), (LUCI, 10), (LUCI, 11), (LUCI, 13))
ARGENTO = rampa((ASFALTO, 8), (ASFALTO, 11), (NEUTRO, 7), (NEUTRO, 8), (NEUTRO, 9), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12), (NEUTRO, 14))
PLATINO = rampa((TERRA, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (PAGLIA, 13), (PAGLIA, 14), (LUCI, 14), (NEUTRO, 14), (NEUTRO, 15))
CANDIDI = rampa((ASFALTO, 9), (ASFALTO, 12), (NEUTRO, 8), (NEUTRO, 9), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12), (NEUTRO, 13), (NEUTRO, 15))
CENERE = rampa((TERRA, 3), (PAGLIA, 4), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14), (NEUTRO, 13))
CORNO = rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 9), (PAGLIA, 11))
RAME = rampa((TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 8), (TERRA, 9), (TERRA, 11), (TERRA, 13), (PAGLIA, 13))

# le tinte della terza ondata: pelle al miele, pelle scottata, sabbia che si dirada, biondo frassino, pelle di chi il sole lo guarda dalla vetrina
MIELE = rampa((TERRA, 1), (TERRA, 2), (TERRA, 4), (PAGLIA, 4), (TERRA, 7), (PAGLIA, 6), (LUCI, 7), (LUCI, 8), (CIELO, 12), (NUVOLE, 13), (NUVOLE, 14))
SCOTTATA = rampa((TERRA, 2), (TERRA, 4), (TERRA, 5), (TERRA, 6), (LUCI, 4), (CIELO, 10), (SISTEMA, 8), (CIELO, 12), (NUVOLE, 13), (NUVOLE, 14), (NUVOLE, 15))
SABBIA = rampa((TERRA, 4), (PAGLIA, 5), (PAGLIA, 6), (LUCI, 7), (LUCI, 10), (LUCI, 11), (PAGLIA, 12), (PAGLIA, 13), (PAGLIA, 15))
ROSEA = rampa((TERRA, 4), (TERRA, 5), (NUVOLE, 7), (NUVOLE, 9), (NUVOLE, 10), (NUVOLE, 11), (NUVOLE, 12), (NUVOLE, 13), (NUVOLE, 14), (NUVOLE, 15), (LUCI, 14))
FRASSINO = rampa((TERRA, 4), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14), (NEUTRO, 13), (NEUTRO, 15))

# --------------------------------------------------------------------------------------------------------------------------- il viso

def contorno_viso(p):
    j, m, g, f = p["mandibola"], p["mento"], p["lungo"], p.get("paffuto", 0)
    if p.get("calvo"):          # la testa intera: non c'è una chioma che copra la calotta
        return [(51.5, 48), (52.5, 62), (55.5, 78), (57 - 0.2 * j - 0.5 * f, 93), (61.5 - j - 1.3 * f, 106 + 0.4 * j), (69 - 0.9 * j - 0.5 * m - 1.4 * f, 117 + 0.4 * g + 0.3 * f), (79 - m - 0.8 * f, 125.5 + g), (90, 128 + g), (99.5 + 0.9 * m + 0.6 * f, 125.5 + g), (107.5 + 0.8 * j + 1.1 * f, 116.5 + 0.4 * g + 0.3 * f), (112.6 + 0.6 * j + 1.2 * f, 104), (115.4 + 0.6 * f, 92), (114.8, 82), (113, 74), (115.6, 62), (116.6, 46), (111, 30), (97, 19.5), (82, 17.5), (66, 23), (55.5, 34)]
    return [(58, 46), (55.5, 62), (56, 78), (57 - 0.2 * j - 0.5 * f, 93), (61.5 - j - 1.3 * f, 106 + 0.4 * j), (69 - 0.9 * j - 0.5 * m - 1.4 * f, 117 + 0.4 * g + 0.3 * f), (79 - m - 0.8 * f, 125.5 + g), (90, 128 + g), (99.5 + 0.9 * m + 0.6 * f, 125.5 + g), (107.5 + 0.8 * j + 1.1 * f, 116.5 + 0.4 * g + 0.3 * f), (112.6 + 0.6 * j + 1.2 * f, 104), (115.4 + 0.6 * f, 92), (114.8, 82), (113, 74), (114.6, 64), (114, 50), (107, 36), (92, 29), (74, 30), (63, 36)]


def rilievo_viso(q, p, u):
    """Il viso come un bassorilievo: altezze in pixel."""
    x, y = q.x, q.y
    m = q.forma(*contorno_viso(p))
    z = q.gonfia(m, 27, 21, 2.4)
    def b(cx, cy, sx, sy, alto, gira=0.0):
        dx, dy = x - cx, y - cy
        if gira:
            k, s = cos(gira), sin(gira)
            dx, dy = dx * k + dy * s, dy * k - dx * s
        return alto * campana(np.hypot(dx / sx, dy / sy))
    ride, giu = u == "ride", u == "storto"
    d = p["donna"]
    g = p["lungo"]
    z += b(86, 52, 20, 9, 2.0)                                                                  # fronte
    z += b(75, 69.5, 9, 3.2, 1.3 if d else 2.6, 0.05) + b(102.5, 69, 7.5, 3.2, 1.3 if d else 2.4, -0.05)      # arcate
    z -= b(74, 77, 9, 5.5, 3.4) + b(103, 76.5, 7.5, 5.5, 3.2)                                     # orbite
    z += b(74, 78, 7, 4.2, 2.6) + b(102.5, 77.5, 6, 4.2, 2.4)                                    # i bulbi
    z -= b(84.5, 76, 3, 6, 1.4)
    su = -2.5 if ride else 0
    z += b(67.5, 92 + su, 8, 6.5, (3.4 if d else 2.6) + 1.2 * ride, -0.35) + b(109, 90.5 + su, 6, 6.5, (3.2 if d else 2.6) + 1.2 * ride, 0.35)     # zigomi
    z -= b(66, 105, 6, 7, 1.0 + p["guance"], 0.5) + b(110, 103, 5, 6, 0.8 + p["guance"], -0.5)       # guance
    # naso: un dorso che sale verso la punta, e due ali
    n = p["naso"]
    y0, y1 = 70, 98 + n["giu"]
    s = np.clip((y - y0) / (y1 - y0), 0, 1)
    asse = 90 + 4.2 * s + n["gobba"] * np.sin(s * pi) * 0.6
    largo = (2.6 + 1.9 * s ** 2) * n["largo"]
    alto = (1.5 + 8.0 * s ** 1.25 + n["gobba"] * campana((s - 0.42) / 0.2)) * n["alto"]
    fine = 1 / (1 + np.exp((y - y1 - 0.5) * 1.15))
    inizio = np.clip((y - y0 + 5) / 8, 0, 1)
    z += alto * campana((x - asse) / largo) * fine * inizio
    z += b(94, 95.5 + n["giu"], 3.6 * n["largo"], 3.0, 2.6 * n["punta"]) + b(86.5, 97.5 + n["giu"], 2.7 * n["largo"], 2.5, 2.9) + b(99.6, 97 + n["giu"], 2.2 * n["largo"], 2.4, 2.4)
    # bocca e mento
    z += b(91, 109, 14, 9, 2.6) - b(91.5, 103.5, 1.3, 2.6, 0.9)
    if u not in ("ride",):
        z -= b(91.5, 117 + 0.4 * g, 8, 1.8, 1.7)
    z += b(91, 123 + g, 7.5 + 0.6 * p["mento"], 4.6, 3.0 + 0.25 * p["mento"])
    if p.get("fossetta"):
        z -= b(91.5, 124 + g, 1.0, 2.6, 1.3)
    if ride:                                                    # le pieghe del sorriso
        z -= b(74.5, 104, 1.6, 6.5, 1.8, 0.42) + b(107.8, 102.5, 1.4, 6, 1.6, -0.42)
    elif not d or p.get("eta"):
        z -= b(77, 103, 1.6, 5.5, 0.9 + p.get("eta", 0), 0.42) + b(106, 102, 1.4, 5, 0.8 + p.get("eta", 0), -0.42)
    if giu and p["stizza"] > 0.6:
        z += b(87, 68, 2.2, 3.2, 1.4) - b(88.8, 67, 0.8, 3.5, 1.4)
    return m, z


def dipingi_viso(q, p, u):
    x, y = q.x, q.y
    m, z = rilievo_viso(q, p, u)
    s, n = q.luce(z, giro=0.34)
    incavo = np.clip(sfuma(z, 5) - z, 0, 4)                     # negli incavi arriva meno cielo
    tono = p["buio"] + (p["chiaro"] - p["buio"]) * s ** 0.95 - 0.42 * incavo
    tono += 1.1 * campana(np.hypot((x - 101) / 11, (y - 50) / 8)) * s          # la fronte verso il sole
    tono += p.get("unto", 1.4) * q.lucido(n, 26)
    tono += 1.0 * np.clip(-n[0] - 0.55, 0, 1) * 2                # un filo di cielo viola che rientra da sinistra
    q.posa(m, "pelle", tono)
    q.viso = m
    # il rossore: guance, naso, orecchie
    if p.get("rossore"):
        q.tocca(-p["rossore"] * (campana(np.hypot((x - 67) / 7, (y - 94) / 5)) + 0.8 * campana(np.hypot((x - 109) / 5, (y - 93) / 5))), "pelle", m)


def naso(q, p):
    n, o = p["naso"], p["buio"] - 1.6
    g = n["giu"]
    q.tratto([(83.6, 97.4 + g), (84.4, 100 + g), (87.4, 100.9 + g)], 1.1, "pelle", o + 0.9, sfila=(0.5, 0.4))
    q.tratto([(85.6, 100.4 + g), (88.4, 99.6 + g), (91, 101.2 + g), (94.6, 101.4 + g)], 1.1, "pelle", o + 0.9, sfila=(0.3, 0.5))
    q.posa(q.tondo(87.6, 100.2 + g, 1.9 * n["largo"] ** 0.5, 0.85, -0.12), "pelle", o - 0.6), q.posa(q.tondo(97.2, 99.8 + g, 1.5 * n["largo"] ** 0.5, 0.8, 0.15), "pelle", o - 0.4)


def occhio(q, p, u, x, y, l, lato):
    """x, y al centro; l: mezza larghezza; lato: -1 l'occhio di qua (a sinistra), 1 quello verso il sole."""
    d = p.get("trucco", p["donna"])
    e = p["occhi"]
    alto = {"ride": 3.4, "storto": 3.7, "parla": 4.9, "serio": 4.6}.get(u, 0) * e["aperti"]
    basso = {"ride": 1.7, "storto": 2.5}.get(u, 2.9) * e["aperti"] ** 0.5
    ob = e["obliqui"]
    ext, inn = (x + lato * l, y - 0.4 - ob), (x - lato * l, y + 1.3)          # angolo di fuori e di dentro
    ciglio = p["ciglio"]
    if u == "chiusi":
        q.tratto([ext, (x + lato * l * 0.4, y + 2.6), (x - lato * l * 0.4, y + 3.2), inn], 1.9 if d else 1.5, "nero", 0.6, sfila=(0.1, 0.4))
        if d:
            for k, dy in ((0.95, 2.0), (0.7, 3.0), (0.4, 3.4)):
                q.tratto([(x + lato * l * k, y + 1.6), (x + lato * (l * k + 2.2), y + 1.6 + dy)], 0.9, "nero", 0.6, sfila=(0, 0.6))
        q.tratto([(x + lato * (l - 1), y - 3.4 - ob), (x + lato * l * 0.2, y - 5.0), (x - lato * l * 0.8, y - 2.4)], 1.0, "pelle", p["buio"] - 0.2, sfila=(0.3, 0.4))
        if p.get("ombretto"):
            q.tocca(1.0, "pelle", q.forma(ext, (x + lato * l * 0.4, y - 4), (x - lato * l * 0.5, y - 3), inn, (x, y + 2)))
        return
    sopra = [ext, (x + lato * l * 0.62, y - alto * 0.74 - ob * 0.6), (x + lato * 0.4, y - alto), (x - lato * l * 0.62, y - alto * 0.62), inn]
    sotto = [inn, (x - lato * l * 0.45, y + basso * 0.86), (x + lato * l * 0.3, y + basso), (x + lato * l * 0.8, y + basso * 0.45 - ob * 0.5)]
    m = q.forma(*sopra, *sotto[1:])
    # la palpebra e il trucco
    if p.get("ombretto"):
        pal = q.forma((ext[0] + lato * 2, ext[1] - 1.5), (x + lato * l * 0.8, y - alto - 1.9 - ob), (x, y - alto - 2.5), (x - lato * l * 0.7, y - alto - 0.6), inn, (x, y - alto + 1), ext)
        q.posa(pal & ~m & (q.m == q.nomi.index("pelle")), "ombretto", 1.2 + 1.6 * np.clip((x + 3 - q.x) / -12 + 0.5, 0, 1) + 0.12 * (q.y - y + 6))
    else:
        q.tocca(-0.9 * sfuma(q.tondo(x, y - alto * 0.5, l + 1, alto + 1), 1.2), "pelle")
    # il bianco, in ombra sotto la palpebra e verso gli angoli
    q.posa(m, "bianco", 5.2 - 2.6 * np.clip(1.6 - (q.y - y + alto) * 0.42, 0, 1) - 1.8 * np.clip(np.abs(q.x - x) / l - 0.45, 0, 1) - (0.9 if lato < 0 else 0))
    q.posa(m & q.tondo(inn[0] + lato * 0.8, inn[1] - 0.2, 1.4, 1.1), "pelle", p["buio"] + 1.6)
    # l'iride
    sg = {"storto": (-1.3, 0.4 + 1.3 * (1 - p["stizza"])), "ride": (0.6, 0.0)}.get(u, p.get("sguardo", (0.8, -0.1)))
    ix, iy, r = x + sg[0], y - alto * 0.18 + sg[1], 3.75
    ir = m & q.tondo(ix, iy, r)
    q.posa(ir, "iride", 1.3 + 0.62 * (q.y - iy + 1.2) + 0.25 * (q.x - ix)), q.posa(ir & ~q.tondo(ix, iy, r - 0.8), "iride", 0.0)
    q.posa(m & q.tondo(ix + 0.05, iy, 1.75), "nero", 0.0)
    # l'ombra della palpebra sull'occhio, poi i due lampi di luce
    q.tocca(-1.4 * np.clip(1.5 - (q.y - y + alto - 0.4) * 0.55, 0, 1), ("bianco", "iride"), m)
    q.posa(m & (np.abs(q.x - ix - 1.5) < 1.0) & (np.abs(q.y - iy + 1.5) < 1.0), "bianco", 7.0)
    q.posa(m & (np.abs(q.x - ix + 1.75) < 0.5) & (np.abs(q.y - iy - 1.75) < 0.5), "bianco", 4.4)
    # le linee: ciglia di sopra piene, di sotto appena accennate, piega della palpebra
    q.tratto(sopra, 2.7 if d else 1.9, "nero", 0.5, sfila=(0.12, 0.45))
    if d:
        q.tratto([(x + lato * l * 0.7, y - alto * 0.66 - ob * 0.6), (ext[0] + lato * 1.0, ext[1] - 0.6), (ext[0] + lato * (2.4 + ciglio), ext[1] - 2.3 - ciglio)], 1.9, "nero", 0.5, sfila=(0.2, 0.75))
        q.tratto([(x + lato * l * 0.35, y - alto), (x + lato * (l * 0.6 + 1.6), y - alto - 2.0 - ciglio * 0.5)], 1.0, "nero", 0.8, sfila=(0, 0.7))
    q.tratto([(x + lato * l * 0.95, y + 0.4 - ob), *sotto[::-1][:3], inn], 0.95, "pelle", p["buio"] - (0.6 if d else 0.1), sfila=(0.1, 0.5))
    if not p.get("ombretto"):
        dy = -2.2 if u != "storto" else -1.4
        q.tratto([(ext[0] - lato * 0.6, ext[1] - 2.0), (x + lato * l * 0.5, y - alto + dy - ob * 0.6), (x - lato * l * 0.35, y - alto + dy + 0.3), (inn[0] + lato * 1.0, inn[1] - 2.8)], 1.0, "pelle", p["buio"] - 0.1, sfila=(0.3, 0.4))
    if p.get("eta") or u == "ride":            # la borsa sotto l'occhio
        q.tratto([(x - lato * l * 0.7, y + basso + 1.7), (x, y + basso + 2.7), (x + lato * l * 0.7, y + basso + 1.6)], 1.0, "pelle", p["buio"] + 1.5, sfila=(0.4, 0.4))


def sopracciglia(q, p, u):
    s = p["ciglia"]
    su = {"ride": -1.8, "storto": 0.8, "parla": -1.2}.get(u, 0)
    dentro = {"storto": 2.6 * p["stizza"] - 2.2 * (1 - p["stizza"]), "ride": -0.8}.get(u, 0)
    a = s["arco"]
    for lato, x0, x1, y in ((-1, 83.5, 62.0, 69.5), (1, 95.5, 112.6, 69.0)):
        y += su + s.get("y", 0)
        sev = s.get("severe", 0) if u not in ("ride", "storto") else 0
        pt = [(x0, y - 0.2 + sev + dentro), (x0 + (x1 - x0) * 0.33, y - 1.3 - a * 0.5 + 0.3 * sev + dentro * 0.4), (x0 + (x1 - x0) * 0.68, y - 1.8 - a), (x1, y + 1.4 - a * 0.2)]
        if lato > 0 and p.get("alza") and u in ("serio", "parla"):          # un sopracciglio più su dell'altro
            pt = [(px, py - p["alza"] * (0.4 + 0.6 * k / 3)) for k, (px, py) in enumerate(pt)]
        g = s["grosse"]
        fin, k, v, t, _ = q.nastro(pt, lambda r: g / 2 * (0.75 + 0.5 * r if r < 0.4 else 0.95 * (1 - ((r - 0.4) / 0.6) ** 1.8) + 0.12))
        r = np.random.default_rng(5 + lato)
        q.m[fin][k] = q.nomi.index("peli")
        q.t[fin][k] = (s["tono"] + 0.9 * np.sin(t * 34 + v * 2.2) * (g > 2.4) + (0.6 if lato > 0 else 0))[k]
        if g > 2.6:                             # i peli che escono all'inizio
            for i in range(4):
                xx = x0 + (x1 - x0) * (0.02 + 0.09 * i)
                yy = y - 0.2 + sev + dentro * (1 - i / 5) - i * 0.5
                q.tratto([(xx, yy + 1.4), (xx + lato * 1.2, yy - g * 0.62 - r.random())], 0.8, "peli", s["tono"], sfila=(0, 0.5))


def bocca(q, p, u):
    d, l = p["donna"], p["labbra"]
    x, y = 91.3, 109.6 + 0.3 * p["lungo"]
    w, sp = l["larga"], l["piene"]
    mat, bt, st = ("rossetto", 3.0, 1.0) if "rossetto" in q.nomi else ("pelle", p["chiaro"] - 3.6 + p.get("labbro", 0), -1.3)
    def labbro_su(cl, cr, my, arco):
        q.posa(q.forma(cl, (x - w * 0.45, my - 1.9 * sp), (x - 2.2, my - 2.9 * sp - arco), (x + 0.4, my - 2.0 * sp - arco), (x + 2.8, my - 2.9 * sp - arco), (x + w * 0.5, my - 1.9 * sp), cr, (x + w * 0.3, my + 0.7), (x - w * 0.35, my + 0.7)), mat, bt + st - 0.3 + 0.09 * (q.x - x) + (0 if mat == "pelle" else -0.5))
    def labbro_giu(cl, cr, my, h):
        m = q.forma(cl, (x - w * 0.5, my + 0.1), (x, my + 0.4), (x + w * 0.5, my - 0.1), cr, (x + w * 0.52, my + h * 0.76), (x + 0.6, my + h), (x - w * 0.5, my + h * 0.8))
        q.posa(m, mat, bt + 0.6 * (mat != "pelle") + 1.5 * campana((q.y - my - h * 0.42) / 1.1) * campana((q.x - x - 2) / (w * 0.42)) - 0.32 * np.clip(q.y - my - h * 0.55, 0, 4) + 0.05 * (q.x - x))
        if mat != "pelle":                     # il lucido del rossetto
            q.posa(m & q.tondo(x + 2.6, my + h * 0.42, 2.1, 0.75), mat, 6.0)
        q.tocca(-1.2 * sfuma(q.tondo(x + 0.3, my + h + 1.5, w * 0.5, 1.1), 0.7), "pelle", ~m)
    o = p["buio"] - 1.2
    if u == "ride":
        cl, cr = (x - w - 1.8, y - 3.4), (x + w + 0.6, y - 4.2)
        apre = 6.6
        vano = q.forma(cl, (x - w * 0.5, y - 1.6), (x, y - 0.8), (x + w * 0.5, y - 2.0), cr, (x + w * 0.62, y + apre * 0.5), (x + 0.4, y + apre), (x - w * 0.62, y + apre * 0.62))
        labbro_su((cl[0] - 0.4, cl[1]), (cr[0] + 0.4, cr[1]), y - 1.0, 0)
        labbro_giu((x - w * 0.86, y + 0.8), (x + w * 0.8, y - 0.2), y + apre * 0.66, 3.9 * sp ** 0.6)
        q.posa(vano, "bocca", 0.8)
        q.posa(vano & q.tondo(x + 0.4, y + apre + 0.8, w * 0.44, 3.0), "bocca", 3.0)          # la lingua
        denti = vano & (q.y < y + apre * 0.36 + 0.035 * (q.x - x) ** 2 * -0.35)
        q.posa(denti, "bianco", 6.3 - 0.34 * np.abs(q.x - x - 2) ** 0.85 - 1.0 * np.clip(y - 0.6 - q.y, 0, 2))
        for i in (-3, -2, -1, 0, 1, 2, 3):
            q.tocca(-1.0, "bianco", denti & (np.abs(q.x - x - 0.4 - i * 3.0) < 0.22))
        q.tratto([(cl[0] - 0.8, cl[1] - 0.8), (x - w * 0.5, y - 1.8), (x, y - 1.0), (x + w * 0.5, y - 2.2), (cr[0] + 0.8, cr[1] - 0.8)], 1.1, "pelle", o, sfila=(0.15, 0.15))
        for cx, cy, s in ((cl[0] - 1.0, cl[1] - 0.6, -1), (cr[0] + 1.0, cr[1] - 0.6, 1)):
            q.tratto([(cx, cy + 1.0), (cx + s * 0.8, cy - 0.6), (cx + s * 0.2, cy - 2.2)], 1.1, "pelle", o + 1.0, sfila=(0.4, 0.5))
    elif u == "parla":
        cl, cr = (x - w * 0.80, y - 0.2), (x + w * 0.80, y - 0.9)
        vano = q.forma(cl, (x - 2.5, y - 2.4), (x + 0.5, y - 1.9), (x + 3, y - 2.5), cr, (x + w * 0.45, y + 3.4), (x + 0.4, y + 4.6), (x - w * 0.5, y + 3.4))
        labbro_su(cl, cr, y - 1.8, 0.4), labbro_giu((cl[0] + 0.6, cl[1] + 0.6), (cr[0] - 0.6, cr[1] + 0.6), y + 3.2, 3.9 * sp ** 0.7)
        q.posa(vano, "bocca", 0.7), q.posa(vano & q.tondo(x + 0.4, y + 5.0, w * 0.42, 2.0), "bocca", 2.8)
        q.posa(vano & (q.y < y + 0.1), "bianco", 5.4 - 0.26 * np.abs(q.x - x - 1.5))
        q.tratto([cl, (x - 2.5, y - 2.5), (x + 0.5, y - 2.0), (x + 3, y - 2.6), cr], 0.9, "pelle", o, sfila=(0.2, 0.2))
    elif p.get("ghigno") and u != "storto":          # il sorriso che non si spegne mai, nemmeno da serio
        cl, cr = (x - w - 0.9, y - 2.2), (x + w + 0.2, y - 3.0)
        vano = q.forma(cl, (x - w * 0.5, y - 0.9), (x, y - 0.3), (x + w * 0.5, y - 1.3), cr, (x + w * 0.62, y + 2.3), (x + 0.4, y + 3.7), (x - w * 0.62, y + 2.7))
        labbro_su(cl, cr, y - 0.6, 0), labbro_giu((x - w * 0.84, y + 0.8), (x + w * 0.78, y), y + 2.3, 3.9 * sp ** 0.6)
        q.posa(vano, "bianco", 6.0 - 0.30 * np.abs(q.x - x - 2) ** 0.9 - 0.9 * np.clip(y + 0.2 - q.y, 0, 2))
        for i in (-3, -2, -1, 0, 1, 2, 3):
            q.tocca(-0.9, "bianco", vano & (np.abs(q.x - x - 0.4 - i * 3.0) < 0.2))
        if p["ghigno"] == "oro":
            q.posa(vano & (np.abs(q.x - x - 7.9) < 1.4) & (q.y < y + 2.4), "oro", 4.6)
        q.tratto([(cl[0] - 0.8, cl[1] - 0.7), (x - w * 0.5, y - 1.3), (x, y - 0.6), (x + w * 0.5, y - 1.6), (cr[0] + 0.8, cr[1] - 0.7)], 1.0, "pelle", o, sfila=(0.15, 0.15))
        for cx, cy, s in ((cl[0] - 0.9, cl[1] - 0.5, -1), (cr[0] + 0.9, cr[1] - 0.5, 1)):
            q.tratto([(cx, cy + 0.9), (cx + s * 0.8, cy - 0.5), (cx + s * 0.2, cy - 2.0)], 1.0, "pelle", o + 1.2, sfila=(0.4, 0.5))
    else:
        giu, su = (2.4, 0) if u == "storto" else (0, p.get("sorriso", 0))
        qua = p.get("sorriso_qua", su * 0.4) if u != "storto" else 0          # l'angolo di qua, per chi sorride solo da questa parte
        cl, cr = (x - w, y + giu * 0.9 - qua + 0.3), (x + w - 0.8, y + giu - su - 0.5)
        my = y - (0.8 if u == "storto" else 0)
        labbro_su(cl, cr, my, 0), labbro_giu((cl[0] + 1.0, cl[1]), (cr[0] - 1.0, cr[1]), my, 4.3 * sp)
        q.tratto([cl, (x - w * 0.45, my + 0.5), (x - 0.4, my + 0.1), (x + 2.6, my + 0.5), (x + w * 0.55, my), cr], 1.25, "bocca" if mat != "pelle" else "pelle", 0.8 if mat != "pelle" else o - 0.3, sfila=(0.2, 0.2))
        for (cx, cy), s in ((cl, -1), (cr, 1)):          # gli angoli
            q.tocca(-1.5 * sfuma(q.tondo(cx + s * 0.8, cy + (0.9 if u == "storto" else -0.1), 1.7, 1.2), 0.6), "pelle")
        if u == "storto":
            q.tratto([(cr[0] + 1.6, cr[1] - 4), (cr[0] + 2.6, cr[1] - 0.6), (cr[0] + 1.8, cr[1] + 2.6)], 1.0, "pelle", o + 1.6, sfila=(0.5, 0.5))


def orecchio(q, p):
    m = q.forma((56.5, 74), (51.4, 72), (48.2, 76), (48.4, 84), (51, 92), (54.4, 96), (57.5, 94))
    z = q.gonfia(m, 4, 4, 0.8)
    s, _ = q.luce(z, giro=0.5)
    q.posa(m, "pelle", p["buio"] + 0.4 + 3.4 * s)
    q.tratto([(55.6, 77), (52.2, 75.2), (50.6, 79), (51.4, 85), (53.8, 88)], 1.2, "pelle", p["buio"] - 0.5, sfila=(0.2, 0.4)), q.tratto([(54.8, 81), (53.4, 84), (55, 87)], 1.4, "pelle", p["buio"] - 0.9, sfila=(0.3, 0.3))


def collo(q, p):
    k = p["collo"]
    m = q.forma((64 - k, 96), (106 + k, 94), (106.5 + k, 116), (109 + k, 128), (124, 138), (100, 158), (72, 158), (44, 140), (60 - k, 130), (63.5 - k, 116))
    x, y = q.x, q.y
    z = q.gonfia(m, 20, 15, 2.5)
    z += 2.0 * campana((x - 101 + (y - 116) * 0.42) / 2.8) * (y > 104) * (1.0 if not p["donna"] else 0.8) + 1.4 * campana((x - 75 - (y - 116) * 0.36) / 2.8) * (y > 104)          # i due tendini
    z += 1.6 * campana(np.hypot((x - 80) / 13, (y - 145) / 2.6)) + 1.6 * campana(np.hypot((x - 101) / 12, (y - 144.5) / 2.6))       # le clavicole
    if not p["donna"]:
        z += 2.2 * campana(np.hypot((x - 91) / 3.2, (y - 131 - p["lungo"]) / 3.4))
    s, _ = q.luce(z, giro=0.35)
    q.posa(m, "pelle", p["buio"] - 0.2 + (p["chiaro"] - p["buio"] - 0.8) * s)
    # la mandibola fa ombra: netta, tagliata verso il sole
    g = p["lungo"]
    om = q.forma((56, 96), (112, 96), (109 + k, 112), (106 + k, 121 + g), (99, 131 + g), (89, 136 + g), (74, 134 + g), (60 - k, 126))
    q.tocca(-3.1 * sfuma(om, 0.9), "pelle", m)
    if p.get("paffuto", 0) >= 1.5:          # il secondo mento
        f = p["paffuto"]
        m = q.forma((66 - f, 113), (69.4 - f, 126 + g), (79, 133 + g + f), (90, 135 + g + f), (101, 132 + g + f), (107 + 0.6 * f, 123.6 + g), (108.4 + 0.6 * f, 112))
        s, _ = q.luce(q.gonfia(m, 9, 8, 1.4), giro=0.3)
        q.posa(m, "pelle", p["buio"] - 0.5 + (p["chiaro"] - p["buio"] - 1.8) * s)


# --------------------------------------------------------------------------------------------------------------------------- i vestiti

def stoffa(q, m, mat, z, base, forte, lucido=0.0, quanto=14, giro=0.2):
    s, n = q.luce(z, giro=giro)
    t = base + forte * s
    if lucido:
        t = t + lucido * q.lucido(n, quanto)
    q.posa(m, mat, t)


def spalle(q, mat, base, forte, lucido=0.0, quanto=14, pieghe=(), larga=0.0):
    a = larga
    q.collo_nudo = q.copia()
    m = q.forma((-14 - a, 176), (-4 - a, 156), (12 - a, 146.5), (34, 140), (54, 131), (66, 127), (106, 126), (118, 130), (138, 139), (156 + a, 146), (170 + a, 156), (182 + a, 176), (84, 190))
    z = q.gonfia(m, 24, 19, 2.5)
    x, y = q.x, q.y
    for cx, cy, sx, sy, gira, alto in pieghe:
        k, s = cos(gira), sin(gira)
        dx, dy = x - cx, y - cy
        z += alto * campana(np.hypot((dx * k + dy * s) / sx, (dy * k - dx * s) / sy))
    stoffa(q, m, mat, z, base, forte, lucido, quanto)
    return m


def pezza(q, mat, base, forte, *punti, raggio=2.2, alto=2.0, ombra=2.0, dritta=True, lucido=0.0, orlo=None, su=None):
    """Un pezzo di stoffa cucito sopra: bavero, tasca, collo. Getta un'ombra sotto di sé."""
    m = q.forma(*punti, dritta=dritta)
    if ombra:
        q.ombra_di(m, -1.6, 2.2, 0.9, ombra, su)
    z = q.gonfia(m, raggio, alto, 0.7)
    stoffa(q, m, mat, z, base, forte, lucido)
    if orlo is not None:
        q.t[m & ~np.roll(np.roll(m, K, 1), -K, 0) & m] += orlo          # il filo di luce sul bordo verso il sole
    return m


def cucitura(q, punti, mat, tono, passo=2.4):
    from pennello import curva
    p = curva(punti, False, 14)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    for d in np.arange(0, s[-1] - passo * 0.55, passo):
        a, b = ([np.interp(v, s, p[:, i]) for i in (0, 1)] for v in (d, d + passo * 0.58))
        q.tratto([a, b], 0.95, mat, tono)


SCOLLI = {          # dove si vede la pelle sotto il mento
    "tonda": [(58, 108), (63, 130), (72, 140), (88, 145), (101, 140), (107.5, 129), (112, 108)],
    "ampia": [(58, 108), (65, 132), (74, 150), (88, 157), (100, 150), (106, 131), (112, 108)],
    "aperta": [(58, 108), (66, 127), (78, 146), (88.5, 162), (97, 146), (105.5, 126), (112, 108)],
}


def maglia(q, p, *area):
    """Quello che si vede fra i due baveri: maglietta, lupetto o camicia aperta."""
    m = q.forma(*area, dritta=True)
    tipo, b = p.get("scollo", "lupetto"), p["maglia_tono"]
    q.posa(m, "maglia", b + 0.03 * (q.x - 84) - 0.04 * (q.y - 140) - 1.3 * campana((q.x - 76 - (q.y - 150) * 0.3) / 1.6) - 0.9 * campana((q.x - 97 + (q.y - 150) * 0.25) / 1.5))
    if tipo == "lupetto":
        q.tocca(-1.9 * sfuma(q.forma((58, 118), (112, 118), (104, 133), (90, 142), (72, 139), dritta=True), 1.6), "maglia")
        q.tratto([(68, 133), (77, 143.6), (89, 147.4), (99, 143.4), (105.6, 131)], 1.4, "maglia", b - 1.6), q.tratto([(68, 134.4), (77, 145), (89, 148.8), (99, 144.8), (105.6, 132.4)], 1.2, "maglia", b + 1.2)
        return
    nudo = q.forma(*SCOLLI[tipo], dritta=tipo == "aperta")
    k = nudo & (q.collo_nudo.m > 0) & (m | (q.y < 128) | (q.m == q.nomi.index("stoffa")) & (np.abs(q.x - 86) < 20 - (q.y - 128) * 0.35))
    q.m[k], q.t[k] = q.collo_nudo.m[k], q.collo_nudo.t[k]
    if tipo == "tonda":
        pt = [(62.4, 128), (72, 140.4), (88, 145.6), (101.4, 140.2), (108, 128)]
        q.tratto(pt, 3.0, "maglia", b - 0.9), q.tratto([(x, y - 0.5) for x, y in pt], 1.6, "maglia", b + 1.5)
    elif tipo == "ampia":
        q.tratto([(65, 132), (74, 150), (88, 157), (100, 150), (106, 131)], 1.5, "maglia", b + 1.5)
        for i in np.linspace(0, 1, 26):          # una catenina
            x = 66 + 39 * i
            q.posa(q.tondo(x, 129 + 19 * (1 - (2 * i - 1) ** 2) ** 0.8, 0.62), "oro", 3.0 + 3.0 * i)
        q.posa(q.tondo(86, 150.6, 2.2, 2.6), "oro", 2.4), q.posa(q.tondo(86.4, 150, 1.2, 1.5), "oro", 5.6)
    else:                                        # la camicia, con il suo colletto
        for s, x0 in ((-1, 66), (1, 105.6)):
            pezza(q, "maglia", b - 0.6 + 0.7 * (s > 0), 2.6, (x0 + s * 2, 122), (x0 + s * 8, 130), (x0 - s * 4, 149), (x0 - s * 14, 141), (x0 - s * 8, 133), raggio=2, alto=1.8, orlo=0.8, ombra=1.6)
        q.posa(q.tondo(88.4, 166, 1.1), "bianco", 6)


def giacca_jeans(q, p):
    x, y = q.x, q.y
    PIEGHE = ((24, 152, 2.4, 12, -0.5, 1.6), (30, 160, 2.4, 9, -0.2, 1.5), (146, 152, 2.4, 11, 0.55, 1.6), (138, 161, 2.4, 9, 0.2, 1.5), (52, 140, 2, 9, -0.9, 1.2), (120, 139, 2, 9, 0.9, 1.2))
    m = spalle(q, "stoffa", 0.6, 5.0, pieghe=PIEGHE, larga=-9 if p["donna"] else 0)
    r = np.random.default_rng(8)
    grana = nd_grana(r, q)
    q.tocca(0.55 * grana, "stoffa")
    maglia(q, p, (63, 122), (107, 121), (98, 150), (93, 172), (78, 172), (73, 150))
    for s, cx in ((-1, 63), (1, 107)):                      # patta dei bottoni, colletto, tasche
        q.tratto([(cx + s * 1, 131), (cx - s * 11, 152), (cx - s * 14, 170)], 1.1, "stoffa", 0.3)
        ch = 1.2 if s > 0 else 0.0
        pezza(q, "stoffa", 1.6 + ch, 4.2, (cx - s * 1, 121.5), (cx + s * 9, 126), (cx + s * 22, 138.5), (cx + s * 11, 150), (cx - s * 3, 143), (cx - s * 8, 137), orlo=0.9)
        cucitura(q, [(cx + s * 9, 128.6), (cx + s * 19.4, 138.6), (cx + s * 10.6, 147.4), (cx - s * 1.5, 141.4)], "filo", 3.2 + ch)
        tx = cx + s * 27
        pezza(q, "stoffa", 1.0 + ch, 4.0, (tx - 10, 153.5), (tx + 10, 153.5), (tx + 10, 159), (tx, 163), (tx - 10, 159), orlo=0.7, ombra=1.6)
        cucitura(q, [(tx - 8.6, 158), (tx, 161.4), (tx + 8.6, 158)], "filo", 3.0 + ch)
        q.posa(q.tondo(tx, 159, 1.5), "metallo", 2.0), q.posa(q.tondo(tx + 0.4, 158.6, 0.8), "metallo", 5.5)
    return m


def nd_grana(r, q):
    from scipy import ndimage as nd
    g = nd.gaussian_filter(r.normal(0, 1, q.t.shape), (0.6 * K, 0.25 * K))
    return (g / g.std()).astype(np.float32)


def giacca_pelle(q, p):
    PIEGHE = ((20, 150, 2.6, 13, -0.6, 2.6), (32, 156, 2.4, 12, -0.35, 2.4), (44, 146, 2.0, 9, -0.9, 1.8), (148, 150, 2.6, 13, 0.6, 2.6), (136, 157, 2.4, 11, 0.3, 2.4), (125, 144, 2, 9, 0.9, 1.8), (8, 158, 2.6, 10, -0.2, 2.2), (160, 159, 2.6, 10, 0.2, 2.2))
    m = spalle(q, "stoffa", 0.2, 3.4, lucido=5.2, quanto=17, pieghe=PIEGHE, larga=-9 if p["donna"] else 0)
    maglia(q, p, (62, 122), (108, 121), (100, 148), (92, 172), (77, 172), (70, 148))
    for s, cx in ((-1, 62), (1, 108)):
        ch = 0.9 if s > 0 else 0.0
        # il revers, poi il collo sopra
        pezza(q, "stoffa", 0.45 + ch, 3.4, (cx - s * 2, 133), (cx + s * 15, 141), (cx + s * 24.5, 151), (cx + s * 10, 156.5), (cx - s * 10, 172), (cx - s * 21, 172), (cx - s * 12, 152), raggio=3, alto=2.6, lucido=3.0, orlo=1.6)
        pezza(q, "stoffa", 0.9 + ch, 3.6, (cx - s * 1, 119.5), (cx + s * 8, 123), (cx + s * 23, 137), (cx + s * 13.5, 146), (cx - s * 1, 138), (cx - s * 7, 132), raggio=3, alto=2.8, lucido=3.4, orlo=1.8)
        for bx, by in ((cx + s * 17.5, 138.3), (cx + s * 18.5, 150.6)):
            q.posa(q.tondo(bx, by, 1.7), "metallo", 1.2), q.posa(q.tondo(bx + 0.3, by - 0.4, 0.95), "metallo", 5.8)
        # spallina
        pezza(q, "stoffa", 0.9 + ch, 3.4, (cx + s * 28, 135.4), (cx + s * 47, 143.2), (cx + s * 45.5, 148), (cx + s * 26.5, 140.4), raggio=2, alto=1.8, lucido=2.6, orlo=1.2, ombra=1.6)
        q.posa(q.tondo(cx + s * 31, 138.8, 1.3), "metallo", 1.4), q.posa(q.tondo(cx + s * 31 + 0.3, 138.4, 0.7), "metallo", 5.6)
    z = [(117, 172), (119.5, 162), (124, 153)]                 # la cerniera di traverso
    q.tratto(z, 3.2, "stoffa", 0.0), q.tratto(z, 1.5, "metallo", 2.2)
    for i in np.linspace(0, 1, 11):
        a = (117 + 7 * i ** 1.2, 171 - 18 * i)
        q.posa(q.tondo(*a, 0.55), "metallo", 5.6)
    q.posa(q.forma((123, 153.5), (126, 153), (127.4, 159), (124.8, 159.8), dritta=True), "metallo", 4.6)
    return m


def giacca_corsa(q, p):
    PIEGHE = ((18, 152, 2.6, 12, -0.5, 1.8), (30, 158, 2.4, 10, -0.2, 1.6), (150, 152, 2.6, 12, 0.5, 1.8), (139, 159, 2.4, 10, 0.2, 1.6), (52, 141, 2, 9, -0.9, 1.3), (120, 140, 2, 9, 0.9, 1.3))
    m = spalle(q, "stoffa", 0.8, 4.6, lucido=1.6, quanto=10, pieghe=PIEGHE, larga=-9 if p["donna"] else 0)
    x, y = q.x, q.y
    luce = np.clip(q.t - 0.8, 0, 5)
    for (a, b), larga in (((131, 120), 6.5), ((141.5, 129), 2.6), ((37, 48), 6.5), ((27.5, 40), 2.6)):          # le righe, che seguono le pieghe
        alto, basso = a, b
        k = m & (np.abs(x - (alto + (basso - alto) * (y - 134) / 38)) < larga / 2)
        q.posa(k, "riga", (1.6 + luce * 1.05) if not isinstance(luce, float) else 3)
    maglia(q, p, (62, 122), (108, 121), (99, 147), (91, 172), (79, 172), (72, 148))
    for s, cx in ((-1, 62), (1, 108)):                      # il collo alla coreana, a coste
        ch = 1.0 if s > 0 else 0.0
        pezza(q, "stoffa", 1.0 + ch, 4.0, (cx - s * 1, 120.5), (cx + s * 9, 125), (cx + s * 13, 131), (cx + s * 3, 146), (cx - s * 10, 160), (cx - s * 13, 156), (cx - s * 4, 140), raggio=2.6, alto=2.6, orlo=1.2)
        for i in range(6):
            q.tratto([(cx + s * (8.5 - i * 3.4), 128 + i * 4.8), (cx + s * (4.2 - i * 3.4), 125.4 + i * 4.8)], 0.9, "stoffa", 1.0 + ch, su="stoffa")
    q.tratto([(85.2, 158), (85, 172)], 1.6, "metallo", 3.4)
    if p.get("toppa"):                                       # la toppa del club
        q.posa(q.tondo(49, 157, 7.2), "riga", 2.4), q.posa(q.tondo(49, 157, 5.8), "toppa", 2.2), q.posa(q.forma((49, 152.4), (50.4, 155.6), (53.8, 155.8), (51.2, 158), (52.2, 161.4), (49, 159.4), (45.8, 161.4), (46.8, 158), (44.2, 155.8), (47.6, 155.6), dritta=True), "riga", 5.4)
    return m


def pieghe_camicia():
    return ((22, 152, 2.4, 12, -0.5, 1.5), (34, 159, 2.2, 9, -0.25, 1.3), (147, 152, 2.4, 11, 0.55, 1.5), (135, 160, 2.2, 9, 0.2, 1.3), (54, 142, 2, 9, -0.9, 1.1), (118, 141, 2, 9, 0.9, 1.1))


def quadri(q, m):
    """La trama scozzese: due serie di righe che seguono la spalla, più scure dove si incrociano."""
    lum = np.clip(q.t, 0, 7)
    yy = q.y - 0.30 * np.abs(q.x - 85)
    xx = q.x + np.sign(q.x - 85) * (q.y - 126) * -0.16
    a, b = np.mod(xx + 3, 17) < 7.0, np.mod(yy + 5, 14) < 5.6
    q.posa(m & (a ^ b), "quadro", 0.4 + lum * 0.92), q.posa(m & a & b, "quadro", -0.6 + lum * 0.66)
    q.posa(m & ((np.abs(np.mod(xx + 3, 17) - 12) < 0.55) | (np.abs(np.mod(yy + 5, 14) - 9.8) < 0.5)), "filo", 0.8 + lum * 0.85)


def colletto(q, b, forte, ch=1.0, orlo=0.9, stretto=0.0, mat="stoffa"):
    for s, x0 in ((-1, 64 + stretto), (1, 106.4 - stretto)):
        pezza(q, mat, b + ch * (s > 0), forte, (x0 - s * 1, 120.5), (x0 + s * 8, 126), (x0 + s * 10, 139), (x0 - s * 3, 149), (x0 - s * 14, 142), (x0 - s * 8, 132), raggio=2.2, alto=2.0, orlo=orlo)


def camicia(q, p):
    """Una camicia: a quadri e aperta sulla maglietta, da lavoro con il nome cucito, o bianca con la cravatta."""
    m = spalle(q, "stoffa", 0.8, 4.9, pieghe=pieghe_camicia(), larga=p.get("larga", 0))
    q.tocca(0.35 * nd_grana(np.random.default_rng(18), q), "stoffa")
    if p.get("quadro"):
        quadri(q, m)
    if p.get("righe"):          # la tela da lavoro a righine
        xx = q.x + np.sign(q.x - 85) * (q.y - 126) * -0.14
        q.tocca(-1.5, "stoffa", m & (np.abs(np.mod(xx, 6.0) - 3) < 0.62))
    if p.get("cravatta"):
        fascia_ = q.forma((60, 126), (110, 125), (106, 140), (88, 150), (68, 141), dritta=True)
        q.posa(fascia_, "stoffa", 2.2 + 0.03 * (q.x - 84)), q.tocca(-1.6 * sfuma(q.forma((58, 116), (112, 116), (106, 131), (90, 139), (70, 134), dritta=True), 1.2), "stoffa")
        q.tratto([(87.4, 146), (87, 170)], 1.0, "stoffa", 1.6, su="stoffa")
        pezza(q, "cravatta", 0.8, 3.6, (81.5, 146), (93.5, 145.6), (96.5, 170), (77.5, 170), raggio=3, alto=2.2, ombra=1.8)
        nodo = pezza(q, "cravatta", 1.3, 4.0, (79.5, 137.5), (96, 137), (93, 147.4), (82.5, 147.8), raggio=3, alto=2.6, ombra=1.6)
        for i in range(5):
            q.tratto([(77.5 + i * 0.4, 154 + i * 6.4), (96, 148.8 + i * 6.4)], 1.5, "cravatta", 4.6, su="cravatta")
        q.tocca(-1.0 * campana((q.x - 84 - (q.y - 137) * 0.2) / 1.1), "cravatta", nodo)
        colletto(q, 2.0, 4.2, 0.7, 1.0, 1.5)
        q.posa(rettangolo(q, 80.5, 155, 95.5, 156.8), "metallo", 2.4 + 0.24 * (q.x - 80))          # il fermacravatta
    else:
        maglia(q, p, (64, 122), (106.5, 121), (100, 146), (90, 168), (82, 168), (74, 147))
        colletto(q, 1.4, 4.4, 0.9)
        if p.get("quadro"):
            quadri(q, q.forma((106.4, 120.5), (114.4, 126), (116.4, 139), (103.4, 149), (92.4, 142), (98.4, 132)) & (q.m == q.nomi.index("stoffa"))), quadri(q, q.forma((64, 120.5), (56, 126), (54, 139), (67, 149), (78, 142), (72, 132)) & (q.m == q.nomi.index("stoffa")))
        for s, x0 in ((-1, 67), (1, 103.4)):          # il bordo del colletto torna in vista
            q.tratto([(x0 + s * 13, 139), (x0, 149), (x0 - s * 11, 142)], 1.0, "stoffa", 0.4 if s < 0 else 1.0, sfila=(0.2, 0.2))
    if p.get("penne"):          # il taschino con le penne e il cartellino della fabbrica
        pezza(q, "stoffa", 1.8, 4.0, (112, 153), (133, 153), (133, 172), (112, 172), orlo=0.8, ombra=1.4)
        for x, mat, t in ((116, "nero", 2.2), (120, "rosso", 3.2), (124, "metallo", 4.0)):
            q.posa(rettangolo(q, x, 146.6, x + 2.6, 154.4), mat, t), q.posa(rettangolo(q, x + 1.6, 147, x + 2.6, 154.4), mat, t + 1.8), q.posa(rettangolo(q, x + 0.6, 149, x + 1.6, 157), "metallo", 5.4)
        k = q.forma((36, 150), (56, 148), (57.6, 162), (37.6, 164), dritta=True)
        q.ombra_di(k, -1, 2, 0.7, 1.6, "stoffa"), q.posa(k, "bianco", 5.4), q.posa(q.forma((38, 151.6), (45, 150.9), (46.2, 161), (39.2, 161.7), dritta=True), "pelle", 5.0), q.posa(q.forma((38, 151.6), (45, 150.9), (45.4, 154), (38.4, 154.7), dritta=True), "nero", 1.6)
        for i, l in enumerate((8, 6, 7.4)):
            q.tratto([(47.6 + i * 0.3, 152.8 + i * 3), (47.6 + i * 0.3 + l, 152 + i * 3)], 1.0, "rosso" if i == 0 else "nero", 2.4)
        q.posa(rettangolo(q, 44.4, 146.4, 48.4, 149.6), "metallo", 4.6)
    if p.get("nome_cucito"):          # il nome ricamato sul petto, come nelle stazioni di servizio
        q.posa(q.tondo(128, 153.6, 20, 8), "rosso", 1.4), q.posa(q.tondo(128, 153.6, 18.8, 6.9), "bianco", 5.0 + 0.05 * (q.x - 128)), scrivi(q, p["nome_cucito"], 128.5, 154, "rosso", 1.8)
        q.posa(q.tondo(42, 154, 8.4, 8.4), "rosso", 1.2), q.posa(q.tondo(42, 154, 7.2, 7.2), "oro", 3.4 + 0.12 * (q.x - 42)), q.posa(q.forma((42, 148), (46.4, 155.6), (45, 159), (42, 160.2), (39, 159), (37.6, 155.6)), "rosso", 2.6), q.posa(q.tondo(43.4, 156, 1.3, 1.8), "rosso", 5.2)
    return m


def rettangolo(q, x0, y0, x1, y1):
    return (q.x > x0) & (q.x < x1) & (q.y > y0) & (q.y < y1)


def scrivi(q, testo, x, y, mat, tono, doppio=0, dentro=None):
    from paesaggio import lettere
    a = lettere(testo, doppio)
    h, w = a.shape
    x0, y0 = int(round(x - w / 2)) * K, int(round(y - h / 2)) * K
    b = np.repeat(np.repeat(a, K, 0), K, 1)[: max(0, H * K - y0)]
    m = np.zeros(q.m.shape, bool)
    m[y0 : y0 + b.shape[0], x0 : x0 + b.shape[1]] = b
    q.posa(m if dentro is None else m & dentro, mat, tono)
    return m


def giubbotto_squadra(q, p):
    """Il giubbotto della squadra: corpo di lana, maniche di pelle chiara, bordi a coste e la lettera di ciniglia."""
    PIEGHE = ((18, 152, 2.6, 13, -0.5, 2.2), (30, 160, 2.4, 10, -0.2, 1.8), (150, 152, 2.6, 13, 0.5, 2.2), (140, 160, 2.4, 10, 0.2, 1.8), (52, 141, 2, 9, -0.9, 1.4), (120, 140, 2, 9, 0.9, 1.4))
    m = spalle(q, "stoffa", 0.7, 4.8, pieghe=PIEGHE, larga=p.get("larga", 0))
    lum = np.clip(q.t - 0.7, 0, 5)
    q.tocca(0.5 * nd_grana(np.random.default_rng(28), q), "stoffa")
    for s in (-1, 1):                       # le maniche partono sotto la cucitura della spalla
        k = m & ((q.x < 33 + (q.y - 140) * 0.22) if s < 0 else (q.x > 137 - (q.y - 140) * 0.22))
        q.posa(k, "manica", 0.9 + lum * 1.12)
        a, b = (33, 40) if s < 0 else (137, 130)
        q.tratto([(a, 140), ((a + b) / 2 - s * 0.4, 156), (b, 172)], 1.3, "stoffa", 0.2)
    maglia(q, p, (62, 122), (108, 121), (101, 147), (93, 172), (78, 172), (71, 148))
    for s, cx in ((-1, 62), (1, 108)):          # il collo a coste con due righe chiare
        ch = 0.9 if s > 0 else 0.0
        z = pezza(q, "stoffa", 0.9 + ch, 4.0, (cx - s * 1, 120), (cx + s * 9, 124.6), (cx + s * 12.5, 131), (cx + s * 3, 146), (cx - s * 11, 162), (cx - s * 14, 158), (cx - s * 5, 140), raggio=2.6, alto=2.6, orlo=0.8)
        for d in (2.2, 6.0):
            q.tratto([(cx + s * (11.6 - d), 126 + d * 0.1), (cx + s * (9.4 - d), 137), (cx + s * (0.6 - d), 148.6), (cx - s * (8.4 + d * 0.5), 159)], 1.3, "manica", 4.0 + ch, su="stoffa")
        for i in range(7):
            q.tratto([(cx + s * (9.4 - i * 3.2), 127 + i * 4.7), (cx + s * (5.4 - i * 3.2), 124.4 + i * 4.7)], 0.8, "stoffa", 0.6 + ch, su="stoffa")
    q.tratto([(85.6, 160), (85.4, 172)], 1.2, "stoffa", 0.2), q.posa(q.tondo(89, 162.4, 1.9), "metallo", 1.8), q.posa(q.tondo(89.5, 161.9, 1.0), "metallo", 5.6)
    t = np.zeros(q.m.shape, bool)
    from paesaggio import lettere
    a = np.kron(lettere(p["lettera"], 1), np.ones((2, 2), bool))
    h, w = a.shape
    x0, y0 = int(118 - w / 2) * K, int(155 - h / 2) * K
    b = np.repeat(np.repeat(a, K, 0), K, 1)[: H * K - y0]
    t[y0 : y0 + b.shape[0], x0 : x0 + b.shape[1]] = b
    giro = sfuma(t, 0.9) > 0.12
    q.ombra_di(giro, -1, 1.6, 0.6, 1.6, "stoffa"), q.posa(giro, "manica", 5.6), q.posa(t, "lettera", 2.6 + 0.10 * (q.x - 112)), q.tocca(0.9 * nd_grana(np.random.default_rng(38), q), "lettera")
    return m


def felpa(q, p):
    """La felpa del college: il girocollo a coste, il triangolino di maglia, le lettere stampate e un po' consumate."""
    m = spalle(q, "stoffa", 1.0, 4.6, pieghe=((20, 152, 3, 13, -0.5, 2.0), (36, 158, 2.6, 11, -0.3, 1.8), (148, 152, 3, 13, 0.5, 2.0), (134, 159, 2.6, 11, 0.3, 1.8), (54, 143, 2.2, 10, -0.9, 1.4), (118, 142, 2.2, 10, 0.9, 1.4), (70, 158, 2, 8, 0.4, 0.8)), larga=-4)
    q.tocca(0.45 * nd_grana(np.random.default_rng(48), q), "stoffa")
    nudo = q.forma((58, 108), (63, 128), (72, 137.6), (88, 142), (101, 137.4), (107.5, 127), (112, 108))
    k = nudo & (q.collo_nudo.m > 0)
    q.m[k], q.t[k] = q.collo_nudo.m[k], q.collo_nudo.t[k]
    giro = [(61.4, 124), (69, 136.6), (87.6, 143.6), (104, 136), (109.4, 123)]
    q.tratto(giro, 6.6, "stoffa", 0.8), q.tratto([(x, y - 0.6) for x, y in giro], 4.8, "stoffa", 3.0), q.tratto([(x + 0.4, y - 1.8) for x, y in giro], 1.4, "stoffa", 4.6)
    for i in np.linspace(0.04, 0.96, 26):
        x = 62 + 47 * i
        y = 124 + 19.4 * (1 - abs(2 * i - 1) ** 2.2)
        q.tratto([(x - 0.4 + (i - 0.5) * 2.4, y - 2.6), (x + 0.2 - (i - 0.5) * 1.6, y + 2.2)], 0.8, "stoffa", 1.2, su="stoffa")
    q.tratto([(80, 146.6), (87.4, 153.4), (95, 146)], 1.0, "stoffa", 1.0)
    lum = q.t.copy()
    t = scrivi(q, p["scritta"], 87, 156, "maglia", 3, 1, m)
    r = np.kron((np.random.default_rng(3).random((H, W)) < 0.10), np.ones((K, K), bool))
    q.posa(t & m, "maglia", 1.0 + lum * 0.9), q.posa(t & m & r, "stoffa", lum)
    return m


def blazer(q, p):
    """La giacca buona: revers a lancia, stemma ricamato, e il foulard di seta nella camicia aperta."""
    m = spalle(q, "stoffa", 1.0, 4.8, pieghe=((20, 150, 3, 14, -0.55, 1.5), (150, 150, 3, 14, 0.55, 1.5), (140, 160, 2.6, 10, 0.2, 1.2), (30, 160, 2.6, 10, -0.2, 1.2)), larga=-3)
    # la camicia e il foulard
    cam = q.forma((61, 122), (109, 121), (101, 150), (92, 172), (79, 172), (70, 150), dritta=True)
    q.posa(cam, "maglia", 4.2 + 0.03 * (q.x - 84))
    seta = q.forma((64, 120), (70, 131), (72, 146), (78, 161), (88, 168), (97, 160), (101, 145), (103.4, 130), (107.6, 119), (98, 126), (86, 130), (74, 127))
    q.ombra_di(seta, -0.4, 1.6, 0.8, 1.8, "maglia")
    z = q.gonfia(seta, 9, 8, 1.2)
    for a, b, d, e, h in ((74, 142, 1.8, 14, -0.24), (81, 148, 1.8, 16, -0.08), (89, 148, 1.8, 16, 0.10), (97, 141, 1.8, 14, 0.26)):
        k_, s_ = cos(h), sin(h)
        z += 2.0 * campana(np.hypot(((q.x - a) * k_ + (q.y - b) * s_) / d, ((q.y - b) * k_ - (q.x - a) * s_) / e))
    stoffa(q, seta, "seta", z, 0.6, 4.6, lucido=1.8, quanto=9, giro=0.3)
    lum = q.t.copy()
    for i in range(6):
        for j in range(7):
            cx, cy = 66 + i * 7.6 + (j % 2) * 3.8, 126 + j * 6.2
            q.posa(seta & q.tondo(cx, cy, 1.25, 1.6, 0.4), "oro", 1.0 + lum * 1.0)
    q.tocca(-2.6 * sfuma(q.forma((58, 112), (112, 112), (106, 126), (91, 134), (72, 130), dritta=True), 1.4), "seta")
    for s, cx in ((-1, 62), (1, 108)):
        ch = 0.8 if s > 0 else 0.0
        pezza(q, "maglia", 3.0 + ch, 3.0, (cx - s * 1, 119), (cx + s * 7, 125), (cx + s * 8, 138), (cx - s * 3, 151), (cx - s * 9, 141), (cx - s * 6, 130), raggio=2, alto=1.8, orlo=0.8, ombra=1.8)
        pezza(q, "stoffa", 1.4 + ch, 4.4, (cx + s * 3, 124), (cx + s * 11, 129), (cx + s * 18, 142), (cx + s * 28, 143.4), (cx + s * 20, 156), (cx + s * 3, 172), (cx - s * 21, 172), (cx - s * 10, 158), (cx + s * 2, 142), raggio=2.4, alto=2.2, orlo=1.1, dritta=True)
        q.tratto([(cx + s * 18, 142), (cx + s * 12.6, 145.6)], 1.2, "stoffa", 0.6 + ch), q.tratto([(cx + s * 6, 131), (cx + s * 12.6, 145.6)], 1.0, "stoffa", 1.4 + ch)
    st = q.forma((129, 153), (143, 153), (143, 160), (136, 167.6), (129, 160), dritta=True)
    q.ombra_di(st, -0.8, 1.4, 0.6, 1.4, "stoffa"), q.posa(st, "oro", 2.0 + 0.2 * (q.x - 129)), q.posa(q.forma((130.6, 154.4), (141.4, 154.4), (141.4, 159.4), (136, 165.2), (130.6, 159.4), dritta=True), "seta", 2.2), q.posa(q.tondo(136, 158.4, 3.2) & ~q.tondo(136, 158.4, 1.9), "oro", 5.2), q.posa(rettangolo(q, 131, 155, 141, 156), "oro", 4.6)
    return m


# --------------------------------------------------------------------------------------------------------------------------- i sette

def fascia(q, punti, largo):
    """Il lustro dei capelli: una fascia morbida lungo una curva."""
    fin, k, u, t, _ = q.nastro(punti, largo * 2.4)
    a = np.zeros_like(q.t)
    a[fin][k] = (campana(u * 2.4))[k]
    return a


def ombra_capelli(q, m, quanto=2.4):
    q.ombra_di(m, -1.8, 3.2, 1.1, quanto, ("pelle", "peli", "bianco", "ombretto") if "ombretto" in q.nomi else ("pelle", "peli", "bianco"))


def milo_dietro(q, p):
    m = q.forma((50, 60), (48, 78), (50, 92), (58, 98), (62, 80), (62, 60))
    q.posa(m, "capelli", 0.6)
    q.chioma([[(52, 58), (49.5, 74), (51.5, 91)], [(60, 58), (57, 74), (58, 95)]], 8, 4.2, "capelli", 2.0, seme=3, rilievo=1.6)


def milo_davanti(q, p):
    L = fascia(q, [(52, 66), (70, 57), (92, 55), (116, 62)], 3)
    # il ciuffo che scappa da sotto la visiera e la basetta
    m = q.forma((52, 50), (52, 78), (57, 88), (59, 74), (64, 64), (74, 66), (82, 60), (92, 67), (99, 60), (108, 65), (115, 60), (115, 48))
    ombra_capelli(q, m, 1.6)
    q.chioma([[(54, 52), (53, 68), (55.5, 87)], [(60, 52), (58, 66), (59, 78)]], 7, 4.0, "capelli", 2.4, seme=5, lustro=L, rilievo=1.8)
    for i, (a, b, d) in enumerate((((64, 50), (62, 60), (64, 70)), ((112, 50), (114, 60), (111.5, 68)), ((70, 48), (68, 60), (74, 69.5)), ((104, 49), (109, 58), (106, 67)), ((78, 48), (74, 59), (81, 67)), ((97, 48), (102, 58), (98.5, 67.5)), ((85, 48), (82, 60), (89.5, 70)), ((91, 48), (93, 58), (90, 64)))):
        q.ciocca([a, b, d], 7.6, "capelli", 2.9 + 0.14 * i, rilievo=2.0, lustro=L, forza=2.4, riga=0.5, seme=i)
    # il berretto
    cupola = q.forma((46.5, 56), (47, 40), (55, 24), (70, 14.5), (87, 12), (104, 16), (117, 28), (121.5, 44), (121, 54), (100, 49), (72, 50))
    z = q.gonfia(cupola, 30, 26, 2.0)
    x, y = q.x, q.y
    stoffa(q, cupola, "rosso", z, 0.5, 4.6, giro=0.3)
    for pt in ([(86, 13), (76, 26), (72, 49)], [(86, 13), (103, 24), (109, 49)], [(86, 13), (62, 22), (52, 52)], [(86, 13), (113, 24), (120, 46)]):          # gli spicchi
        q.tratto(pt, 1.0, "rosso", 0.6, su="rosso"), q.tratto([(a + 1.1, b) for a, b in pt], 0.9, "rosso", 4.6, su="rosso", sfila=(0.3, 0.3))
        cucitura(q, [(a - 1.6, b) for a, b in pt], "rosso", 1.2, 2.2)
    q.posa(q.tondo(86.5, 13, 3.0, 1.7), "rosso", 2.0), q.posa(q.tondo(87.2, 12.4, 1.6, 0.8), "rosso", 5.6)
    # il tondo bianco con il numero
    q.posa(q.tondo(91, 34, 12.4, 11.6), "rosso", 0.6), q.posa(q.tondo(91, 34, 11.4, 10.6), "bianco", 4.6 + 0.10 * (x - 91) - 0.05 * (y - 34))
    cifre(q, "89", 91, 34)
    # la visiera: sotto è in ombra, sopra prende luce
    vis = q.forma((52, 55), (62, 48), (86, 44.5), (110, 47), (126, 53), (131, 59.5), (122, 60), (102, 55.5), (82, 54.5), (64, 58))
    ombra_capelli(q, vis, 3.0), q.tocca(-1.6 * sfuma(np.roll(vis, 4 * K, 0), 1.5), "capelli")
    z = q.gonfia(vis, 7, 5, 1.2)
    stoffa(q, vis, "rosso", z, 0.9, 5.0, giro=0.3)
    q.tratto([(54, 55.6), (66, 57.4), (84, 54.6), (102, 55.6), (121, 60), (130, 59.6)], 1.5, "rosso", 0.3, sfila=(0.2, 0.2))
    for d in (2.4, 4.6):
        cucitura(q, [(60, 55.4 - d), (84, 51.6 - d * 0.7), (106, 52.4 - d * 0.6), (124, 57.4 - d * 0.6)], "rosso", 1.8, 2.4)


def cifre(q, testo, x, y):
    from paesaggio import lettere
    a = lettere(testo, 1)
    h, w = a.shape
    x0, y0 = int(round(x - w / 2)) * K, int(round(y - h / 2)) * K
    m = np.zeros(q.m.shape, bool)
    m[y0 : y0 + h * K, x0 : x0 + w * K] = np.repeat(np.repeat(a, K, 0), K, 1)
    q.posa(m, "nero", 1.0)


def riccio(q, x, y, r, base, L, giro, verso, largo=5.0):
    """Un ricciolo: un tratto che gira su sé stesso, più chiaro dove il nastro sale verso la luce."""
    n = 11
    p = [(x + (r * (1 - 0.62 * i / n)) * cos(giro + verso * i / n * 5.2), y + (r * (1 - 0.62 * i / n)) * sin(giro + verso * i / n * 5.2)) for i in range(n)]
    q.ciocca(p, largo, "capelli", base, rilievo=3.0, lustro=L, forza=3.2, radice=0.12, punta=0.35, bordo=2.2, riga=0.3, seme=x)


def dora_dietro(q, p):
    m = q.forma((48, 44), (36, 60), (31, 80), (33, 102), (41, 119), (55, 126), (66, 112), (106, 112), (116, 122), (128, 114), (136, 98), (137, 76), (131, 56), (118, 42), (84, 30))
    q.posa(m, "capelli", 0.3)
    r = np.random.default_rng(4)
    L = np.clip(campana(np.hypot((q.x - 130) / 9, (q.y - 74) / 22)) + 0.75 * campana(np.hypot((q.x - 41) / 7, (q.y - 72) / 16)), 0, 1)
    posti = [(47, 60), (40, 70), (50, 74), (37, 83), (47, 87), (38, 97), (49, 100), (43, 109), (53, 113), (120, 56), (127, 66), (119, 72), (131, 78), (122, 84), (131, 92), (121, 97), (127, 105), (117, 109)]
    for i in r.permutation(len(posti)):
        x, y = posti[i]
        riccio(q, x + r.normal(0, 0.8), y + r.normal(0, 0.8), r.uniform(7.4, 9.4), 2.7 + (1.0 if x > 84 else 0) - 0.012 * (y - 60) + r.normal(0, 0.25), L, r.uniform(0, 6.3), 1 if x > 84 else -1, 6.6)


def dora_davanti(q, p):
    L = np.clip(campana(np.hypot((q.x - 98) / 22, (q.y - 47) / 5)), 0, 1)
    m = q.forma((52, 46), (50, 62), (56, 70), (64, 60), (76, 57), (90, 59), (104, 57), (113, 62), (119, 58), (117, 44), (84, 36))
    ombra_capelli(q, m, 2.2)
    q.posa(m, "capelli", 0.6)
    for x, y, r, g, v in ((54, 62, 6.4, 1.0, -1), (115, 58, 6.0, 2.0, 1), (61, 54, 7.0, 2.4, -1), (108, 53, 7.0, 0.6, 1), (72, 51, 7.4, 2.6, -1), (98, 50, 7.4, 0.4, 1), (85, 50, 7.8, 2.2, 1)):
        riccio(q, x, y, r, 3.3 + (x - 54) * 0.016, L, g, v, 6.6)
    # il foulard a pois annodato in cima
    f = q.forma((45, 53), (47, 38), (57, 25), (72, 18), (90, 16.5), (107, 21), (119, 33), (124.5, 50), (112, 44), (98, 41), (84, 40), (66, 43), (54, 48))
    q.ombra_di(f, -0.5, 2.6, 1.0, 2.0, "capelli")
    x, y = q.x, q.y
    z = q.gonfia(f, 22, 18, 1.6)
    for a, b, d, e, h in ((70, 30, 1.8, 11, 0.9), (60, 36, 1.8, 10, 0.6), (101, 28, 1.8, 11, -0.9), (112, 37, 1.8, 10, -0.7), (86, 30, 1.8, 10, 0.05)):          # le pieghe corrono al nodo
        k, s = cos(h), sin(h)
        z += 1.7 * campana(np.hypot(((x - a) * k + (y - b) * s) / d, ((y - b) * k - (x - a) * s) / e))
    stoffa(q, f, "rosso", z, 0.6, 4.5, giro=0.3)
    lum = q.t.copy()
    pois = np.zeros_like(f)
    for i in range(-4, 5):
        for j in range(5):
            cx = 85 + i * 9.6 + (j % 2) * 4.8
            cy = 21 + j * 6.4 + 0.013 * (cx - 85) ** 2
            pois |= q.tondo(cx, cy, 1.75, 1.6)
    q.posa(f & pois, "bianco", 1.4 + lum * 1.15)
    for s, pt in ((-1, [(84, 19), (74, 10), (64, 5.5), (58.5, 10), (62, 16.5), (74, 20.5)]), (1, [(88, 19), (98, 9), (109, 4), (115, 9), (111, 16), (98, 20.5)])):          # il fiocco
        e = q.forma(*pt)
        q.ombra_di(e, -1, 2, 0.8, 1.6, "rosso")
        z = q.gonfia(e, 6, 6, 0.8)
        stoffa(q, e, "rosso", z, 0.8 + 0.5 * (s > 0), 4.8, giro=0.3)
        lum = q.t.copy()
        for cx, cy in ((86 + s * 13, 13.4), (86 + s * 21, 9.4), (86 + s * 23.4, 14.6), (86 + s * 8, 17)):
            q.posa(e & q.tondo(cx, cy, 1.5), "bianco", 1.4 + lum * 1.15)
        q.tratto([(86 + s * 3, 19), (86 + s * 11, 15.6), (86 + s * 17, 13.6)], 1.1, "rosso", 0.8, su="rosso", sfila=(0, 0.6))
    nd_ = q.tondo(86, 19.4, 5.2, 4.4)
    z = q.gonfia(nd_, 4, 4.4, 0.6)
    q.ombra_di(nd_, -0.6, 1.4, 0.7, 1.6, "rosso"), stoffa(q, nd_, "rosso", z, 0.8, 5.2, giro=0.3)
    for s, x0 in ((-1, 50.5), (1, 0)):                     # la perla all'orecchio
        if x0:
            q.posa(q.tondo(x0, 97.5, 2.3), "bianco", 2.4), q.posa(q.tondo(x0 + 0.6, 96.9, 1.2), "bianco", 6.4)


def luna_dietro(q, p):
    m = q.forma((50, 40), (38, 66), (33, 100), (29, 134), (27, 170), (64, 170), (70, 118), (104, 118), (110, 170), (146, 170), (143, 130), (138, 92), (131, 60), (118, 38), (84, 24))
    q.posa(m, "capelli", 0.4)
    L = np.clip(fascia(q, [(26, 88), (44, 78), (60, 76)], 5) * 0.8 + fascia(q, [(112, 70), (128, 72), (144, 84)], 7), 0, 1)
    L = np.clip(L + 0.7 * fascia(q, [(112, 126), (128, 122), (148, 132)], 5), 0, 1)
    q.chioma([[(54, 44), (44, 70), (41, 104), (36, 134), (30, 168)], [(60, 48), (56, 78), (55, 108), (54, 136), (47, 166)], [(66, 60), (64, 90), (66, 116), (65, 140), (62, 168)]], 17, 8.0, "capelli", 2.3, seme=11, lustro=L, forza=3.8, disordine=1.1, riga=0.4, punta=0.45)
    q.chioma([[(106, 60), (110, 92), (108, 118), (112, 142), (110, 168)], [(114, 48), (122, 78), (121, 108), (126, 136), (127, 166)], [(119, 44), (131, 70), (134, 102), (140, 134), (145, 168)]], 17, 8.0, "capelli", 3.4, seme=12, lustro=L, forza=4.0, disordine=1.1, riga=0.4, punta=0.45)


def luna_davanti(q, p):
    L = np.clip(fascia(q, [(48, 58), (62, 40), (86, 33), (108, 39), (122, 56)], 4.4), 0, 1)
    m = q.forma((84, 24), (62, 30), (49, 48), (45, 72), (45, 100), (53, 112), (55.5, 88), (59, 70), (68, 56), (84, 45), (90, 43), (100, 49), (109, 58), (114.5, 74), (117, 96), (123, 108), (127, 84), (125, 56), (113, 34), (98, 26))
    ombra_capelli(q, m, 2.6)
    q.posa(m, "capelli", 1.2)
    q.chioma([[(87, 26), (62, 34), (50, 56), (47, 82), (50, 112)], [(88, 30), (68, 40), (56, 58), (52, 80), (55, 104)], [(89, 36), (74, 47), (62, 60), (57, 74), (55.5, 90)]], 14, 7.0, "capelli", 2.7, seme=21, lustro=L, forza=4.2, disordine=0.7, riga=0.4, ordine="indietro", radice=0.15)
    q.chioma([[(88, 26), (108, 32), (121, 50), (126, 78), (123, 108)], [(88, 30), (105, 38), (117, 54), (121, 78), (120, 100)], [(89, 36), (100, 45), (111, 57), (115.5, 72), (117, 90)]], 13, 7.0, "capelli", 3.8, seme=22, lustro=L, forza=4.4, disordine=0.7, riga=0.4, ordine="indietro", radice=0.15)
    q.tratto([(88, 25), (88.4, 34), (89.4, 43)], 1.2, "capelli", 0.8, sfila=(0.2, 0.2))          # la riga in mezzo
    # la fascia intrecciata, bassa sulla fronte
    pt = [(46.4, 66), (55, 57), (70, 51.6), (88, 50), (104, 52), (116, 57.5), (125, 65)]
    fin, k, u, t, _ = q.nastro(pt, 2.7)
    mm = np.zeros_like(m)
    mm[fin] = k
    q.ombra_di(mm, -0.8, 2.6, 0.7, 2.2, ("pelle", "capelli"))
    q.m[fin][k] = q.nomi.index("fascia")
    q.t[fin][k] = (2.4 + 1.5 * t - 1.1 * u + 0.9 * np.sign(np.sin(t * 74 + u * 1.7)))[k]
    q.tratto([(116, 58), (124, 72), (122, 88)], 1.6, "fascia", 3.2, sfila=(0, 0.3)), q.tratto([(117, 58), (128, 70), (130, 82)], 1.6, "fascia", 2.4, sfila=(0, 0.3))
    for a, b in ((122, 90), (130, 84)):                    # due piume piccole
        fin, k, u, t, _ = q.nastro([(a, b), (a + 0.8, b + 8), (a - 0.6, b + 15)], lambda s: 2.6 * sin(pi * min(1, 0.15 + s * 0.85)) ** 0.7 + 0.1)
        q.m[fin][k] = q.nomi.index("bianco")
        q.t[fin][k] = (5.4 - 1.6 * (np.abs(u) < 0.18) - 3.6 * (t > 0.72) + 0.8 * u)[k]


def axel_dietro(q, p):
    q.posa(q.forma((51, 46), (49.5, 70), (52, 84), (58, 88), (62, 60)), "capelli", 1.0)


def axel_davanti(q, p):
    r = np.random.default_rng(6)
    # i lati rasati: puntini fitti sulla pelle
    lato = q.forma((52, 40), (50, 60), (52, 78), (57, 86), (58.5, 72), (61, 58), (66, 48), (66, 36))
    q.posa(lato, "capelli", 2.4 + 0.10 * (q.x - 52) - 0.02 * (q.y - 50))
    for _ in range(90):
        x, y = r.uniform(50, 66), r.uniform(38, 86)
        q.tratto([(x, y), (x - 0.5, y + 2.6)], 0.8, "capelli", r.uniform(1.2, 4.4), su="capelli")
    m = q.forma((49, 52), (49, 38), (53.5, 30), (66, 26.5), (88, 24.5), (107, 26), (116.5, 30.5), (120.5, 39), (119.5, 52), (115.5, 60), (113, 50), (106, 46.5), (88, 46), (70, 47.5), (62, 53), (56, 58))
    ombra_capelli(q, m, 2.2)
    q.posa(m, "capelli", 1.2)
    # la spazzola: ciocche corte e dritte, più chiare in punta, tagliate in piano
    for fila, (y0, y1, base) in enumerate(((48, 34, 1.9), (44, 30.5, 2.9), (39, 26.5, 4.0))):
        xs = np.arange(51, 119, 2.3)
        r.shuffle(xs)
        for x in xs:
            u = (x - 86) / 34
            y = y0 + 3.5 * u * u * (fila < 2) + (5 if x < 58 else 0) * (fila == 0) + r.normal(0, 0.6)
            cima = y1 + 3.4 * u * u + r.normal(0, 0.7)
            q.ciocca([(x + r.normal(0, 0.4), y), (x + u * 1.0, (y + cima) / 2), (x + u * 3.0 + r.normal(0, 0.5), cima)], 3.5, "capelli", base + 0.8 * u + r.normal(0, 0.35), rilievo=1.6, radice=0.1, punta=0.4, bordo=1.6)
    q.tocca(1.6 * campana((q.y - 29 - 2.8 * ((q.x - 88) / 34) ** 2) / 2.4) * np.clip((q.x - 58) / 50, 0.1, 1), "capelli")
    if p["umore"] in ("serio", "chiusi"):          # lo stecchino
        q.tratto([(100.5, 109.8), (110, 107.2), (118.5, 104.6)], 2.0, "nero", 1.0, sfila=(0, 0.3)), q.tratto([(100.5, 109.4), (110, 106.8), (118.5, 104.2)], 1.1, "oro", 5.4)


def nina_dietro(q, p):
    m = q.forma((50, 36), (39, 60), (35, 88), (36, 112), (46, 120), (62, 118), (66, 92), (106, 92), (110, 116), (124, 119), (135, 111), (136, 84), (131, 56), (118, 34), (84, 18))
    q.posa(m, "capelli", 0.3)
    L = np.clip(fascia(q, [(32, 88), (44, 80), (58, 78)], 4.5) * 0.8 + fascia(q, [(110, 74), (124, 76), (138, 86)], 5.5), 0, 1)
    q.chioma([[(52, 44), (41, 72), (38, 96), (44, 117)], [(58, 50), (52, 78), (50, 100), (56, 117)], [(64, 60), (61, 84), (62, 104), (66, 113)]], 20, 5.6, "capelli", 1.3, seme=31, lustro=L, forza=4.2, disordine=0.6, punta=0.2, riga=0.4)
    q.chioma([[(108, 60), (111, 84), (109, 104), (105, 113)], [(114, 48), (122, 78), (121, 100), (114, 117)], [(119, 44), (131, 72), (134, 96), (126, 117)]], 20, 5.6, "capelli", 1.8, seme=32, lustro=L, forza=4.6, disordine=0.6, punta=0.2, riga=0.4)


def nina_davanti(q, p):
    L = np.clip(fascia(q, [(47, 50), (62, 38), (86, 32), (108, 36), (124, 50)], 4.6), 0, 1)
    lati = [[(82, 19), (56, 32), (47, 60), (47, 88), (52, 100)], [(84, 22), (62, 38), (53, 58), (52, 78), (55, 92)]], [[(88, 19), (114, 32), (124, 58), (125, 84), (121, 100)], [(87, 22), (108, 36), (118, 58), (119, 78), (117, 90)]]
    m = q.forma((84, 18), (58, 28), (46, 54), (45, 88), (51, 102), (55.5, 90), (57, 66), (66, 62.5), (80, 61.5), (98, 61), (112, 62), (116, 70), (118, 92), (123, 100), (127, 84), (125, 52), (110, 27))
    ombra_capelli(q, m, 2.2)
    q.posa(m, "capelli", 0.6)
    q.chioma(lati[0], 12, 5.0, "capelli", 1.5, seme=33, lustro=L, forza=4.6, disordine=0.5, punta=0.3, riga=0.4, radice=0.15), q.chioma(lati[1], 12, 5.0, "capelli", 2.0, seme=34, lustro=L, forza=5.0, disordine=0.5, punta=0.3, riga=0.4, radice=0.15)
    # la frangia, pettinata dritta
    q.chioma([[(80, 20), (60, 36), (55.5, 52), (57, 66)], [(83, 20), (72, 34), (69, 50), (69, 63.5)], [(86, 20), (86, 34), (86.5, 50), (86.5, 62)], [(89, 20), (100, 34), (103.5, 50), (103, 62)], [(91, 20), (111, 34), (116.5, 50), (115.5, 64)]], 26, 5.4, "capelli", 1.7, seme=35, lustro=L, forza=5.2, disordine=0.35, punta=0.12, radice=0.2, riga=0.4)
    for x, y in ((51.5, 100), (120.5, 97)):                # i cerchi d'oro
        k = q.tondo(x, y + 6, 6.4, 7.4) & ~q.tondo(x, y + 6, 4.6, 5.6)
        q.ombra_di(k, -1, 1.6, 0.5, 1.4, ("pelle", "capelli", "stoffa"))
        q.posa(k, "oro", 3.4 + 0.42 * (q.x - x) - 0.22 * (q.y - y - 6)), q.posa(k & q.tondo(x + 4.8, y + 2.4, 1.5), "oro", 6.4)


def rex_dietro(q, p):
    q.posa(q.forma((50, 40), (45, 62), (47, 84), (54, 96), (62, 92), (62, 50)), "capelli", 0.6)
    q.chioma([[(50, 50), (46, 68), (50, 92)], [(58, 50), (55, 70), (57, 95)]], 8, 4.6, "capelli", 1.2, seme=41, rilievo=1.6)


def rex_davanti(q, p):
    x, y = q.x, q.y
    # le basette
    b1 = q.forma((51, 56), (50.5, 78), (54, 97), (60.5, 98), (60, 80), (61.5, 62), (64, 50)), q.forma((112, 52), (113.4, 72), (113.4, 88), (118, 84), (119, 62), (118, 48))
    for k in b1:
        q.posa(k, "capelli", 1.0)
    q.chioma([[(54, 56), (52, 76), (56, 97)], [(62, 54), (58.5, 76), (60, 96)]], 7, 3.6, "capelli", 1.5, seme=42, disordine=0.3, punta=0.2)
    q.chioma([[(114, 52), (114.6, 70), (114.4, 87)], [(118, 52), (118, 68), (117, 82)]], 5, 3.0, "capelli", 2.0, seme=43, disordine=0.3, punta=0.2)
    # il ciuffo alla brillantina: i lati tirati indietro, l'onda che rotola in avanti
    m = q.forma((46, 60), (43, 40), (50, 23), (66, 11), (88, 4.5), (110, 6), (126, 15), (131, 29), (126, 41), (118, 49), (112, 52), (104, 47), (90, 46), (76, 50), (65, 58), (58, 68), (51, 72))
    ombra_capelli(q, m, 2.6)
    q.posa(m, "capelli", 0.5)
    L = np.clip(fascia(q, [(50, 44), (62, 28), (84, 17), (106, 14), (122, 20)], 3.4) + 0.75 * fascia(q, [(66, 44), (86, 34), (108, 32), (124, 34)], 2.4), 0, 1)
    q.chioma([[(58, 70), (47, 56), (46, 38), (56, 22), (72, 13)], [(64, 60), (54, 48), (55, 34), (66, 22), (84, 12)]], 12, 5.0, "capelli", 1.2, seme=44, lustro=L, forza=4.8, disordine=0.5, riga=0.5, punta=0.3)
    q.chioma([[(64, 58), (62, 36), (80, 18), (106, 10), (127, 20)], [(70, 53), (71, 38), (90, 25), (110, 20), (129, 29)], [(78, 50), (82, 39), (98, 32), (114, 30), (126, 37)], [(88, 47), (95, 40), (106, 38), (115, 39), (119, 45)]], 30, 5.8, "capelli", 1.6, seme=45, lustro=L, forza=5.4, disordine=0.6, riga=0.6, ordine="giù", punta=0.35, radice=0.2)
    q.ciocca([(112, 40), (121, 45), (119, 54), (112, 60)], 3.4, "capelli", 2.0, lustro=L, punta=0.8)          # il ricciolo che scende
    if p["umore"] in ("serio", "chiusi"):          # la sigaretta e il filo di fumo
        sig = [(101, 111.6), (110, 113.4), (120, 115.4)]
        q.tratto(sig, 3.6, "nero", 0.6), q.tratto(sig, 2.5, "bianco", 5.6), q.tratto([(101, 112.4), (120, 116.2)], 0.9, "bianco", 2.6), q.tratto([(118.6, 115.1), (121.6, 115.7)], 2.7, "rosso", 5.8)
        fumo = [(122, 113), (126, 104), (121.5, 94), (128, 82), (124, 68), (130, 54)]
        fin, k, u, t, _ = q.nastro(fumo, lambda s: 0.55 + 0.9 * s)
        k = k & (q.m[fin] == 0)
        q.m[fin][k] = q.nomi.index("fumo")
        q.t[fin][k] = (3.4 - 3.2 * t)[k]


def vega_dietro(q, p):
    q.posa(q.forma((50, 40), (44, 66), (42, 94), (46, 116), (58, 122), (64, 96), (62, 50)), "capelli", 0.5)
    L = fascia(q, [(40, 84), (50, 78), (60, 78)], 4)
    q.chioma([[(52, 50), (45, 76), (44, 98), (48, 117)], [(60, 54), (54, 80), (54, 102), (60, 118)]], 12, 5.0, "capelli", 1.3, seme=51, lustro=L, forza=3.6, disordine=0.9, riga=0.4)


def vega_davanti(q, p):
    m = q.forma((48, 88), (45, 60), (47, 40), (57, 25), (74, 17.5), (94, 16.5), (111, 23), (121, 38), (123, 58), (118.5, 72), (114.5, 60), (109, 49), (97, 43.5), (82, 43.5), (69, 50), (61, 60), (57.5, 74), (56, 90))
    ombra_capelli(q, m, 2.2)
    q.posa(m, "capelli", 0.6)
    L = np.clip(fascia(q, [(46, 58), (56, 38), (78, 27), (100, 27), (118, 44)], 3.8), 0, 1)
    q.chioma([[(73, 44), (58, 50), (50, 66), (50, 90)], [(76, 38), (60, 42), (49, 58), (47, 82)]], 11, 4.8, "capelli", 1.5, seme=52, lustro=L, forza=4.4, disordine=0.5, riga=0.5)
    q.chioma([[(70, 49), (60, 38), (66, 26), (82, 19)], [(76, 46), (74, 34), (84, 24), (98, 19)], [(84, 44), (88, 33), (98, 25), (110, 25)], [(94, 43), (101, 34), (110, 31), (119, 38)], [(104, 46), (111, 41), (117, 44), (121, 56)]], 30, 5.0, "capelli", 1.7, seme=53, lustro=L, forza=5.0, disordine=0.6, riga=0.5, punta=0.3)
    # la ciocca bianca, dalla tempia all'indietro
    for i, (g, w) in enumerate((([(66, 51), (60, 40), (66, 28), (80, 20)], 6.0), ([(69, 49), (64, 39), (70, 29), (84, 21)], 5.0), ([(63, 55), (56.5, 44), (61, 31), (74, 22)], 4.6))):
        q.ciocca(g, w, "bianco", 4.2 - 0.3 * i, rilievo=2.4, riga=0.9, seme=i, radice=0.2, punta=0.6)


# --------------------------------------------------------------------------------------------------------------------------- i sei del parco grande

def mike_dietro(q, p):
    m = q.forma((52, 42), (45, 58), (43.4, 76), (47, 92), (54, 98), (62, 94), (66, 60), (106, 44), (118, 40), (90, 24))
    q.posa(m, "capelli", 0.6)
    q.chioma([[(54, 46), (47, 62), (47, 80), (52, 97)], [(62, 54), (57, 70), (56, 84), (61, 95)]], 11, 5.0, "capelli", 1.6, seme=71, disordine=1.4, punta=0.7, riga=0.4)


def mike_davanti(q, p):
    L = np.clip(fascia(q, [(46, 52), (60, 34), (84, 24), (106, 28), (122, 42)], 4.4), 0, 1)
    m = q.forma((60, 24), (48, 38), (44.6, 56), (48, 74), (54, 84), (58, 74), (61, 63), (70, 60), (84, 60), (98, 55), (108, 50), (113, 56), (115, 68), (118.6, 72), (121.4, 58), (121, 40), (111, 26), (94, 17), (76, 16))
    ombra_capelli(q, m, 2.0)
    q.posa(m, "capelli", 1.2)
    q.chioma([[(98, 19), (72, 23), (53, 40), (49, 58), (53, 78)], [(100, 23), (80, 31), (63, 47), (58, 60), (58, 74)]], 11, 5.8, "capelli", 2.3, seme=73, lustro=L, forza=3.6, disordine=1.4, riga=0.4, punta=0.75)
    q.chioma([[(101, 19), (112, 28), (120, 42), (120, 56), (118.4, 70)], [(100, 25), (108, 35), (113, 47), (114.6, 58), (115.6, 68)]], 8, 5.0, "capelli", 3.6, seme=74, lustro=L, forza=3.6, disordine=1.2, riga=0.4, punta=0.75)
    # il ciuffo che il vento ha buttato di traverso sulla fronte
    for i, (a, b, d, e) in enumerate((((99, 19), (78, 25), (61, 41), (55, 63)), ((100, 19), (84, 28), (69, 44), (62, 66)), ((101, 20), (90, 30), (78, 45), (73, 64)), ((102, 20), (95, 32), (87, 46), (85, 62)), ((102, 20), (100, 32), (97, 45), (97, 58)), ((103, 21), (107, 32), (107, 43), (109, 54)))):
        for d_ in (-2.2, 1.6):
            q.ciocca([(a[0], a[1]), (b[0] + d_, b[1]), (d[0] + d_ * 1.5, d[1] + 0.5 * d_), (e[0] + d_ * 1.7 - 1.5, e[1] - abs(d_) * 0.8)], 7.4, "capelli", 2.8 + 0.22 * i + 0.1 * d_, rilievo=2.6, lustro=L, forza=3.4, radice=0.2, punta=0.85, riga=0.4, seme=80 + i * 2 + d_)
    for pt, w in (([(76, 22), (65, 14.6), (56, 16)], 8.0), ([(94, 21), (84, 11.6), (74, 11.4)], 8.6), ([(108, 25), (104, 14.4), (95, 11)], 8.0), ([(62, 32), (50, 27), (43.4, 31)], 7.6), ([(108, 27), (118, 23.4), (125, 27.6)], 7.4), ([(54, 46), (44.6, 47), (40.4, 54)], 7.0)):          # quello che il sale tiene dritto
        q.ciocca(pt, w, "capelli", 3.4, rilievo=2.4, punta=0.95, radice=0.25, riga=0.4, seme=pt[0][0])


def butch_dietro(q, p):
    q.posa(q.forma((52, 46), (49.4, 66), (50, 82), (54, 90), (62, 88), (62, 50)), "capelli", 0.8)


def butch_davanti(q, p):
    r = np.random.default_rng(16)
    lato = q.forma((51, 50), (50.6, 70), (53, 86), (58, 90), (59, 74), (62, 60), (70, 54), (70, 44)), q.forma((112, 48), (113.6, 62), (113.6, 74), (117.4, 70), (118.6, 50))
    for k in lato:
        q.posa(k, "capelli", 0.9)
    for _ in range(150):          # i capelli cortissimi, a puntini
        x, y = r.uniform(50, 70) if r.random() < 0.8 else r.uniform(112, 119), r.uniform(48, 88)
        q.tratto([(x, y), (x - 0.4, y + 1.4)], 0.9, "capelli", r.uniform(1.6, 4.2), su="capelli")
    # il berretto con la visiera della stazione di servizio
    piatto = q.forma((38, 33), (42, 22), (58, 11.5), (84, 6), (110, 8.5), (128, 18), (134.5, 30), (128, 38), (106, 38), (84, 39), (62, 42), (46, 41))
    z = q.gonfia(piatto, 16, 14, 1.8)
    for a, b, d, e, h in ((60, 28, 2.4, 12, 0.7), (112, 24, 2.4, 11, -0.7), (86, 30, 2.6, 9, 0.0)):
        k_, s_ = cos(h), sin(h)
        z += 1.6 * campana(np.hypot(((q.x - a) * k_ + (q.y - b) * s_) / d, ((q.y - b) * k_ - (q.x - a) * s_) / e))
    stoffa(q, piatto, "berretto", z, 0.6, 4.8, giro=0.3)
    q.tratto([(40, 30), (52, 17.6), (84, 9.6), (114, 13), (131.6, 27)], 1.1, "berretto", 0.8, sfila=(0.2, 0.2)), q.tratto([(41, 28.8), (53, 16.4), (84, 8.4), (113, 11.6), (130.6, 25.4)], 1.0, "berretto", 5.4, sfila=(0.3, 0.3))
    banda = q.forma((47, 40), (60, 37), (84, 35), (106, 35.4), (122, 38), (121.4, 51), (104, 47.4), (84, 47), (64, 49.6), (49, 55))
    ombra_capelli(q, banda, 2.6)
    q.posa(banda, "nero", 1.6 + 1.6 * campana((q.x - 106) / 9) + 0.5 * campana((q.x - 60) / 6)), q.tratto([(47.4, 41.4), (62, 38.2), (84, 36.4), (106, 36.8), (122, 39.4)], 1.0, "oro", 3.0, sfila=(0.1, 0.1))
    vis = q.forma((48, 55), (58, 50), (84, 46), (108, 47), (122.6, 51.4), (127, 58.4), (118, 60.4), (100, 57), (82, 56.6), (64, 60), (52, 63))
    ombra_capelli(q, vis, 3.4), q.tocca(-1.8 * sfuma(np.roll(vis, 5 * K, 0), 1.7), ("pelle", "peli"))
    z = q.gonfia(vis, 6, 5, 1.0)
    stoffa(q, vis, "nero", z, 0.4, 2.8, lucido=3.0, quanto=12, giro=0.3), q.tratto([(60, 54.4), (84, 50), (106, 50.8), (120, 54.6)], 1.3, "nero", 4.6, su="nero", sfila=(0.4, 0.4))
    # la placca
    q.ombra_di(q.forma((86, 17), (97, 22), (96, 32), (86, 38.6), (76, 32), (75, 22), dritta=True), -1, 1.8, 0.7, 1.6, "berretto")
    q.posa(q.forma((86, 16), (97, 21), (96.4, 31), (86, 38), (75.6, 31), (75, 21), dritta=True), "oro", 2.2 + 0.16 * (q.x - 76) - 0.06 * (q.y - 26)), q.posa(q.forma((86, 18.4), (94.6, 22.4), (94, 30), (86, 35.4), (78, 30), (77.4, 22.4), dritta=True), "rosso", 2.4 + 0.10 * (q.x - 86))
    q.posa(q.forma((86, 20.4), (90, 27.4), (88.8, 31), (86, 32), (83.2, 31), (82, 27.4)), "bianco", 5.0 + 0.25 * (q.x - 86))


def biff_dietro(q, p):
    q.posa(q.forma((50, 74), (49, 90), (52, 106), (60, 112), (64, 92)), "pelle", 1.4)          # la nuca piena


def biff_davanti(q, p):
    x, y = q.x, q.y
    r = np.random.default_rng(26)
    # il cranio rasato: un velo freddo dove i capelli ricrescerebbero, con le tempie rientrate
    rasa = q.forma((50, 74), (49, 48), (54, 32), (66, 21), (82, 16), (98, 18), (112, 29), (118, 46), (116, 62), (113, 54), (109, 45), (100, 39), (92, 41), (84, 38), (72, 41), (64, 50), (60, 62), (56.5, 76))
    velo = sfuma(rasa, 1.4)
    punti = np.kron((r.random((H, W)) < 0.36).astype(np.float32), np.ones((K, K), np.float32))
    q.tocca(-velo * (0.7 + 0.95 * punti), "pelle", q.viso)
    q.tocca(2.6 * campana(np.hypot((x - 99) / 9, (y - 26.5) / 3.6)) + 0.8 * campana(np.hypot((x - 92) / 18, (y - 30) / 7)), "pelle", q.viso)          # il riflesso sulla testa
    for a, b, d in ((68, 47.6, 1.2), (70, 53, 0.9)):          # le rughe della fronte
        q.tratto([(a, b + 1), (86, b - d), (106, b + 0.4)], 1.0, "pelle", p["buio"] + 2.3, su="pelle", sfila=(0.4, 0.4))
    q.tratto([(107.6, 60), (105.4, 66), (106.6, 72.6)], 1.7, "pelle", p["chiaro"] + 1.2, sfila=(0.2, 0.3)), q.tratto([(108.6, 60.4), (106.5, 66), (107.6, 72.4)], 0.8, "pelle", p["buio"] + 1.4, sfila=(0.2, 0.3))          # la cicatrice nel sopracciglio
    q.tratto([(85.6, 83.6), (90.4, 85.8), (94.6, 84.8)], 1.2, "pelle", p["buio"] + 2.2, su="pelle", sfila=(0.3, 0.4))          # dove il naso si è rotto


def frank_dietro(q, p):
    q.posa(q.forma((51, 44), (47.6, 60), (47.4, 78), (51, 92), (60, 94), (62, 50)), "capelli", 1.0)
    q.chioma([[(53, 48), (49.4, 66), (52, 90)], [(60, 54), (56, 70), (58, 92)]], 9, 4.0, "capelli", 2.2, seme=91, rilievo=1.6)


def frank_davanti(q, p):
    L = np.clip(fascia(q, [(50, 40), (62, 26), (84, 18), (106, 22)], 3.0), 0, 1)
    m = q.forma((55.6, 82), (52, 66), (48.6, 48), (53, 32), (66, 20), (84, 14.6), (102, 16.6), (114, 26), (119.4, 42), (118, 62), (114.4, 70), (113.6, 58), (112, 47), (107, 38), (98, 32.6), (84, 31), (74, 33), (66, 40), (63, 52), (60.6, 66), (58, 80))
    ombra_capelli(q, m, 1.7)
    q.posa(m, "capelli", 1.6)
    q.chioma([[(66, 40), (56, 44), (51, 58), (54, 80)], [(68, 45), (62, 52), (58, 64), (57.6, 80)]], 10, 4.0, "capelli", 2.4, seme=92, lustro=L, forza=3.0, disordine=0.4, riga=0.5)
    q.chioma([[(112, 34), (117, 44), (117.4, 56), (115.6, 68)], [(108, 38), (112.6, 46), (114.4, 56), (114.4, 66)]], 6, 3.4, "capelli", 3.6, seme=93, lustro=L, forza=3.0, disordine=0.4, riga=0.5)
    # la riga a sinistra e i capelli tirati sulla calotta con la brillantina
    q.chioma([[(65, 40), (58, 36), (66, 24), (84, 17), (104, 19), (116, 34)], [(68, 38), (68, 31), (80, 23), (98, 22), (112, 34)], [(72, 35), (78, 30), (92, 27), (104, 32), (110, 40)]], 22, 3.8, "capelli", 2.6, seme=94, lustro=L, forza=3.6, disordine=0.35, riga=0.7, punta=0.2, radice=0.1)
    q.tratto([(66, 41.4), (60, 35), (62, 28)], 1.1, "capelli", 0.8, su="capelli", sfila=(0.1, 0.5))
    for a, b, d in ((72, 46.4, 1.2), (71, 52.4, 1.0), (74, 58, 0.7)):
        q.tratto([(a, b + 1), (88, b - d), (106, b + 0.6)], 1.0, "pelle", p["buio"] + 2.4, su="pelle", sfila=(0.4, 0.4))
    for lato, x0 in ((-1, 63.4), (1, 113)):          # le zampe di gallina
        for i in (-1, 0, 1):
            q.tratto([(x0, 79 + i * 1.6), (x0 + lato * 3.0, 78.6 + i * 3)], 0.9, "pelle", p["buio"] + 1.2, su="pelle", sfila=(0.2, 0.6))


def andy_dietro(q, p):
    q.posa(q.forma((52, 40), (45, 58), (45, 78), (50, 92), (58, 94), (64, 80), (62, 50)), "capelli", 0.5)
    q.chioma([[(54, 46), (48, 62), (48.6, 78), (53, 92)], [(60, 54), (55, 70), (55, 82), (59, 92)]], 10, 4.2, "capelli", 1.4, seme=101, disordine=0.8, punta=0.5)


def andy_davanti(q, p):
    L = np.clip(fascia(q, [(47, 46), (62, 34), (86, 28), (108, 33), (122, 46)], 4.0), 0, 1)
    m = q.forma((84, 13.6), (63, 19), (50, 35), (45.6, 54), (47.6, 74), (53, 84), (57.4, 76), (60, 65), (68, 62.4), (80, 64), (92, 60.4), (104, 62), (111, 59), (114.4, 66), (117, 74), (120.6, 70), (122.6, 56), (119, 36), (106, 20))
    ombra_capelli(q, m, 2.4)
    q.posa(m, "capelli", 0.7)
    q.chioma([[(84, 14), (61, 25), (50, 44), (48, 62), (52, 82)], [(85, 17), (67, 31), (58, 47), (56, 62), (57, 76)]], 12, 5.2, "capelli", 1.6, seme=103, lustro=L, forza=4.2, disordine=0.9, punta=0.6, riga=0.4, radice=0.15)
    q.chioma([[(88, 14), (109, 24), (119, 40), (121, 56), (118.6, 72)], [(88, 17), (105, 31), (114, 46), (116, 60), (116, 70)]], 9, 4.8, "capelli", 2.2, seme=104, lustro=L, forza=4.6, disordine=0.9, punta=0.6, riga=0.4, radice=0.15)
    q.chioma([[(81, 15), (62, 31), (56, 48), (58, 66)], [(84, 15), (72, 31), (66, 48), (68, 64)], [(87, 15), (84, 31), (80, 48), (83, 64)], [(90, 15), (97, 31), (95, 48), (98, 62)], [(92, 15), (109, 31), (111, 46), (112.6, 60)]], 24, 5.6, "capelli", 1.7, seme=105, lustro=L, forza=4.8, disordine=1.5, punta=0.7, radice=0.2, riga=0.4)
    for pt, w in (([(80, 20), (72, 11.6), (63, 12)], 7.4), ([(92, 20), (100, 10.6), (108.6, 11.6)], 7.0), ([(56, 38), (47, 38.6), (42, 45)], 6.4), ([(113, 34), (121.6, 34), (126, 40)], 6.4)):          # due notti senza pettine
        q.ciocca(pt, w, "capelli", 2.2, rilievo=2.4, punta=0.95, radice=0.2, riga=0.4, seme=pt[0][0])
    # la matita dietro l'orecchio
    mt = [(35, 86), (45, 80), (55.6, 73.8)]
    q.ombra_di(q.forma((35, 88), (45, 82), (55, 76), (55, 72), (45, 78), (35, 84)), -0.6, 2.0, 0.8, 1.6, ("capelli", "pelle"))
    q.tratto(mt, 3.8, "nero", 0.6), q.tratto(mt, 2.7, "oro", 3.4), q.tratto([(a, b - 0.8) for a, b in mt], 0.9, "oro", 5.8), q.tratto([(34.4, 86.4), (37.4, 84.8)], 2.9, "rosso", 5.0), q.tratto([(37.6, 84.6), (39.6, 83.4)], 2.9, "metallo", 5.6)
    q.chioma([[(60, 44), (54, 58), (53, 72)], [(66, 46), (60, 58), (57, 70)]], 5, 4.6, "capelli", 2.0, seme=106, lustro=L, forza=4.0, disordine=0.6, punta=0.7, riga=0.4)          # due ciocche le ricadono sopra
    # la ditata di primer grigio sullo zigomo
    for i, (a, b, e) in enumerate((((60.6, 95), (66, 97.4), (74, 98.6)), ((61.4, 98), (67, 100.2), (73, 101)), ((63.4, 101), (68, 102.6), (71.4, 103)))):
        q.tratto([a, b, e], 2.0, "metallo", 1.9 + 0.35 * i, su="pelle", sfila=(0.1, 0.6))


def william_dietro(q, p):
    q.posa(q.forma((51, 42), (46.6, 60), (46.4, 80), (51, 92), (60, 92), (62, 50)), "capelli", 0.5)
    q.chioma([[(53, 48), (48.6, 66), (51, 89)], [(60, 54), (55, 70), (58, 91)]], 9, 4.4, "capelli", 1.4, seme=111, rilievo=1.6)


def william_davanti(q, p):
    L = np.clip(fascia(q, [(50, 48), (60, 33), (80, 24), (102, 24), (117, 37)], 2.8), 0, 1)
    m = q.forma((57, 82), (51.4, 68), (48.4, 50), (53, 34), (66, 21.6), (86, 16.4), (104, 18.6), (115.6, 28), (120.4, 42), (118.6, 58), (114.8, 68), (113.8, 58), (111, 49), (104, 43), (92, 40), (80, 40.4), (71, 43.6), (65, 51), (61.4, 64), (59.6, 78))
    ombra_capelli(q, m, 2.0)
    q.posa(m, "capelli", 0.8)
    q.chioma([[(68, 42), (57, 46), (51, 60), (55, 80)], [(70, 46), (64, 52), (59, 64), (58.6, 79)]], 11, 3.8, "capelli", 1.8, seme=112, lustro=L, forza=4.4, disordine=0.2, riga=0.7)
    q.chioma([[(112, 38), (117.6, 46), (117.6, 56), (115.8, 66)], [(108, 43), (112.6, 50), (114.6, 58), (114.8, 65)]], 6, 3.2, "capelli", 2.8, seme=113, lustro=L, forza=4.4, disordine=0.2, riga=0.7)
    # la riga dritta come una cucitura, e tutto il resto pettinato di lato
    q.chioma([[(68, 42), (60, 37), (68, 25), (86, 19), (104, 21), (118, 40)], [(71, 41.6), (68, 34), (80, 26), (98, 25), (111, 33), (116, 46)], [(74, 41), (78, 33), (92, 30), (104, 33), (111, 44)], [(79, 40.4), (88, 36), (98, 36.4), (105, 40), (109, 47)]], 30, 3.8, "capelli", 1.8, seme=114, lustro=L, forza=5.0, disordine=0.2, riga=0.9, punta=0.2, radice=0.1)
    q.tratto([(69, 43.4), (62, 35.4), (62.4, 27)], 1.3, "capelli", 0.0, su="capelli", sfila=(0.05, 0.5)), q.tratto([(68.4, 44), (64.4, 39), (62.8, 34)], 0.8, "pelle", p["buio"] + 3.4, su="capelli", sfila=(0.1, 0.6))


def occhiali_corno(q, p, u):
    """La montatura nera da ingegnere: spessa sopra, filo d'acciaio sotto, le lenti con un riflesso sottile."""
    x, y = q.x, q.y
    tutte = np.zeros(q.m.shape, bool)
    for s, (x0, x1) in ((-1, (60.0, 86.4)), (1, (92.4, 116.0))):
        w = x1 - x0
        def lente(d):
            return q.forma((x0 + d, 72.4 + d), (x0 + w * 0.5, 70.4 + d), (x1 - d, 72 + d), (x1 - d * 0.9, 80), (x1 - w * 0.16 - d * 0.4, 88.4 - d), (x0 + w * 0.5, 90.6 - d), (x0 + w * 0.16 + d * 0.4, 88.4 - d), (x0 + d * 0.9, 80))
        fuori, dentro = lente(0), lente(1.7)
        tutte |= fuori
        anello = fuori & ~dentro
        q.ombra_di(anello, -1.2, 2.2, 0.7, 1.7, ("pelle", "bianco"))
        q.posa(anello, "metallo", 2.2 + 0.10 * (x - x0)), q.posa(fuori & (y < 77.4) & ~lente(2.5), "nero", 0.8 + 0.07 * (x - x0))
        q.tratto([(x0 + 2, 72.6), (x0 + w * 0.5, 71.0), (x1 - 2, 72.4)], 0.95, "nero", 3.8 if s > 0 else 2.6, su="nero", sfila=(0.3, 0.2))
        riga_ = dentro & (np.abs((x - x0) + (y - 74) * 0.8 - w * 0.86) < 1.0)
        q.tocca(1.8, ("pelle", "bianco", "iride"), riga_), q.tocca(1.0, ("pelle",), dentro & (np.abs((x - x0) + (y - 74) * 0.8 - w * 0.99) < 0.5))
        q.posa(q.tondo(x1 - 2.6 if s > 0 else x0 + 2.8, 74.6, 1.0, 0.8), "metallo", 6.0)
    q.tratto([(85.6, 76.4), (89.4, 73.8), (93, 76.2)], 2.4, "nero", 1.6), q.tratto([(86.4, 75.2), (89.4, 73.2), (92.4, 75)], 0.9, "nero", 4.0)
    q.tratto([(61, 74.6), (55.4, 75.6), (49, 78)], 2.8, "nero", 0.8), q.tratto([(61, 73.6), (55.4, 74.6), (49, 77)], 0.9, "nero", 3.2)


def barba(q, p, u):
    """Baffi e barba corta: ciocche cortissime, nel verso in cui crescono."""
    r = np.random.default_rng(9)
    g = p["lungo"]
    m = q.forma((55.5, 84), (57, 97), (60, 104), (68, 104), (76, 103), (84, 104), (91, 104.6), (99, 103.6), (106, 102), (112, 98), (115.6, 86), (115.4, 98), (113, 110), (107, 121 + g), (99, 131 + g), (90, 134 + g), (78, 131.5 + g), (67, 122 + g), (59, 109))
    vano = q.forma((79, 110), (86, 106.6), (91.5, 107.4), (97, 106.4), (104, 109), (101.5, 116.5), (91.5, 118.5), (82, 117))
    if u == "ride":
        vano = q.forma((76, 104), (84, 107), (91.5, 107.4), (99, 106.6), (107.5, 103), (104, 116), (91.5, 121.5), (80, 117))
    elif u == "parla":
        vano = q.forma((80, 109), (86, 105.6), (91.5, 106.4), (97, 105.4), (103, 108), (101.5, 118), (91.5, 120.5), (82, 118))
    tutta = m & ~vano
    z = q.gonfia(tutta, 7, 7, 1.0)
    s, _ = q.luce(z, giro=0.3)
    q.posa(tutta, "capelli", 0.4 + 2.6 * s)
    for i in range(330):
        x, y = r.uniform(55, 116), r.uniform(88, 133 + g)
        k = tutta[min(H * K - 1, int(y * K)), min(W * K - 1, int(x * K))]
        if not k:
            continue
        dx = (x - 90) * 0.055
        l = r.uniform(2.4, 4.4)
        if y < 107 and 74 < x < 109:
            dx, l = np.sign(x - 91.5) * 2.0, 3.4
        q.tratto([(x, y), (x + dx * 0.6, y + l * 0.5), (x + dx * 1.2, y + l)], 0.95, "capelli", float(s[int(y * K), int(x * K)]) * 3.8 + r.uniform(-0.6, 2.4), su="capelli", sfila=(0, 0.5))


def baffi(q, p, u):
    r = np.random.default_rng(3)
    d = -1.4 if u == "ride" else 0
    for s, cx in ((-1, 91), (1, 92)):
        l = 17 if s < 0 else 15.5
        g = [[(cx, 102.6 + d), (cx + s * l * 0.5, 103.2 + d * 1.2), (cx + s * l, 109.5 + d * 2.2 + (1.4 if u == "storto" else 0))], [(cx, 106.4 + d), (cx + s * l * 0.5, 106.6 + d * 1.2), (cx + s * l * 0.92, 111 + d * 2.2 + (1.4 if u == "storto" else 0))]]
        q.ombra_di(q.forma(*g[0], *g[1][::-1]), -0.6, 1.8, 0.7, 1.4, "pelle")
        q.chioma(g, 11, 2.9, "capelli", 1.4 + 0.9 * (s > 0), seme=60 + s, disordine=0.25, rilievo=1.8, radice=0.3, punta=0.5, riga=0.4)


def baffi_corti(q, p, u):
    """Curati, sopra il labbro, con il solco in mezzo: pieni, o sottili come una matita."""
    r = np.random.default_rng(13)
    d = -1.4 if u == "ride" else (0.4 if u == "storto" else -0.4 if u != "parla" else -1.8)
    fini = p["baffi_corti"] == "sottili"
    for s, cx in ((-1, 90.4), (1, 92.6)):
        l = (9.6 if fini else 12.4) - (s > 0)
        if fini:
            q.tratto([(cx + s * 0.6, 104.6 + d), (cx + s * l * 0.5, 104.9 + d), (cx + s * l, 107.0 + d * 1.6)], 1.7, "capelli", 1.6 + 0.7 * (s > 0), sfila=(0.05, 0.6))
            continue
        k = q.forma((cx, 102.8 + d), (cx + s * l * 0.55, 102.9 + d), (cx + s * l, 106.6 + d * 1.8), (cx + s * l * 0.6, 105.4 + d * 1.2), (cx, 105.0 + d))
        q.posa(k, "capelli", 1.2 + 0.8 * (s > 0))
        for _ in range(26):
            a, b = cx + s * l * r.random(), 102.9 + d + 3.2 * r.random()
            q.tratto([(a, b), (a + s * 1.1, b + 1.3)], 0.8, "capelli", r.uniform(1.8, 4.4), su="capelli")


def ispida(q, p, quanto=1.5):
    """La barba di un giorno: un velo freddo sulla mandibola, a puntini."""
    g = p["lungo"]
    m = sfuma(q.forma((55, 92), (62, 103), (74, 105), (80, 101.5), (102, 101.5), (107, 103), (115, 92), (115, 106), (107, 121 + g), (96, 131 + g), (80, 131 + g), (66, 121 + g), (57, 106)), 1.6)
    r = np.random.default_rng(12)
    punti = np.kron((r.random((H, W)) < 0.42).astype(np.float32), np.ones((K, K), np.float32))
    q.tocca(-quanto * m * (0.62 + 0.9 * punti), "pelle", q.viso)


def lentiggini(q, p):
    for x, y in ((63, 91), (66, 94), (70, 92), (73, 95.4), (68, 97.4), (76.4, 92.4), (62.4, 95.8), (102, 92), (105.4, 94.8), (108.4, 91.4), (111, 94.4), (106.6, 97.6), (101.6, 96), (88.4, 89), (95.6, 90.4), (91.8, 86.4)):
        i, j = int(y), int(x)
        k = np.zeros(q.m.shape, bool)
        k[i * K : i * K + K, j * K : j * K + K] = True
        q.tocca(-2.7, "pelle", k)
        q.fermi[i, j] = True


def occhiali(q, p, u):
    """Da aviatore. Le lenti riflettono il tramonto: cielo, sole e la linea della pista."""
    x, y = q.x, q.y
    lenti = []
    for s, (x0, x1) in ((-1, (60.5, 86)), (1, (92.5, 115.6))):
        w = x1 - x0
        pt = [(x0, 72.5), (x0 + w * 0.5, 70.6), (x1, 72.2), (x1 + 0.2, 80), (x1 - w * 0.18, 88.6), (x0 + w * 0.46, 91.4), (x0 + w * 0.14, 87.6), (x0 - 0.2, 80)] if s < 0 else [(x0, 72.2), (x0 + w * 0.5, 70.4), (x1, 72), (x1, 79.6), (x1 - w * 0.14, 87), (x0 + w * 0.54, 91), (x0 + w * 0.18, 88.2), (x0 - 0.2, 80)]
        lenti.append((q.forma(*pt), x0, x1))
    tutte = lenti[0][0] | lenti[1][0]
    q.ombra_di(tutte, -1.6, 3.0, 0.9, 2.4, "pelle")
    q.tratto([(61, 74.4), (55, 75), (49, 77)], 2.4, "oro", 1.6), q.tratto([(61, 73.8), (55, 74.4), (49, 76.4)], 1.0, "oro", 4.0)
    for m, x0, x1 in lenti:
        w = x1 - x0
        interno = m & (q.gonfia(m, 1, 1, 0.01) > 0)
        q.posa(m, "oro", 2.6 + 0.12 * (x - x0) - 0.16 * (y - 80))
        d = m & np.roll(m, K, 0) & np.roll(m, -K, 0) & np.roll(m, K, 1) & np.roll(m, -K, 1)
        q.posa(d, "lente", 0.5 + 0.44 * (y - 72))                                       # il cielo che si accende verso l'orizzonte
        oriz = 83.2
        q.posa(d & q.tondo(x0 + w * 0.66, oriz, 4.4, 4.2) & (y < oriz), "oro", 5.6 - 0.4 * (y - oriz + 4)), q.posa(d & (y > oriz), "nero", 1.4 + 0.10 * (x - x0))
        q.posa(d & (np.abs(x - (x0 + w * 0.60 + (oriz - y) * -0.5)) < 0.55) & (y > oriz + 0.8), "oro", 3.0)
        q.posa(d & (np.abs((x - x0) + (y - 72) * 0.9 - w * 0.46) < 1.5) & (y < 80), "bianco", 5.8), q.posa(d & (np.abs((x - x0) + (y - 72) * 0.9 - w * 0.64) < 0.6) & (y < 79), "bianco", 4.4)
    q.tratto([(86, 75.6), (89.2, 73.6), (92.6, 75.4)], 2.0, "oro", 4.4), q.tratto([(80, 71.0), (89, 69.8), (99, 70.8)], 1.4, "oro", 5.4)


# --------------------------------------------------------------------------------------------------------------------------- gli attrezzi dei diciotto nuovi

def solco(q, punti, largo, quanto, su="pelle", luce=0.45):
    """Una ruga: scura nel fondo e con il suo filo di luce sotto. Segue l'ombra che c'è, non la copre."""
    for dy, forza in ((largo * 0.8, luce * quanto), (0, -quanto)):
        fin, k, u, t, _ = q.nastro([(x, y + dy) for x, y in punti], largo / 2)
        k = k & (q.m[fin] == q.nomi.index(su))
        q.t[fin][k] += (forza * np.clip(1 - u * u, 0, 1) ** 0.5 * np.sin(pi * np.clip(t, 0.04, 0.96)) ** 0.6)[k]


def rughe(q, p, u, quanto):
    """Gli anni: fronte, zampe di gallina, guance, angoli della bocca. `quanto` da 0,5 (appena) a 2 (una vita al sole)."""
    x, y = q.x, q.y
    su = -1.6 if u in ("ride", "parla") else 0
    if p.get("fronte", True):
        for a, b, d, f in ((69, 47.6, 1.4, 0.9), (68, 53.2, 1.1, 1.1), (71, 58.6, 0.8, 0.9)):
            solco(q, [(a, b + su + 1), (80, b + su - d), (92, b + su + 0.2), (107, b + su + 0.4)], 1.5, 1.3 * quanto * f)
    for lato, x0 in ((-1, 63.2), (1, 112.4)):
        for i in (-1, 0, 1):
            solco(q, [(x0, 79 + i * 1.7), (x0 + lato * 2.4, 79 + i * 2.8), (x0 + lato * 4.6, 80 + i * 4.4)], 1.2, (1.5 + 0.7 * (u == "ride")) * quanto)
    g = p["lungo"]
    solco(q, [(80, 98), (76, 103), (75.4, 109.6)], 1.7, 1.5 * quanto), solco(q, [(103, 97), (106.6, 102), (107, 108.4)], 1.7, 1.3 * quanto)
    solco(q, [(78.6, 112), (77.4, 116), (78.6, 121 + g)], 1.4, 1.1 * quanto), solco(q, [(103.8, 110.4), (105, 114.6), (104, 119.4 + g)], 1.4, 1.0 * quanto)
    if quanto >= 1.2:
        solco(q, [(66.4, 96), (65, 104), (68, 112)], 1.4, 1.1 * quanto), solco(q, [(111, 94), (112, 101), (110, 108)], 1.4, 0.9 * quanto)
        solco(q, [(85.4, 66.4), (85, 70.4)], 1.3, 1.5 * quanto), solco(q, [(91, 66), (91.6, 70)], 1.3, 1.3 * quanto)


def ombra_sopra(q, m, giu=5, quanto=2.6):
    """Quello che un cappello toglie alla fronte."""
    q.ombra_di(m, -1.4, 2.4, 1.0, quanto, [n for n in ("pelle", "peli", "bianco", "capelli") if n in q.nomi])
    q.tocca(-0.55 * quanto * sfuma(np.roll(m, round(giu * K), 0), 1.8), ("pelle", "peli", "bianco"), ~m)


def pelle_da(q, *punti, dritta=False):
    """Riapre lo scollo: sotto la stoffa torna il collo dipinto prima."""
    k = q.forma(*punti, dritta=dritta) & (q.collo_nudo.m == q.nomi.index("pelle"))
    q.m[k], q.t[k] = q.collo_nudo.m[k], q.collo_nudo.t[k]
    return k


def bottone(q, x, y, r, mat, tono=2.2, luce=5.4):
    q.ombra_di(q.tondo(x, y, r), -0.5, 0.9, 0.4, 1.2), q.posa(q.tondo(x, y, r), mat, tono), q.posa(q.tondo(x + r * 0.25, y - r * 0.3, r * 0.55), mat, luce)


def macchia(q, x, y, r, quanto, su, seme):
    """Una ditata di grasso: bordo irregolare, più carica da una parte."""
    g = np.random.default_rng(seme)
    a = np.arctan2(q.y - y, q.x - x)
    bordo = r * (1 + sum(g.uniform(-0.16, 0.16) * np.sin(a * n + g.uniform(0, 6)) for n in (2, 3, 5, 7)))
    d = np.hypot(q.x - x, (q.y - y) * 1.25)
    q.tocca(-quanto * np.clip((bordo - d) / 1.2, 0, 1), su)


def striscia(q, punti, largo, quanto, su="pelle"):
    """Il dorso di una mano sporca passato di fretta: carico all'inizio, sfumato in fondo, con i filetti delle dita."""
    fin, k, u, t, _ = q.nastro(punti, lambda s: largo / 2 * (1 - 0.45 * s))
    k = k & (q.m[fin] == q.nomi.index(su))
    q.t[fin][k] -= (quanto * np.clip(1.15 - u * u, 0, 1) * (1 - 0.75 * t) * (0.75 + 0.45 * np.sin(u * 6.5 + t * 2)))[k]


def targhetta(q, testo, x, y, fondo_, tono, mat, inchiostro, margine=3, alta=11):
    from paesaggio import lettere
    w = lettere(testo).shape[1] / 2 + margine
    k = rettangolo(q, round(x - w), round(y - alta / 2), round(x + w), round(y + alta / 2))
    q.ombra_di(k, -0.8, 1.4, 0.6, 1.4), q.posa(k, fondo_, tono), scrivi(q, testo, x, y + 0.5, mat, inchiostro)
    return k


def completo(q, p):
    """La giacca con i revers: tessuto, camicia e cravatta li dice ogni persona."""
    trama_ = p.get("tessuto") or (lambda q, m: None)
    m = spalle(q, "stoffa", 0.9, 4.7, pieghe=((20, 150, 3, 14, -0.55, 1.5), (150, 150, 3, 14, 0.55, 1.5), (140, 160, 2.6, 10, 0.2, 1.2), (30, 160, 2.6, 10, -0.2, 1.2)), larga=p.get("larga", 0))
    trama_(q, m)
    cam = q.forma((60, 121), (110, 120), (104, 150), (95, 174), (77, 174), (68, 150), dritta=True)
    q.posa(cam, "maglia", p["maglia_tono"] + 0.03 * (q.x - 84)), q.tocca(-1.7 * sfuma(q.forma((58, 116), (112, 116), (106, 131), (90, 139), (70, 134), dritta=True), 1.2), "maglia")
    if p.get("righe"):
        q.tocca(-1.3, "maglia", cam & (np.abs(np.mod(q.x, 5.0) - 2.5) < 0.6))
    if p.get("gilet"):
        g = cam & (q.y > 151 + 0.9 * (17 - np.abs(q.x - 86.4)))
        q.ombra_di(g, -0.4, -1.0, 0.8, 1.6, "maglia"), q.posa(g, "gilet", 2.4 + 0.05 * (q.x - 86) + 0.7 * np.sign(np.sin(q.x * 2 * pi / 3)))
    tipo = p.get("cravatta")
    if tipo in ("larga", "sottile"):
        lama, nodo = (((77.6, 147), (97, 146.6), (102, 174), (72.6, 174)), ((77.6, 136), (98, 135.4), (95.4, 148.6), (80.8, 149))) if tipo == "larga" else (((84, 146), (91, 145.8), (93.4, 174), (81.8, 174)), ((82.4, 138), (93.2, 137.6), (91.2, 146.8), (84.4, 147)))
        lama = pezza(q, "cravatta", 0.8, 3.7, *lama, raggio=3, alto=2.2, ombra=1.8)
        if p.get("disegno"):
            p["disegno"](q, lama)
        nodo = pezza(q, "cravatta", 1.3, 4.2, *nodo, raggio=3, alto=2.6, ombra=1.6)
        if p.get("disegno"):
            p["disegno"](q, nodo)
        q.tocca(-1.0 * campana((q.x - 85 - (q.y - 137) * 0.2) / 1.1), "cravatta", nodo)
    colletto(q, p["maglia_tono"] - 1.8, 4.2, 0.7, 1.0, 1.5, mat="maglia")
    if tipo == "papillon":
        for s in (-1, 1):
            a = q.forma((87 + s * 2, 142.6), (87 + s * 8, 138.4), (87 + s * 16, 137), (87 + s * 17.4, 143.6), (87 + s * 16, 150.6), (87 + s * 8, 148.6), (87 + s * 2, 145.6))
            q.ombra_di(a, -1, 2, 0.8, 1.9, ("maglia", "gilet") if "gilet" in q.nomi else "maglia")
            stoffa(q, a, "cravatta", q.gonfia(a, 4, 4, 0.7), 0.9 + 0.5 * (s > 0), 4.2)
            q.tratto([(87 + s * 3, 144), (87 + s * 9, 143.2), (87 + s * 12, 142.4)], 1.0, "cravatta", 0.6, sfila=(0, 0.6)), q.tratto([(87 + s * 3, 145), (87 + s * 8, 146)], 0.9, "cravatta", 0.8, sfila=(0, 0.6))
            if p.get("disegno"):
                p["disegno"](q, a)
        nodo = q.forma((83.6, 140.6), (90.4, 140.4), (91, 147.4), (83.2, 147.6))
        q.ombra_di(nodo, -0.4, 1, 0.6, 1.6, "cravatta"), stoffa(q, nodo, "cravatta", q.gonfia(nodo, 3, 3, 0.6), 1.2, 4.4)
    r = p.get("revers", 1.0)
    for s, cx in ((-1, 62), (1, 108)):
        ch = 0.8 if s > 0 else 0.0
        k = pezza(q, "stoffa", 1.4 + ch, 4.4, (cx + s * 3, 124), (cx + s * 11, 129), (cx + s * 18 * r, 142), (cx + s * 28 * r, 143.4), (cx + s * 21 * r, 156), (cx + s * 3, 172), (cx - s * 21, 172), (cx - s * 10, 158), (cx + s * 2, 142), raggio=2.4, alto=2.2, orlo=1.1, dritta=True)
        trama_(q, k)
        q.tratto([(cx + s * 18 * r, 142), (cx + s * 12.6 * r, 145.6)], 1.2, "stoffa", 0.4 + ch), q.tratto([(cx + s * 6, 131), (cx + s * 12.6 * r, 145.6)], 1.0, "stoffa", 1.0 + ch)
        bordo_ = k & ~np.roll(k, -s * round(0.9 * K), 1) & (q.y > 143)
        q.tocca(-1.6 if s < 0 else 1.2, dove=bordo_)
    if p.get("fazzoletto"):          # il taschino
        q.tratto([(122, 160.4), (141, 158.6)], 1.3, "stoffa", 0.4)
        f = q.forma((125, 160), (127, 151.6), (130.4, 156), (133.4, 150), (136, 155), (139, 152.4), (139.6, 158.6), dritta=True)
        q.ombra_di(f, -0.8, 1.2, 0.6, 1.4, "stoffa"), q.posa(f, "fazzoletto", 2.6 + 0.24 * (q.x - 125))
    return m


SFONDI = {}          # chi non sta in sfondi.py ha qui il suo angolo di Pacific


def luogo(nome):
    def segna(f):
        SFONDI[nome] = f
        return f
    return segna


def dietro_di(nome):
    if nome not in SFONDI:
        return sfondo(nome)
    q = Tela(W, H + 2, LUOGHI)
    SFONDI[nome](q)
    q.tocca(-1.0 * campana(np.hypot((q.x - 84) / 40, (q.y - 96) / 48)))          # dietro alla testa un po' più buio: il viso stacca
    return q.pixel(GRANA_LUOGHI)

# --------------------------------------------------------------------------------------------------------------------------- i dodici che vendono l'usato

def vedova_dietro(q, p):
    q.posa(q.forma((52, 50), (48, 66), (49, 84), (54, 94), (62, 92), (64, 50)), "capelli", 1.6)
    q.chioma([[(56, 90), (50, 74), (52, 56)], [(62, 90), (56, 74), (58, 56)]], 7, 4.4, "capelli", 2.4, seme=121, rilievo=1.8)
    # la crocchia, alta dietro la testa
    b = q.tondo(79, 17, 17.2, 14.6)
    q.posa(b, "capelli", 1.4)
    L = fascia(q, [(66, 9), (80, 5), (94, 9)], 3.4)
    for r_, base_, seme in ((15.5, 3.0, 1), (10.4, 3.7, 2), (5.6, 4.3, 3)):
        for i in range(9):
            a = i * 2 * pi / 9 + seme * 0.5
            pt = [(79 + (r_ + 1.4 * sin(j * 1.5)) * cos(a + j * 0.36), 17 + r_ * 0.80 * sin(a + j * 0.36)) for j in range(5)]
            q.ciocca(pt, 6.0, "capelli", base_ - 1.5 * max(0, sin(a + 0.8)) + 0.6 * cos(a), rilievo=2.2, lustro=L, forza=2.0, riga=0.6, seme=i, radice=0.2, punta=0.3)


def vedova_davanti(q, p):
    m = q.forma((56, 84), (51.4, 70), (47.6, 54), (50.6, 38), (61, 26), (78, 20.6), (97, 22), (112, 30), (119.6, 44), (119.4, 60), (116, 71), (113.6, 61), (110, 51), (103, 45), (93, 43.4), (83, 45.4), (74, 48), (66, 54), (61, 64), (58.6, 76))
    ombra_capelli(q, m, 1.7)
    q.posa(m, "capelli", 1.8)
    L = np.clip(fascia(q, [(49, 52), (60, 36), (80, 28), (102, 30), (118, 46)], 4.2), 0, 1)
    q.chioma([[(58, 82), (51, 68), (51, 48), (62, 31), (76, 21)], [(61, 65), (57, 52), (62, 37), (73, 26), (80, 21)], [(67, 54), (65, 43), (70, 32), (78, 25), (82, 20)]], 12, 5.8, "capelli", 2.9, seme=122, lustro=L, forza=2.2, disordine=0.7, riga=0.7, punta=0.25)
    q.chioma([[(117, 68), (119, 52), (113, 37), (102, 27), (88, 21)], [(111, 53), (111, 42), (104, 33), (95, 26), (85, 21)], [(101, 45), (102, 37), (96, 30), (89, 25), (82, 20)]], 12, 5.8, "capelli", 3.9, seme=123, lustro=L, forza=2.2, disordine=0.7, riga=0.7, punta=0.25)
    q.chioma([[(68, 53), (69, 40), (76, 29), (81, 21)], [(82, 46), (84, 36), (83, 27), (82, 20)], [(102, 45), (99, 35), (91, 27), (84, 20)]], 13, 6.2, "capelli", 3.4, seme=124, lustro=L, forza=2.4, disordine=0.8, riga=0.7, punta=0.25)
    for x, y, r_, g_, v in ((59.4, 63, 5.0, 2.2, -1), (57, 73, 4.2, 1.2, -1), (114.6, 60, 4.6, 0.8, 1)):          # i riccioli delle tempie
        riccio(q, x, y, r_, 3.2, L, g_, v, 4.2)
    q.posa(q.tondo(53, 97, 2.6), "perla", 1.4), q.posa(q.tondo(53.5, 96.4, 1.5), "perla", 4.8)


def cardigan(q, p):
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.0, 4.6, pieghe=pieghe_camicia(), larga=-7)
    yy = y + 1.3 * np.abs(np.mod(x, 4.0) - 2.0) - 0.28 * np.abs(x - 85)
    q.tocca(0.75 * np.sin(yy * 2 * pi / 3.0), "stoffa")          # la maglia ai ferri, a spighe
    cam = q.forma((60, 122), (110, 121), (103, 150), (95, 174), (77, 174), (69, 150), dritta=True)
    q.posa(cam, "maglia", 4.6 + 0.03 * (x - 84) - 0.9 * campana((x - 80) / 1.4) - 0.8 * campana((x - 93) / 1.4))
    pelle_da(q, (58, 108), (62, 128), (70, 138), (86, 143), (101, 138), (108, 127), (112, 108))
    for s, cx in ((-1, 62), (1, 108.6)):          # il collettino tondo
        pezza(q, "maglia", 2.6 + 0.8 * (s > 0), 3.4, (cx + s * 1, 122), (cx - s * 7, 134), (cx - s * 21, 142.6), (cx - s * 20, 149.6), (cx - s * 7, 151), (cx + s * 1, 143), (cx + s * 4.6, 131), dritta=False, orlo=0.6, ombra=1.6)
    for s, a, b in ((-1, (55, 125), (76, 174)), (1, (115.4, 124), (97.6, 174))):          # i bordi a coste, con i bottoni di madreperla
        k = q.forma((a[0] - s * 4, a[1] - 1), (a[0] + s * 3.6, a[1] + 1), (b[0] + s * 5, b[1]), (b[0] - s * 4, b[1]), dritta=True)
        q.ombra_di(k, -0.8, 1.6, 0.8, 1.6, ("stoffa", "maglia")), q.posa(k, "stoffa", 3.4 + 0.9 * (s > 0) + 0.8 * np.sin((x * 0.55 + y) * 2 * pi / 3.0))
        if s > 0:
            for i in (0.44, 0.78):
                bottone(q, a[0] + (b[0] - a[0]) * i, a[1] + (b[1] - a[1]) * i, 2.2, "perla", 2.2, 5.4)
    from pennello import curva
    for pt, r_, passo in (([(63, 122), (71, 136.4), (86, 142.4), (101, 136.4), (108, 121)], 2.1, 4.1), ([(60, 124), (69, 143), (86, 150.6), (103, 142.6), (111, 123)], 2.4, 4.7)):          # due fili di perle
        c_ = curva(pt, False, 20)
        s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c_, axis=0), axis=1))])
        for d in np.arange(1, s_[-1], passo):
            a, b = np.interp(d, s_, c_[:, 0]), np.interp(d, s_, c_[:, 1])
            q.ombra_di(q.tondo(a, b, r_), -0.6, 1.3, 0.5, 1.5), q.posa(q.tondo(a, b, r_), "perla", 1.6 + 0.9 * (a > 84)), q.posa(q.tondo(a + 0.5, b - 0.6, r_ * 0.55), "perla", 5.0)
    return m


def piazzista_dietro(q, p):
    q.posa(q.forma((51, 42), (46, 60), (46, 82), (51, 94), (60, 94), (62, 50)), "capelli", 0.7)
    q.chioma([[(53, 48), (48, 66), (51, 92)], [(60, 54), (55, 70), (58, 94)]], 9, 4.6, "capelli", 1.6, seme=131, rilievo=1.8)


def piazzista_davanti(q, p):
    # basette larghe, da stagione nuova
    for k, g_, n, w in ((q.forma((50, 60), (50.6, 84), (52.6, 99), (57, 103), (62, 100), (61.4, 90), (60.4, 76), (62, 58)), [[(54, 58), (53, 80), (56, 104)], [(61, 58), (59, 82), (60.4, 100)]], 9, 4.0), (q.forma((113, 54), (114.4, 72), (113.4, 88), (111.4, 98), (117, 96), (119.6, 78), (119, 54)), [[(115, 54), (115.6, 74), (113.4, 96)], [(118.6, 54), (118.6, 74), (116.4, 93)]], 6, 3.0)):
        q.posa(k, "capelli", 1.2), q.chioma(g_, n, w, "capelli", 2.2, seme=132, disordine=0.4, punta=0.3, riga=0.4)
    # l'onda laccata, che parte dalla riga e arriva fino al parafango
    m = q.forma((55, 74), (47, 58), (46, 38), (54, 21), (71, 9.6), (93, 6), (113, 11), (126, 24), (128, 40), (121, 52), (115.4, 62), (113.4, 52), (107, 45), (98, 44), (88, 39), (78, 36.6), (70, 40), (68, 48), (62, 55), (59.4, 68))
    ombra_capelli(q, m, 2.4)
    q.posa(m, "capelli", 1.0)
    L = np.clip(fascia(q, [(48, 50), (58, 30), (80, 18), (104, 17), (123, 32)], 3.6) + 0.7 * fascia(q, [(74, 34), (92, 29), (110, 32), (121, 43)], 2.2), 0, 1)
    q.chioma([[(60, 70), (50, 58), (49, 42), (57, 27), (69, 21)], [(67, 50), (57, 48), (56, 38), (62, 29), (70, 26)]], 11, 5.0, "capelli", 1.8, seme=133, lustro=L, forza=3.4, disordine=0.5, riga=0.6, punta=0.3)
    q.chioma([[(69, 42), (60, 27), (76, 12), (102, 9), (126, 28), (125, 46)], [(71, 40), (70, 28), (86, 18), (106, 18), (122, 33), (120, 50)], [(76, 37), (82, 28), (96, 25), (110, 28), (118, 40), (116.6, 58)], [(84, 38), (92, 33.6), (102, 33.6), (110, 38), (114, 46), (114.6, 58)]], 32, 5.4, "capelli", 2.0, seme=134, lustro=L, forza=3.8, disordine=0.5, riga=0.7, punta=0.3, radice=0.12)
    q.tratto([(69.4, 43), (63, 31), (66, 22)], 1.3, "capelli", 0.0, su="capelli", sfila=(0.05, 0.5))


def cachemire(q, m):
    """La cravatta di Al: gocce e tondini, più ce n'è meglio è."""
    lum = q.t.copy()
    for i, (x, y) in enumerate(((82, 141), (93, 144), (80, 154), (91, 157), (98, 166), (81, 167), (90, 170), (100, 154))):
        q.posa(m & q.tondo(x, y, 2.9, 2.2, 0.7), "filo", 0.4 + lum * 0.95), q.posa(m & q.tondo(x + 0.4, y - 0.2, 1.3, 1.0), "rosso", 1.0 + lum * 0.7)


def spilla_al(q, p):
    k = q.tondo(33, 153, 10, 10)
    q.ombra_di(k, -1, 1.6, 0.7, 1.8), q.posa(k, "rosso", 1.8), q.posa(q.tondo(33, 153, 8.6), "bianco", 5.0 + 0.10 * (q.x - 33)), scrivi(q, "AL", 33, 153, "rosso", 2.4)


def aviere_dietro(q, p):
    q.posa(q.forma((52, 46), (49.6, 64), (50.4, 80), (54, 88), (62, 86), (62, 50)), "capelli", 0.9)


def capelli_rasati(q, seme=16, quanti=150, tono=0.9):
    """Macchinetta ai lati: puntini fitti sulla pelle."""
    r = np.random.default_rng(seme)
    for k in (q.forma((51, 48), (50.6, 68), (53, 83), (57.6, 86), (58.6, 72), (61, 58), (69, 53), (70, 42)), q.forma((112, 46), (113.6, 60), (113.6, 71), (117.4, 67), (118.6, 48))):
        q.posa(k, "capelli", tono)
    for _ in range(quanti):
        x, y = r.uniform(50, 70) if r.random() < 0.8 else r.uniform(112, 119), r.uniform(46, 86)
        q.tratto([(x, y), (x - 0.4, y + 1.4)], 0.9, "capelli", r.uniform(tono + 0.7, tono + 3.3), su="capelli")


def aviere_davanti(q, p):
    capelli_rasati(q, 17)
    fr = q.forma((60, 58), (66, 53.6), (80, 51.6), (98, 51), (111, 52.4), (114, 58), (112, 44), (62, 44))          # quel poco che esce sotto la bustina
    ombra_capelli(q, fr, 1.4), q.posa(fr, "capelli", 1.4)
    r = np.random.default_rng(171)
    for x in np.arange(61, 114, 1.9):
        q.ciocca([(x, 45), (x + r.normal(0.6, 0.4), 50), (x + r.normal(1.0, 0.5), 54.4 + 0.004 * (x - 88) ** 2 + r.normal(0, 0.7))], 2.8, "capelli", 1.9 + 0.012 * (x - 60), rilievo=1.4, punta=0.5)
    # la bustina blu, storta di due dita come nessuno gli ha insegnato
    corpo = q.forma((46.6, 47), (50, 33), (61, 18), (78, 9), (97, 4.6), (110, 8), (118, 20), (123.4, 36), (124, 45), (110, 43), (98, 42), (78, 43), (60, 47))
    z = q.gonfia(corpo, 20, 17, 1.8)
    z -= 3.0 * campana((q.x - 98 - (q.y - 6) * 0.10) / 2.2) * (q.y < 30)          # la piega in mezzo
    stoffa(q, corpo, "bustina", z, 0.5, 4.6, giro=0.3)
    q.tratto([(97, 5.6), (99.4, 16), (101, 27)], 1.2, "bustina", 0.2, su="bustina", sfila=(0.1, 0.3)), q.tratto([(98.6, 5.8), (101, 16), (102.6, 27)], 1.0, "bustina", 4.8, su="bustina", sfila=(0.2, 0.3))
    for s, pt in ((-1, [(44.6, 53), (47, 38), (62, 31.6), (82, 27), (100.6, 24.6), (103, 34), (102, 47.6), (84, 46.8), (64, 49.6)]), (1, [(100, 25), (113, 28), (122, 35.6), (126, 50), (115, 48), (101, 47.8), (103.4, 36)])):          # i due risvolti
        k = q.forma(*pt)
        q.ombra_di(k, -0.6, -1.4, 0.9, 1.8, "bustina"), ombra_capelli(q, k, 2.4)
        stoffa(q, k, "bustina", q.gonfia(k, 9, 7, 1.4), 0.7 + 0.8 * (s > 0), 4.4, giro=0.3)
    q.tocca(-0.9 * sfuma(q.forma((46, 56), (124, 52), (124, 58), (46, 62), dritta=True), 1.6), ("pelle", "peli"))
    q.tratto([(46.6, 38.6), (62, 31.4), (82, 26.8), (100.6, 24.4)], 1.5, "metallo", 3.4), q.tratto([(100.6, 24.6), (113, 27.8), (122, 35.4)], 1.5, "metallo", 5.4)          # il cordoncino d'argento
    q.posa(q.tondo(113.4, 38, 4.4, 5.0), "metallo", 1.4), q.posa(q.tondo(113.6, 37.8, 3.6, 4.2), "metallo", 3.0 + 0.6 * (q.x - 113)), q.posa(q.forma((113.6, 34.6), (114.6, 37), (116.6, 37.4), (115, 39), (115.6, 41.4), (113.6, 40), (111.6, 41.4), (112.2, 39), (110.6, 37.4), (112.6, 37), dritta=True), "bustina", 0.6)


def camicia_kaki(q, p):
    """La kaki d'ordinanza: spalline, taschini con la patta, il colletto aperto sulla maglietta bianca."""
    m = spalle(q, "stoffa", 0.8, 4.9, pieghe=pieghe_camicia(), larga=p.get("larga", 0))
    q.tocca(0.25 * nd_grana(np.random.default_rng(58), q), "stoffa")
    maglia(q, p, (64, 122), (106.5, 121), (100, 146), (90, 168), (82, 168), (74, 147))
    colletto(q, 1.5, 4.5, 0.9)
    for s, x0 in ((-1, 67), (1, 103.4)):
        q.tratto([(x0 + s * 13, 139), (x0, 149), (x0 - s * 11, 142)], 1.0, "stoffa", 0.4 if s < 0 else 1.0, sfila=(0.2, 0.2))
    for s, cx in ((-1, 62), (1, 108)):
        ch = 0.9 if s > 0 else 0.0
        pezza(q, "stoffa", 1.2 + ch, 4.2, (cx + s * 27, 134.6), (cx + s * 46, 142), (cx + s * 44.6, 147.4), (cx + s * 25.4, 140), raggio=2, alto=1.6, orlo=0.8, ombra=1.4), bottone(q, cx + s * 30, 138.6, 1.4, "stoffa", 0.6, 5.0)
        tx = cx + s * 24
        pezza(q, "stoffa", 1.3 + ch, 4.2, (tx - 11, 158.5), (tx + 11, 158.5), (tx + 11, 163), (tx, 167.4), (tx - 11, 163), orlo=0.7, ombra=1.6), bottone(q, tx, 163.4, 1.4, "stoffa", 0.4, 5.0)
        k = q.tondo(cx + s * 3.0, 138.6, 2.4)
        q.ombra_di(k, -0.6, 1, 0.5, 1.2, "stoffa"), q.posa(k, "metallo", 1.6), q.posa(q.tondo(cx + s * 3.0 + 0.4, 138, 1.4), "metallo", 5.6)
    return m


def targa_aviere(q, p):
    targhetta(q, "RUIZ", 38, 153, "nero", 0.8, "bianco", 5.6, 3, 11)
    for i, (mat, t) in enumerate((("rosso", 2.4), ("oro", 4.4), ("bustina", 3.0), ("bianco", 5.4), ("bustina", 3.0), ("oro", 4.4), ("rosso", 3.0))):          # il primo nastrino, e per ora l'unico
        q.posa(rettangolo(q, 122 + i * 2, 151, 124 + i * 2, 156), mat, t)


def contadino_dietro(q, p):
    q.posa(q.forma((51, 50), (48.6, 66), (50, 84), (55, 92), (62, 88), (62, 50)), "capelli", 1.6)
    q.chioma([[(53, 52), (50, 68), (54, 90)], [(60, 54), (56, 72), (59, 89)]], 8, 3.6, "capelli", 2.4, seme=141, rilievo=1.6)


def paglia(q, m, cx, cy, tondo_):
    """L'intreccio: due versi di paglia che si alternano, un pixel sì e uno no."""
    a = np.arctan2((q.y - cy) * 3.2, q.x - cx) if tondo_ else (q.x - cx) / 24
    r = np.hypot(q.x - cx, (q.y - cy) * 3.6) if tondo_ else q.y * 1.0 + 0.006 * (q.x - cx) ** 2
    u, v = np.floor(a * (26 if tondo_ else 11)), np.floor(r / (4.6 if tondo_ else 2.6))
    q.tocca(0.62 * np.where((u + v) % 2 == 0, 1.0, -1.0), dove=m), q.tocca(-0.8, dove=m & (np.mod(r / (4.6 if tondo_ else 2.6), 1) < 0.2))


def contadino_davanti(q, p):
    r = np.random.default_rng(142)
    q.chioma([[(54, 56), (52.6, 70), (55, 84)], [(62, 54), (59, 66), (59, 80)]], 7, 3.2, "capelli", 2.8, seme=143, disordine=0.5, punta=0.4, riga=0.4)
    q.chioma([[(114, 54), (115, 62), (114.6, 72)], [(118, 54), (118, 62), (116.6, 70)]], 4, 2.8, "capelli", 3.8, seme=144, disordine=0.4, punta=0.4)
    tesa = q.forma((5, 47), (18, 38.4), (46, 33), (84, 30.6), (122, 32), (150, 36.6), (165, 43.6), (156, 52), (132, 55), (108, 52.4), (86, 52), (62, 54.6), (36, 58), (14, 55))
    ombra_sopra(q, tesa, 9, 3.4)
    for _ in range(26):          # il sole che passa fra la paglia rotta
        q.tocca(1.7 * campana(np.hypot(q.x - r.uniform(70, 112), q.y - r.uniform(60, 72)) / 0.8), "pelle")
    sotto = q.forma((40, 53), (62, 50), (86, 48), (110, 48.6), (130, 52), (110, 55.4), (86, 55.4), (60, 58.4))
    q.posa(sotto, "paglia", 0.6)          # il sotto della tesa
    x, y = q.x, q.y
    z = 5.0 * campana((y - 41 - 0.0012 * (x - 84) ** 2) / 6)
    stoffa(q, tesa, "paglia", z, 1.0, 5.0, giro=0.3), paglia(q, tesa, 85, 40, True)
    q.tocca(-1.6 * campana((x - 30) / 16) * (y > 46), "paglia", tesa)
    q.tratto([(8, 49.6), (20, 56), (40, 57), (62, 54), (86, 51.4), (108, 51.8), (132, 54.4), (154, 51.6)], 1.3, "paglia", 0.8, su="paglia", sfila=(0.2, 0.2))
    cupola = q.forma((49, 42), (49.6, 27), (55, 14), (67, 7.4), (80, 10), (88, 13), (97, 8.6), (108, 8), (116, 17), (119.6, 30), (121, 41), (104, 45), (84, 46), (64, 45.4))
    q.ombra_di(cupola, -2.4, 1.6, 1.2, 2.2, "paglia")
    z = q.gonfia(cupola, 18, 16, 1.8) - 3.4 * campana(np.hypot((x - 86) / 8, (y - 12) / 9))          # la fossetta, dove la mano lo prende
    stoffa(q, cupola, "paglia", z, 0.9, 5.4, giro=0.3), paglia(q, cupola, 85, 40, False)
    na = q.forma((48.6, 34), (62, 36.6), (84, 37.6), (106, 36.4), (120.4, 33), (121.4, 41.4), (104, 45.4), (84, 46.4), (64, 45.8), (48.6, 42.6))
    q.posa(na, "rosso", 0.4 + 2.2 * np.clip((x - 50) / 66, 0, 1) - 0.7 * (np.abs(np.mod(y + 0.0016 * (x - 84) ** 2, 4) - 2) < 0.7))
    for a, b, d, e in ((7, 47, 1.6, 45), (160, 45, 166.4, 41), (30, 57, 25, 60.6), (138, 54, 143, 57.4), (54, 15, 50, 10.4), (110, 9, 114, 5), (152, 38, 158, 34)):          # paglia che scappa
        q.tratto([(a, b), (d, e)], 1.0, "paglia", 4.6, sfila=(0, 0.6))


def barba_bianca(q, p, u):
    """Tre giorni di barba bianca: punti chiari sulla pelle bruciata."""
    g = p["lungo"]
    m = sfuma(q.forma((57, 94), (64, 104), (75, 105), (81, 101.5), (102, 101.5), (107, 103), (114, 93), (114, 106), (106, 121 + g), (96, 131 + g), (80, 131 + g), (67, 121 + g), (58.6, 107)), 1.4)
    r = np.random.default_rng(32)
    for _ in range(340):
        x, y = r.uniform(57, 115), r.uniform(94, 131 + g)
        if m[min(H * K - 1, int(y * K)), int(x * K)] > r.uniform(0.35, 1.0):
            q.tratto([(x, y), (x + (x - 90) * 0.02, y + 1.5)], 0.85, "capelli", r.uniform(2.6, 5.2) + 0.03 * (x - 88), su="pelle")


def salopette(q, p):
    camicia(q, p)
    x, y = q.x, q.y
    pett = q.forma((55, 155), (117, 155), (121, 176), (51, 176), dritta=True)
    for s, cx in ((-1, 60), (1, 112)):          # le bretelle
        b = q.forma((cx + s * 24, 134), (cx + s * 33.6, 139), (cx + s * 7, 161), (cx - s * 5, 157), dritta=True)
        q.ombra_di(b, -1.4, 2.0, 0.9, 1.8, ("stoffa", "quadro", "filo")), stoffa(q, b, "jeans", q.gonfia(b, 2.4, 1.8, 0.6), 1.4 + 0.9 * (s > 0), 4.2)
        for d in (1.6, 8.6):
            cucitura(q, [(cx + s * (23.6 + d), 135.4 + d * 0.5), (cx - s * 4 + s * d * 1.1, 155.4 + d * 0.4)], "filo", 4.4 + 0.8 * (s > 0))
    q.ombra_di(pett, -1, -1.6, 0.9, 1.6, ("stoffa", "quadro", "filo")), stoffa(q, pett, "jeans", q.gonfia(pett, 3, 2.4, 0.7), 1.6, 4.2)
    q.tocca(0.5 * nd_grana(np.random.default_rng(68), q), "jeans")
    cucitura(q, [(56, 157.6), (116, 157.6)], "filo", 5.0)
    for s, cx in ((-1, 60), (1, 112)):          # le fibbie di ottone
        f = q.forma((cx - 6, 148), (cx + 6, 148), (cx + 5, 158.6), (cx - 5, 158.6), dritta=True) & ~q.forma((cx - 3.6, 150), (cx + 3.6, 150), (cx + 3, 155.6), (cx - 3, 155.6), dritta=True)
        q.ombra_di(f, -0.8, 1.4, 0.6, 1.8, "jeans"), q.posa(f, "oro", 2.4 + 0.34 * (x - cx) - 0.10 * (y - 153)), bottone(q, cx, 160, 2.4, "oro", 2.0, 5.8)

def studente_dietro(q, p):
    m = q.forma((54, 38), (42, 58), (37, 84), (34, 112), (33, 136), (40, 154), (54, 158), (66, 146), (70, 118), (103, 118), (108, 144), (120, 156), (134, 152), (141, 134), (139, 108), (135, 82), (129, 56), (117, 36), (84, 22))
    q.posa(m, "capelli", 0.5)
    L = np.clip(fascia(q, [(30, 90), (46, 82), (62, 82)], 5) * 0.8 + fascia(q, [(110, 74), (126, 78), (144, 88)], 6) + 0.6 * fascia(q, [(110, 122), (126, 120), (146, 130)], 5), 0, 1)
    q.chioma([[(56, 42), (44, 64), (46, 84), (37, 104), (43, 124), (37, 146)], [(60, 50), (52, 74), (54, 94), (46, 112), (52, 132), (47, 153)], [(66, 58), (60, 82), (63, 102), (57, 120), (62, 136), (60, 150)]], 17, 7.4, "capelli", 1.9, seme=151, lustro=L, forza=3.2, disordine=1.8, riga=0.5, punta=0.5)
    q.chioma([[(106, 58), (112, 84), (107, 104), (113, 122), (109, 144)], [(114, 48), (122, 74), (119, 98), (127, 118), (121, 150)], [(119, 42), (132, 68), (130, 94), (140, 114), (135, 146)]], 17, 7.4, "capelli", 2.7, seme=152, lustro=L, forza=3.4, disordine=1.8, riga=0.5, punta=0.5)


def studente_davanti(q, p):
    m = q.forma((85, 23.6), (64, 28), (50, 46), (45, 70), (43, 98), (47, 118), (54, 116), (57, 98), (57, 82), (61, 68), (69, 56), (79, 47), (86, 43), (96, 48), (106, 56), (113, 68), (116.4, 84), (117, 100), (122, 116), (129, 104), (129, 78), (126, 54), (114, 34), (100, 26))
    ombra_capelli(q, m, 2.5)
    q.posa(m, "capelli", 0.9)
    L = np.clip(fascia(q, [(47, 60), (61, 40), (85, 32), (109, 38), (124, 58)], 4.6), 0, 1)
    q.chioma([[(86, 25), (62, 33), (50, 54), (49, 74), (43, 94), (48, 116)], [(87, 29), (68, 39), (56, 58), (56, 76), (50, 94), (53, 114)], [(87, 36), (75, 47), (62, 62), (59, 76), (56, 90), (56, 102)]], 15, 6.4, "capelli", 2.3, seme=153, lustro=L, forza=3.4, disordine=1.2, riga=0.5, ordine="indietro", radice=0.15)
    q.chioma([[(88, 25), (108, 32), (121, 50), (124, 70), (130, 90), (124, 112)], [(88, 29), (105, 38), (116, 54), (119, 72), (123, 92), (119, 110)], [(88, 36), (99, 46), (110, 58), (114.6, 72), (117, 86), (117, 98)]], 14, 6.4, "capelli", 3.2, seme=154, lustro=L, forza=3.6, disordine=1.2, riga=0.5, ordine="indietro", radice=0.15)
    q.tratto([(87, 24), (87.4, 34), (87.6, 43)], 1.2, "capelli", 0.6, sfila=(0.2, 0.2))
    for pt in ([(60, 30), (48, 36), (41, 47)], [(112, 32), (123, 38), (130, 50)], [(70, 25), (58, 25), (50, 31)]):          # quelli che non stanno mai giù
        q.ciocca(pt, 3.0, "capelli", 2.6, rilievo=1.8, punta=0.9, radice=0.2)


def barba_rada(q, p, u):
    """Vent'anni: la barba c'è, ma va cercata."""
    g = p["lungo"]
    r = np.random.default_rng(155)
    dove = sfuma(q.forma((57, 92), (62, 106), (72, 113), (82, 116), (101, 116), (108, 108), (115, 92), (114, 106), (106, 121 + g), (97, 132 + g), (80, 132 + g), (67, 121 + g), (58, 107)), 1.2)
    q.tocca(-0.8 * dove, "pelle", q.viso)
    for _ in range(230):
        x, y = r.uniform(57, 115), r.uniform(94, 131 + g)
        if dove[min(H * K - 1, int(y * K)), int(x * K)] > r.uniform(0.3, 1.1):
            l = r.uniform(1.8, 3.6)
            q.tratto([(x, y), (x + (x - 90) * 0.03, y + l * 0.5), (x + (x - 90) * 0.07 + r.normal(0, 0.4), y + l)], 0.8, "capelli", r.uniform(1.0, 3.0) + 0.02 * (x - 88), sfila=(0, 0.6))
    d = {"ride": -1.6, "parla": -1.6, "storto": 0.6}.get(u, 0)
    for _ in range(44):          # i baffetti
        s = r.choice((-1, 1))
        a = r.uniform(1.5, 12)
        x, y = 91.6 + s * a, 102.4 + d + 0.02 * a * a + r.uniform(0, 2)
        q.tratto([(x, y), (x + s * 1.0, y + 2.2)], 0.8, "capelli", r.uniform(1.0, 2.8), sfila=(0, 0.5))
    for _ in range(40):          # il ciuffo sul mento
        x = r.normal(91, 4.6)
        y = r.uniform(120, 129) + g
        q.tratto([(x, y), (x + (x - 91) * 0.05, y + 2.6), (x - (x - 91) * 0.06, y + 5.6)], 0.95, "capelli", r.uniform(1.0, 3.2), sfila=(0, 0.7))


def camicia_aperta(q, p):
    """Il colletto largo, aperto: sotto c'è la pelle, oppure la maglietta."""
    m = spalle(q, "stoffa", 0.8, 4.9, pieghe=pieghe_camicia(), larga=p.get("larga", 0))
    q.tocca(0.4 * nd_grana(np.random.default_rng(78), q), "stoffa")
    if p.get("righe"):
        xx = q.x + np.sign(q.x - 85) * (q.y - 126) * -0.14
        q.tocca(-1.5, "stoffa", m & (np.abs(np.mod(xx, 6.0) - 3) < 0.62))
    a = p.get("apre", 160)
    if p.get("maglietta"):
        q.posa(q.forma((62, 122), (109, 121), (98, a - 8), (88, a + 6), (78, a - 8), dritta=True), "maglia", p["maglia_tono"] + 0.04 * (q.x - 86))
        pelle_da(q, (58, 108), (63, 130), (72, 138), (88, 143), (101, 138), (107.5, 129), (112, 108))
        pt = [(62.4, 128), (72, 138.4), (88, 143.6), (101.4, 138.2), (108, 128)]
        q.tratto(pt, 2.6, "maglia", p["maglia_tono"] - 0.9), q.tratto([(x, y - 0.5) for x, y in pt], 1.4, "maglia", p["maglia_tono"] + 1.4)
    else:
        pelle_da(q, (60, 106), (65, 126), (74, 144), (88, a), (99, 144), (106, 125), (112, 106))
    q.tratto([(88, a), (87.4, 174)], 1.2, "stoffa", 0.4), q.tratto([(93.6, a - 3), (93.4, 174)], 0.9, "stoffa", 1.6)
    for s, cx in ((-1, 63), (1, 107.6)):
        k = pezza(q, "stoffa", 1.5 + 0.9 * (s > 0), 4.4, (cx - s * 1, 120), (cx + s * 8, 125), (cx + s * 17, 138), (cx + s * 11, 152.6), (cx - s * 4, 146), (cx - s * 13, 148), (cx - s * 7, 132), raggio=2.4, alto=2.2, orlo=0.9)
        cucitura(q, [(cx + s * 15, 138.4), (cx + s * 9.8, 150), (cx - s * 3.4, 144)], "stoffa", 5.8 if s > 0 else 4.6)
    return m


def tela_ricamata(q, p):
    from pennello import curva
    camicia_aperta(q, p)
    for s in (-1, 1):          # il ricamo della sorella, sui due lati
        for i in range(4):
            a, b = 88 + s * (31 + i * 1.6), 143 + i * 7.4
            q.tratto([(a - 3, b + 3.4), (a, b), (a + 3, b + 3.4)], 1.1, "filo" if i % 2 else "rosso", 4.4), q.posa(q.tondo(a, b + 3.6, 1.3), "turchese" if i % 2 else "filo", 4.0)
    c_ = curva([(64, 124), (69, 140), (87, 150.4), (102, 139), (108, 123)], False, 20)          # le perline
    s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c_, axis=0), axis=1))])
    for i, d in enumerate(np.arange(1, s_[-1], 3.3)):
        a, b = np.interp(d, s_, c_[:, 0]), np.interp(d, s_, c_[:, 1])
        mat, t = (("turchese", 2.6), ("filo", 3.4), ("rosso", 2.6), ("turchese", 2.6), ("bianco", 4.6))[i % 5]
        q.ombra_di(q.tondo(a, b, 1.7), -0.4, 1.1, 0.5, 1.4), q.posa(q.tondo(a, b, 1.7), mat, t), q.posa(q.tondo(a + 0.4, b - 0.4, 0.8), mat, t + 2.2)
    d = q.tondo(87, 155.8, 5.4)
    q.ombra_di(d, -0.8, 1.6, 0.6, 1.8, "pelle"), q.posa(d & ~q.tondo(87, 155.8, 4.0), "metallo", 3.2 + 0.4 * (q.x - 87))
    for pt in ([(87, 150.8), (87, 160.8)], [(87, 156), (83.2, 159.4)], [(87, 156), (90.8, 159.4)]):
        q.tratto(pt, 1.1, "metallo", 4.8)


def meccanico_dietro(q, p):
    q.posa(q.forma((52, 44), (48.4, 60), (48.6, 78), (52, 90), (60, 92), (62, 50)), "capelli", 1.0)
    q.chioma([[(53, 48), (50, 66), (53, 88)], [(60, 54), (56, 70), (58, 90)]], 9, 3.8, "capelli", 2.0, seme=161, rilievo=1.6)


def meccanico_davanti(q, p):
    m = q.forma((55.4, 82), (51.4, 66), (48.6, 50), (51, 35), (60, 23), (77, 15.6), (96, 15.6), (110.6, 23), (118.4, 36), (119.4, 52), (117, 66), (114.2, 69), (113.6, 57), (111, 45), (106, 36), (98, 34), (91, 39.4), (85, 35), (76, 32.6), (68, 38), (64, 50), (60.6, 66), (58.4, 80))
    ombra_capelli(q, m, 1.6)
    q.posa(m, "capelli", 1.2)
    L = np.clip(fascia(q, [(50, 42), (62, 26), (84, 18), (106, 21), (118, 36)], 3.2), 0, 1)
    q.chioma([[(57, 81), (52, 64), (51, 48), (56, 34)], [(62, 60), (58, 48), (58, 36), (65, 26)], [(66, 43), (63, 35), (67, 26), (75, 19)]], 14, 3.8, "capelli", 2.2, seme=162, lustro=L, forza=2.6, disordine=0.8, riga=0.5, punta=0.4)
    q.chioma([[(116, 67), (118, 53), (117, 42), (112, 29)], [(112, 48), (113, 40), (110, 31), (105, 22)], [(104, 37), (106, 30), (103, 23), (98, 17)]], 9, 3.6, "capelli", 3.2, seme=163, lustro=L, forza=2.8, disordine=0.8, riga=0.5, punta=0.4)
    q.chioma([[(68, 41), (66, 32), (72, 21)], [(76, 35), (76, 27), (82, 16.6)], [(85, 38), (87, 28), (91, 16)], [(92, 41), (95, 30), (99, 17)], [(100, 37), (104, 29), (107, 21)]], 24, 4.2, "capelli", 2.7, seme=164, lustro=L, forza=3.0, disordine=0.9, riga=0.5, punta=0.5, radice=0.15)          # spazzolati all'indietro con le dita
    mt = [(34, 84), (45, 77.6), (57, 70.6)]          # la matita da falegname, dietro l'orecchio
    q.ombra_di(q.forma((34, 86), (45, 79.6), (57, 72.6), (56, 68.6), (44, 75.6), (33, 82), dritta=True), -0.4, 2.2, 0.8, 1.8, ("capelli", "pelle"))
    q.tratto(mt, 4.4, "nero", 0.6), q.tratto(mt, 3.2, "rosso", 2.4), q.tratto([(a - 0.3, b - 0.9) for a, b in mt], 1.0, "rosso", 5.0), q.tratto([(57, 70.6), (59.6, 69.0), (62, 67.6)], 3.0, "oro", 4.8, sfila=(0, 0.9)), q.tratto([(60.6, 68.4), (62.6, 67.2)], 1.4, "nero", 1.0)
    q.chioma([[(56, 62), (52, 70), (52, 80)], [(61, 60), (57.6, 68), (56.4, 78)]], 4, 3.4, "capelli", 2.4, seme=165, disordine=0.5, punta=0.6)
    striscia(q, [(61, 90), (67, 94), (75, 96)], 5.0, 1.7), striscia(q, [(63, 95), (68, 98), (73, 99)], 3.4, 1.5), striscia(q, [(92, 50), (100, 48.6), (109, 51)], 4.6, 1.9)          # il segno del dorso della mano, dove si è asciugato la fronte


def tricheco(q, p, u):
    """Baffoni spioventi: coprono il labbro di sopra e scendono ai lati della bocca."""
    d = {"ride": -2.2, "parla": -2.0, "storto": 0.4}.get(u, 0)
    for s, cx in ((-1, 90.6), (1, 92.4)):
        l = 16.4 - 1.4 * (s > 0)
        a, b = [(cx, 100.6 + d), (cx + s * l * 0.52, 101.4 + d), (cx + s * l * 0.98, 107.4 + d * 1.4), (cx + s * l * 1.04, 116.4 + d)], [(cx, 107.6 + d), (cx + s * l * 0.40, 108.8 + d), (cx + s * l * 0.70, 112.4 + d * 1.2), (cx + s * l * 0.80, 118.4 + d)]
        q.ombra_di(q.forma(*a, *b[::-1]), -0.8, 2.0, 0.8, 1.8, ("pelle", "bianco")), q.posa(q.forma(*a, *b[::-1]), "capelli", 1.4)
        q.chioma([a, b], 17, 3.2, "capelli", 2.5 + 1.0 * (s > 0), seme=166 + s, disordine=0.35, rilievo=2.0, radice=0.3, punta=0.5, riga=0.5)


def tuta(q, p):
    """La tuta da officina: cerniera, toppe sulle spalle, il taschino con lo straccio."""
    camicia_aperta(q, dict(p, maglietta=True, apre=150))
    x, y = q.x, q.y
    z = [(88, 151), (87.4, 172)]
    q.tratto(z, 4.4, "stoffa", 0.8), q.tratto(z, 2.0, "metallo", 1.8)
    for i in range(9):
        q.posa(rettangolo(q, 87 - (i % 2), 151 + i * 1.7, 89 - (i % 2), 151.8 + i * 1.7), "metallo", 5.4)
    q.posa(q.forma((86, 150), (90, 150), (90.6, 156.6), (85.6, 156.6), dritta=True), "metallo", 4.0), q.posa(rettangolo(q, 87.4, 152, 89, 155), "nero", 1.0)
    for s, cx in ((-1, 62), (1, 108)):          # la cucitura della spalla, doppia
        for d in (0, 2.6):
            cucitura(q, [(cx + s * 16, 131.6 + d), (cx + s * 34, 139 + d), (cx + s * 52, 145 + d)], "filo", 3.6 + 0.9 * (s > 0))
    f = q.forma((22, 166), (21, 156), (23, 149.6), (28, 147.4), (33, 149.6), (37, 146.6), (43, 147.6), (47, 153), (46.6, 160), (47.4, 166))          # lo straccio rosso
    q.ombra_di(f, -0.8, 1.6, 0.8, 1.6, "stoffa"), stoffa(q, f, "rosso", q.gonfia(f, 5, 5, 0.8) + 1.2 * np.sin(x * 0.62 + 0.9 * np.sin(y * 0.3)), 0.6, 4.0)
    pezza(q, "stoffa", 1.4, 4.2, (20, 159), (49, 158), (50, 176), (20, 176), orlo=0.7, ombra=1.4), cucitura(q, [(21.4, 161), (48, 160)], "filo", 3.8)


def nome_walt(q, p):
    q.posa(q.tondo(129, 155.4, 18, 7.6), "rosso", 1.2), q.posa(q.tondo(129, 155.4, 16.8, 6.4), "bianco", 5.0 + 0.05 * (q.x - 128)), scrivi(q, "WALT", 129.5, 155.6, "rosso", 1.8)


def demolitore_dietro(q, p):
    m = q.forma((52, 50), (44, 68), (40, 92), (38, 114), (46, 128), (60, 128), (66, 96), (64, 52))
    q.posa(m, "capelli", 0.8)
    q.chioma([[(54, 52), (44, 76), (45, 98), (40, 120)], [(62, 54), (54, 80), (56, 102), (54, 126)]], 12, 5.0, "capelli", 2.8, seme=171, disordine=1.3, riga=0.5, punta=0.6)


def bandana_testa(q, p):
    x, y = q.x, q.y
    q.chioma([[(54, 54), (51.6, 70), (53, 90)], [(62, 54), (59, 70), (59, 88)]], 7, 4.0, "capelli", 3.2, seme=172, disordine=0.6, punta=0.3, riga=0.5), q.chioma([[(114, 52), (115, 66), (114.6, 86)], [(118.6, 52), (119, 66), (117, 82)]], 5, 3.2, "capelli", 4.2, seme=173, disordine=0.5, punta=0.3)
    for pt in ([(48, 56), (38, 58), (28, 66), (20, 80), (27, 80), (33, 72), (42, 66), (49, 62)], [(48, 58), (41, 66), (36, 78), (35, 92), (42, 88), (45, 76), (50, 64)]):          # le due code del nodo
        k = q.forma(*pt)
        q.ombra_di(k, -1, 2, 0.8, 1.8), stoffa(q, k, "rosso", q.gonfia(k, 4, 4, 0.8), 0.4, 4.0)
    m = q.forma((47.4, 63), (45, 45), (51, 28), (66, 16.6), (86, 13), (105, 16), (117.6, 27.4), (123, 43), (122.6, 57), (110, 52.4), (96, 50.4), (80, 51.4), (63, 56))
    ombra_sopra(q, m, 4, 2.4)
    z = q.gonfia(m, 28, 23, 1.8)
    for a, b, d, e, h in ((60, 44, 1.7, 13, 1.15), (68, 34, 1.7, 14, 0.95), (80, 30, 1.7, 13, 0.75), (58, 53, 1.4, 11, 1.4), (100, 34, 1.7, 13, 0.7), (112, 40, 1.6, 10, 0.4)):          # le pieghe tirano verso il nodo
        k, s = cos(h), sin(h)
        z += 1.6 * campana(np.hypot(((x - a) * k + (y - b) * s) / d, ((y - b) * k - (x - a) * s) / e))
    stoffa(q, m, "rosso", z, 0.4, 4.3, giro=0.3)
    lum = q.t.copy()
    for i in range(-3, 4):
        for j in range(4):
            a, b = 86 + i * 12.4 + (j % 2) * 6.2, 21 + j * 9.4 + 0.010 * (i * 12.4) ** 2
            q.posa(m & q.tondo(a, b, 2.5, 1.9, 0.6) & ~q.tondo(a, b, 1.3, 0.8, 0.6), "bianco", 1.4 + lum), q.posa(m & (q.tondo(a + 4.4, b + 3.6, 0.8) | q.tondo(a - 4.4, b - 3.4, 0.8)), "bianco", 1.0 + lum)
    q.tratto([(48, 60), (63, 53.4), (80, 49), (96, 48), (110, 50), (122, 54.4)], 1.1, "bianco", 3.6, su="rosso"), q.tratto([(47.6, 62.6), (63, 56), (80, 51.6), (96, 50.6), (110, 52.6), (122.4, 57)], 1.2, "rosso", 0.2)
    n = q.tondo(47.6, 58.6, 4.4, 5.0)
    q.ombra_di(n, -0.6, 1.4, 0.7, 1.6, "rosso"), stoffa(q, n, "rosso", q.gonfia(n, 4, 4, 0.6), 0.8, 4.4)


def barbone(q, p, u):
    """La barba di chi non la taglia da quando ha comprato la gru."""
    x, y = q.x, q.y
    m = q.forma((52, 80), (52, 98), (48, 114), (47, 132), (56, 149), (70, 160), (86, 165), (102, 160), (115, 148), (122, 130), (121, 112), (116.4, 96), (115.8, 82), (112.6, 96), (106, 100.6), (99, 101.6), (91, 102.6), (84, 101.6), (74, 100), (64, 96), (58, 88))
    vano = q.forma((79, 110), (86, 106.6), (91.5, 107.4), (97, 106.4), (104, 109), (101.5, 116.5), (91.5, 118), (82, 117))
    if u == "ride":
        vano = q.forma((77, 105), (84, 107), (91.5, 107.4), (99, 106.6), (107, 104), (103, 116), (91.5, 120.5), (81, 117))
    elif u == "parla":
        vano = q.forma((80, 109), (86, 105.6), (91.5, 106.4), (97, 105.4), (103, 108), (101.5, 118), (91.5, 120), (82, 118))
    m = m & ~vano
    q.ombra_di(m, -1.6, 3.0, 1.4, 2.4, ("pelle", "maglia"))
    s, _ = q.luce(q.gonfia(m, 14, 13, 1.4), giro=0.35)
    q.posa(m, "capelli", 1.6 + 3.0 * s)
    prima = q.m.copy(), q.t.copy()
    L = np.clip(campana(np.hypot((x - 106) / 9, (y - 122) / 16)), 0, 1)
    buio = 3.0 * s - 1.5
    q.chioma([[(55, 84), (56, 104), (50, 124), (58, 148)], [(62, 98), (62, 116), (62, 134), (70, 158)], [(76, 104), (74, 122), (78, 142), (82, 163)], [(90, 119), (88, 132), (92, 148), (90, 165)], [(104, 106), (106, 122), (102, 142), (99, 161)], [(113, 98), (114, 114), (116, 132), (110, 152)], [(116, 86), (118, 104), (121, 124), (117, 144)]], 60, 4.8, "capelli", 3.5, seme=174, lustro=L, forza=1.8, disordine=1.5, riga=0.6, punta=0.7, rilievo=2.0, buio=buio)
    fuori = vano & (q.m == q.nomi.index("capelli"))
    q.m[fuori], q.t[fuori] = prima[0][fuori], prima[1][fuori]


def baffoni_grigi(q, p, u):
    d = {"ride": -2.0, "parla": -1.8, "storto": 0.6}.get(u, 0)
    for s, cx in ((-1, 90.6), (1, 92.4)):
        l = 18.4 - 1.4 * (s > 0)
        a, b = [(cx, 100.4 + d), (cx + s * l * 0.5, 100.6 + d), (cx + s * l, 107 + d * 1.4), (cx + s * l * 1.06, 115 + d)], [(cx, 106.0 + d), (cx + s * l * 0.40, 107.4 + d), (cx + s * l * 0.72, 111 + d * 1.2), (cx + s * l * 0.88, 117 + d)]
        q.ombra_di(q.forma(*a, *b[::-1]), -0.6, 1.8, 0.8, 1.6, ("pelle", "bianco", "capelli")), q.posa(q.forma(*a, *b[::-1]), "capelli", 2.6)
        q.chioma([a, b], 15, 3.2, "capelli", 4.2 + 1.0 * (s > 0), seme=176 + s, disordine=0.4, rilievo=2.0, radice=0.3, punta=0.5, riga=0.5)


def canottiera(q, p):
    """Braccia nude, spalle da facchino, un tatuaggio fatto a San Diego."""
    x, y = q.x, q.y
    q.collo_nudo = q.copia()
    spalle(q, "pelle", p["buio"] - 0.6, p["chiaro"] - p["buio"] - 0.2, lucido=1.4, quanto=12, larga=10, pieghe=((14, 158, 13, 15, 0.2, 7.0), (154, 158, 13, 15, -0.2, 7.0), (42, 137, 12, 4, 0.45, 2.4), (128, 136, 12, 4, -0.45, 2.4), (66, 152, 12, 3, -0.15, 1.6), (104, 151, 12, 3, 0.15, 1.6)))
    for a, b, d in (((33, 150), (36, 160), (36, 172)), ((135, 149), (132, 160), (133, 172))):
        solco(q, [a, b, d], 2.4, 2.0)
    m = q.forma((45, 134), (57, 129.6), (61, 144), (70, 154), (87, 158), (103, 153), (111, 143), (113, 129), (125, 133), (125, 150), (131, 163), (134, 178), (36, 178), (40, 163), (45, 150))
    q.ombra_di(m, -0.8, 1.6, 0.9, 1.8, "pelle")
    z = q.gonfia(m, 3, 2.4, 0.8)
    stoffa(q, m, "maglia", z, 2.0, 3.4), q.tocca(-0.8, "maglia", m & (np.mod(x, 3.0) < 0.9)), q.tocca(-1.0 * campana((x - 70 - (y - 160) * 0.3) / 2) - 0.8 * campana((x - 108 + (y - 160) * 0.3) / 2), "maglia")
    for pt in ([(57, 129.6), (61, 144), (70, 154), (87, 158), (103, 153), (111, 143), (113, 129)], [(45, 134), (45, 150), (40, 163), (37, 174)], [(125, 133), (125, 150), (131, 163), (134, 174)]):
        q.tratto(pt, 1.6, "maglia", 5.6)
    macchia(q, 54, 160, 4.4, 2.2, "maglia", 3), macchia(q, 116, 158, 3.4, 2.0, "maglia", 4)


def tatuaggio(q, p):
    """Una chiave inglese con le ali, un po' sbiadita."""
    cx, cy = 148, 153
    for pt, w in (([(cx, cy - 6), (cx, cy + 8)], 2.6), ([(cx - 2.6, cy - 9), (cx - 2.4, cy - 6), (cx, cy - 5)], 1.6), ([(cx + 2.6, cy - 9), (cx + 2.4, cy - 6), (cx, cy - 5)], 1.6)):
        q.tratto(pt, w, "inchiostro", 2.4)
    for s in (-1, 1):
        for i, (l, h) in enumerate(((13, -5.0), (11, -2.0), (8, 0.8))):
            q.tratto([(cx + s * 2, cy + i * 1.6 - 1), (cx + s * l * 0.6, cy + h + 0.6), (cx + s * l, cy + h - 2.4)], 1.3, "inchiostro", 2.0 + 0.5 * i, sfila=(0, 0.5))


def padre_dietro(q, p):
    q.posa(q.forma((52, 46), (48.6, 60), (48.6, 78), (52, 90), (60, 92), (62, 52)), "capelli", 1.4)
    q.chioma([[(53, 50), (50, 66), (53, 88)], [(60, 54), (56, 70), (59, 90)]], 9, 3.8, "capelli", 2.4, seme=181, rilievo=1.6)


def padre_davanti(q, p):
    L = np.clip(fascia(q, [(50, 48), (60, 30), (82, 20), (104, 22), (117, 38)], 3.0), 0, 1)
    k = q.forma((56, 82), (51.8, 68), (49.4, 52), (51.6, 39), (58, 30), (64, 30), (63, 40), (63.4, 52), (61, 66), (58.8, 80)), q.forma((114, 69), (113.8, 58), (112.6, 46), (109, 36), (112, 31), (117.4, 40), (119, 53), (117.4, 66))
    for m in k:
        ombra_capelli(q, m, 1.4), q.posa(m, "capelli", 1.8)
    q.chioma([[(57, 81), (52.6, 66), (52, 50), (57, 34)], [(61.4, 66), (61, 54), (60.6, 42), (63, 31)]], 10, 3.8, "capelli", 2.8, seme=182, lustro=L, forza=2.4, disordine=0.4, riga=0.6, punta=0.3), q.chioma([[(115.4, 68), (116.6, 54), (114.6, 42), (111.6, 32)], [(118, 62), (118.6, 52), (116.6, 40), (112.6, 32)]], 6, 3.0, "capelli", 4.0, seme=183, lustro=L, forza=2.4, disordine=0.3, riga=0.6)
    # il riporto: pochi capelli, molta convinzione, e la testa che si vede in mezzo
    q.tocca(-1.0 * sfuma(q.forma((58, 36), (66, 22), (86, 17), (106, 21), (116, 36), (108, 31), (90, 28), (72, 31)), 1.6), "pelle")
    r = np.random.default_rng(184)
    for i in range(17):
        a = i / 16
        y0 = 40 - 15 * a
        q.ciocca([(60 + 3 * a, y0 + 1), (68 + 2 * a, 29 - 10.4 * a + r.normal(0, 0.5)), (88, 27.6 - 10.4 * a + r.normal(0, 0.5)), (106 + 2 * a, 30.6 - 9 * a + r.normal(0, 0.6)), (115 - a, 41 - 8 * a)], 2.0 + 1.0 * a + 0.4 * r.random(), "capelli", 3.0 + 0.5 * r.random(), rilievo=1.6, lustro=L, forza=2.4, radice=0.1, punta=0.35, bordo=1.0)


def occhiali_sopracciglio(q, p, u):
    """La montatura del '59: tartaruga sopra, filo d'oro sotto."""
    x, y = q.x, q.y
    for s, (x0, x1) in ((-1, (59.6, 86.6)), (1, (92.2, 116.4))):
        w = x1 - x0
        def lente(d):
            return q.forma((x0 + d, 72.6 + d), (x0 + w * 0.5, 71 + d), (x1 - d, 72.4 + d), (x1 - d, 81), (x1 - w * 0.2, 90.4 - d), (x0 + w * 0.5, 92.4 - d), (x0 + w * 0.2, 90.4 - d), (x0 + d, 81))
        fuori, dentro = lente(0), lente(1.1)
        q.ombra_di(fuori & ~dentro, -1.0, 2.0, 0.7, 1.5, ("pelle", "bianco"))
        q.tocca(0.7, ("pelle",), dentro), q.posa(fuori & ~dentro, "oro", 3.0 + 0.09 * (x - x0))
        riga_ = dentro & (np.abs((x - x0) + (y - 74) * 0.8 - w * 0.90) < 1.1)
        q.tocca(1.8, ("pelle", "bianco", "iride"), riga_)
        est, int_ = (x0, x1) if s < 0 else (x1, x0)
        b = q.forma((est + s * 2.4, 70.4), (est, 69.4), ((x0 + x1) / 2, 67.8), (int_, 70.6), (int_ - s * 0.4, 74.4), ((x0 + x1) / 2, 72.6), (est + s * 0.4, 75.8), (est + s * 2.6, 74.6))
        q.ombra_di(b, -0.8, 1.8, 0.7, 1.6, ("pelle", "bianco")), q.posa(b, "corno", 1.2 + 1.6 * (s > 0) + 1.0 * np.sin(x * 0.9 + y * 0.6)), q.tratto([(est, 70.6), ((x0 + x1) / 2, 69), (int_, 71.6)], 0.9, "corno", 4.6, su="corno", sfila=(0.2, 0.3)), q.posa(q.tondo(est - s * 1.4, 72, 1.0), "oro", 5.4)
    q.tratto([(86, 75.6), (89.4, 73.4), (92.8, 75.4)], 1.8, "oro", 4.0), q.tratto([(60, 72.8), (54.6, 74), (48.6, 76.6)], 2.6, "corno", 1.0), q.tratto([(60, 71.8), (54.6, 73), (48.6, 75.6)], 0.9, "corno", 3.6)


def polo(q, p):
    """La maglia da domenica in giardino: colletto a coste, listelli chiari, due bottoni e nessuna cravatta."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 0.9, 4.8, pieghe=pieghe_camicia(), larga=p.get("larga", 0))
    q.tocca(0.35 * np.sin(y * 2 * pi / 2.0), "stoffa")
    lum = q.t.copy()
    for a, l in ((26, 3.0), (31, 1.4)):          # i listelli in verticale, ai due lati
        for s in (-1, 1):
            q.posa(m & (np.abs(np.abs(x - 87) - a + (y - 150) * 0.05) < l / 2) & (y > 133), "maglia", 1.0 + lum * 0.95)
    pelle_da(q, (60, 106), (66, 126), (76, 140), (88, 153), (98, 140), (105, 125), (112, 106))
    pezza(q, "stoffa", 1.4, 4.0, (83, 146), (94, 145), (94.6, 176), (82, 176), orlo=0.6, ombra=1.2)
    q.posa(q.forma((84, 143), (93, 142), (89, 154), dritta=True) & (q.collo_nudo.m > 0), "pelle", p["buio"] + 1.6)
    for b in (156, 163.4):
        bottone(q, 88.4, b, 1.5, "maglia", 2.6, 5.8)
    for s, cx in ((-1, 63), (1, 107.4)):
        k = pezza(q, "stoffa", 1.6 + 0.9 * (s > 0), 4.2, (cx - s * 1, 119.6), (cx + s * 8.6, 125), (cx + s * 14, 137), (cx + s * 6, 148.4), (cx - s * 9, 150), (cx - s * 15, 148), (cx - s * 8, 132), raggio=2.4, alto=2.2, orlo=0.8)
        q.tocca(0.4 * np.sin((x * 0.6 + y * s) * 2 * pi / 2.6), "stoffa", k)
        q.tratto([(cx + s * 12, 137.4), (cx + s * 5.2, 146.2), (cx - s * 9, 147.6)], 1.3, "maglia", 4.0 + 0.8 * (s > 0), su="stoffa")
    return m

def crespi(q, m, base, forte, seme, quanti=360, raggio=12, alto=13, passo=1.7, orlo=True):
    """Capelli crespi e corti: una massa morbida fatta di tanti ricci piccolissimi."""
    r = np.random.default_rng(seme)
    s, _ = q.luce(q.gonfia(m, raggio, alto, 1.6), giro=0.35)
    if orlo:          # la sagoma non è liscia
        b = m & ~(np.roll(m, K, 0) & np.roll(m, -K, 0) & np.roll(m, K, 1) & np.roll(m, -K, 1))
        yy, xx = np.nonzero(b)
        for i in r.choice(len(yy), min(len(yy), 110), replace=False):
            m = m | q.tondo(xx[i] / K, yy[i] / K, r.uniform(0.8, 1.7))
        s = np.where(s > 0, s, 0.3)
    q.posa(m, "capelli", base + forte * s)
    yy, xx = np.nonzero(m)
    for i in r.choice(len(yy), quanti, replace=False):
        x, y, a = xx[i] / K, yy[i] / K, r.uniform(0, 2 * pi)
        t = base + forte * float(s[yy[i], xx[i]]) + r.uniform(-1.3, 1.9)
        q.tratto([(x + passo * cos(a + j * 0.9), y + passo * sin(a + j * 0.9)) for j in range(4)], 1.0, "capelli", t, su="capelli")
    return m


def concessionaria_dietro(q, p):
    m = q.forma((85, 3.6), (60, 7), (41, 25), (34, 52), (36, 80), (36, 98), (27, 109), (21, 111), (28, 119.6), (44, 121), (56, 113), (64, 92), (104, 92), (112, 112), (126, 121), (142, 119), (149, 110), (142, 108), (135, 98), (137, 78), (138, 50), (129, 24), (110, 7))
    q.posa(m, "capelli", 0.4)
    L = np.clip(fascia(q, [(30, 76), (44, 70), (60, 70)], 5) * 0.8 + fascia(q, [(112, 66), (126, 66), (142, 74)], 6) + 0.8 * fascia(q, [(26, 114), (40, 112), (52, 108)], 3) + fascia(q, [(116, 108), (130, 113), (146, 112)], 3), 0, 1)
    q.chioma([[(58, 16), (40, 46), (41, 78), (42, 98), (34, 111), (22, 112)], [(62, 24), (47, 54), (48, 82), (51, 102), (43, 115), (29, 118)], [(66, 40), (56, 66), (57, 88), (59, 104), (53, 114), (42, 120)]], 18, 6.2, "capelli", 1.5, seme=191, lustro=L, forza=4.0, disordine=0.6, riga=0.4, punta=0.35)
    q.chioma([[(104, 40), (112, 66), (110, 88), (110, 104), (118, 114), (128, 120)], [(112, 24), (124, 54), (122, 82), (121, 102), (129, 114), (141, 118)], [(114, 16), (132, 46), (130, 78), (130, 98), (137, 109), (148, 111)]], 18, 6.2, "capelli", 2.2, seme=192, lustro=L, forza=4.4, disordine=0.6, riga=0.4, punta=0.35)


def concessionaria_davanti(q, p):
    L = np.clip(fascia(q, [(44, 46), (56, 25), (82, 14), (108, 17), (127, 40)], 4.2) + 0.5 * fascia(q, [(60, 54), (76, 42), (94, 36), (108, 34)], 2.4), 0, 1)
    m = q.forma((86, 4), (61, 8), (44, 27), (39, 56), (43, 84), (51, 97), (56.4, 88), (57, 72), (62, 62), (74, 57.6), (88, 53), (101, 46), (108, 42), (113.6, 52), (116, 68), (118, 88), (124, 96), (130, 80), (132, 50), (124, 23), (108, 8))
    ombra_capelli(q, m, 2.4)
    q.posa(m, "capelli", 0.7)
    q.chioma([[(108, 22), (120, 32), (127, 52), (128, 74), (124, 94)], [(108, 28), (115, 40), (120, 56), (121, 72), (120, 90)], [(108, 36), (112, 46), (115, 57), (117, 68), (117.6, 80)]], 14, 5.8, "capelli", 2.4, seme=193, lustro=L, forza=4.4, disordine=0.5, riga=0.5, punta=0.3)
    q.chioma([[(104, 20), (72, 22), (52, 44), (47, 68), (50, 94)], [(106, 24), (82, 32), (62, 48), (54, 66), (53.6, 88)], [(107, 30), (92, 42), (76, 52), (62, 60), (56.6, 76)], [(108, 37), (100, 46), (88, 52.6), (74, 57), (62, 61.6)]], 28, 5.8, "capelli", 1.6, seme=194, lustro=L, forza=4.6, disordine=0.5, riga=0.5, punta=0.3, radice=0.12)
    # la cotonatura dietro il cerchietto
    c_ = q.forma((86, 3), (60, 7), (43, 27), (38.6, 54), (46, 50), (54, 33), (70, 21), (90, 17), (108, 20), (121, 33), (129, 53), (133.4, 50), (125, 22), (109, 7))
    q.posa(c_, "capelli", 0.9)
    q.chioma([[(43, 56), (45, 33), (60, 13), (86, 5)], [(47, 51), (52, 33), (66, 19), (86, 11)], [(56, 36), (64, 25), (76, 19), (90, 16)]], 15, 5.6, "capelli", 1.9, seme=195, lustro=L, forza=4.2, disordine=0.5, riga=0.5, punta=0.3), q.chioma([[(131, 54), (128, 33), (112, 13), (86, 5)], [(127, 50), (121, 33), (107, 19), (88, 11)], [(118, 34), (110, 25), (100, 19), (90, 16)]], 14, 5.6, "capelli", 2.7, seme=196, lustro=L, forza=4.4, disordine=0.5, riga=0.5, punta=0.3)
    pt = [(42.4, 58), (46.6, 43), (56, 31), (71, 22.4), (90, 18.6), (108, 21.6), (121, 33), (130.4, 55)]
    fin, k, u, t, _ = q.nastro(pt, 2.3)
    q.m[fin][k], q.t[fin][k] = q.nomi.index("bordo"), (1.8 + 2.4 * t - 1.0 * u)[k]
    q.tratto([(a, b - 2.4) for a, b in pt], 1.0, "capelli", 0.2, su="capelli")
    for x, y in ((54, 97), (118.4, 95)):          # le clip di perla
        q.ombra_di(q.tondo(x, y, 3.4), -0.8, 1.6, 0.6, 1.6), q.posa(q.tondo(x, y, 3.5), "oro", 2.0 + 0.7 * (x > 84)), q.posa(q.tondo(x, y, 2.4), "bianco", 3.6), q.posa(q.tondo(x + 0.6, y - 0.7, 1.2), "bianco", 7.0)


def tailleur(q, p):
    """Bouclé senza colletto, passamaneria in contrasto, bottoni dorati e il fiocco della camicetta."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.0, 4.7, pieghe=pieghe_camicia(), larga=-9)
    r = np.random.default_rng(88)
    from scipy import ndimage as nd
    g = nd.gaussian_filter(r.normal(0, 1, q.t.shape), 0.42 * K)
    q.tocca(0.85 * (g / g.std()).astype(np.float32) * (0.6 + 0.4 * np.sign(np.sin(y * 2 * pi / 4))), "stoffa")
    cam = q.forma((58, 121), (112, 120), (106, 142), (96, 174), (78, 174), (66, 142), dritta=True)
    q.posa(cam, "maglia", 4.4 + 0.04 * (x - 86)), q.tocca(-1.6 * sfuma(q.forma((58, 116), (112, 116), (106, 130), (90, 137), (70, 133), dritta=True), 1.2), "maglia")
    pelle_da(q, (60, 106), (65, 124), (74, 134), (87, 138.4), (99, 133), (106, 123), (112, 106))
    for s, cx in ((-1, 62), (1, 109)):
        a = [(cx - s * 1, 122), (cx + s * 4.6, 133), (cx - s * 3, 147), (cx - s * 11, 162), (cx - s * 13.6, 176)]
        fin, k, u, t, _ = q.nastro(a, 3.3)
        mm = np.zeros_like(m)
        mm[fin] = k
        q.ombra_di(mm, -0.9, 1.8, 0.8, 1.8, ("stoffa", "maglia")), q.posa(mm, "bordo", 2.2 + 1.2 * (s > 0)), q.tratto([(b + s * 1.1, c_) for b, c_ in a], 0.95, "maglia", 5.2, su="bordo"), q.tratto([(b - s * 1.4, c_) for b, c_ in a], 0.95, "maglia", 4.2, su="bordo")
        for b, c_ in ((cx + s * 6, 150), (cx - s * 2, 163)):
            bottone(q, b, c_, 2.5, "oro", 1.8, 5.8)
        q.tratto([(cx + s * 20, 160), (cx + s * 40, 158.6)], 3.0, "bordo", 2.0 + 1.0 * (s > 0)), q.tratto([(cx + s * 20, 160), (cx + s * 40, 158.6)], 1.0, "maglia", 4.8)
    for s, pt in ((-1, [(85, 140), (77, 134), (68, 134.6), (66, 142), (70, 148.6), (79, 147), (85, 143.6)]), (1, [(89, 140), (97, 133.6), (106, 134), (108, 141), (104, 148), (95, 146.6), (89, 143.6)]), (-1, [(85, 143), (80, 152), (74, 166), (82, 168), (87.6, 152), (88, 144)]), (1, [(88, 143), (91, 153), (94, 167), (101, 164), (96, 150), (91, 143)])):          # il fiocco
        k = q.forma(*pt)
        q.ombra_di(k, -0.8, 1.8, 0.8, 1.8, ("maglia", "pelle", "bordo")), stoffa(q, k, "maglia", q.gonfia(k, 5, 5, 0.8), 2.0 + 0.6 * (s > 0), 4.4)
    for a in ([(84, 141.4), (77, 139.4), (71, 140)], [(90, 141.4), (97, 139), (103, 139.4)]):
        q.tratto(a, 1.0, "maglia", 1.8, sfila=(0, 0.6))
    k = q.tondo(87, 142, 3.8, 3.6)
    q.ombra_di(k, -0.4, 1.2, 0.6, 1.6, "maglia"), stoffa(q, k, "maglia", q.gonfia(k, 3, 3, 0.6), 2.4, 4.2)
    return m


def smanettone_dietro(q, p):
    m = q.forma((52, 42), (43, 56), (42, 76), (47, 92), (55, 97), (62, 92), (66, 60), (106, 44), (118, 40), (90, 24))
    q.posa(m, "capelli", 0.5)
    q.chioma([[(56, 46), (46, 60), (43, 76), (48, 95)], [(62, 54), (55, 70), (55, 84), (61, 94)]], 10, 5.6, "capelli", 1.6, seme=201, disordine=1.8, punta=0.8, riga=0.4)


def smanettone_davanti(q, p):
    L = np.clip(fascia(q, [(48, 40), (62, 22), (86, 15), (108, 19), (122, 36)], 4.2), 0, 1)
    m = q.forma((55, 26), (46, 42), (45, 60), (50, 78), (55, 82), (58.6, 70), (62, 60), (72, 63), (84, 59), (98, 61), (108, 57), (113.6, 64), (117, 72), (121, 60), (123, 44), (116, 27), (98, 16), (74, 16))
    ombra_capelli(q, m, 2.2)
    q.posa(m, "capelli", 0.8)
    r = np.random.default_rng(202)
    for i in range(34):          # la frangia, tagliata da solo
        a = r.uniform(0, 1)
        x = 54 + 62 * a
        q.ciocca([(84 + (x - 84) * 0.5, 26), (84 + (x - 84) * 0.86 + r.normal(0, 1.4), 44), (x + r.normal(0, 2.4), (60 if 60 < x < 112 else 73) + r.normal(0, 3.4))], r.uniform(4.6, 7.4), "capelli", 1.7 + 1.0 * a + r.normal(0, 0.4), rilievo=2.4, lustro=L, forza=3.0, radice=0.15, punta=0.8, riga=0.4, seme=i)
    # gli occhialoni da saldatore, spinti su
    cin = [(45.6, 56), (52, 47.4), (66, 41.6), (88, 39.4), (108, 41), (118, 45.6), (123.4, 53)]
    fin, k, u, t, _ = q.nastro(cin, 3.4)
    q.m[fin][k], q.t[fin][k] = q.nomi.index("nero"), (1.8 + 1.4 * t - 0.8 * u)[k]
    q.tratto([(a, b - 1.8) for a, b in cin], 0.9, "nero", 4.2, su="nero", sfila=(0.2, 0.2))
    for s, a, b, w, h in ((-1, 72.4, 43, 13.4, 10.2), (1, 103, 41.8, 12.0, 9.8)):
        f = q.tondo(a, b, w, h)
        q.ombra_di(f, -1.2, 2.6, 0.9, 2.4), q.posa(f, "metallo", 1.0 + 0.19 * (q.x - a + w) - 0.12 * (q.y - b))
        q.posa(q.tondo(a, b, w - 2.2, h - 2.2), "nero", 0.6), q.posa(q.tondo(a, b, w - 3.2, h - 3.2), "lente", 1.0 + 0.24 * (q.y - b + 6))
        d = q.tondo(a, b, w - 3.2, h - 3.2)
        q.posa(d & (np.abs((q.x - a) + (q.y - b) * 0.8 + 2.6) < 1.5), "bianco", 5.4), q.posa(d & (np.abs((q.x - a) + (q.y - b) * 0.8 - 1.4) < 0.6), "bianco", 4.2)
        for j in range(4):
            q.posa(q.tondo(a + (w - 1.2) * cos(j * pi / 2 + 0.8), b + (h - 1.2) * sin(j * pi / 2 + 0.8), 0.8), "metallo", 6.0)
    q.tratto([(84.6, 42), (88, 40.4), (91.6, 41.4)], 3.0, "nero", 1.6), q.tratto([(84.8, 41.2), (88, 39.6), (91.6, 40.6)], 1.0, "metallo", 4.6)
    # quello che la cinghia non tiene
    for pt, w, t_ in (([(60, 38), (48, 32), (38, 35)], 7.6, 2.2), ([(56, 48), (44, 47), (35, 53)], 7.0, 1.9), ([(66, 32), (55, 20), (43, 19)], 8.4, 2.6), ([(76, 30), (68, 13), (57, 6)], 9.0, 3.0), ([(86, 29), (84, 11), (77, 2)], 9.0, 3.4), ([(94, 29), (98, 11), (95, 3)], 8.6, 3.8), ([(102, 30), (111, 15), (113, 6)], 8.4, 4.0), ([(110, 33), (122, 24), (129, 17)], 7.8, 4.0), ([(114, 40), (127, 37), (134, 32)], 6.8, 3.6), ([(116, 52), (126, 56), (130, 64)], 5.4, 3.0), ([(70, 32), (60, 26), (50, 27)], 6.6, 3.0), ([(98, 30), (104, 18), (104, 9)], 6.6, 4.4), ([(82, 31), (76, 18), (68, 13)], 6.6, 3.6)):
        q.ciocca(pt, w, "capelli", t_, rilievo=2.6, lustro=L, forza=2.4, punta=0.95, radice=0.25, riga=0.5, seme=pt[0][0])
    striscia(q, [(100, 89), (106, 91.4), (113, 90.6)], 4.4, 2.0), striscia(q, [(71, 100), (66, 97), (61, 92)], 5.0, 1.9)


def maglietta_unta(q, p):
    """Bianca, una volta: girocollo rosso, la fiamma stampata, tutte le sue ditate."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.0, 4.8, pieghe=((22, 152, 2.6, 13, -0.5, 1.8), (36, 158, 2.4, 11, -0.3, 1.5), (147, 152, 2.6, 13, 0.5, 1.8), (134, 159, 2.4, 11, 0.3, 1.5), (54, 143, 2.2, 10, -0.9, 1.2), (118, 142, 2.2, 10, 0.9, 1.2)), larga=-5)
    lum = np.clip(q.t - 1.0, 0, 5)
    for s in (-1, 1):          # le maniche rosse
        k = m & ((x < 30 + (y - 140) * 0.26) if s < 0 else (x > 141 - (y - 140) * 0.26))
        q.posa(k, "rosso", 0.4 + lum * 0.95)
        a, b = (30, 38) if s < 0 else (141, 133)
        q.tratto([(a, 140), ((a + b) / 2 - s * 0.4, 156), (b, 172)], 1.1, "stoffa", 0.6)
    pelle_da(q, (58, 108), (63, 129), (72, 139), (88, 143.6), (101, 138.6), (107.5, 128), (112, 108))
    giro = [(61.6, 125.6), (69.6, 138), (87.6, 145.2), (104, 137.6), (109.2, 124.4)]
    q.tratto([(a, b + 1.2) for a, b in giro], 5.0, "stoffa", 1.4), q.tratto(giro, 4.0, "rosso", 1.8), q.tratto([(a + 0.4, b - 1.0) for a, b in giro], 1.1, "rosso", 4.6)
    for a, b, r_, f, n in ((52, 146, 5.4, 2.4, 3), (47, 150, 3.4, 2.0, 5), (118, 146, 4.0, 2.2, 7), (125, 160, 5.2, 2.2, 11), (62, 161, 3.4, 1.8, 13)):
        macchia(q, a, b, r_, f, "stoffa", n)
    for i in range(4):          # quattro dita, pulite lì
        striscia(q, [(110 + i * 3.4, 150 + i * 0.6), (112 + i * 3.4, 157), (113 + i * 3.2, 163)], 2.6, 1.8, "stoffa")


def scritta_vroom(q, p):
    m = np.isin(q.m, [q.nomi.index("stoffa")])
    for pt, mat, t in (([(62, 163), (60, 155), (64, 150), (66, 154), (70, 148.6), (74, 153.6), (79, 147.6), (84, 152.6), (90, 147), (94, 153), (99, 148.8), (102, 154.4), (107, 151), (109, 157), (107, 163)], "rosso", 3.2), ([(65, 163), (65, 157), (69, 154), (72, 157), (78, 152.6), (84, 156.6), (90, 152), (95, 157), (99, 154), (103, 158), (104, 163)], "oro", 4.0)):
        k = q.forma(*pt, dritta=True)
        q.posa(k & m, mat, t + 0.02 * (q.x - 85))
        m = m | k
    scrivi(q, "VROOM", 85, 159.6, "rosso", 0.8)


def dottore_dietro(q, p):
    q.posa(q.forma((52, 46), (48.6, 60), (48.6, 78), (52, 88), (60, 90), (62, 52)), "capelli", 1.4)


def dottore_davanti(q, p):
    m = q.forma((56, 81), (51.6, 68), (47.6, 52), (50, 36), (59, 23), (74, 15.6), (92, 14), (108, 19), (118.6, 32), (120.4, 48), (118, 62), (114.6, 68), (113.6, 58), (111.6, 48), (104, 42.6), (92, 41), (78, 41.6), (68, 45), (63, 53), (60.4, 66), (58.8, 78))
    ombra_capelli(q, m, 1.5)
    crespi(q, m, 1.0, 5.2, 211, 460, 13, 13, 1.5)
    q.tratto([(68.4, 45.4), (64.6, 35), (67.6, 24)], 1.5, "capelli", 0.6, su="capelli", sfila=(0.05, 0.6)), q.tratto([(69.8, 45), (66, 35), (69, 24.4)], 1.0, "capelli", 6.4, su="capelli", sfila=(0.1, 0.5))          # la riga, fatta col regolo


def occhiali_tondi(q, p, u):
    """Filo d'oro, rotondi, puliti tre volte al giorno."""
    x, y = q.x, q.y
    for s, a, w in ((-1, 73.4, 13.2), (1, 103.8, 11.8)):
        f, d = q.tondo(a, 80, w, 12.6), q.tondo(a, 80, w - 1.6, 11.0)
        q.ombra_di(f & ~d, -1.0, 2.2, 0.7, 1.7, ("pelle", "bianco")), q.tocca(0.4, "pelle", d)
        q.posa(f & ~d, "oro", 3.2 + 0.8 * (s > 0) + 0.05 * (x - a) - 0.05 * (y - 80)), q.posa((f & ~d) & (np.hypot((x - a) / (w - 0.7), (y - 80) / 11.9) > 0.97) & (y < 74) & (x > a), "oro", 6.0)
        q.tocca(1.8, ("pelle", "bianco", "iride"), d & (np.abs((x - a) + (y - 80) * 0.8 - w * 0.34) < 1.1)), q.tocca(1.1, "pelle", d & (np.abs((x - a) + (y - 80) * 0.8 - w * 0.60) < 0.5))
    q.tratto([(85.8, 78), (89.2, 75.4), (92.6, 77.6)], 1.8, "oro", 3.6), q.tratto([(60.6, 77), (54.6, 76.4), (48.6, 78.4)], 1.8, "oro", 2.2)


def spina(q, m):
    """Il tweed: una spina di pesce fitta, con qualche nodo di lana colorata."""
    xx = q.x + np.sign(q.x - 85) * (q.y - 126) * -0.12
    z = q.y + np.abs(np.mod(xx, 9.0) - 4.5) * 1.0
    q.tocca(0.72 * np.sign(np.sin(z * 2 * pi / 3.4)), "stoffa", m)
    r = np.random.default_rng(218)
    yy, xs = np.nonzero(m & (q.m == q.nomi.index("stoffa")))
    for i in r.choice(len(yy), len(yy) // (K * K * 170), replace=False):
        q.posa(m & q.tondo(xs[i] / K, yy[i] / K, 0.75), ("filo", "rosso", "gilet")[i % 3], 2.6 + (xs[i] / K > 85))


def pallini(q, m):
    lum = q.t.copy()
    for i in range(9):
        for j in range(5):
            q.posa(m & q.tondo(69 + i * 4.6, 137.6 + j * 3.4 + (i % 2) * 1.7, 0.95), "bianco", 2.0 + lum * 0.8)


def maestra_dietro(q, p):
    q.posa(q.forma((53, 48), (49.4, 64), (50, 82), (55, 91), (62, 90), (64, 50)), "capelli", 0.6)
    crespi(q, q.forma((86, 1.6), (70, 3), (60, 11), (59, 22), (66, 32), (86, 36), (106, 32), (114, 21), (112, 10), (102, 3)), 0.6, 5.2, 221, 420, 14, 17, 2.0)          # lo chignon, morbido e altissimo


def maestra_davanti(q, p):
    m = q.forma((57, 84), (52, 72), (48.4, 56), (50.6, 42), (60, 31), (76, 25.4), (94, 25), (110, 31), (118.8, 43), (119, 58), (116, 70), (113.8, 62), (111, 52), (104, 45.6), (94, 43), (84, 42.6), (74, 46), (66, 53), (61.4, 63), (59.4, 76))
    ombra_capelli(q, m, 1.7)
    q.posa(m, "capelli", 0.7)
    L = np.clip(fascia(q, [(49, 56), (60, 41), (80, 33), (102, 34), (118, 48)], 3.4), 0, 1)
    q.chioma([[(58, 82), (52, 68), (52, 52), (62, 38), (76, 27)], [(62, 64), (59, 52), (64, 42), (74, 33), (82, 26)], [(68, 54), (68, 46), (74, 38), (80, 31), (85, 26)]], 13, 4.2, "capelli", 1.6, seme=222, lustro=L, forza=5.0, disordine=0.3, riga=0.7, punta=0.2)
    q.chioma([[(117, 68), (118.6, 54), (113, 42), (103, 33), (93, 26)], [(111.6, 54), (110, 45), (103, 37), (95, 31), (90, 26)], [(100, 46), (99, 39), (94, 33), (90, 29), (87, 26)]], 13, 4.2, "capelli", 2.2, seme=223, lustro=L, forza=5.2, disordine=0.3, riga=0.7, punta=0.2), q.chioma([[(70, 51), (73, 41), (80, 32), (85, 26)], [(84, 44), (85, 38), (86, 32), (87, 26)], [(101, 46), (97, 38), (91, 31), (88, 26)]], 12, 4.2, "capelli", 1.9, seme=224, lustro=L, forza=5.2, disordine=0.3, riga=0.7, punta=0.2)
    pt = [(62, 30), (74, 26.6), (87, 25.4), (100, 26.4), (111, 30.4)]          # il nastro giallo
    fin, k, u, t, _ = q.nastro(pt, lambda s: 2.6 * sin(pi * min(0.94, max(0.06, s))) ** 0.4)
    q.m[fin][k], q.t[fin][k] = q.nomi.index("oro"), (2.6 + 2.4 * t - 1.0 * u)[k]
    for s, pp in ((-1, [(66, 29), (57, 22), (50, 25), (50, 33), (58, 35)]), (-1, [(65, 30), (60, 37), (54, 43), (60, 45), (66, 36)])):
        k = q.forma(*pp)
        q.ombra_di(k, -0.6, 1.8, 0.7, 1.8), stoffa(q, k, "oro", q.gonfia(k, 4, 4, 0.7), 1.2, 4.4)
    q.posa(q.tondo(66, 30, 3.2), "oro", 2.4), q.posa(q.tondo(66.6, 29.4, 1.6), "oro", 5.0)
    for x, y in ((55.6, 96),):
        q.posa(q.tondo(x, y, 2.4), "oro", 2.4), q.posa(q.tondo(x + 0.4, y - 0.5, 1.2), "oro", 5.8)


def occhiali_farfalla(q, p, u):
    """Rossi, con gli angoli all'insù e due strass."""
    x, y = q.x, q.y
    for s, (x0, x1) in ((-1, (58.4, 86.6)), (1, (92.4, 117.6))):
        est, int_ = (x0, x1) if s < 0 else (x1, x0)
        w = x1 - x0
        def lente(d):
            return q.forma((est - s * d * 0.4, 68.6 + d * 1.5), (est - s * w * 0.34, 71 + d), (int_ + s * w * 0.22, 72 + d), (int_ + s * d, 76 + d * 0.4), (int_ + s * (w * 0.06 + d), 84), (int_ + s * w * 0.34, 90.4 - d), (est - s * w * 0.30, 89 - d), (est - s * (w * 0.08 + d), 80))
        f, dentro = lente(0), lente(2.0)
        q.ombra_di(f & ~dentro, -1.0, 2.2, 0.7, 1.8, ("pelle", "bianco")), q.tocca(0.4, "pelle", dentro)
        q.posa(f & ~dentro, "rosso", 2.0 + 1.6 * (s > 0) - 0.07 * (y - 78)), q.posa((f & ~dentro) & (y < 74.6) & ~np.roll(f, round(0.9 * K), 0), "rosso", 5.6)
        q.tocca(1.8, ("pelle", "bianco", "iride"), dentro & (np.abs((x - x0) + (y - 74) * 0.8 - w * 0.88) < 1.0))
        for i in (0, 1):
            q.posa(q.tondo(est - s * (2.4 + i * 2.6), 71.2 + i * 0.5, 0.85), "bianco", 7.0)
    q.tratto([(86.2, 76.4), (89.4, 74), (92.8, 76)], 2.3, "rosso", 2.6), q.tratto([(59, 71.4), (54.6, 73.4), (49, 77)], 2.4, "rosso", 1.4), q.tratto([(59, 70.4), (54.6, 72.4), (49, 76)], 0.9, "rosso", 4.0)


def scamiciato(q, p):
    """La camicetta col colletto tondo e lo scamiciato di lana. La spilla è una mela, regalo della terza B."""
    x, y = q.x, q.y
    m = spalle(q, "maglia", 1.6, 5.0, pieghe=pieghe_camicia(), larga=-9)
    for i in range(18):          # i puntini
        for j in range(6):
            q.posa(m & q.tondo(4 + i * 9.6 + (j % 2) * 4.8, 134 + j * 6.4, 0.9), "stoffa", 5.0)
    v = q.forma((38, 141), (53, 133), (60, 148), (72, 159), (87, 163), (101, 158), (112, 147), (118, 132), (132, 139), (129, 156), (134, 178), (36, 178), (41, 156))
    q.ombra_di(v, -0.8, 1.8, 0.9, 2.0, "maglia"), stoffa(q, v, "stoffa", q.gonfia(v, 4, 3.4, 0.8), 1.6, 3.8), q.tocca(0.4 * nd_grana(np.random.default_rng(98), q), "stoffa")
    cucitura(q, [(55.6, 135.6), (62, 149), (73.6, 161), (87, 165)], "oro", 3.0), cucitura(q, [(116, 134.4), (110, 149), (100, 160.4), (88, 165)], "oro", 4.0)
    pelle_da(q, (59, 106), (64, 125), (73, 134.6), (87, 138.6), (100, 134), (106.6, 124), (112, 106))
    for s, cx in ((-1, 62), (1, 109)):          # il colletto tondo, orlato
        pt = [(cx + s * 1, 121), (cx - s * 6, 132.6), (cx - s * 21.6, 139), (cx - s * 20.6, 148.6), (cx - s * 7, 152.6), (cx + s * 6, 146), (cx + s * 9.4, 132)]
        k = pezza(q, "maglia", 2.8 + 0.8 * (s > 0), 3.4, *pt, dritta=False, orlo=0.6, ombra=1.9)
        q.tratto([(cx - s * 21.2, 141), (cx - s * 20.4, 147.8), (cx - s * 7, 151.4), (cx + s * 5, 145.2), (cx + s * 8.4, 132)], 1.1, "rosso", 2.8 + 0.9 * (s > 0), su="maglia")
    bottone(q, 86.6, 143.6, 1.9, "oro", 2.4, 5.8)
    return m


def spilla_mela(q, p):
    k = q.tondo(119.4, 152, 4.2, 4.8) | q.tondo(124.2, 152, 4.2, 4.8)
    q.ombra_di(k, -0.8, 1.6, 0.6, 1.8), q.posa(k, "rosso", 2.2 + 0.24 * (q.x - 117)), q.posa(q.tondo(124.8, 150, 1.3), "bianco", 6.0), q.tratto([(121.8, 148.6), (122.4, 145.4), (123.6, 143.6)], 1.2, "nero", 1.4), q.posa(q.forma((123, 146), (126, 142.6), (129, 143), (127, 146)), "stoffa", 6.0)

# --------------------------------------------------------------------------------------------------------------------------- i sei rivali nuovi

def dick_dietro(q, p):
    q.posa(q.forma((52, 44), (48.6, 60), (48.8, 76), (52, 86), (60, 88), (62, 50)), "capelli", 1.0)
    q.chioma([[(53, 48), (50, 64), (53, 85)], [(60, 54), (56, 68), (59, 86)]], 8, 3.8, "capelli", 1.8, seme=231, rilievo=1.6)


def dick_davanti(q, p):
    L = np.clip(fascia(q, [(50, 46), (60, 30), (82, 21), (104, 23), (118, 38)], 3.0), 0, 1)
    m = q.forma((56.4, 80), (51.6, 66), (47.8, 50), (52, 34), (64, 22), (84, 16), (104, 18), (116.4, 28), (121, 44), (118.6, 60), (114.6, 67), (113.8, 58), (112.4, 50), (109, 45), (104, 48), (94, 52.6), (80, 55), (68, 55.6), (62.6, 60), (60.4, 69), (58.8, 78))
    ombra_capelli(q, m, 2.0)
    q.posa(m, "capelli", 1.2)
    q.chioma([[(57.6, 79), (52.6, 64), (51.6, 48), (60, 32)], [(61, 66), (58, 56), (59, 44), (68, 30)]], 9, 3.8, "capelli", 2.0, seme=232, lustro=L, forza=3.2, disordine=0.3, riga=0.6, punta=0.3), q.chioma([[(108, 26), (117, 38), (119, 50), (115.8, 65)], [(107, 32), (112.6, 42), (115, 52), (114.8, 62)]], 7, 3.6, "capelli", 3.2, seme=233, lustro=L, forza=3.2, disordine=0.3, riga=0.6, punta=0.3)
    # la riga dalla parte del cuore e la frangia bagnata col pettine
    q.chioma([[(107, 28), (86, 20), (66, 28), (53, 46), (55, 62)], [(108, 32), (90, 28), (72, 36), (62, 50), (60, 62)], [(108, 37), (96, 37), (82, 44), (72, 52), (64, 57)], [(108, 42), (102, 45), (94, 50), (84, 53.6), (74, 55)]], 26, 4.2, "capelli", 2.4, seme=234, lustro=L, forza=3.6, disordine=0.35, riga=0.7, punta=0.25, radice=0.1)
    q.tratto([(109.4, 45), (109.4, 36), (106, 26)], 1.3, "capelli", 0.2, su="capelli", sfila=(0.05, 0.5))
    for pt, w in (([(78, 20), (72, 11), (63, 8.6)], 4.4), ([(83, 19), (80, 9), (73, 4.4)], 4.4), ([(88, 19), (88, 11), (84, 6)], 3.6)):          # il ciuffo che l'acqua non piega
        q.ciocca(pt, w, "capelli", 3.2, rilievo=2.2, lustro=L, punta=0.9, radice=0.2, riga=0.5, seme=pt[0][0])


def grembiule(q, p):
    """La camicia a quadretti chiusa fino in cima e il grembiule di tela del negozio."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.4, 4.6, pieghe=pieghe_camicia(), larga=p.get("larga", 0))
    def quadretti(k):
        lum = np.clip(q.t, 0, 7)
        xx, yy = x + np.sign(x - 85) * (y - 126) * -0.14, y - 0.28 * np.abs(x - 85)
        a, b = np.mod(xx, 6) < 3, np.mod(yy, 6) < 3
        q.posa(k & (a ^ b), "quadro", lum * 0.92), q.posa(k & a & b, "quadro", lum * 0.62 - 0.8)
    quadretti(m)
    q.posa(q.forma((61, 121), (110, 120), (104, 138), (88, 147), (69, 139), dritta=True), "stoffa", 2.4), quadretti(q.forma((61, 121), (110, 120), (104, 138), (88, 147), (69, 139), dritta=True))
    pelle_da(q, (60, 106), (64, 122), (74, 134), (87, 139), (100, 133.4), (107, 121), (112, 106))
    for s, cx in ((-1, 63), (1, 108)):
        k = pezza(q, "stoffa", 2.0 + 0.8 * (s > 0), 4.2, (cx - s * 1, 119.6), (cx + s * 7.6, 125), (cx + s * 8, 138), (cx - s * 4, 151.6), (cx - s * 20, 142), (cx - s * 12, 133), raggio=2.2, alto=2.0, orlo=0.8)
        quadretti(k)
        q.tratto([(cx + s * 7.4, 138), (cx - s * 4, 150.8), (cx - s * 19, 142)], 1.0, "stoffa", 6.0, su=("stoffa", "quadro"))
    bottone(q, 86, 144.4, 1.8, "bianco", 3.0, 6.8)
    for s, cx in ((-1, 60), (1, 113)):          # i lacci attorno al collo
        k = q.forma((cx + s * 0, 126), (cx + s * 6.4, 128.4), (cx + s * 1.6, 158), (cx - s * 6, 158), dritta=True)
        q.ombra_di(k, -0.8, 1.6, 0.8, 1.6, ("stoffa", "quadro")), stoffa(q, k, "tela", q.gonfia(k, 2, 1.6, 0.6), 1.8 + 0.8 * (s > 0), 4.0)
    k = q.forma((50, 151.6), (120, 151.6), (128, 178), (42, 178), dritta=True)
    q.ombra_di(k, -0.8, -1.4, 0.9, 1.6, ("stoffa", "quadro")), stoffa(q, k, "tela", q.gonfia(k, 3, 2.4, 0.7), 2.0, 4.2), q.tocca(0.3 * nd_grana(np.random.default_rng(108), q), "tela")
    cucitura(q, [(51, 153.8), (119, 153.8)], "rosso", 3.0)
    for s, cx in ((-1, 58.6), (1, 111.6)):
        bottone(q, cx, 155, 1.9, "metallo", 2.0, 5.8)
    f = q.forma((121.4, 154), (134, 154), (135, 166), (121.4, 166), dritta=True)          # il metro, agganciato al bordo
    q.ombra_di(f, -0.8, 1.6, 0.7, 1.8), stoffa(q, f, "oro", q.gonfia(f, 3, 3, 0.7), 1.6, 3.8), q.posa(q.tondo(128, 160.6, 3.6), "nero", 1.6), q.posa(q.tondo(128.6, 160, 1.4), "metallo", 5.6)
    return m


def scritte_dick(q, p):
    k = np.isin(q.m, [q.nomi.index("tela")])
    scrivi(q, "HARDWARE", 86, 159.6, "rosso", 2.2, 0, k), targhetta(q, "DICK", 29, 154, "bianco", 5.4, "nero", 1.0, 3, 11)


def john_dietro(q, p):
    q.posa(q.forma((52, 46), (49.6, 64), (50.4, 80), (54, 90), (62, 88), (62, 50)), "capelli", 0.6)


def john_davanti(q, p):
    x, y = q.x, q.y
    capelli_rasati(q, 24, 120, 0.7)
    # il basco: la fascia di pelle, la falda tirata sull'orecchio, lo scudetto sopra l'occhio sinistro
    b = q.forma((25, 58), (24, 45), (35, 30), (55, 18), (80, 11.6), (103, 13), (118, 23), (123.6, 38), (122.6, 51), (108, 46.6), (90, 45.4), (72, 49), (58, 56), (49, 65), (38, 69), (29, 66))
    ombra_sopra(q, b, 4, 2.8)
    z = q.gonfia(b, 22, 19, 2.0)
    for a, c_, d, e, h in ((52, 42, 2.4, 17, 0.85), (42, 50, 2.2, 13, 0.55), (66, 32, 2.6, 18, 1.1), (84, 28, 2.6, 15, 1.35), (34, 56, 1.8, 9, 0.3)):          # le pieghe cadono verso l'orecchio
        k_, s_ = cos(h), sin(h)
        z += 1.9 * campana(np.hypot(((x - a) * k_ + (y - c_) * s_) / d, ((y - c_) * k_ - (x - a) * s_) / e))
    stoffa(q, b, "basco", z, 0.4, 4.9, giro=0.28), q.tocca(0.35 * nd_grana(np.random.default_rng(118), q), "basco")
    pt = [(48, 66), (58, 56.4), (72, 49.6), (90, 46), (108, 47.2), (122.8, 51.8)]
    q.tratto(pt, 4.0, "nero", 1.2), q.tratto([(a, c_ - 1.1) for a, c_ in pt], 1.0, "nero", 3.6, su="nero", sfila=(0.3, 0.2)), q.tratto([(a, c_ - 2.4) for a, c_ in pt], 1.0, "basco", 0.4, su="basco")
    s = q.forma((97, 24), (113, 25.6), (113.4, 35), (105.6, 43), (97.4, 34), dritta=True)
    q.ombra_di(s, -1, 1.8, 0.8, 1.8, "basco"), q.posa(s, "oro", 2.4 + 0.18 * (x - 97)), q.posa(q.forma((98.6, 25.8), (111.4, 27), (111.8, 34.4), (105.6, 40.8), (99, 33.4), dritta=True), "rosso", 1.6 + 0.10 * (x - 97)), q.posa(s & (np.abs(x - 98 - (y - 24) * 0.9) < 1.5), "oro", 4.4)
    q.posa(q.tondo(105.4, 32.4, 3.5, 3.7), "metallo", 1.6), q.posa(q.tondo(105.6, 32.2, 2.7, 2.9), "metallo", 3.6 + 0.7 * (x - 105)), q.posa(q.forma((105.6, 29.8), (106.4, 31.6), (108, 31.8), (106.8, 33), (107, 34.8), (105.6, 33.8), (104.2, 34.8), (104.4, 33), (103.2, 31.8), (104.8, 31.6), dritta=True), "metallo", 1.0)
    solco(q, [(64.4, 88), (69.6, 92), (73, 98.4)], 1.7, 2.0, luce=0.9)          # un graffio vecchio, che non racconta


def decorazioni(q, p):
    """Tre file di nastrini, il disco con la sigla, i gradi sulla manica."""
    file_ = ((("rosso", 2.6), ("oro", 4.2), ("bianco", 5.4), ("oro", 4.2), ("rosso", 2.6)), (("turchino", 2.4), ("bianco", 5.4), ("rosso", 2.6), ("bianco", 5.4), ("turchino", 2.4)), (("oro", 4.6), ("basco", 5.0), ("rosso", 3.0), ("basco", 5.0), ("oro", 4.6)), (("basco", 5.4), ("oro", 4.0), ("turchino", 3.0), ("oro", 4.0), ("basco", 5.4)))
    for r_ in range(3):
        for j in range(2):
            a, b = 121 + j * 11, 148 + r_ * 5
            k = rettangolo(q, a, b, a + 10, b + 4)
            q.ombra_di(k, -0.5, 0.9, 0.4, 1.2, "stoffa")
            for i, (mat, t) in enumerate(file_[(r_ * 2 + j) % 4]):
                q.posa(k & rettangolo(q, a + i * 2, b, a + i * 2 + 2, b + 4), mat, t)
    for s, cx in ((-1, 51), (1, 119.6)):
        q.ombra_di(q.tondo(cx, 140, 3.6), -0.6, 1.2, 0.6, 1.4), q.posa(q.tondo(cx, 140, 3.6), "oro", 2.0), q.posa(q.tondo(cx + 0.4, 139.6, 2.5), "oro", 4.6), q.posa(rettangolo(q, cx - 1, 139, cx + 1, 141), "oro", 1.0)
    for i in range(4):          # tre punte in su e una barra sotto
        b = 149 + i * 3.8
        pt = [(12, b + 5), (23, b - 1.6), (34, b + 3)] if i < 3 else [(12.6, b + 2.6), (23, b + 6), (34, b + 1)]
        q.tratto(pt, 2.9, "nero", 1.0), q.tratto(pt, 1.7, "oro", 4.2)


def clyde_dietro(q, p):
    q.posa(q.forma((52, 46), (48.4, 62), (48.6, 80), (52, 92), (60, 94), (62, 50)), "capelli", 1.2)
    q.chioma([[(53, 50), (50, 68), (53, 90)], [(60, 54), (56, 72), (59, 92)]], 8, 3.8, "capelli", 2.0, seme=241, rilievo=1.6)


def clyde_davanti(q, p):
    x, y = q.x, q.y
    for k, g_, n, w, t in ((q.forma((52, 52), (50.8, 72), (53, 90), (57, 101), (62.4, 99), (60.4, 86), (60, 70), (62, 54)), [[(54, 52), (52.4, 74), (57, 99)], [(61, 52), (58.6, 76), (60.8, 97)]], 9, 3.6, 2.6), (q.forma((113, 50), (114.4, 68), (113.6, 84), (117, 82), (119, 66), (119, 50)), [[(115, 50), (115.6, 68), (114.6, 82)], [(118.6, 50), (118.4, 66), (116.6, 80)]], 5, 2.8, 3.8)):
        q.posa(k, "capelli", 1.4), q.chioma(g_, n, w, "capelli", t, seme=242, disordine=0.4, punta=0.3, riga=0.5)
    # il berretto da meccanico di volo, con la visiera girata in su dal 1944
    c_ = q.forma((46.4, 57), (45, 41), (52, 26), (67, 15.6), (87, 12), (106, 15), (119, 26), (124.4, 42), (123, 55), (106, 49), (88, 47.6), (70, 49.6), (57, 54.6))
    ombra_sopra(q, c_, 4, 2.4)
    z = q.gonfia(c_, 26, 22, 1.8)
    stoffa(q, c_, "berretto", z, 0.6, 4.6, giro=0.3)
    for pt in ([(87, 12.6), (70, 22), (56, 52)], [(87, 12.6), (108, 22), (118, 50)], [(87, 12.6), (58, 22), (47, 46)], [(87, 12.6), (117, 24), (123.6, 46)]):
        q.tratto(pt, 1.0, "berretto", 0.6, su="berretto"), cucitura(q, [(a + 1.8, b) for a, b in pt], "berretto", 5.4)
    q.posa(q.tondo(87.4, 12.6, 3.0, 1.8), "berretto", 5.0)
    v = q.forma((54, 53.4), (52.6, 39), (60, 30.4), (74, 26.6), (90, 25.4), (106, 27), (119, 33), (122.6, 42), (121, 52.4), (106, 47.6), (88, 46.2), (70, 48.4))
    q.ombra_di(v, -1.2, -2.0, 1.2, 2.4, "berretto")
    stoffa(q, v, "berretto", q.gonfia(v, 6, 5, 1.0), 1.8, 4.4, giro=0.3)
    for d in (3.4, 6.8, 10.2):
        cucitura(q, [(55 + d * 0.4, 50 - d * 0.1), (56 + d * 0.6, 40 + d * 0.3), (64 + d * 0.5, 31.6 + d * 0.9), (88, 26.4 + d), (106 - d * 0.3, 28.4 + d * 0.95), (117.6 - d * 0.5, 34.4 + d * 0.6), (119 - d * 0.3, 48 - d * 0.1)], "berretto", 1.2)
    q.tratto([(55, 54), (70, 49), (88, 46.8), (106, 48.2), (121, 53)], 1.4, "berretto", 0.4)
    for s in (-1, 1):          # le ali d'ottone
        q.tratto([(89 + s * 2, 41.4), (89 + s * 5.4, 41.3), (89 + s * 9, 39)], 3.2, "berretto", 0.2, sfila=(0, 0.5))
        for i, (l, h) in enumerate(((15, -2.6), (12.6, 0.0), (9, 2.4))):
            q.tratto([(89 + s * 2, 37.6 + i * 1.4), (89 + s * l * 0.6, 36.6 + h * 0.7 + i), (89 + s * l, 35.6 + h)], 1.9, "metallo", 3.6 + 1.0 * (s > 0) + 0.6 * i, sfila=(0, 0.6))
    q.posa(q.tondo(89, 38.6, 4.4), "metallo", 1.4), q.posa(q.tondo(89.3, 38.3, 3.2), "metallo", 5.2), q.posa(q.tondo(89.2, 38.4, 1.5), "rosso", 2.6)
    solco(q, [(85.4, 84), (90.2, 86), (94.4, 85)], 1.4, 1.8)
    striscia(q, [(108, 95), (112, 99), (112, 105)], 3.6, 1.6)


def montone(q, p):
    """Il giubbotto da volo: pelle consumata, collo di montone, le cuffie da pista appese al collo."""
    x, y = q.x, q.y
    PIEGHE = ((20, 150, 2.6, 13, -0.6, 2.4), (32, 157, 2.4, 11, -0.35, 2.0), (148, 150, 2.6, 13, 0.6, 2.4), (136, 157, 2.4, 11, 0.3, 2.0), (8, 158, 2.6, 10, -0.2, 2.0), (160, 159, 2.6, 10, 0.2, 2.0))
    m = spalle(q, "stoffa", 0.6, 4.2, lucido=3.4, quanto=14, pieghe=PIEGHE, larga=p.get("larga", 0))
    r = np.random.default_rng(128)
    for _ in range(70):          # le screpolature
        a, b = r.uniform(0, 168), r.uniform(136, 164)
        q.tratto([(a, b), (a + r.uniform(-3, 3), b + r.uniform(1, 4))], 0.7, "stoffa", r.uniform(3.6, 5.4), su="stoffa", sfila=(0.4, 0.4))
    maglia(q, p, (62, 122), (108, 121), (101, 150), (93, 174), (78, 174), (70, 150))
    z = [(86, 158), (85.6, 174)]
    q.tratto(z, 3.0, "stoffa", 0.2), q.tratto(z, 1.6, "oro", 3.0)
    for s in (-1, 1):
        cx = 85.4 + s * 23
        k = q.forma((cx - s * 1, 117), (cx + s * 11, 121), (cx + s * 24, 131), (cx + s * 30, 143), (cx + s * 24, 153), (cx + s * 8, 160), (cx - s * 10, 170), (cx - s * 21, 176), (cx - s * 21, 162), (cx - s * 12, 150), (cx - s * 5, 136))
        q.ombra_di(k, -1.6, 2.6, 1.2, 2.4)
        z = q.gonfia(k, 9, 9, 1.2)
        lu, _ = q.luce(z, giro=0.35)
        q.posa(k, "lana", 1.0 + 4.4 * lu)
        yy, xx = np.nonzero(k)
        for i in r.choice(len(yy), 210, replace=False):          # i ricci del montone
            a, b = xx[i] / K, yy[i] / K
            t = 1.0 + 4.4 * float(lu[yy[i], xx[i]])
            g_ = q.tondo(a, b, r.uniform(1.3, 2.3))
            q.posa(g_ & k, "lana", t - 0.9), q.posa(q.tondo(a + 0.5, b - 0.5, 1.1) & k, "lana", t + r.uniform(0.6, 1.6))
    fascia_ = [(47, 141), (50, 129), (57, 120)], [(124, 140), (121, 128), (114, 119)]
    for f in fascia_:
        q.tratto(f, 3.4, "nero", 1.0), q.tratto([(a + 0.6, b - 0.6) for a, b in f], 1.1, "nero", 4.0)
    for s, a, b in ((-1, 47.4, 147), (1, 124.6, 146)):          # le due coppe
        k = q.tondo(a, b, 8.6, 10.6, 0.2 * s)
        q.ombra_di(k, -1.4, 2.4, 1.0, 2.4), q.posa(k, "nero", 1.0 + 0.10 * (x - a + 8))
        d = q.tondo(a + s * 1.4, b, 7.0, 9.0, 0.2 * s)
        stoffa(q, d, "rosso", q.gonfia(d, 6, 6, 0.8), 0.8 + 0.5 * (s > 0), 4.4), q.posa(q.tondo(a + s * 1.8, b, 2.4, 3.0), "nero", 1.4), q.posa(q.tondo(a + s * 1.8 + 0.4, b - 0.8, 1.1), "metallo", 5.0)
    return m


def robert_dietro(q, p):
    q.posa(q.forma((52, 52), (49.4, 64), (49.6, 78), (53, 88), (60, 88), (62, 56)), "capelli", 0.6)


def robert_davanti(q, p):
    x, y = q.x, q.y
    q.tocca(2.4 * campana(np.hypot((x - 99) / 10, (y - 27) / 4)) + 0.8 * campana(np.hypot((x - 90) / 20, (y - 32) / 8)), "pelle", q.viso)          # la testa lucida come una scrivania
    L = np.clip(fascia(q, [(48, 60), (56, 50), (62, 46)], 2.6) + fascia(q, [(112, 48), (120, 54)], 2.6), 0, 1)
    for k in (q.forma((56.6, 82), (52, 70), (49.4, 58), (50.4, 47), (55, 40.6), (60, 42), (62, 50), (62, 60), (60.4, 70), (59, 80)), q.forma((114.4, 68), (113.6, 58), (112.6, 48), (115.4, 42), (118.8, 49), (118.8, 59), (117, 67))):
        ombra_capelli(q, k, 1.2), q.posa(k, "capelli", 0.8)
    q.chioma([[(61, 46), (55, 56), (53, 68), (57, 81)], [(62, 52), (60, 60), (58, 70), (59, 79)], [(55, 42), (51, 54), (51, 66), (56, 80)]], 12, 3.2, "capelli", 1.6, seme=251, lustro=L, forza=4.0, disordine=0.2, riga=0.7), q.chioma([[(113.6, 47), (115, 56), (115.6, 66)], [(117.4, 46), (118, 56), (117, 65)]], 5, 2.6, "capelli", 2.4, seme=252, lustro=L, forza=4.0, disordine=0.2, riga=0.6)
    for i in range(7):          # sette capelli, tutti registrati
        solco(q, [(61 + i * 0.5, 45 - i * 3.0), (73 + i * 0.6, 32.6 - i * 2.1), (92, 27.4 - i * 1.5), (110, 37 - i * 2.4)], 1.1, 2.5, luce=0)


def occhiali_quadrati(q, p, u):
    """Due finestre d'ufficio: neri, spessi, con la luce del neon che si ferma sopra."""
    x, y = q.x, q.y
    for s, (x0, x1) in ((-1, (59.0, 87.0)), (1, (92.0, 117.4))):
        w = x1 - x0
        f = q.forma((x0, 69.4), (x0 + 1.6, 68), (x1 - 1.6, 68), (x1, 69.4), (x1 - 0.6, 89), (x1 - 3, 91.4), (x0 + 3, 91.4), (x0 + 0.6, 89), dritta=True)
        d = q.forma((x0 + 2.8, 71.8), (x1 - 2.8, 71.8), (x1 - 3.2, 87.6), (x1 - 4.6, 89), (x0 + 4.6, 89), (x0 + 3.2, 87.6), dritta=True)
        q.ombra_di(f & ~d, -1.2, 2.6, 0.8, 2.0, ("pelle", "bianco"))
        q.tocca(0.9, "pelle", d)
        q.posa(f & ~d, "nero", 1.0 + 0.045 * (x - x0) + 0.6 * (s > 0)), q.tratto([(x0 + 1.4, 69.0), (x1 - 1.4, 69.0)], 1.0, "nero", 4.0 if s > 0 else 3.0, su="nero", sfila=(0.1, 0.1))
        for a, l, t in ((0.24, 2.0, 5.4), (0.40, 0.8, 4.4)):
            q.posa(d & (np.abs((x - x0) + (y - 72) * 0.75 - w * a - 3) < l) & (y < 84), "bianco", t)
        q.posa(q.tondo(x1 - 2.2 if s > 0 else x0 + 2.2, 71.4, 0.9), "metallo", 6.0)
    q.tratto([(86.4, 75.6), (89.4, 73.6), (92.6, 75.4)], 2.8, "nero", 1.6), q.tratto([(87, 74.6), (89.4, 73), (92, 74.6)], 0.9, "nero", 4.0), q.tratto([(60, 72), (54.6, 73.4), (48.6, 76.4)], 2.8, "nero", 0.9), q.tratto([(60, 71), (54.6, 72.4), (48.6, 75.4)], 0.9, "nero", 3.2)


def gessato(q, m):
    xx = q.x + np.sign(q.x - 85) * (q.y - 126) * -0.12
    q.tocca(1.3, "stoffa", m & (np.abs(np.mod(xx, 8.0) - 4) < 0.45))


def penna_robert(q, p):
    q.tratto([(121, 156.6), (141, 155)], 1.3, "stoffa", 0.4)
    k = q.forma((123, 156.4), (123.4, 153), (138.6, 151.8), (139, 155.2), dritta=True)
    q.ombra_di(k, -0.6, 1, 0.5, 1.2, "stoffa"), q.posa(k, "bianco", 5.0 + 0.08 * (q.x - 123)), q.posa(rettangolo(q, 80, 157, 94, 159) & (q.m == q.nomi.index("cravatta")), "metallo", 3.0 + 0.24 * (q.x - 82))


def onde(q, guide, quante, largo, base, seme, lustro, ampie=2.6, passo=15.0, fase=0.0, disordine=0.6, punta=0.6):
    """Capelli mossi: le ciocche ondeggiano insieme, e dove l'onda sporge prende luce."""
    from pennello import curva
    r = np.random.default_rng(seme)
    G = [curva(g, False, 12) for g in guide]
    G = np.array([p[np.linspace(0, len(p) - 1, 15).round().astype(int)] for p in G])
    posti = np.linspace(0, len(G) - 1, quante)
    r.shuffle(posti)
    for v in posti:
        i = min(len(G) - 2, int(v))
        p = G[i] + (v - i) * (G[i + 1] - G[i]) + r.normal(0, disordine, 2)
        d = np.gradient(p, axis=0)
        d = d / np.maximum(1e-6, np.linalg.norm(d, axis=1))[:, None]
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        w = ampie * np.sin(s * 2 * pi / passo + fase + 0.25 * v) * np.clip(s / 12, 0, 1)
        q.ciocca(np.stack([p[:, 0] - d[:, 1] * w, p[:, 1] + d[:, 0] * w], 1), largo * r.uniform(0.75, 1.25), "capelli", base + r.normal(0, 0.45), rilievo=2.6, lustro=lustro, forza=3.6, radice=0.12, punta=punta, riga=0.5, seme=r.uniform(0, 6))


def lustro_onde(q, passo=15.0, su=0.0):
    z = np.sin((q.y + 0.45 * np.abs(q.x - 86) + su) * 2 * pi / passo)
    return (np.clip(z, 0, 1) ** 1.6 * (0.55 + 0.45 * (q.x > 84))).astype(np.float32)


def chris_dietro(q, p):
    m = q.forma((53, 38), (42, 52), (39, 68), (42, 82), (39, 94), (46, 104), (56, 102), (64, 92), (66, 60), (106, 46), (112, 88), (121, 94), (129, 84), (127, 70), (130, 56), (118, 36), (88, 22))
    q.posa(m, "capelli", 0.5)
    L = lustro_onde(q)
    onde(q, [[(58, 44), (46, 62), (45, 82), (42, 102)], [(62, 54), (54, 74), (52, 92), (52, 107)], [(66, 60), (61, 80), (61, 94), (62, 104)]], 14, 6.4, 1.7, 261, L), onde(q, [[(110, 48), (116, 66), (116, 84), (118, 96)], [(118, 42), (127, 60), (125, 78), (129, 92)]], 9, 6.0, 2.6, 262, L)


def chris_davanti(q, p):
    L = lustro_onde(q, 15.0, 4)
    m = q.forma((72, 13), (55, 21), (44, 37), (41, 54), (44, 68), (42, 82), (49, 92), (55.6, 88), (56.6, 76), (61, 64), (66, 53), (72, 45), (80, 49), (92, 50), (102, 47), (110, 50), (115, 60), (116.6, 72), (119, 84), (126, 82), (126, 68), (129.6, 54), (122, 34), (107, 17), (88, 9))
    ombra_capelli(q, m, 2.4)
    q.posa(m, "capelli", 0.9)
    onde(q, [[(72, 17), (55, 30), (48, 48), (47, 70), (44, 94)], [(72, 23), (61, 38), (56, 54), (53, 74), (52, 92)], [(72, 32), (67, 46), (62, 60), (58, 74), (57, 86)]], 13, 6.4, 2.1, 263, L, 2.4, fase=1.0)
    onde(q, [[(72, 15), (90, 11), (110, 20), (123, 38), (125, 60), (128, 84)], [(72, 19), (88, 17), (105, 26), (115, 42), (120, 58), (121, 80)], [(72, 25), (84, 25), (98, 32), (108, 44), (114, 56), (117, 74)], [(72, 33), (80, 34), (91, 40), (101, 46), (110, 51), (115, 62)]], 26, 6.4, 2.9, 264, L, 2.6, fase=0.4)
    for i, (pt, w, t) in enumerate((([(73, 36), (74, 47), (82, 54), (90, 51), (97, 58)], 6.0, 2.9), ([(76, 35), (82, 46), (92, 48), (99, 44), (107, 53)], 5.6, 3.6), ([(46, 84), (42, 92), (35, 93)], 5.0, 2.6), ([(123, 74), (128, 82), (135, 81)], 4.8, 3.8), ([(66, 20), (56, 17), (49, 21)], 5.4, 2.8), ([(104, 18), (114, 15), (121, 20)], 5.4, 4.2))):
        q.ciocca(pt, w, "capelli", t, rilievo=2.6, lustro=L, punta=0.85, radice=0.2, riga=0.5, seme=i)
    q.tratto([(72, 41), (71, 30), (72.6, 17)], 1.3, "capelli", 0.2, su="capelli", sfila=(0.1, 0.4))
    for a, b, d in (((74.6, 100), (71.8, 105), (73, 111)), ((108.8, 98), (111, 103), (109.6, 109))):          # le fossette
        solco(q, [a, b, d], 1.9, 1.9)
    striscia(q, [(60, 90), (65, 93.6), (72, 94.6)], 4.0, 1.6)


def divisa_chris(q, p):
    """La camicia della stazione: arancione, bordo bianco, lo straccio azzurro sulla spalla."""
    x, y = q.x, q.y
    m = camicia_aperta(q, dict(p, maglietta=True, apre=156))
    for s, cx in ((-1, 63), (1, 107.6)):
        q.tratto([(cx + s * 8, 125.6), (cx + s * 16.4, 138), (cx + s * 10.6, 151.6), (cx - s * 4, 145), (cx - s * 12, 147)], 1.8, "maglia", 4.4 + 0.8 * (s > 0), su="stoffa")
    b = q.forma((58, 122), (64, 131), (75, 138.6), (87, 141.6), (100, 138), (107.4, 130), (112, 121), (113, 129), (106, 141), (92, 149.6), (84, 150), (69, 143), (58, 132))          # il fazzoletto al collo
    q.ombra_di(b, -0.8, 2.0, 0.9, 2.0), stoffa(q, b, "rosso", q.gonfia(b, 5, 5, 0.9) + 1.0 * np.sin((x * 0.4 + np.abs(x - 87) * 0.5 + y) * 0.9), 0.5, 4.2)
    lum = q.t.copy()
    for i in range(12):
        for j in range(5):
            q.posa(b & q.tondo(58 + i * 5 + (j % 2) * 2.5, 124 + j * 5.4, 0.85), "bianco", 1.6 + lum)
    for pt in ([(83, 147), (76, 154), (73, 164), (81, 161), (86, 152)], [(90, 147), (97, 154), (102, 162), (93, 161), (87, 152)]):
        k = q.forma(*pt)
        q.ombra_di(k, -0.8, 1.8, 0.8, 1.8), stoffa(q, k, "rosso", q.gonfia(k, 4, 4, 0.7), 0.7, 4.2)
    k = q.tondo(87, 147.6, 4.2, 4.0)
    q.ombra_di(k, -0.4, 1.2, 0.6, 1.6, "rosso"), stoffa(q, k, "rosso", q.gonfia(k, 3, 3, 0.6), 1.0, 4.4)
    st = q.forma((12, 147), (24, 140), (38, 136), (44, 141), (43, 152), (46, 170), (30, 176), (14, 172), (9, 158))          # lo straccio
    q.ombra_di(st, -1.0, 2.2, 1.0, 2.0, "stoffa"), stoffa(q, st, "panno", q.gonfia(st, 6, 6, 1.0) + 1.5 * np.sin(x * 0.55 + 0.7 * np.sin(y * 0.16)), 0.8, 4.4)
    macchia(q, 30, 158, 4.6, 2.2, "panno", 21), macchia(q, 20, 151, 3.0, 1.8, "panno", 22)
    return m


def nome_chris(q, p):
    q.posa(q.tondo(131, 154.6, 20, 7.8), "nero", 1.2), q.posa(q.tondo(131, 154.6, 18.8, 6.6), "bianco", 5.0 + 0.05 * (q.x - 130)), scrivi(q, "CHRIS", 131.5, 154.8, "nero", 1.6)


def jill_dietro(q, p):
    q.posa(q.forma((60, 40), (44, 60), (42, 92), (52, 116), (70, 128), (100, 126), (118, 110), (126, 88), (126, 58), (110, 36)), "seta", 0.6)


def jill_davanti(q, p):
    x, y = q.x, q.y
    L = np.clip(fascia(q, [(60, 56), (76, 46), (96, 42), (112, 52)], 3.6), 0, 1)
    m = q.forma((88, 28), (68, 34), (57, 48), (54, 68), (56, 86), (58.6, 76), (62, 66), (72, 61), (86, 55), (97, 47), (103, 42), (109, 50), (114, 62), (117, 74), (119, 60), (114, 42), (102, 30))          # la frangia di platino che esce dalla seta
    ombra_capelli(q, m, 2.0)
    q.posa(m, "capelli", 2.0)
    q.chioma([[(102, 34), (82, 38), (64, 50), (57, 66), (56.6, 84)], [(103, 38), (90, 47), (76, 55), (63, 62), (59, 74)], [(103, 42), (97, 49), (88, 55), (77, 60), (68, 63)]], 17, 5.0, "capelli", 3.0, seme=271, lustro=L, forza=3.6, disordine=0.5, riga=0.6, punta=0.35), q.chioma([[(103, 34), (111, 44), (116, 56), (117, 72)], [(103, 40), (108, 48), (113, 58), (115.6, 70)]], 7, 4.4, "capelli", 4.2, seme=272, lustro=L, forza=3.4, disordine=0.4, riga=0.6, punta=0.35)
    # il foulard, annodato sotto il mento come per non farsi riconoscere: la riconoscono tutti
    fuori = q.forma((88, 9), (66, 12), (48, 27), (40, 50), (39, 76), (43, 98), (53, 116), (68, 130), (86, 138), (103, 132), (117, 118), (126, 98), (130, 74), (129, 50), (121, 28), (107, 13))
    apre = q.forma((92, 33), (74, 36), (61, 47), (55, 64), (54.6, 82), (57.6, 98), (64, 111), (74, 122), (88, 131.4), (101, 126), (111, 113.6), (117, 98), (119.4, 80), (118.6, 62), (113, 46), (104, 36.4))
    f = fuori & ~apre
    ombra_capelli(q, f, 2.6), q.tocca(-1.6 * sfuma(f, 1.6), "capelli")
    z = q.gonfia(fuori, 24, 20, 1.8) - 5 * sfuma(apre, 2.0)
    for a, b, d, e, h in ((50, 96, 1.7, 16, -0.50), (60, 116, 1.6, 13, -0.85), (46, 78, 1.7, 14, -0.15), (121, 98, 1.6, 15, 0.45), (111, 118, 1.6, 12, 0.85), (54, 44, 1.8, 12, 0.5), (70, 23, 1.8, 13, 1.0), (117, 40, 1.8, 12, -0.45), (102, 21, 1.8, 11, -0.9)):          # tira tutto verso il nodo
        k_, s_ = cos(h), sin(h)
        z += 1.7 * campana(np.hypot(((x - a) * k_ + (y - b) * s_) / d, ((y - b) * k_ - (x - a) * s_) / e))
    stoffa(q, f, "seta", z, 1.0, 4.8, lucido=2.0, quanto=9, giro=0.3)
    anelli(q, f)
    from scipy import ndimage as nd
    bordo_ = f & (nd.distance_transform_edt(~apre) / K < 3.4)          # l'orlo in tinta
    lum = q.t.copy()
    q.posa(bordo_, "orlo", 0.6 + lum * 0.62), q.posa(f & (np.abs(nd.distance_transform_edt(~apre) / K - 4.3) < 0.45), "oro", 1.6 + lum * 0.6)
    for pt in ([(84, 136), (74, 144), (64, 158), (72, 162), (82, 154), (89, 142)], [(91, 136), (100, 146), (112, 157), (106, 164), (95, 156), (88, 142)]):          # le due punte
        k = q.forma(*pt)
        q.ombra_di(k, -1.0, 2.4, 1.0, 2.2), stoffa(q, k, "seta", q.gonfia(k, 5, 5, 0.8), 1.2, 4.6, lucido=1.6, quanto=9), anelli(q, k)
        q.tocca(-1.0, "seta", k & ~np.roll(k, -round(1.4 * K), 0))
    n = q.forma((80, 131), (88, 129.6), (96, 131), (96.4, 139.6), (88, 142.4), (80, 140))
    q.ombra_di(n, -0.6, 1.6, 0.8, 2.0), stoffa(q, n, "orlo", q.gonfia(n, 4, 4, 0.7), 1.0, 4.2), q.tratto([(84, 131.6), (86, 136), (84.6, 140.6)], 1.0, "orlo", 0.6, sfila=(0.2, 0.4))


def anelli(q, m):
    """La stampa: anelli incrociati e punti, fitti come un'agenda."""
    lum = q.t.copy()
    for i in range(12):
        for j in range(16):
            a, b = 34 + i * 10.4 + (j % 2) * 5.2, 8 + j * 9.4
            if (i + j) % 2:
                q.posa(m & q.tondo(a, b, 3.7) & ~q.tondo(a, b, 2.4), "stampa", 0.2 + lum * 0.85)
            else:
                q.posa(m & q.tondo(a, b, 1.6), "orlo", 0.8 + lum * 0.7)


def occhiali_diva(q, p, u):
    """Enormi, montatura bianca, lenti sfumate: si vede che ti guarda, e che pensa ad altro."""
    from pennello import LAB
    x, y = q.x, q.y
    lum = np.zeros_like(q.t)
    for i, r_ in enumerate(q.rampe):
        if i:
            k = q.m == i
            lum[k] = LAB[r_, 0][np.clip(q.t[k] + 0.5, 0, len(r_) - 1).astype(int)]
    for s, a, w in ((-1, 72.6, 16.4), (1, 104.6, 14.0)):
        f, d = q.tondo(a, 80.6, w, 15.0), q.tondo(a, 80.6, w - 2.8, 12.2)
        q.ombra_di(f, -1.6, 3.2, 1.0, 2.2, ("pelle", "capelli", "seta", "orlo", "oro"))
        q.posa(d, "lente", 9.4 * (lum - 0.13) - 1.5 * np.clip(1 - (y - 68.4) / 16, 0, 1))
        riga_ = d & (np.abs((x - a) + (y - 80) * 0.85 - w * 0.52) < 1.3)
        q.tocca(1.7, "lente", riga_), q.tocca(1.0, "lente", d & (np.abs((x - a) + (y - 80) * 0.85 - w * 0.80) < 0.55))
        z = q.gonfia(f & ~d, 1.5, 1.5, 0.4)
        stoffa(q, f & ~d, "bianco", z, 3.0 + 0.6 * (s > 0), 4.0, giro=0.4)
        q.tratto([(a + s * (w - 1.2), 76.6), (a + s * (w + 0.4), 75.8)], 2.0, "oro", 4.6)
    q.tratto([(87, 77.4), (89.8, 75.4), (92.6, 77)], 2.8, "bianco", 4.6), q.tratto([(87.4, 78.6), (89.8, 76.8), (92.4, 78.2)], 0.9, "bianco", 1.6)


def soprabito(q, p):
    """Nero, tagliato a Parigi, con il collo di raso e tre bottoni che costano come una frizione."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 0.9, 4.0, lucido=1.6, quanto=10, pieghe=((22, 150, 3, 14, -0.55, 1.6), (148, 150, 3, 14, 0.55, 1.6), (52, 141, 2, 9, -0.9, 1.1), (120, 140, 2, 9, 0.9, 1.1)), larga=-8)
    for s in (-1, 1):
        cx = 85.6 + s * 22
        k = pezza(q, "maglia", 1.8 + 0.9 * (s > 0), 4.4, (cx - s * 4, 124), (cx + s * 8, 126), (cx + s * 25, 137), (cx + s * 31, 148), (cx + s * 22, 160), (cx + s * 2, 168), (cx - s * 21, 174), (cx - s * 20, 156), (cx - s * 10, 140), raggio=4, alto=3.6, lucido=2.0, orlo=1.0, dritta=False, ombra=2.4)
        q.tratto([(cx + s * 26, 140), (cx + s * 28, 148.6), (cx + s * 20, 157), (cx + s * 2, 165)], 1.0, "maglia", 2.0, su="maglia", sfila=(0.2, 0.2))
    b = q.tondo(120, 158, 5.0)          # la spilla
    q.ombra_di(b, -0.8, 1.6, 0.7, 1.8)
    for i in range(8):
        a = i * pi / 4 + 0.2
        q.tratto([(120, 153), (120 + 6.4 * cos(a), 153 + 6.4 * sin(a))], 1.8, "oro", 3.0 + 2.2 * cos(a) - 1.4 * sin(a), sfila=(0, 0.4)), q.posa(q.tondo(120 + 6.2 * cos(a), 153 + 6.2 * sin(a), 1.2), "bianco", 5.0 + 1.6 * cos(a))
    q.posa(q.tondo(120, 153, 2.6), "bianco", 3.4), q.posa(q.tondo(120.6, 152.4, 1.4), "bianco", 7.0)
    return m


# --------------------------------------------------------------------------------------------------------------------------- i sei della terza ondata

def ralph_dietro(q, p):
    q.posa(q.forma((52, 46), (48.6, 62), (48.6, 80), (52, 92), (60, 92), (62, 50)), "capelli", 1.0)
    q.chioma([[(53, 50), (50, 68), (53, 90)], [(60, 54), (56, 72), (59, 92)]], 9, 3.8, "capelli", 2.6, seme=281, rilievo=1.8)


def schizzi(q, dove, quali, quanti, seme, grandi=1.9):
    """Gocce di vernice: tonde, qualcuna con la coda. Tengono la luce della stoffa che c'è sotto."""
    r = np.random.default_rng(seme)
    lum = q.t.copy()
    yy, xx = np.nonzero(dove)
    for j, i in enumerate(r.choice(len(yy), quanti, replace=False)):
        a, b, g = xx[i] / K, yy[i] / K, 0.65 + (grandi - 0.65) * r.random() ** 2.2
        mat, t = quali[j % len(quali)]
        k = q.tondo(a, b, g * r.uniform(0.9, 1.3), g)
        if g > 1.3:
            h = r.uniform(0, 2 * pi)
            k = k | q.tondo(a + 2.0 * g * cos(h), b + 1.6 * g * sin(h), g * 0.42)
        k = k & dove
        q.posa(k, mat, t + 0.42 * (lum - 4.0))


def ralph_davanti(q, p):
    x, y = q.x, q.y
    for k, g_, n, w, t in ((q.forma((52, 52), (50.6, 70), (53, 88), (57, 96), (61.6, 92), (60.2, 80), (60.4, 66), (62, 54)), [[(54, 54), (52.4, 72), (57, 95)], [(61, 54), (58.6, 72), (60.6, 91)]], 11, 3.2, 3.0), (q.forma((113, 52), (114.4, 66), (113.8, 80), (117, 77), (119, 64), (119, 52)), [[(115, 52), (115.6, 66), (114.6, 78)], [(118.6, 52), (118.4, 64), (116.6, 76)]], 6, 2.6, 4.2)):
        q.posa(k, "capelli", 1.6), q.chioma(g_, n, w, "capelli", t, seme=282, disordine=0.5, punta=0.4, riga=0.5)
    # il berretto di tela: una scatola bassa, la cima che si affloscia, la visiera corta
    c_ = q.forma((47.4, 53), (44.6, 38), (45.4, 24), (53, 14.6), (70, 9.6), (90, 8), (110, 10.4), (123, 17.6), (127.6, 30), (126, 50), (106, 45.6), (86, 44.4), (66, 47.4))
    ombra_sopra(q, c_, 4, 2.0)
    z = q.gonfia(c_, 17, 14, 1.6)
    for a, b, d, e, h in ((58, 32, 1.8, 13, 0.18), (74, 30, 1.6, 12, 0.08), (99, 30, 1.7, 12, -0.10), (115, 32, 1.8, 13, -0.22), (52, 24, 2.2, 9, 0.9), (118, 21, 2.0, 9, -0.9)):          # le pieghe scendono dal tondo di sopra
        k_, s_ = cos(h), sin(h)
        z += 1.5 * campana(np.hypot(((x - a) * k_ + (y - b) * s_) / d, ((y - b) * k_ - (x - a) * s_) / e))
    cima = q.forma((45.4, 25), (53, 14.6), (70, 9.6), (90, 8), (110, 10.4), (123, 17.6), (127.4, 29), (114, 23.4), (90, 20.4), (64, 21.4))
    stoffa(q, c_, "tela", z, 1.0, 5.2, giro=0.3), q.tocca(0.7, "tela", cima)
    orlo_ = [(45.4, 25.6), (64, 21.8), (90, 20.8), (114, 23.8), (127.2, 29.4)]
    q.tratto(orlo_, 1.1, "tela", 1.6, su="tela"), q.tratto([(a, b + 1.3) for a, b in orlo_], 0.9, "tela", 6.0, su="tela", sfila=(0.4, 0.1)), cucitura(q, [(a, b - 1.8) for a, b in orlo_], "tela", 3.0)
    banda = q.forma((47, 44), (66, 39.4), (86, 37.4), (106, 38.4), (126.6, 42), (126, 51), (106, 46), (86, 44.8), (66, 47.8), (47.6, 54))
    stoffa(q, banda, "tela", q.gonfia(banda, 4, 3, 0.8), 1.4, 5.0, giro=0.3), q.tratto([(47, 44), (66, 39.6), (86, 37.6), (106, 38.6), (126.6, 42)], 1.0, "tela", 1.8, su="tela")
    v = q.forma((50, 54), (60, 49), (86, 45), (110, 46.4), (124.6, 50), (130.4, 58.4), (121, 62.6), (103, 59.4), (84, 59.4), (65, 63), (52, 66.6), (47, 62))
    ombra_capelli(q, v, 3.0), q.tocca(-1.5 * sfuma(np.roll(v, 5 * K, 0), 1.7), ("pelle", "peli"))
    stoffa(q, v, "tela", q.gonfia(v, 7, 6, 1.0) + 0.10 * y, 0.0, 4.0, giro=0.3), q.ombra_di(banda, 0, 2.6, 0.8, 2.2, "tela"), q.tocca(-1.6, "tela", v & ~np.roll(v, -round(1.3 * K), 0))
    for d in (2.6, 5.2, 7.8):          # le cuciture della visiera, in giro
        cucitura(q, [(51 + d * 0.3, 63.8 - d), (66, 60.6 - d), (84, 57.4 - d), (103, 57.4 - d), (119, 60.4 - d), (127 - d * 0.5, 57.6 - d * 0.7)], "tela", 1.8, 2.8)
    q.tratto([(52, 55), (62, 50), (86, 45.8), (110, 47.2), (124.4, 51.6)], 1.3, "tela", 0.8, su="tela")
    schizzi(q, (c_ | v) & (q.m == q.nomi.index("tela")), (("rosso", 2.8), ("turchese", 2.6), ("oro", 3.6), ("filtro", 1.4), ("rosso", 3.4), ("stoffa", 3.4), ("turchese", 3.4)), 46, 283, 2.6)
    macchia(q, 60.6, 33, 4.6, 1.6, "tela", 284)
    # cinquant'anni di carteggiatura a umido
    for pt, w, t in (([(66, 88), (73, 91), (81, 89.4)], 1.6, 1.6), ([(98, 88), (104, 90), (110, 87.6)], 1.6, 1.4), ([(63.4, 80), (59.8, 80.4), (57, 82.6)], 1.3, 1.6), ([(63.6, 82.6), (60, 84.6), (58, 87.6)], 1.3, 1.4), ([(63, 77.4), (60, 76.4), (57.4, 76.6)], 1.2, 1.3), ([(112, 80), (114.4, 81.6)], 1.2, 1.6), ([(85.6, 65.6), (85, 70.6)], 1.4, 1.8), ([(91.4, 65.4), (91.8, 70)], 1.4, 1.4), ([(66, 98), (65.4, 106), (69.4, 114)], 1.6, 1.4)):
        solco(q, pt, w, t)
    # polvere di stucco su uno zigomo
    for i, (a, b, e) in enumerate((((60.6, 96), (66, 98), (73, 98.4)), ((62, 99.4), (67, 101), (71.4, 101.2)))):
        q.tratto([a, b, e], 1.9, "filtro", 2.0 + 0.4 * i, su="pelle", sfila=(0.1, 0.6))


def ferro_di_cavallo(q, p, u):
    """Baffi che scendono dritti ai lati della bocca fino alla mandibola: neri una volta, adesso sale e pepe."""
    d = {"ride": -2.0, "parla": -1.8, "storto": 0.5}.get(u, 0)
    e = {"ride": 1.8, "parla": 0.2}.get(u, 0)
    g = p["lungo"]
    r = np.random.default_rng(285)
    q.posa(q.forma((87, 101 + d), (96, 101 + d), (95.4, 106.4 + d), (91.4, 107.2 + d), (87.6, 106.4 + d)), "capelli", 1.6)          # sotto il naso non c'è riga: è tutto un pezzo
    for s, cx in ((-1, 90.6), (1, 92.4)):
        l = 14.0 - 0.9 * (s > 0)
        a = [(cx, 99.8 + d), (cx + s * l * 0.52, 100.0 + d), (cx + s * (l + 1.6), 104.6 + d), (cx + s * (l + 4.0 + e), 113), (cx + s * (l + 2.8 + e * 0.6), 124 + g)]
        b = [(cx, 106.4 + d), (cx + s * l * 0.50, 107.0 + d), (cx + s * (l - 2.8 + e * 0.6), 110.4 + d), (cx + s * (l - 2.2 + e), 115.4), (cx + s * (l - 2.6 + e * 0.6), 123.4 + g)]
        k = q.forma(*a, *b[::-1])
        q.ombra_di(k, -0.8, 2.0, 0.8, 1.7, ("pelle", "bianco")), q.posa(k, "capelli", 0.6)
        q.chioma([a, b], 17, 2.7, "capelli", 1.7 + 0.7 * (s > 0), seme=286 + s, disordine=0.5, rilievo=1.1, bordo=0.9, radice=0.15, punta=0.14, riga=0.7)
        yy, xx = np.nonzero(k)
        for i in r.choice(len(yy), 64, replace=False):          # i peli, uno a uno: scendono, e più scendono più sono bianchi
            m_, n_ = xx[i] / K, yy[i] / K
            f = np.clip((n_ - 103) / 20, 0, 1)
            l_ = r.uniform(2.0, 3.8)
            dx = s * (1.7 * (1 - f) + r.normal(0, 0.35))
            bianco_ = r.random() < 0.42 + 0.30 * f
            q.tratto([(m_, n_), (m_ + dx, n_ + l_ * (0.45 + 0.55 * f))], 0.9, "capelli", (r.uniform(4.0, 6.6) if bianco_ else r.uniform(0.2, 2.6)) + 0.4 * (s > 0), sfila=(0.1, 0.4))
        for i in range(5):          # in fondo sfrangiano
            f = (i + 0.5) / 5
            m_ = a[-1][0] * (1 - f) + b[-1][0] * f
            q.ciocca([(m_, 120 + g), (m_ + r.normal(0, 0.3), 123.4 + g), (m_ + r.normal(0, 0.7), 126.4 + g + r.uniform(-1.4, 0.8))], 1.7, "capelli", r.uniform(1.2, 4.6), rilievo=1.2, punta=0.9)


def tuta_ralph(q, p):
    """La tuta della carrozzeria: tela stinta, spolverata di primer, il respiratore al collo e la spatola per il piombo."""
    x, y = q.x, q.y
    m = camicia_aperta(q, dict(p, maglietta=True, apre=152))
    q.tocca(1.0 * sfuma(q.forma((-10, 150), (30, 138), (58, 128), (60, 134), (34, 148), (-10, 164)), 3), "stoffa")
    for s, cx in ((-1, 62), (1, 108)):
        for d in (0, 2.6):
            cucitura(q, [(cx + s * 16, 131.6 + d), (cx + s * 34, 139 + d), (cx + s * 52, 145 + d)], "stoffa", 5.6 + 0.6 * (s > 0))
    # la spatola: acero duro, la punta annerita e una lacrima di piombo
    s_ = q.forma((130.4, 160), (128.4, 136), (129.6, 127.6), (131.4, 126.2), (142.4, 124.8), (144.4, 126), (145.4, 134), (145.4, 160), dritta=True)
    q.ombra_di(s_, -1.6, 1.8, 0.9, 2.2), stoffa(q, s_, "legno", q.gonfia(s_, 1.6, 1.4, 0.5), 1.0, 4.2)
    q.tocca(0.5 * np.sin((x - 130) * 0.9 + 1.2 * np.sin(y * 0.16)), "legno", s_)
    q.tocca(-2.8 * np.clip((134.5 - y - 0.12 * (x - 130)) / 5, 0, 1), "legno", s_), q.posa(q.forma((132, 126.2), (141.6, 125.2), (143, 129), (139.6, 131.6), (138.4, 135.6), (136.4, 132), (132.6, 131.4)), "metallo", 3.4 + 0.22 * (x - 137))
    pezza(q, "stoffa", 1.8, 4.6, (121.6, 150), (152, 151), (153, 176), (121, 176), orlo=0.9, ombra=2.2), cucitura(q, [(123, 153), (151, 154)], "stoffa", 6.4), q.tratto([(121.6, 150.2), (152, 151.2)], 1.0, "stoffa", 6.4, su="stoffa")
    schizzi(q, m & (q.m == q.nomi.index("stoffa")), (("filtro", 3.4), ("rosso", 3.4), ("oro", 3.8), ("turchese", 3.0), ("filtro", 4.4)), 30, 287, 1.7)
    # il respiratore, appeso: le cinghie, la gomma, i due filtri
    for s in (-1, 1):
        pt = [(87 + s * 12, 150), (87 + s * 21, 141), (87 + s * 24.6, 131), (87 + s * 20.6, 119)]
        q.ombra_di(q.forma(*pt, *[(a + 3, b) for a, b in pt[::-1]]), -0.8, 1.8, 0.7, 1.4, ("stoffa", "maglia", "pelle"))
        q.tratto(pt, 3.6, "nero", 1.0), q.tratto([(a + 0.8, b - 0.6) for a, b in pt], 0.9, "nero", 3.8, su="nero")
    g = q.forma((87, 137.6), (94, 139), (99.6, 146), (103, 154), (100, 166), (87, 172), (74, 166), (71, 154), (74.4, 146), (80, 139))
    q.ombra_di(g, -1.4, 2.0, 1.2, 2.6)
    stoffa(q, g, "gomma", q.gonfia(g, 9, 9, 0.9), 0.4, 4.6, lucido=1.6, quanto=12, giro=0.3)
    q.tratto([(80.6, 141), (87, 139.4), (93.4, 141)], 1.0, "gomma", 5.6, su="gomma", sfila=(0.4, 0.3)), q.tratto([(87, 139), (87, 148)], 1.0, "gomma", 0.8, su="gomma", sfila=(0.2, 0.5))
    for s, a, b in ((-1, 66, 151.6), (1, 108, 151)):
        k = q.tondo(a, b, 11.4, 11.8)
        q.ombra_di(k, -1.4, 2.2, 1.0, 2.6), q.posa(k, "gomma", 0.6 + 0.10 * (x - a + 11)), q.posa(q.tondo(a, b, 10.2, 10.6), "metallo", 2.6 + 0.16 * (x - a) - 0.14 * (y - b)), q.posa(q.tondo(a, b, 8.4, 8.8), "gomma", 0.4)
        f = q.tondo(a, b, 7.6, 8.0)
        q.posa(f, "feltro", 3.6 + 0.10 * (x - a) - 0.10 * (y - b)), q.tocca(-1.6 * campana(np.hypot((x - a + 3) / 4.4, (y - b - 3) / 3.6)), "feltro", f)
        q.tocca(-1.2, "feltro", f & (np.mod(x - a, 3) < 1) & (np.mod(y - b, 3) < 1))
        q.posa(q.tondo(a, b, 1.7), "metallo", 2.0), q.posa(q.tondo(a + 0.4, b - 0.5, 0.9), "metallo", 5.8)
    q.posa(q.tondo(87, 154.6, 5.0), "metallo", 1.4), q.posa(q.tondo(87, 154.6, 4.0), "metallo", 3.4 + 0.4 * (x - 87))
    for i in range(3):
        q.posa(rettangolo(q, 84.6, 152.4 + i * 1.8, 89.6, 153.2 + i * 1.8), "nero", 0.6)
    return m


def eddie_dietro(q, p):
    q.posa(q.forma((52, 44), (49.6, 60), (50.4, 76), (54, 86), (60, 86), (62, 50)), "capelli", 0.8)


def eddie_davanti(q, p):
    L = np.clip(fascia(q, [(52, 50), (59, 33), (74, 22), (92, 18.6), (105, 22)], 2.6) + 0.9 * fascia(q, [(62, 54), (70, 41), (82, 32.6), (99, 29)], 1.7) + fascia(q, [(108, 27), (115, 36), (118.6, 48)], 2.2) + 0.9 * fascia(q, [(50, 62), (55, 58), (62, 57)], 2.4), 0, 1)
    m = q.forma((57.6, 78), (53, 66), (49.6, 52), (51.4, 36), (61, 22), (78, 13.4), (97, 13), (111.4, 20.4), (119.6, 34), (119.8, 52), (117, 66), (114.4, 66), (113.6, 55), (110.6, 46), (105.4, 40), (98, 38), (88, 39.4), (78, 43), (69, 49), (63.4, 58), (60.6, 73))
    ombra_capelli(q, m, 1.8)
    q.posa(m, "capelli", 1.0)
    q.chioma([[(65, 47), (55, 50), (52.4, 60), (57.4, 78)], [(69, 48), (64, 54), (60, 63), (59.6, 76)]], 11, 3.0, "capelli", 2.8, seme=291, lustro=L, forza=5.6, disordine=0.1, riga=0.9)
    # la riga dalla parte del sole, poi ogni dente del pettine al suo posto
    q.chioma([[(103, 22), (112, 28), (118.4, 40), (119, 53), (116.6, 65)], [(104, 30), (110, 37), (114, 47), (115.4, 56), (115.4, 64)]], 10, 3.0, "capelli", 2.8, seme=292, lustro=L, forza=4.6, disordine=0.1, riga=0.9)
    q.chioma([[(101, 15.6), (83, 15.4), (65, 23), (53, 39), (51.6, 58)], [(102, 21), (86, 21), (69, 29), (58, 43), (54, 60)], [(103, 28), (90, 27.4), (76, 34), (65, 46), (58, 62)], [(104, 35), (95, 33.6), (84, 36.6), (73, 43), (64, 54)], [(104.6, 39), (97, 37), (87, 39.4), (77, 44), (68, 50.6)]], 40, 3.1, "capelli", 2.7, seme=293, lustro=L, forza=5.6, disordine=0.1, riga=1.2, punta=0.2, radice=0.06, ordine="fila")
    q.tratto([(105, 40.6), (103.4, 28), (100, 15.4)], 1.5, "capelli", 0.0, su="capelli", sfila=(0.02, 0.4)), q.tratto([(105.8, 40), (104.4, 30), (101.6, 17)], 1.2, "pelle", p["buio"] + 3.4, su="capelli", sfila=(0.05, 0.3))


def baffetti(q, p, u):
    """Una matita, passata due volte e rifilata sopra e sotto."""
    d = {"ride": -1.6, "parla": -1.8, "storto": 0.6}.get(u, 0)
    for s, cx in ((-1, 90.6), (1, 92.4)):
        l = 11.6 - 0.9 * (s > 0)
        k = q.forma((cx + s * 0.4, 102.0 + d), (cx + s * l * 0.5, 100.9 + d), (cx + s * l, 103.6 + d * 1.5), (cx + s * l * 0.98, 104.8 + d * 1.5), (cx + s * l * 0.5, 103.5 + d), (cx + s * 0.4, 104.5 + d))
        q.tocca(0.8, "pelle", np.roll(k, round(1.6 * K), 0) & ~k)          # il filo di pelle rasata sopra il labbro
        q.posa(k, "capelli", 0.8 + 0.6 * (s > 0)), q.tratto([(cx + s * 2, 102.0 + d), (cx + s * l * 0.5, 101.4 + d), (cx + s * l * 0.9, 103.6 + d * 1.5)], 0.8, "capelli", 3.6 + 0.9 * (s > 0), su="capelli", sfila=(0.2, 0.5))


def giacca_barbiere(q, p):
    """Cotone inamidato, collo dritto, abbottonata di lato: una riga di celeste dove passa il dito."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.0, 5.3, pieghe=((14, 154, 2.4, 12, -0.45, 2.2), (62, 152, 2.0, 12, -0.6, 1.6), (150, 150, 2.4, 13, 0.55, 2.6), (141, 157, 2.2, 11, 0.3, 2.2), (160, 158, 2.2, 10, 0.2, 2.0), (54, 141, 1.8, 8, -0.9, 1.6), (76, 160, 1.8, 13, 0.25, 1.6), (96, 158, 1.8, 13, -0.15, 1.4), (124, 141, 1.8, 8, 0.9, 1.6)), larga=p.get("larga", 0))
    davanti_ = q.forma((60, 128), (84, 138), (107, 128), (117, 137), (125, 149), (129.6, 162), (131, 178), (40, 178), dritta=False) & (x > 76)          # la falda che passa sopra
    q.ombra_di(davanti_, 1.2, 1.4, 0.8, 1.4, "stoffa")
    orlo_ = [(107.4, 134), (116.6, 139.4), (123.6, 149), (127.6, 160), (129, 176)]
    q.tratto([(a + 1.2, b) for a, b in orlo_], 1.2, "stoffa", 1.0), q.tratto([(a - 0.6, b + 0.2) for a, b in orlo_], 1.6, "bordo", 3.6), cucitura(q, [(a - 4.2, b + 1.2) for a, b in orlo_], "stoffa", 3.0, 2.8)
    for a, b in ((110.6, 141.4), (117.6, 149.6), (121.4, 159.4)):
        bottone(q, a, b, 2.3, "stoffa", 2.6, 7.0), q.posa(q.tondo(a - 0.5, b + 0.2, 0.45), "nero", 2.0), q.posa(q.tondo(a + 0.8, b - 0.2, 0.45), "nero", 2.0)
    # il collo alla coreana, chiuso
    co = q.forma((62.6, 119.6), (64, 127), (69, 133.4), (77, 137), (88, 138.4), (99, 136), (105, 129), (107, 119), (110.4, 122.6), (111, 131.4), (105.6, 141.4), (97, 146.6), (87, 148), (75, 146.4), (65, 141), (59.4, 131.6), (59, 123))
    q.ombra_di(co, -1.0, 2.2, 0.9, 2.2, "stoffa"), stoffa(q, co, "stoffa", q.gonfia(co, 5, 4.4, 0.9), 1.4, 4.8, giro=0.3)
    q.tocca(-2.0 * sfuma(q.forma((58, 112), (112, 112), (107, 127), (90, 136), (70, 132), dritta=True), 1.4), "stoffa", co)
    q.tratto([(61, 131.6), (66.4, 139.4), (75.6, 144.2), (87, 145.6), (97, 144.2), (104.6, 139.4), (109.4, 131)], 1.4, "bordo", 3.4, su="stoffa")
    q.tratto([(102, 132.6), (104, 137.4), (104.6, 141.6)], 1.2, "stoffa", 0.8, sfila=(0.1, 0.1)), bottone(q, 99.6, 140.4, 1.9, "stoffa", 2.4, 7.0)
    # il taschino: il pettine e le forbici buone
    k = q.forma((27.6, 160), (26.2, 137.6), (32.6, 137), (34, 160), dritta=True)
    q.ombra_di(k, -1.0, 1.6, 0.7, 1.8, "stoffa"), q.posa(k, "corno", 2.2 + 0.5 * (x - 28))
    for i in range(12):
        q.posa(rettangolo(q, 30, 139 + i * 2, 34.4, 140 + i * 2) & k, "stoffa", 2.0)
    q.tratto([(27.6, 139), (28.8, 158)], 1.0, "corno", 5.6, su="corno")
    for a, b, h in ((41.4, 137.4, 0.30), (52.0, 137.0, -0.30)):          # anelli smaltati di nero, lame d'acciaio
        f_ = [(a + (46.6 - a) * 0.28, 142), (46.4 + (46.6 - a) * 0.10, 148), (46.6 + (46.6 - a) * 0.5, 158)]
        q.tratto(f_, 3.4, "nero", 1.0), q.tratto([(m_ + 0.3, n_) for m_, n_ in f_], 1.8, "metallo", 3.4 + 1.4 * (a > 46))
        an = q.tondo(a, b, 4.9, 5.9, h) & ~q.tondo(a, b, 2.9, 3.9, h)
        q.ombra_di(an, -1.0, 1.6, 0.6, 1.8, "stoffa"), q.posa(an, "nero", 1.2 + 0.34 * (x - a) - 0.16 * (y - b))
    q.posa(q.tondo(46.6, 148.6, 1.5), "metallo", 5.6)
    pezza(q, "stoffa", 1.0, 5.0, (22.6, 152.6), (56, 151), (57.6, 176), (23, 176), orlo=0.8, ombra=2.4), q.tratto([(23.4, 154.8), (56, 153.2)], 1.3, "bordo", 3.0, su="stoffa")
    return m


def bill_dietro(q, p):
    q.posa(q.forma((52, 48), (49.6, 62), (50, 76), (53, 86), (60, 86), (62, 54)), "capelli", 1.8)


def segno_occhiali(q, p, u):
    """Una settimana di cantiere al sole con gli occhiali su: il viso è cotto, il contorno degli occhi no."""
    x, y = q.x, q.y
    k = q.forma((58.6, 70), (66, 68.6), (78, 69.4), (85.4, 72.4), (90, 72.8), (94, 71.8), (102, 68.6), (111, 68.4), (117, 70), (116, 80), (112, 87.4), (103, 89.4), (95.6, 86), (92, 78.6), (88, 78.6), (84, 86.6), (74, 90.4), (64, 87.6), (59, 80))
    k = k | q.forma((48, 74), (60, 71.4), (60, 75.4), (48, 78), dritta=True)
    a = sfuma(k & q.viso, 0.45)
    q.tocca(2.1 * a + 0.5 * a * (x < 90), "pelle", q.viso)
    q.tocca(-0.9 * campana(np.hypot((x - 94) / 6, (y - 95) / 5)) - 0.8 * campana(np.hypot((x - 88) / 26, (y - 60) / 5)), "pelle", q.viso & ~k)          # naso e fronte, i primi a scottarsi
    r = np.random.default_rng(301)
    for a_, b_ in ((91, 90), (95.6, 93), (88.6, 94.6), (97, 97)):          # si spella
        q.tratto([(a_, b_), (a_ + r.uniform(1, 2.4), b_ + r.uniform(-0.6, 0.8))], 1.0, "pelle", p["chiaro"] + 0.6, su="pelle", sfila=(0.2, 0.4))


def bill_davanti(q, p):
    x, y = q.x, q.y
    L = np.clip(fascia(q, [(50, 48), (60, 30), (82, 19), (104, 21), (117, 38)], 3.0), 0, 1)
    for k, g_, n, w, t in ((q.forma((56.6, 80), (52.4, 68), (49.6, 54), (51, 40), (57, 31), (64, 27), (66, 36), (63.6, 46), (62.4, 58), (60.8, 68), (59, 78)), [[(57, 79), (52.6, 64), (52, 49), (58, 33)], [(61, 66), (60.6, 54), (62, 42), (65, 29)]], 12, 3.4, 3.0), (q.forma((114.2, 68), (113.6, 57), (112, 44), (108, 31), (112.6, 30), (117.6, 40), (119, 53), (117.2, 66)), [[(115.4, 67), (116, 54), (114, 42), (110, 31)], [(118, 62), (118.4, 52), (116.6, 40), (112.4, 31)]], 7, 2.8, 4.4)):
        ombra_capelli(q, k, 1.2), q.posa(k, "capelli", 2.0), q.chioma(g_, n, w, "capelli", t, seme=302, lustro=L, forza=2.4, disordine=0.4, riga=0.6, punta=0.3)
    for pt, w, t in (([(70, 60.6), (82, 59), (96, 59.6), (107, 59.4)], 1.4, 1.3), ([(73, 65), (84, 63.8), (92, 64.4)], 1.2, 1.0), ([(77.4, 98.6), (73, 104), (73.4, 110)], 1.8, 1.3), ([(104.6, 97.4), (109, 102.6), (108.8, 108)], 1.8, 1.6), ([(63.6, 79.4), (59.6, 78.6), (56.8, 79.4)], 1.3, 2.2), ([(63.6, 82), (60, 83.4), (57.4, 86)], 1.3, 2.2), ([(64.4, 84.8), (61.6, 87.6), (60, 91)], 1.2, 1.8), ([(112.4, 79.6), (115, 79.4)], 1.2, 2.0), ([(112, 82.4), (114.8, 84.4)], 1.2, 2.0), ([(67, 88.4), (74, 90.6), (81, 88.8)], 1.3, 1.4), ([(98.6, 87.8), (104.4, 89.6), (110, 87.4)], 1.3, 1.3)):          # il sole, e trent'anni di sorrisi a cottimo
        solco(q, pt, w, t)
    q.tocca(0.9 * campana(np.hypot((x - 101) / 9, (y - 25) / 4)), "pelle", q.viso)          # la testa che riluce fra un capello e l'altro
    r = np.random.default_rng(303)
    for i in range(34):          # quelli che restano: radi, corti, spazzolati in su
        a = r.random()
        x0 = 68 + 40 * a
        y0 = 33 - 7.5 * (1 - (2 * a - 1) ** 2) + 5.0 * campana((x0 - 90) / 6)
        c_ = 17.4 + 0.012 * (x0 - 88) ** 2
        l = min(r.uniform(6, 10), y0 - c_ + 3)
        q.ciocca([(x0, y0), (x0 + 0.9, y0 - l * 0.55), (x0 + 2.4, y0 - l)], r.uniform(1.3, 2.1), "capelli", 2.6 + 1.6 * a + r.normal(0, 0.5), rilievo=1.4, lustro=L, forza=2.4, radice=0.3, punta=0.6)
    # gli occhiali da sole, su: dentro c'è il cielo di mezzogiorno
    q.tratto([(60, 45), (54.6, 49), (51, 57), (50.6, 66)], 3.2, "corno", 1.4), q.tratto([(60, 44), (54.8, 48), (51.4, 56)], 1.0, "corno", 4.4, su="corno"), q.tratto([(116, 42), (118.4, 46), (119, 52)], 2.6, "corno", 2.4)
    for s, (x0, x1), b in ((-1, (58.4, 87.4), 44.4), (1, (91.6, 118.4), 42.6)):
        w, c0 = x1 - x0, (x0 + x1) / 2
        def lente(d):
            pt = [(x0 + d, b - 7.4 + d), (c0, b - 9.6 + d), (x1 - d, b - 8.0 + d), (x1 - d - 0.6, b + 0.6), (x1 - w * 0.16 - d * 0.5, b + 8.4 - d), (c0, b + 10.2 - d), (x0 + w * 0.18 + d * 0.5, b + 8.0 - d), (x0 + d + 0.8, b + 0.4)]
            return q.forma(*pt)
        f, d = lente(0), lente(2.4)
        q.ombra_di(f, -1.0, 3.0, 1.0, 2.6, ("pelle", "capelli"))
        q.posa(f, "corno", 1.6 + 0.10 * (x - x0) - 0.10 * (y - b) + 0.9 * np.sin(x * 0.8 + y * 0.5)), q.tratto([(x0 + 2, b - 7.0), (c0, b - 8.8), (x1 - 2, b - 7.6)], 1.0, "corno", 5.4, su="corno", sfila=(0.2, 0.2))
        q.posa(d, "lente", 0.6 + 0.30 * (y - b + 8)), q.posa(d & (np.abs((x - c0) + (y - b) * 0.9 + 3.4) < 1.7), "bianco", 6.4), q.posa(d & (np.abs((x - c0) + (y - b) * 0.9 - 0.8) < 0.6), "bianco", 5.0)
        q.posa(q.tondo(x1 - 2.4 if s > 0 else x0 + 2.4, b - 6.2, 0.9), "metallo", 6.0)
    q.tratto([(86.4, 41.6), (89.6, 39.8), (92.8, 41)], 3.0, "corno", 2.4), q.tratto([(87, 40.4), (89.6, 39), (92.4, 40)], 0.9, "corno", 5.4)


def ibischi(q, m, seme, quanti=9, passo=17.0):
    """La stampa delle Hawaii: foglie a pettine sotto, fiori larghi una mano sopra."""
    x, y = q.x, q.y
    r = np.random.default_rng(seme)
    lum = np.clip(q.t, 0, 7)
    posti = []
    for i in range(11):
        for j in range(4):
            posti.append((-6 + i * passo + (j % 2) * passo / 2 + r.uniform(-2, 2), 124 + j * 13 + r.uniform(-1.6, 1.6), r.uniform(0, 2 * pi)))
    for a, b, h in posti:          # le foglie
        for v in (0, 2.2):
            u_, w_ = (x - a) * cos(h + v) + (y - b) * sin(h + v), -(x - a) * sin(h + v) + (y - b) * cos(h + v)
            k = m & (u_ > 0) & (u_ < 12.5) & (np.abs(w_) < 3.3 * np.clip(np.sin(u_ * pi / 12.5), 0, 1) ** 0.8)
            q.posa(k, "foglia", 0.6 + lum * 0.80), q.posa(k & ((np.abs(w_) < 0.45) | (np.mod(u_ - np.abs(w_) * 0.8, 3.2) < 0.8)), "foglia", lum * 0.45 - 0.2)
    for a, b, h in posti:          # i fiori
        d, an = np.hypot(x - a, y - b), np.arctan2(y - b, x - a) - h
        pet = 5.9 * (0.62 + 0.38 * np.abs(np.cos(an * 2.5)) ** 0.6)
        k = m & (d < pet)
        q.posa(k, "fiore", 1.0 + lum * 0.86 - 0.9 * campana(d / 2.2)), q.posa(k & (np.abs(np.cos(an * 2.5)) < 0.16) & (d > 1.4), "fiore", lum * 0.55), q.posa(k & (d < 1.7), "rosso", 0.6 + lum * 0.62)
        q.posa(m & q.tondo(a + 3.0 * cos(h + 0.6), b + 3.0 * sin(h + 0.6), 0.85), "oro", 1.6 + lum * 0.7), q.tratto([(a, b), (a + 3.0 * cos(h + 0.6), b + 3.0 * sin(h + 0.6))], 0.8, "oro", 3.6, su=("fiore", "rosso"))


def hawaiana(q, p):
    m = camicia_aperta(q, dict(p, apre=158))
    s_ = q.nomi.index("stoffa")
    collo_ = [q.forma((cx - s * 1, 120), (cx + s * 8, 125), (cx + s * 17, 138), (cx + s * 11, 152.6), (cx - s * 4, 146), (cx - s * 13, 148), (cx - s * 7, 132), dritta=True) for s, cx in ((-1, 63), (1, 107.6))]
    colli = collo_[0] | collo_[1]
    ibischi(q, (q.m == s_) & ~colli, 304), ibischi(q, (q.m == s_) & colli, 305)
    for s, cx in ((-1, 63), (1, 107.6)):          # il bordo del colletto torna in vista, sopra i fiori
        q.tratto([(cx + s * 8, 125.4), (cx + s * 16.6, 138), (cx + s * 10.8, 152), (cx - s * 4, 145.6), (cx - s * 12.4, 147.4)], 1.1, "stoffa", 0.4 if s < 0 else 5.6, sfila=(0.1, 0.2))
    for i in np.linspace(0, 1, 30):          # la catenina, con una pinna d'oro
        q.posa(q.tondo(68 + 37 * i, 131 + 18 * (1 - (2 * i - 1) ** 2) ** 0.8, 0.7), "oro", 2.6 + 3.0 * i)
    q.posa(q.forma((85.4, 149), (88.4, 149), (90.4, 156), (86.6, 154.6), (83.6, 156), dritta=True), "oro", 4.8)
    return m


def charlie_dietro(q, p):
    q.posa(q.forma((53, 46), (46.4, 58), (44.6, 72), (47, 86), (52, 95), (60, 94), (64, 60), (108, 50), (113, 80), (119, 84), (123.6, 72), (122, 54), (110, 38)), "capelli", 0.8)
    L = lustro_onde(q, 11.0)
    onde(q, [[(58, 48), (49, 62), (48, 78), (52, 95)], [(62, 54), (55, 70), (55, 84), (59, 95)]], 11, 5.2, 2.9, 311, L, 1.8, 11.0), onde(q, [[(112, 48), (117, 60), (116.6, 72), (118, 84)], [(116, 44), (122, 56), (121.6, 70), (121, 80)]], 7, 4.8, 3.4, 312, L, 1.8, 11.0)


def charlie_davanti(q, p):
    x, y = q.x, q.y
    L = lustro_onde(q, 11.0, 3)
    for m in (q.forma((60, 48), (50, 56), (46.4, 70), (49, 83), (54.6, 88), (58.4, 80), (59.6, 68), (64, 60), (70, 52)), q.forma((108, 48), (113.6, 58), (115, 70), (116.8, 79), (121.6, 74), (122.6, 60), (118, 48))):
        ombra_capelli(q, m, 1.6), q.posa(m, "capelli", 1.8)
    onde(q, [[(64, 48), (52, 58), (48.6, 72), (53, 87)], [(68, 50), (59, 60), (55.6, 72), (57, 84)], [(74, 50), (66, 57), (60.6, 65), (59.6, 74)]], 14, 5.0, 3.7, 313, L, 1.8, 11.0, disordine=0.8), onde(q, [[(108, 48), (114, 57), (115.6, 67), (117, 78)], [(114, 46), (121, 56), (121.6, 66), (119.6, 77)]], 8, 4.6, 4.2, 314, L, 0.9, 11.0, disordine=0.7)
    # il berretto dell'azienda: la molla del piatto l'ha tolta lei il primo giorno, e la stoffa ricade
    def g(*pt, h=-0.075):          # storto quanto basta
        return [(90 + (a - 90) * cos(h) - (b - 58) * sin(h), 58 + (a - 90) * sin(h) + (b - 58) * cos(h)) for a, b in pt]
    piatto = q.forma(*g((37, 41), (36.6, 30), (45, 19.6), (60, 11.6), (80, 7), (99, 8.4), (113, 14.6), (124, 25), (130.6, 38), (128, 46), (118, 44), (104, 38.6), (84, 37), (64, 40.6), (52, 47.6), (42, 49)))
    z = q.gonfia(piatto, 15, 13, 1.6)
    for a, b, d, e, h in ((54, 29, 2.2, 13, 0.75), (67, 24, 2.0, 12, 0.45), (106, 23, 2.0, 12, -0.55), (118, 32, 2.2, 11, -0.8), (86, 25, 2.2, 10, 0.05), (44, 38, 1.8, 8, 0.4)):
        k_, s_ = cos(h), sin(h)
        z += 1.9 * campana(np.hypot(((x - a) * k_ + (y - b) * s_) / d, ((y - b) * k_ - (x - a) * s_) / e))
    stoffa(q, piatto, "berretto", z, 0.6, 5.2, giro=0.3), q.tocca(0.3 * nd_grana(np.random.default_rng(315), q), "berretto")
    q.tratto(g((38.6, 38), (46, 27), (61, 17.4), (82, 12.4), (101, 14), (115, 21.6), (127.6, 38)), 1.0, "berretto", 0.6, su="berretto", sfila=(0.2, 0.2))
    banda = q.forma(*g((50, 46), (64, 39.6), (84, 36), (104, 37.6), (119, 43), (120, 54), (104, 49), (84, 47.6), (66, 50.6), (52, 57)))
    ombra_capelli(q, banda, 2.4), stoffa(q, banda, "berretto", q.gonfia(banda, 6, 4, 1.0), 0.0, 3.8, giro=0.3)
    for d, t in ((0.8, 4.2), (7.4, 3.4)):
        q.tratto(g((50.6, 46 + d), (65, 39.8 + d), (84, 36.4 + d), (104, 38 + d), (119.4, 43.4 + d)), 1.3, "oro", t, sfila=(0.05, 0.05))
    vis = q.forma(*g((50, 57), (57, 51.4), (72, 47.6), (88, 46), (106, 47.6), (119.4, 52.4), (122.6, 60), (113, 61.6), (98, 58.4), (82, 58.6), (66, 62), (54, 65.4)))
    ombra_capelli(q, vis, 3.2), q.tocca(-1.5 * sfuma(np.roll(vis, 5 * K, 0), 1.7), ("pelle", "peli"))
    stoffa(q, vis, "nero", q.gonfia(vis, 6, 5, 1.0), 0.4, 2.8, lucido=3.0, quanto=12, giro=0.3), q.tratto(g((58, 56.6), (74, 53), (92, 51.6), (108, 53), (117, 56.4)), 1.2, "nero", 4.8, su="nero", sfila=(0.4, 0.4))
    # la placca: una ruota con le ali, e il numero del deposito
    s_ = q.tondo(85, 28.6, 8.2, 7.0)
    q.ombra_di(s_, -1.0, 1.8, 0.8, 2.0, "berretto"), q.posa(s_, "oro", 1.8 + 0.16 * (x - 77) - 0.12 * (y - 28)), q.posa(q.tondo(85, 28.6, 6.4, 5.2), "berretto", 0.6), q.posa(q.tondo(85, 28.6, 4.0) & ~q.tondo(85, 28.6, 2.6), "oro", 5.2), q.posa(rettangolo(q, 80.4, 28, 89.6, 29.2) | rettangolo(q, 84.4, 25, 85.6, 32), "oro", 5.2), q.posa(q.tondo(85, 28.6, 1.4), "rosso", 3.0)
    # il grasso: la mano è passata dallo zigomo senza farci caso
    striscia(q, [(62, 93.6), (67, 97.4), (75, 99.4)], 5.6, 2.3), striscia(q, [(63.6, 99), (68, 101.8), (73, 102.6)], 3.6, 1.9), macchia(q, 66, 95, 3.0, 1.0, "pelle", 316)
    solco(q, [(108.4, 100), (110.4, 104.4), (109.4, 109)], 1.7, 1.8)          # la fossetta di chi la sa lunga


def occhiali_spessi(q, p, u):
    """Fondi di bottiglia: l'orlo del vetro fa tre cerchi, e dietro gli occhi sembrano più grandi."""
    x, y = q.x, q.y
    for s, (x0, x1) in ((-1, (58.4, 87.2)), (1, (92.0, 117.6))):
        w, c0 = x1 - x0, (x0 + x1) / 2
        def lente(d):
            return q.forma((x0 + d, 73 + d * 0.6), (x0 + w * 0.22, 68.6 + d), (c0, 67.6 + d), (x1 - w * 0.22, 68.4 + d), (x1 - d, 73 + d * 0.6), (x1 - d * 1.05, 82.6), (x1 - w * 0.2, 91 - d), (c0, 92.6 - d), (x0 + w * 0.2, 91 - d), (x0 + d * 1.05, 82.6))
        f, d1, d2, d3 = lente(0), lente(2.6), lente(3.9), lente(5.0)
        q.ombra_di(f & ~d1, -1.2, 2.6, 0.8, 2.0, ("pelle", "bianco", "capelli"))
        q.tocca(0.7, "pelle", d1), q.tocca(1.7, ("pelle",), d1 & ~d2), q.tocca(-0.9, ("pelle",), d2 & ~d3)
        q.posa(f & ~d1, "montatura", 1.6 + 0.09 * (x - x0) - 0.05 * (y - 80)), q.tratto([(x0 + 2.4, 71.8), (x0 + w * 0.24, 69.4), (c0, 68.4), (x1 - w * 0.24, 69.2), (x1 - 2.4, 71.8)], 1.0, "montatura", 5.6, su="montatura", sfila=(0.15, 0.15))
        q.tocca(2.0, ("pelle", "bianco", "iride"), d2 & (np.abs((x - x0) + (y - 74) * 0.8 - w * 0.95) < 1.2)), q.tocca(1.2, ("pelle", "bianco"), d2 & (np.abs((x - x0) + (y - 74) * 0.8 - w * 1.08) < 0.55))
        q.posa(q.tondo(x1 - 2.4 if s > 0 else x0 + 2.2, 74, 1.0), "metallo", 6.0)
    q.tratto([(86, 77), (89.6, 74.6), (93, 76.6)], 3.0, "montatura", 2.4), q.tratto([(86.6, 75.8), (89.6, 73.8), (92.6, 75.4)], 1.0, "montatura", 5.6), q.tratto([(59.6, 74.4), (54, 75.6), (48.4, 78.4)], 3.0, "montatura", 1.2), q.tratto([(59.6, 73.4), (54, 74.6), (48.4, 77.4)], 1.0, "montatura", 4.4)


def tuta_charlie(q, p):
    """La tuta grigia del deposito: cerniera fino in gola, le cuciture triple, la torcia ad angolo nel taschino, accesa."""
    x, y = q.x, q.y
    m = camicia_aperta(q, dict(p, maglietta=True, apre=148))
    z = [(88, 149), (87.4, 174)]
    q.tratto(z, 4.6, "stoffa", 0.8), q.tratto(z, 2.0, "metallo", 1.8)
    for i in range(9):
        q.posa(rettangolo(q, 87 - (i % 2), 149 + i * 1.8, 89 - (i % 2), 149.9 + i * 1.8), "metallo", 5.4)
    q.posa(q.tondo(88, 152.6, 2.8, 3.0) & ~q.tondo(88, 152.8, 1.5, 1.7), "metallo", 4.6)
    for s, cx in ((-1, 62), (1, 108)):
        for d in (0, 2.6):
            cucitura(q, [(cx + s * 16, 131.6 + d), (cx + s * 34, 139 + d), (cx + s * 52, 145 + d)], "stoffa", 6.0 + 0.6 * (s > 0))
    macchia(q, 18, 152, 5.0, 1.6, "stoffa", 317), macchia(q, 146, 146, 3.4, 1.4, "stoffa", 318)
    c_ = q.forma((31, 178), (31, 143), (43, 142), (43.6, 178), dritta=True)          # la torcia: manico nero, testa girata verso chi guarda
    q.ombra_di(c_, -1.4, 2.0, 0.9, 2.4), stoffa(q, c_, "gomma", q.gonfia(c_, 5, 5, 0.6), 0.8, 4.6, lucido=1.6)
    for b in (149.4, 151.6, 153.8):
        q.tratto([(31, b + 0.4), (43.4, b - 0.4)], 0.9, "gomma", 0.4, su="gomma")
    q.posa(rettangolo(q, 40.4, 147.6, 42.4, 157), "metallo", 5.0)          # la molletta
    q.tocca(1.6 * campana(np.hypot(x - 36.6, y - 137) / 13), ("stoffa", "gomma"))
    t_ = q.tondo(36.6, 137, 9.6)
    q.ombra_di(t_, -1.4, 2.2, 0.9, 2.4), q.posa(t_, "gomma", 0.8 + 0.20 * (x - 30) - 0.14 * (y - 137)), q.posa(q.tondo(36.6, 137, 7.0), "metallo", 2.0 + 0.36 * (x - 34) + 0.26 * (y - 137)), q.posa(q.tondo(36.6, 137, 5.9), "oro", 6.6 - 0.10 * np.hypot(x - 37, y - 136.6) ** 1.5), q.posa(q.tondo(36.8, 136.6, 2.8), "bianco", 7.0)
    pezza(q, "stoffa", 1.4, 4.4, (22, 157), (52, 155.6), (53.4, 178), (22.4, 178), orlo=0.8, ombra=2.0), cucitura(q, [(23.4, 159.6), (51.6, 158.2)], "stoffa", 6.4)
    return m


def nome_charlie(q, p):
    targhetta(q, "CHARLIE", 131, 155, "berretto", 1.0, "oro", 6.0, 4, 13)
    k = rettangolo(q, 106, 148, 156, 162) & (q.m == q.nomi.index("berretto"))
    q.posa(k & ~(np.roll(k, K, 0) & np.roll(k, -K, 0) & np.roll(k, K, 1) & np.roll(k, -K, 1)), "oro", 3.4)


def lawrence_dietro(q, p):
    q.posa(q.forma((52, 44), (49, 60), (50, 76), (54, 86), (60, 86), (62, 50)), "capelli", 1.4)
    q.chioma([[(53, 48), (50.6, 62), (54, 84)], [(60, 54), (56, 68), (59, 85)]], 8, 3.6, "capelli", 2.2, seme=321, disordine=0.1, rilievo=1.6)


def lawrence_davanti(q, p):
    L = np.clip(fascia(q, [(52, 44), (64, 27), (84, 17.6), (106, 20), (120, 36)], 3.2) + 0.7 * fascia(q, [(72, 38), (88, 32), (104, 34), (114, 44)], 2.0), 0, 1)
    m = q.forma((57, 79), (52.4, 66), (49.6, 50), (53, 34), (63, 22), (80, 14.6), (99, 14.4), (113, 21), (120.4, 33), (120.4, 46), (117.8, 58), (115.4, 66), (114, 58), (112.4, 50), (107, 50), (99, 47.4), (90, 43.6), (80, 41), (71, 41.6), (65.4, 48), (62, 58), (60, 75))
    ombra_capelli(q, m, 2.4)
    q.posa(m, "capelli", 2.0)
    q.chioma([[(69, 41), (57, 43), (51.6, 56), (56.6, 78)], [(71, 44), (64, 50), (60, 61), (59.4, 76)]], 11, 3.6, "capelli", 2.8, seme=322, lustro=L, forza=2.6, disordine=0.12, riga=0.8)
    # l'onda di lato: parte dalla riga, sale, gira e finisce dove deve finire
    q.chioma([[(69, 40), (60.6, 33.6), (70, 21), (90, 16.4), (109, 20.4), (119, 37), (116.6, 63)], [(71, 40.4), (69, 32), (82, 23.4), (100, 23), (112.6, 31.6), (117.4, 44), (115.6, 61)], [(74, 40.6), (80, 31), (94, 27.6), (106, 32), (114, 42), (114.8, 56)], [(78, 40.6), (88, 36.8), (98, 38.4), (106, 43), (111.6, 50)]], 34, 4.2, "capelli", 3.1, seme=323, lustro=L, forza=4.0, disordine=0.15, riga=0.9, punta=0.18, radice=0.08, ordine="fila")
    q.tratto([(70, 43), (62.6, 35), (64.6, 24)], 1.3, "capelli", 0.2, su="capelli", sfila=(0.05, 0.5)), q.tratto([(69.2, 43.6), (64, 37.6), (63.4, 31)], 0.9, "pelle", p["chiaro"] - 2.0, su="capelli", sfila=(0.1, 0.6))


def maglione_tennis(q, p):
    """Lana bianca a trecce, lo scollo a V con la riga blu e la riga rossa del club; la pelle di daino è per chi tocca."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.3, 5.2, pieghe=((20, 150, 3, 14, -0.55, 1.9), (150, 150, 3, 14, 0.55, 1.5), (52, 142, 2.4, 9, -0.9, 1.4), (120, 141, 2.4, 9, 0.9, 1.1)), larga=p.get("larga", 0))
    d = np.abs(x - 87)
    yy = y - 0.34 * d
    for i in range(5):          # le trecce: due capi che si scavalcano
        u_ = d + (y - 126) * 0.12 - (26 + i * 14.5)
        f = yy * 2 * pi / 13 + i * 1.7
        a, b = 2.6 * np.sin(f), -2.6 * np.sin(f)
        k = m & (np.abs(u_) < 5.2)
        sopra_, sotto_ = np.where(np.cos(f) > 0, a, b), np.where(np.cos(f) > 0, b, a)
        q.tocca(np.maximum(1.5 * campana((u_ - sopra_) / 1.5), 0.6 * campana((u_ - sotto_) / 1.4)) - 1.3 * campana((np.abs(u_ - sopra_) - 2.4) / 0.7) * (np.abs(a - b) < 4.4) - 0.7, "stoffa", k)
        q.tocca(-1.8, "stoffa", m & (np.abs(np.abs(u_) - 5.8) < 0.65)), q.tocca(0.6 * np.sign(np.sin(yy * pi)), "stoffa", m & (np.abs(u_) > 6.4) & (np.abs(u_) < 8.2))
    # la camicia, dentro la V
    v = q.forma((67, 121), (107.4, 120), (103, 138), (88, 171), (71, 138), dritta=True)
    q.posa(v, "maglia", 3.4 + 0.05 * (x - 84)), q.tocca(-1.7 * sfuma(q.forma((58, 116), (112, 116), (106, 131), (90, 139), (70, 134), dritta=True), 1.2), "maglia")
    pelle_da(q, (60, 106), (66, 124), (76, 136), (87.6, 147), (98, 135), (105.6, 123), (112, 106))
    q.tratto([(88, 147), (87.6, 171)], 1.0, "maglia", 1.4, su="maglia"), q.tratto([(92.6, 146), (92, 171)], 0.9, "maglia", 2.4, su="maglia"), bottone(q, 90, 156, 1.4, "bianco", 3.4, 7.0)
    for s, x0 in ((-1, 65), (1, 106.4)):
        pezza(q, "maglia", 1.8 + 1.0 * (s > 0), 4.2, (x0 - s * 1, 119.6), (x0 + s * 1.4, 125), (x0 + s * 0.6, 137), (x0 - s * 7, 151.6), (x0 - s * 18, 144), (x0 - s * 9, 132), raggio=2.2, alto=2.0, orlo=1.0)
        q.posa(q.tondo(x0 - s * 6, 148.2, 0.8), "bianco", 6.6)
    for s in (-1, 1):          # il bordo a coste
        pt = [(87.2 + s * 21.6, 121.6), (87.2 + s * 21.8, 131), (87.2 + s * 13.6, 151), (87.4 - s * 1.0, 177)]
        fin, k, u, t, _ = q.nastro(pt, 6.6)
        mm = np.zeros_like(m)
        mm[fin] = k
        q.ombra_di(mm, -0.8, 1.8, 0.8, 1.8, ("stoffa", "maglia"))
        giu = -u * s          # da fuori (-1) a dentro (+1)
        tono = 3.8 + 1.0 * (s > 0) + 1.5 * np.sqrt(np.clip(1 - u * u, 0, 1)) + 0.9 * np.sign(np.sin((t * 62) * pi))
        for a, b, mat, e in ((-1, 1, "stoffa", 0.0), (-0.42, 0.04, "blu", -2.0), (0.24, 0.62, "rosso", -2.4)):
            z = k & (giu >= a) & (giu <= b)
            q.m[fin][z], q.t[fin][z] = q.nomi.index(mat), (tono + e)[z]
    # la pelle scamosciata, piegata sulla spalla
    sotto_ = q.forma((121, 137), (118.6, 146), (117.6, 156), (119, 163), (126, 159), (130, 150))
    st = q.forma((123, 134), (131, 131), (143, 133.6), (154, 139.4), (161, 146), (163, 156), (162.6, 168), (146, 172), (129, 171), (126.6, 162), (127, 152), (123.4, 144))
    q.ombra_di(st | sotto_, -2.0, 2.6, 1.4, 3.0, ("stoffa", "blu", "rosso", "maglia"))
    q.posa(sotto_, "daino", 1.8 + 0.10 * (x - 118)), q.ombra_di(st, -1.4, 1.0, 0.8, 1.6, "daino")          # piegata in due: il lembo di sotto esce
    z = q.gonfia(st, 6, 5, 1.0)
    for a, b, d, e, h, o in ((133, 153, 2.6, 17, 0.10, 1.7), (143.6, 158, 3.4, 18, -0.02, 2.2), (155, 158, 2.4, 13, -0.10, 1.6), (138, 142, 2.0, 8, 0.7, 0.9)):          # il peso la tira giù in tre pieghe
        k_, s_ = cos(h), sin(h)
        z += o * campana(np.hypot(((x - a) * k_ + (y - b) * s_) / d, ((y - b) * k_ - (x - a) * s_) / e))
    s_, _ = q.luce(z, giro=0.35)
    q.posa(st, "daino", 0.2 + 5.0 * s_ - 1.3 * campana((x - 138.4 + 0.06 * (y - 150)) / 1.5) * (y > 142) - 1.5 * campana((x - 150.4 + 0.02 * (y - 150)) / 1.7) * (y > 146))
    q.tratto([(124, 135.4), (131, 132.4), (143, 135), (153.6, 140.8), (160, 147)], 1.0, "daino", 6.6, su="daino", sfila=(0.2, 0.3)), q.tratto([(123.6, 144), (127.4, 152), (127.2, 162), (129.4, 170)], 1.0, "daino", 6.0, su="daino", sfila=(0.2, 0.1))
    macchia(q, 148, 150, 3.0, 1.2, "daino", 324)          # cera, di quella buona
    return m


def johnny_dietro(q, p):
    m = q.forma((50, 30), (36, 44), (33.6, 62), (38, 80), (47, 92), (56, 96), (64, 88), (66, 50), (108, 46), (112, 84), (119, 88), (130, 78), (136, 62), (134, 44), (122, 28))
    crespi(q, m, 0.3, 2.8, 331, 420, 14, 12, 1.6)


def johnny_davanti(q, p):
    m = q.forma((57.6, 84), (52, 84), (42.4, 76), (35.4, 62), (33, 45), (37, 28), (48, 13.6), (65, 5), (86, 2), (107, 4.4), (123.6, 13), (134.6, 28), (138, 45), (135, 62), (127, 75.6), (119, 81), (116.6, 76), (115.2, 66), (113.6, 57), (109.6, 48), (101, 43.4), (88, 42), (75, 43.6), (66.4, 49), (62.4, 58), (60.8, 70), (59.4, 82))
    ombra_capelli(q, m, 1.8)
    r = np.random.default_rng(332)
    m = crespi(q, m, 0.4, 1.6, 333, 300, 26, 26, 1.7)
    tutta = q.forma((57, 90), (42.4, 76), (35.4, 62), (33, 45), (37, 28), (48, 13.6), (65, 5), (86, 2), (107, 4.4), (123.6, 13), (134.6, 28), (138, 45), (135, 62), (127, 75.6), (117, 90))
    s, _ = q.luce(q.gonfia(tutta, 40, 36, 3.0), giro=0.2)          # una palla sola: la luce la tornisce, il viso ci sta dentro
    s = np.clip(s - 0.35 * sfuma(q.viso, 3.0), 0, 1)
    q.t[m] = (0.2 + 4.7 * s ** 1.5)[m]
    yy, xx = np.nonzero(m)
    for i in r.choice(len(yy), 1300, replace=False):          # il pettine largo l'ha gonfiata: mille ricci piccoli
        a, b, h = xx[i] / K, yy[i] / K, r.uniform(0, 2 * pi)
        q.tratto([(a + 1.5 * cos(h + j * 0.9), b + 1.5 * sin(h + j * 0.9)) for j in range(4)], 1.0, "capelli", 0.2 + 4.7 * float(s[yy[i], xx[i]]) ** 1.5 + r.uniform(-1.0, 1.5), su="capelli")
    for k in (q.forma((57.4, 80), (55, 90), (57, 101), (61, 102), (61.6, 92), (60.6, 78)), q.forma((115.4, 72), (115.6, 84), (113.6, 95), (112, 90), (113.6, 80), (113.6, 70))):          # basette dritte
        crespi(q, k, 0.2, 1.5, 334, 60, 4, 3, 1.0, False)


def pizzetto(q, p, u):
    """Una linea di baffi che va in su con il sorriso e il quadratino sotto il labbro, rifiniti con il rasoio."""
    d = {"ride": -1.8, "parla": -1.8, "storto": 0.6}.get(u, 0)
    e = {"ride": 7.0, "parla": 3.6}.get(u, 0)
    g = p["lungo"]
    r = np.random.default_rng(335)
    for s, cx in ((-1, 90.6), (1, 92.4)):
        l = 12.6 - (s > 0)
        k = q.forma((cx, 102.6 + d), (cx + s * l * 0.5, 101.8 + d), (cx + s * l, 104.2 + d * 1.6), (cx + s * l * 0.97, 105.6 + d * 1.6), (cx + s * l * 0.5, 103.8 + d), (cx, 104.6 + d))
        q.posa(k, "capelli", 0.8 + 0.8 * (s > 0))
        for _ in range(16):
            a, b = cx + s * l * r.random(), 101.8 + d + 3.4 * r.random()
            q.tratto([(a, b), (a + s * 1.0, b + 1.0)], 0.8, "capelli", r.uniform(1.4, 3.2), su="capelli")
    if u != "ride":
        y0 = 117.4 + e * 0.5 + 0.4 * g
        q.posa(q.forma((87.4, y0), (91.4, y0 + 0.6), (95.6, y0 - 0.2), (94.4, y0 + 2.6), (91.4, y0 + 4.6), (88.6, y0 + 2.8)), "capelli", 1.2 + 0.10 * (q.x - 90))


def sharkskin(q):
    """Due fili di colore diverso, petrolio nella trama e malva nell'ordito: da vicino è una scacchiera, da lontano cambia colore."""
    k = q.m == q.nomi.index("stoffa")
    q.tocca(0.7 * np.clip(q.t - 4.0, 0, 1.4), "stoffa")          # la piega che batte la luce
    q.posa(k & ((q.x.astype(int) + q.y.astype(int)) % 2 == 0), "riflesso", q.t * 0.96 + 0.1)


def completo_johnny(q, p):
    x, y = q.x, q.y
    m = completo(q, p)
    for i in range(6):          # la cravatta: righe d'argento di sbieco
        q.tratto([(80, 152 + i * 6.4), (96, 147.6 + i * 6.4)], 1.0, "cravatta", 5.0, su="cravatta")
    # le cuffie, giù dalle orecchie fra un disco e l'altro
    for s, pt in ((-1, [(50, 137), (50.6, 126), (57, 116)]), (1, [(127, 136), (124, 125), (115, 115.6)])):
        q.tratto(pt, 5.0, "nero", 0.8), q.tratto([(a + 0.8, b - 0.4) for a, b in pt], 2.6, "metallo", 3.4 + 0.8 * (s > 0)), q.tratto([(a + 1.4, b - 0.8) for a, b in pt], 0.9, "metallo", 6.0)
    for s, a, b in ((-1, 48.4, 144.6), (1, 129, 143.6)):
        k = q.tondo(a, b, 10.6, 12.4, 0.16 * s)
        q.ombra_di(k, -1.8, 2.6, 1.2, 2.8), stoffa(q, k, "nero", q.gonfia(k, 5, 5, 0.8), 0.4, 3.8)
        d = q.tondo(a + s * 1.2, b, 8.2, 10.0, 0.16 * s)
        stoffa(q, d, "maglia", q.gonfia(d, 7, 7, 0.8), 1.6 + 0.6 * (s > 0), 4.8), q.posa(q.tondo(a + s * 1.4, b, 4.6, 5.6, 0.16 * s), "metallo", 1.4), q.posa(q.tondo(a + s * 1.4, b, 3.8, 4.8, 0.16 * s), "rosso", 2.6 + 0.2 * (x - a)), q.posa(q.tondo(a + s * 1.4 + 0.8, b - 1.4, 1.3), "rosso", 5.6)
    for i in range(9):          # il filo a molla
        q.posa(q.tondo(43.4 - i * 1.0, 157.4 + i * 1.6, 2.0) & ~q.tondo(43.4 - i * 1.0, 157.4 + i * 1.6, 1.0), "nero", 1.0 + 2.4 * (i % 2))
    return m


def microfono(q, p):
    """Il vecchio nastro della stazione, grosso come una pagnotta: entra dal basso e si ferma sotto il mento."""
    x, y = q.x, q.y
    sharkskin(q)          # la trama si tesse qui, a misura fatta: un pixel per filo
    a, h = 105.0, 0.08
    u_, v_ = (x - a) * cos(h) + (y - 150) * sin(h), -(x - a) * sin(h) + (y - 150) * cos(h)
    r_ = 13.4
    corpo = (np.abs(u_) < r_) & (v_ > -11) | (np.hypot(u_, v_ + 11) < r_)
    q.ombra_di(corpo, -2.4, 2.6, 1.6, 3.0)
    q.posa(corpo, "metallo", 0.6)
    dentro = (np.abs(u_) < r_ - 1.3) & (v_ > -11) | (np.hypot(u_, v_ + 11) < r_ - 1.3)
    giro_ = np.clip(0.5 + 0.5 * np.sin(np.clip(u_ / r_, -1, 1) * 1.45 + 0.55) - 0.75 * np.clip(-u_ / r_ - 0.35, 0, 1), 0, 1)
    tono = 1.0 + 4.6 * giro_ + 1.4 * campana((u_ - 4.6) / 1.5) - 0.6 * campana((u_ + 6) / 2.2)
    q.posa(dentro, "metallo", tono)
    griglia = dentro & (v_ < 1.4)
    q.posa(griglia & (np.mod(v_, 3.0) < 1.25) & (np.abs(u_) < r_ - 2.4), "nero", 0.8 + 0.8 * giro_)          # le feritoie
    q.posa(griglia & (np.abs(u_) < 1.1), "metallo", tono + 0.4)          # la costola in mezzo
    fascia_ = corpo & (v_ > 1.4) & (v_ < 11.0)
    q.posa(fascia_, "rosso", 0.8 + 3.2 * giro_), q.posa(corpo & ((np.abs(v_ - 1.6) < 0.7) | (np.abs(v_ - 11.0) < 0.7)), "oro", 1.6 + 4.4 * giro_)
    scrivi(q, "KPAC", 104.4, 156.6, "bianco", 6.4)


# --------------------------------------------------------------------------------------------------------------------------- dove stanno

@luogo("vedova")
def _(q):          # il salotto buono: carta da parati, l'abat-jour, la fotografia di Harold con l'automobile
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "lavagna", 3.0 + 1.8 * campana(np.hypot((x - 146) / 44, (y - 50) / 50)))
    q.tocca(-0.5, "lavagna", np.mod(x, 21) < 1.2), q.tocca(0.4, "lavagna", np.abs(np.mod(x, 21) - 2.2) < 0.6)
    for i in range(9):          # i mazzolini
        for j in range(8):
            a, b = 11.5 + i * 21, 9 + j * 21 + (i % 2) * 10.5
            if abs(a - 148) < 24 and 48 < b < 100:
                continue
            q.tratto([(a - 1, b + 2), (a - 0.4, b + 7)], 1.0, "turchese", 0.8)
            for dx, dy, r_ in ((-2.6, 1.0, 1.9), (2.4, 0.6, 1.9), (0, -1.8, 2.2)):
                q.posa(q.tondo(a + dx, b + dy, r_), "rosa", 1.4 + 0.5 * (dx > 0) + 0.8 * campana(np.hypot(a - 146, b - 50) / 40)), q.posa(q.tondo(a + dx + 0.4, b + dy - 0.4, 0.7), "ambra", 3.0)
    q.posa(rett(q, 0, 134, 168, 170), "muro", 2.4), q.posa(rett(q, 0, 131, 168, 135), "muro", 4.4), q.posa(rett(q, 0, 131, 168, 132), "muro", 6.6)
    k = q.tondo(24, 66, 19, 25)          # la cornice ovale
    q.ombra_di(k, -2.4, 3, 1.4, 1.8), q.posa(k, "ambra", 1.6 + 0.09 * (x - 6) - 0.02 * (y - 66)), q.posa(q.tondo(24, 66, 16.6, 22.4), "ambra", 0.4), q.posa(q.tondo(24, 66, 15.4, 21.2), "muro", 7.2)
    d = q.tondo(24, 66, 15.4, 21.2)
    q.posa(d & (y > 72), "muro", 5.4), q.posa(d & q.tondo(20, 58, 4.4, 5.6), "muro", 6.4), q.posa(d & (q.tondo(20, 53.6, 5.4, 2.6) | rett(q, 13, 54.4, 27, 55.8)), "muro", 2.2), q.posa(d & q.forma((12, 72), (15, 64.6), (25, 64.6), (28, 74), dritta=True), "muro", 2.6)
    q.posa(d & q.forma((9, 80), (12, 74), (20, 73), (23, 68.4), (32, 68.4), (36, 74), (40, 75), (40, 81), (9, 82), dritta=True), "muro", 1.4), q.posa(d & q.forma((23.6, 73), (25, 69.8), (31, 69.8), (33.6, 73), dritta=True), "muro", 6.4)
    for a in (15.6, 34):
        q.posa(d & q.tondo(a, 81.4, 2.8), "muro", 0.4), q.posa(d & q.tondo(a, 81.4, 1.1), "muro", 6.6)
    q.tocca(2.0 * campana(np.hypot((x - 148) / 26, (y - 76) / 30)), ("lavagna", "rosa", "muro"))          # l'abat-jour
    q.t[q.m == q.nomi.index("lavagna")] = np.minimum(q.t, 5.3)[q.m == q.nomi.index("lavagna")]
    q.posa(rett(q, 146, 92, 150, 126), "ambra", 1.8), q.posa(rett(q, 148.4, 92, 150, 126), "ambra", 4.4), q.posa(q.tondo(148, 112, 6.6, 9), "turchese", 1.0 + 0.24 * (x - 142)), q.posa(q.tondo(148, 131, 11, 3), "ambra", 2.0)
    par = q.forma((139, 58), (157, 58), (168, 90), (128, 90), dritta=True)
    q.posa(par, "ambra", 4.6 - 0.05 * np.abs(x - 148) - 0.7 * (np.mod(x + (x - 148) * (90 - y) * 0.016, 6) < 0.9) + 0.9 * campana((y - 78) / 9)), q.posa(par & (y < 60), "rosa", 3.0), q.posa(par & (y > 87.4), "rosa", 3.4)
    for a in range(129, 168, 3):
        q.posa(rett(q, a, 90, a + 1, 94), "rosa", 3.0)


@luogo("piazzista")
def _(q):          # il lotto di Honest Al: bandierine, lampadine e prezzi scritti sul parabrezza
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "aria", 1.8 + 7.4 * np.clip(y / 122, 0, 1) ** 1.4)
    for j, (y0, y1, f) in enumerate(((8, 26, 9), (36, 20, 12))):          # i festoni
        n = 16
        for i in range(n):
            a, b = i * 11 - 2, (i + 1) * 11 - 2
            h = lambda v: y0 + (y1 - y0) * v / 168 + f * (1 - ((v % 84) / 42 - 1) ** 2)
            q.tratto([(a, h(a)), (b, h(b))], 0.9, "buio", 1.0)
            q.posa(q.forma((a + 1, h(a + 1)), (b - 1, h(b - 1)), ((a + b) / 2 + 1, h((a + b) / 2) + 11), dritta=True), ("fuoco", "ambra", "turchese", "acciaio")[(i + j) % 4], (3.0, 3.8, 2.8, 5.0)[(i + j) % 4] + 0.10 * (x - a - 5))
    q.posa(rett(q, 30, 58, 33, 140), "buio", 0.8)          # l'insegna
    ins = rett(q, 3, 58, 47, 98)
    q.posa(ins, "buio", 1.6), q.posa(ins & ~rett(q, 5, 60, 45, 96), "fuoco", 2.8)
    neon(q, scritta(q, "$99", 25, 64, 1), "ambra", 4.6, 2.6, 1.6), neon(q, scritta(q, "DOWN", 25.5, 84, 0), "turchese", 3.8, 2.4, 1.6)
    for i in range(12):
        a, b = 3 + i * 4, 57
        q.posa(q.tondo(a, b, 1.4), "ambra", 5.0 if i % 3 else 2.4)
    q.posa(y > 134, "sera", 2.0)
    for cx, col, t in ((12, "turchese", 1.4), (58, "ambra", 1.8), (112, "acciaio", 3.0), (152, "fuoco", 1.8)):          # le auto in fila, di muso
        q.posa(q.forma((cx - 21, 141), (cx - 14, 121), (cx + 14, 121), (cx + 21, 141), dritta=True), col, t), q.posa(q.forma((cx - 17, 139), (cx - 11.6, 123.4), (cx + 11.6, 123.4), (cx + 17, 139), dritta=True), "sera", 3.0 + 0.07 * (x - cx)), q.tratto([(cx - 14, 121), (cx, 119.6), (cx + 14, 121)], 1.0, "aria", 11.0)
        q.posa(q.forma((cx - 23, 141), (cx + 23, 141), (cx + 24, 170), (cx - 24, 170), dritta=True), col, t + 0.6 + 1.0 * campana((y - 143) / 2.4))
    for cx, t in ((13, "$495"), (152, "$750")):
        q.posa(scritta(q, t, cx, 128, 0), "ambra", 5.0)


@luogo("aviere")
def _(q):          # la camerata: l'armadietto, il borsone e il calendario con i giorni sbarrati
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "sera", 3.0)
    for i, a in enumerate((-10, 118, 143, 168)):
        w = 24
        q.posa(rett(q, a, 14, a + w, 170), "lavagna", 3.6 + 0.045 * (x - a)), q.posa(rett(q, a, 14, a + 1, 170), "lavagna", 0.8), q.posa(rett(q, a + w - 1.6, 14, a + w - 0.6, 170), "lavagna", 5.6)
        for j in range(5):
            q.posa(rett(q, a + 6, 24 + j * 4, a + w - 6, 25.6 + j * 4), "lavagna", 0.8), q.posa(rett(q, a + 6, 25.6 + j * 4, a + w - 6, 26.4 + j * 4), "lavagna", 5.6)
        q.posa(rett(q, a + w - 6, 84, a + w - 3.4, 96), "acciaio", 3.4), q.posa(rett(q, a + w - 4.4, 84, a + w - 3.4, 96), "acciaio", 5.6), q.posa(rett(q, a + 7, 54, a + w - 7, 60), "acciaio", 4.4)
    q.posa(rett(q, 0, 8, 168, 14), "sera", 5.0), q.posa(rett(q, 0, 0, 168, 8), "sera", 1.4)
    k = rett(q, 5, 32, 50, 106)          # il calendario
    q.ombra_di(k, -2, 3, 1.4, 1.8), q.posa(k, "ambra", 5.3), q.posa(rett(q, 5, 32, 50, 58), "aria", 3.0 + 0.30 * (y - 32))
    q.posa(q.forma((8, 52), (30, 45), (47, 36), (44, 41), (36, 47), (38, 53), (33, 53), (28, 50.6), (14, 55), dritta=True) & k, "acciaio", 5.0), q.posa(q.forma((26, 47), (20, 39), (24, 39), (33, 45), dritta=True), "acciaio", 3.8)          # un aereo in salita
    q.posa(scritta(q, "JULY", 27.5, 61, 0), "fuoco", 2.0)
    for r_ in range(5):
        for c_ in range(7):
            a, b, n = 8 + c_ * 5.8, 73 + r_ * 6.4, r_ * 7 + c_
            q.posa(rett(q, a, b, a + 4.6, b + 5.2), "ambra", 4.0)
            if n < 19:
                q.tratto([(a + 0.4, b + 0.4), (a + 4.2, b + 4.8)], 1.2, "fuoco", 2.0), q.tratto([(a + 4.2, b + 0.4), (a + 0.4, b + 4.8)], 1.2, "fuoco", 2.0)
            elif n == 22:
                q.posa(q.tondo(a + 2.3, b + 2.6, 4.8) & ~q.tondo(a + 2.3, b + 2.6, 3.4), "fuoco", 3.0), q.posa(rett(q, a + 1, b + 1.4, a + 3.6, b + 4), "buio", 1.0)
    q.posa(q.tondo(27.5, 33.6, 1.4), "acciaio", 6.0)
    b = q.forma((8, 122), (22, 116), (44, 117), (56, 124), (58, 142), (52, 158), (16, 160), (4, 146))          # il borsone già pronto
    q.ombra_di(b, 1, 3, 1.6, 1.6), q.posa(b, "lavagna", 1.8 + 4.0 * Tela.luce(q.gonfia(b, 14, 12, 1.6))[0]), q.tratto([(20, 118), (26, 138), (22, 160)], 2.0, "lavagna", 1.2), q.tratto([(44, 118), (48, 138), (44, 159)], 2.0, "lavagna", 1.4), q.tocca(2.2, "sera", rett(q, 0, 160, 0.1, 161))


@luogo("contadino")
def _(q):          # il fienile, la pompa a vento e i solchi, all'ora di mungere
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "aria", 3.4 + 8.2 * np.clip(y / 112, 0, 1) ** 1.25)
    for a, b, h, t in ((90, 168, 66, 9.4), (112, 168, 70, 10.4), (0, 40, 60, 8.2)):
        q.posa(q.tondo((a + b) / 2, h, (b - a) / 2, 1.5), "aria", t)
    q.posa(q.forma((0, 112), (40, 107), (90, 109), (140, 105), (168, 108), (168, 170), (0, 170)), "lavagna", 2.0)
    q.posa(y > 118 + 0.0006 * (x - 100) ** 2, "muro", 3.0 + 1.6 * np.sign(np.sin((x - 104) / np.maximum(3, y - 108) * 9)) * np.clip((y - 118) / 20, 0, 1))
    f = q.forma((-6, 122), (-6, 78), (6, 62), (24, 53), (42, 62), (54, 78), (54, 122), dritta=True)          # il fienile
    q.posa(f, "fuoco", 1.5 + 0.012 * x - 0.5 * (np.mod(x, 5) < 0.9)), q.tratto([(-6, 79), (6, 62.6), (24, 53), (42, 62.6), (55, 79)], 3.0, "sera", 5.6), q.tratto([(-6, 77.6), (6, 61.2), (24, 51.6), (42, 61.2), (55, 77.6)], 1.0, "aria", 12.0)
    q.posa(rett(q, 9, 90, 39, 122), "muro", 0.6), q.posa(rett(q, 9, 90, 24, 122), "fuoco", 1.9)
    for a, b in (((10, 91), (23, 121)), ((23, 91), (10, 121)), ((9.6, 90.6), (39, 90.6)), ((9.8, 90), (9.8, 122)), ((23.6, 90), (23.6, 122)), ((38.4, 90), (38.4, 122))):
        q.tratto([a, b], 1.4, "acciaio", 5.4)
    q.posa(rett(q, 19, 67, 29, 77), "ambra", 3.6), q.posa(rett(q, 23.4, 67, 24.6, 77), "acciaio", 5.4), q.posa(rett(q, 25, 108, 38, 122), "ambra", 2.4)
    for a, b in (((148, 34), (138, 118)), ((148, 34), (159, 118)), ((144, 66), (153, 66)), ((141.6, 90), (156, 90)), ((144, 66), (156, 90)), ((153, 66), (141.6, 90)), ((141.6, 90), (159, 117)), ((156, 90), (138, 117))):          # la pompa a vento
        q.tratto([a, b], 1.4, "buio", 1.0)
    a, d = np.arctan2(y - 34, x - 148), np.hypot(x - 148, y - 34)
    q.posa((d < 17) & (d > 4.4) & (np.mod(a * 14 / (2 * pi), 1) < 0.62), "acciaio", 1.8 + 0.09 * (x - 132)), q.posa(np.abs(d - 11) < 0.6, "buio", 1.0), q.posa(d < 2.2, "buio", 0.6), q.posa(q.forma((128, 31), (118, 26), (118, 41), (128, 36.4), dritta=True), "fuoco", 2.6), q.tratto([(148, 34), (127, 34)], 1.3, "buio", 1.0)

@luogo("studente")
def _(q):          # la stanza in affitto: il manifesto del concerto e la chitarra
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "aria", 1.8 + 1.4 * campana(np.hypot((x - 150) / 50, (y - 30) / 60)) - 0.008 * y)
    k = rett(q, 3, 10, 55, 100)
    q.ombra_di(k, -2, 3, 1.4, 1.6), q.posa(k, "rosa", 1.0)
    i_ = rett(q, 5, 12, 53, 98)
    a, d = np.arctan2(y - 46, x - 29), np.hypot((x - 29) * 1.1, y - 46)
    onda = d + 3.4 * np.sin(a * 5 + d * 0.10)
    for n, (mat, t) in enumerate((("fuoco", 3.4), ("ambra", 4.2), ("turchese", 2.6), ("rosa", 3.4))):
        q.posa(i_ & (np.floor(onda / 5.2).astype(int) % 4 == n), mat, t)
    q.posa(i_ & (onda < 6), "ambra", 5.4), q.posa(i_ & (onda < 3), "fuoco", 2.4)
    q.posa(i_ & (y > 80 + 2.0 * np.sin(x * 0.25)), "buio", 1.0), q.posa(scritta(q, "LOVE", 29.5, 87, 0), "ambra", 5.0)
    for a, b in ((4.6, 11.6), (53.4, 11.6)):
        q.posa(q.tondo(a, b, 1.3), "acciaio", 5.6)
    man = q.forma((146.6, 10), (152.6, 10), (152, 98), (147, 98), dritta=True)          # la chitarra
    corpo = q.tondo(149.6, 96, 14.5, 13) | q.tondo(149.6, 124, 20, 19) | q.forma((138, 100), (161, 100), (163, 112), (136, 112), dritta=True)
    q.ombra_di(corpo | man, -3, 3, 1.8, 1.8)
    q.posa(corpo, "muro", 1.4), q.posa(sfuma(corpo, 0.8) > 0.86, "ambra", 1.4 + 0.075 * (x - 130) - 0.012 * (y - 96)), q.posa(q.tondo(149.6, 106, 6.6), "ambra", 4.6), q.posa(q.tondo(149.6, 106, 5.4), "muro", 0.4), q.posa(rett(q, 142, 126, 157, 129), "muro", 0.8)
    q.posa(man, "muro", 1.0), q.posa(q.forma((145.6, 2), (153.6, 2), (153, 13), (146.2, 13), dritta=True), "muro", 1.8)
    for b in range(16, 96, 7):
        q.posa(rett(q, 146.8, b, 152.4, b + 1), "ambra", 3.0)
    for a in (147.6, 149, 150.4, 151.8):
        q.posa(rett(q, a, 6, a + 0.5, 127), "acciaio", 5.0)
    for b in (4, 8):
        q.posa(q.tondo(144.6, b, 1.2) | q.tondo(154.6, b, 1.2), "acciaio", 5.0)
    q.posa(rett(q, 0, 146, 168, 170), "muro", 1.6), q.posa(rett(q, 0, 146, 168, 147.4), "muro", 4.4)
    for i in range(13):          # i dischi in fila per terra
        q.posa(q.forma((4 + i * 3.4, 120), (6.6 + i * 3.4, 119), (6.6 + i * 3.4, 150), (4 + i * 3.4, 150), dritta=True), ("fuoco", "turchese", "ambra", "rosa", "acciaio")[i * 7 % 5], 1.4 + 0.5 * (i % 3))
    q.posa(rett(q, 1, 132, 50, 152), "muro", 3.0), q.posa(rett(q, 1, 132, 50, 133.4), "muro", 6.0), q.posa(rett(q, 1, 141, 50, 142), "muro", 1.0)


@luogo("meccanico")
def _(q):          # la buca di Walt: un'auto sul ponte, le gomme, la cassettiera rossa
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "sera", 2.4 + 1.4 * campana(np.hypot((x - 30) / 54, (y - 60) / 40)))
    for j in range(6):          # i mattoni
        for i in range(-1, 12):
            a, b = i * 16 + (j % 2) * 8, 46 + j * 9
            q.tocca(0.7, "sera", rett(q, a + 1, b + 1, a + 15, b + 2)), q.tocca(-0.7, "sera", rett(q, a, b, a + 1, b + 9) | rett(q, a, b, a + 16, b + 1))
    q.posa(q.forma((0, 0), (168, 0), (168, 20), (150, 26), (18, 26), (0, 20), dritta=True), "turchese", 0.8 + 1.4 * (y > 17))          # il sotto dell'auto
    q.posa(rett(q, 0, 25, 168, 30), "buio", 1.2), q.posa(rett(q, 0, 25, 168, 26), "acciaio", 3.0), q.tratto([(0, 33), (70, 33), (84, 30), (168, 31)], 3.4, "acciaio", 1.8), q.tratto([(0, 32), (70, 32), (84, 29), (168, 30)], 1.0, "acciaio", 4.6)
    for a in (16, 152):
        q.posa(q.tondo(a, 26, 17, 18), "buio", 0.4), q.posa(q.tondo(a, 26, 17, 18) & ~q.tondo(a - 1.4, 27, 15.6, 16.6), "sera", 5.4), q.posa(q.tondo(a, 26, 9.6), "acciaio", 2.4 + 0.22 * (x - a)), q.posa(q.tondo(a, 26, 3.4), "acciaio", 5.4)
    q.posa(rett(q, 118, 34, 125, 170), "ambra", 2.0), q.posa(rett(q, 123, 34, 125, 170), "ambra", 4.0)          # il pistone del ponte
    for b in range(36, 166, 10):
        q.posa(q.forma((118, b), (125, b - 5), (125, b), (118, b + 5), dritta=True), "buio", 0.8)
    q.posa(rett(q, 0, 92, 47, 170), "fuoco", 1.6), q.posa(rett(q, 45, 92, 47, 170), "fuoco", 3.2), q.posa(rett(q, 0, 92, 47, 93.4), "fuoco", 4.2)          # la cassettiera
    for i, b in enumerate((98, 107, 116, 128, 142)):
        q.posa(rett(q, 2, b, 43, b + 1), "fuoco", 0.2), q.posa(rett(q, 8, b + 3, 37, b + 4.6), "acciaio", 5.0), q.posa(rett(q, 8, b + 4.6, 37, b + 5.4), "fuoco", 0.4)
    for a, l, h in ((6, 5, 12), (14, 3, 18), (20, 7, 9), (31, 4, 15), (38, 6, 10)):          # quello che ci resta sempre sopra
        q.posa(rett(q, a, 92 - h, a + l, 92), "acciaio" if l < 6 else "turchese", 2.2 + 0.5 * (x - a))
    for i, b in enumerate((96, 113, 130, 147)):          # la pila di gomme
        a = 149 + (2 if i % 2 else -1)
        t = q.forma((a - 19, b + 4), (a - 16, b), (a + 16, b), (a + 19, b + 4), (a + 19, b + 13), (a + 16, b + 17), (a - 16, b + 17), (a - 19, b + 13))
        q.posa(t, "buio", 0.6 + 0.045 * (x - a + 19)), q.posa(t & (y < b + 1.6), "sera", 6.4)
        for c_ in np.arange(a - 17, a + 18, 3.4):
            q.posa(t & (np.abs(x - c_ - 0.8 * np.sin(y * 1.4)) < 0.6) & (np.abs(y - b - 8.4) < 5.6), "sera", 4.4 if c_ > a else 2.6)
    q.tratto([(62, 0), (60, 52)], 1.0, "buio", 0.8)          # la lampada a gabbia
    q.tocca(2.6 * campana(np.hypot(x - 36, y - 68) / 17), "sera"), q.tratto([(44, 30), (41, 44), (36, 58)], 1.4, "fuoco", 1.6), q.posa(q.tondo(36, 68, 5.4, 8), "ambra", 5.2), q.posa(q.tondo(36, 68, 5.4, 8) & (np.abs(np.mod(x, 3.6) - 1.8) < 0.5), "acciaio", 1.6), q.posa(rett(q, 32, 57, 40, 62), "buio", 1.0)


@luogo("demolitore")
def _(q):          # le cataste e la gru con la calamita, contro l'ultimo sole
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "aria", 2.2 + 9.0 * np.clip(y / 118, 0, 1) ** 1.35)
    s = q.tondo(118, 96, 26)
    q.tocca(1.4 * campana(np.hypot(x - 118, y - 96) / 44), "aria"), q.posa(s, "ambra", 5.0)
    q.posa(y > 126, "muro", 1.4)
    for pt in ([(168, 4), (92, 20)], [(168, 12), (92, 20)]):          # il braccio della gru
        q.tratto(pt, 1.8, "buio", 1.0)
    for i in range(7):
        a = 100 + i * 10
        q.tratto([(a, 20 - (a - 92) * 0.105), (a + 5, 20 - (a - 87) * 0.21)], 1.1, "buio", 1.0), q.tratto([(a + 5, 20 - (a - 87) * 0.21), (a + 10, 20 - (a - 82) * 0.105)], 1.1, "buio", 1.0)
    q.tratto([(146, 12), (146, 38)], 1.1, "buio", 0.8), q.posa(q.forma((137, 40), (155, 40), (157, 46), (135, 46), dritta=True), "sera", 2.0), q.posa(rett(q, 135, 44, 157, 46), "fuoco", 3.0), q.posa(rett(q, 143, 36, 149, 40), "sera", 4.0)
    q.posa(q.forma((128, 58), (134, 48), (156, 46), (162, 54), (170, 56), (170, 64), (128, 66), dritta=True), "turchese", 1.2), q.posa(q.forma((135, 56), (138, 50), (146, 49), (146, 56), dritta=True), "buio", 1.0), q.posa(q.forma((149, 56), (149, 49), (155, 48.6), (160, 55), dritta=True), "buio", 1.0), q.tratto([(128, 58), (134, 48), (156, 46), (162, 54)], 0.9, "turchese", 4.0)
    for a in (137, 160):
        q.posa(q.tondo(a, 65, 4.6), "buio", 0.6), q.posa(q.tondo(a, 65, 1.8), "acciaio", 4.0)
    rg = np.random.default_rng(6)
    for cx, l, cima in ((14, 46, 48), (152, 42, 84)):          # le cataste: auto schiacciate, una sull'altra
        b = 168
        n = 0
        while b > cima:
            h = rg.uniform(9, 13)
            d = rg.uniform(-4, 4)
            mat, t = (("fuoco", 1.4), ("turchese", 0.9), ("muro", 4.6), ("acciaio", 2.4), ("ambra", 1.6), ("lavagna", 4.0))[(n * 5 + int(cx)) % 6]
            a0, a1 = cx - l / 2 + d, cx + l / 2 + d
            k = q.forma((a0, b - h * 0.4), (a0 + 4, b - h * 0.62), (a0 + l * 0.24, b - h * 0.7), (a0 + l * 0.32, b - h), (a0 + l * 0.68, b - h + 0.8), (a0 + l * 0.8, b - h * 0.66), (a1, b - h * 0.5), (a1, b - 1), (a0, b), dritta=True)
            q.posa(k, mat, t + 0.022 * (x - cx)), q.tratto([(a0 + l * 0.32, b - h), (a0 + l * 0.68, b - h + 0.8), (a0 + l * 0.8, b - h * 0.66), (a1, b - h * 0.5)], 1.0, mat, t + 2.6)
            q.posa(q.forma((a0 + l * 0.30, b - h * 0.62), (a0 + l * 0.36, b - h * 0.86), (a0 + l * 0.64, b - h * 0.82), (a0 + l * 0.72, b - h * 0.60), dritta=True), "buio", 0.6), q.tratto([(a0, b - 0.6), (a1, b - 1.4)], 1.4, "buio", 0.4)
            for c_ in (0.16, 0.84):
                q.posa(q.tondo(a0 + l * c_, b - h * 0.24, 2.6, 2.2), "buio", 0.4), q.posa(q.tondo(a0 + l * c_, b - h * 0.24, 1.0), "acciaio", 3.4)
            b -= h * 0.94
            n += 1


@luogo("padre")
def _(q):          # il vialetto di casa: la porta del garage, il canestro, il prato rasato
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "aria", 2.6 + 0.055 * y)
    q.posa(q.forma((-4, 40), (30, 18), (146, 18), (180, 40), dritta=True), "muro", 2.2), q.tocca(-0.8, "muro", np.mod(y, 5) < 1.0), q.tocca(-0.6, "muro", (np.mod(x + 6 * (np.floor(y / 5) % 2), 12) < 0.8))          # il tetto
    q.posa(rett(q, 0, 40, 168, 45), "acciaio", 4.8), q.posa(rett(q, 0, 44, 168, 46), "sera", 3.0)
    q.posa(rett(q, 0, 46, 168, 140), "lavagna", 4.4), q.tocca(-0.8, "lavagna", rett(q, 0, 46, 168, 140) & (np.mod(y, 6) < 1.0))
    q.posa(rett(q, 4, 54, 116, 140), "acciaio", 5.0), q.posa(rett(q, 7, 57, 113, 140), "acciaio", 3.8)          # la porta
    for i in range(4):
        for j in range(4):
            a, b = 9 + i * 26, 60 + j * 20
            q.posa(rett(q, a, b, a + 23, b + 16), "acciaio", 4.6 - 0.24 * j), q.posa(rett(q, a, b, a + 23, b + 1), "acciaio", 2.4), q.posa(rett(q, a + 22, b, a + 23, b + 16), "acciaio", 5.8)
            if j == 0:
                q.posa(rett(q, a + 2, b + 3, a + 21, b + 14), "ambra", 2.4 + 0.10 * (x - a)), q.posa(rett(q, a + 11, b + 3, a + 12, b + 14), "acciaio", 4.4)
    t = rett(q, 5, 12, 49, 44)          # il canestro del figlio
    q.ombra_di(t, -1, 3, 1.4, 1.8), q.posa(t, "acciaio", 5.4), q.posa(rett(q, 5, 12, 49, 13.4) | rett(q, 5, 42.6, 49, 44) | rett(q, 5, 12, 6.4, 44) | rett(q, 47.6, 12, 49, 44), "sera", 5.0), q.posa(rett(q, 19, 24, 35, 38) & ~rett(q, 20.6, 25.6, 33.4, 36.4), "fuoco", 3.0)
    q.posa(q.tondo(27, 44, 11, 3) & ~q.tondo(27, 44, 9.4, 1.8), "fuoco", 3.8)
    for i in range(7):
        q.tratto([(17 + i * 3.3, 46), (21 + i * 2.0, 60)], 0.8, "acciaio", 6.0), q.tratto([(37 - i * 3.3, 46), (33 - i * 2.0, 60)], 0.8, "acciaio", 6.0)
    q.tocca(2.6 * campana(np.hypot(x - 141, y - 66) / 17), ("lavagna", "acciaio"))
    k = q.m == q.nomi.index("lavagna")
    q.t[k] = np.minimum(q.t[k], 5.4)
    q.posa(q.forma((136, 60), (146, 60), (144, 74), (138, 74), dritta=True), "ambra", 5.2), q.posa(q.forma((134, 60), (141, 54), (148, 60), dritta=True), "buio", 1.0), q.posa(rett(q, 138, 74, 144, 76), "buio", 1.0)          # il lume e il numero civico
    q.posa(scritta(q, "1147", 141, 82, 0), "ambra", 4.6)
    q.posa(y > 139, "sera", 4.4), q.posa(q.forma((120, 140), (168, 140), (168, 170), (132, 170), dritta=True), "lavagna", 3.0)
    for i in range(6):          # la siepe, tosata con la livella
        q.posa(q.tondo(124 + i * 9, 124 + 0.6 * (i % 2), 8, 9) | rett(q, 118, 124, 168, 142), "lavagna", 1.6)
    rg = np.random.default_rng(9)
    for _ in range(120):
        a, b = rg.uniform(118, 168), rg.uniform(116, 141)
        q.tocca(rg.uniform(0.4, 2.0) * campana(np.hypot(x - a, y - b) / 1.0) * (b < 128), "lavagna")

@luogo("concessionaria")
def _(q):          # la vetrina di Harbor Motors: l'auto sulla pedana, la palma, il neon e il porto oltre il vetro
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "aria", 0.6 + 5.6 * np.clip(y / 96, 0, 1) ** 1.3)
    q.posa(rett(q, 0, 92, 168, 104), "acqua", 1.8)
    rg = np.random.default_rng(23)
    for i in range(22):          # le luci del porto
        a = rg.uniform(0, 168)
        mat, t = ("ambra", 4.6) if i % 3 else ("turchese", 3.8)
        q.posa(rett(q, a, 88, a + 1.6, 90), mat, t), q.posa(rett(q, a, 93, a + 1.4, 93 + rg.uniform(3, 9)), mat, t - 1.8)
    for a in (12, 122):          # due gru del porto
        q.tratto([(a, 90), (a + 3, 52), (a + 6, 90)], 1.2, "buio", 2.0), q.tratto([(a - 8, 58), (a + 24, 50)], 1.2, "buio", 2.0), q.tratto([(a + 3, 44), (a + 22, 50)], 0.8, "buio", 2.0)
    for a in (54, 112, 166):          # i montanti
        q.posa(rett(q, a, 30, a + 3, 116), "acciaio", 2.0), q.posa(rett(q, a + 2, 30, a + 3, 116), "acciaio", 5.4)
    q.posa(rett(q, 0, 0, 168, 30), "buio", 1.6), q.posa(rett(q, 0, 29, 168, 31), "acciaio", 4.0)
    neon(q, scritta(q, "HARBOR", 41, 6, 0), "turchese", 4.0, 3, 1.8), neon(q, scritta(q, "MOTORS", 129, 6, 0), "turchese", 4.0, 3, 1.8), neon(q, rett(q, 0, 19, 168, 20.6), "rosa", 3.4, 4, 1.8)
    q.posa(y > 114, "sera", 3.0 + 0.03 * (y - 114)), q.posa(rett(q, 0, 114, 168, 115.4), "acciaio", 4.6)
    q.posa(q.tondo(30, 143, 52, 9), "acciaio", 1.8), q.posa(q.tondo(30, 141, 52, 9), "acciaio", 4.0 - 0.012 * np.abs(x - 40))          # la pedana
    k = q.forma((-6, 118), (-2, 112), (16, 110), (24, 101), (46, 100), (56, 110), (74, 113), (80, 120), (79, 130), (-6, 131), dritta=True)
    q.ombra_di(k, 0, 6, 2, 2.4, "acciaio"), q.posa(k, "fuoco", 1.8 + 1.6 * campana((y - 114) / 3) + 0.010 * x), q.posa(q.forma((20, 110), (26, 103), (35, 102.6), (35, 110), dritta=True) | q.forma((37, 110), (37, 102.4), (45, 102.4), (52, 110), dritta=True), "aria", 5.4), q.tratto([(-4, 121), (79, 121)], 1.4, "acciaio", 5.4), q.posa(rett(q, 76, 115, 80, 119), "ambra", 5.0)
    for a in (8, 62):
        q.posa(q.tondo(a, 131, 8), "buio", 0.4), q.posa(q.tondo(a, 131, 5.2), "acciaio", 5.0), q.posa(q.tondo(a, 131, 2), "acciaio", 2.4)
    q.posa(q.forma((139, 134), (159, 134), (156, 152), (142, 152), dritta=True), "ambra", 2.4 + 0.10 * (x - 139)), q.posa(rett(q, 138, 132, 160, 136), "ambra", 4.4)          # la palma accanto all'uscita
    for i, (dx, dy, cade) in enumerate(((-27, -34, 16), (-20, -52, 12), (-9, -64, 7), (24, -36, 16), (17, -54, 12), (5, -68, 5), (-25, -18, 14), (24, -20, 14), (-3, -46, 4))):
        fg = [(149, 132), (149 + dx * 0.34, 132 + dy * 0.72), (149 + dx * 0.82, 132 + dy), (149 + dx * 1.12, 132 + dy + cade)]
        q.tratto(fg, 1.4, "turchese", 0.8)
        for t in np.linspace(0.22, 0.98, 13):          # le foglioline, a pettine
            a, b = np.interp(t, (0, 0.33, 0.7, 1), [v[0] for v in fg]), np.interp(t, (0, 0.33, 0.7, 1), [v[1] for v in fg])
            for s in (-1, 1):
                q.tratto([(a, b), (a + s * 4.6 * (1.2 - t), b + 6.4 * (1.2 - t))], 1.2, "lavagna" if s < 0 else "turchese", 4.8 if s < 0 else 0.5 + 0.28 * (i % 3), sfila=(0, 0.6))


@luogo("smanettone")
def _(q):          # il garage di sua madre: il motore appeso alla catena, tre auto a pezzi sugli scaffali
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "muro", 2.0 + 2.8 * campana(np.hypot((x - 84) / 80, (y - 4) / 50)))
    q.tocca(-0.8, "muro", np.mod(x, 14) < 1.0), q.tocca(0.5, "muro", np.abs(np.mod(x, 14) - 1.6) < 0.5)
    for a in range(5, 168, 14):
        q.tratto([(a, 20), (a + 0.8, 60), (a - 0.4, 120)], 0.8, "muro", 1.2, su="muro")
    q.posa(rett(q, 0, 8, 168, 15), "muro", 1.2), q.posa(rett(q, 0, 8, 168, 9.2), "muro", 5.0)          # la trave
    for i in range(13):          # la catena
        b = 14 + i * 4.4
        q.posa(q.tondo(27, b, 1.8 if i % 2 else 1.0, 2.8) & ~q.tondo(27, b, 0.7 if i % 2 else 0.1, 1.6), "acciaio", 3.0 + 1.4 * (i % 2))
    q.posa(q.tondo(27, 12, 5.4), "fuoco", 2.0), q.posa(q.tondo(27, 12, 2.0), "acciaio", 5.0)
    q.tratto([(27, 70), (10, 82)], 1.4, "acciaio", 3.0), q.tratto([(27, 70), (44, 82)], 1.4, "acciaio", 4.0)
    blocco = q.forma((6, 96), (12, 84), (42, 84), (49, 96), (47, 116), (40, 126), (14, 126), (7, 116), dritta=True)          # l'otto a V
    q.ombra_di(blocco, -3, 4, 2, 1.8), q.posa(blocco, "turchese", 0.8 + 0.035 * (x - 6)), q.tocca(1.0, "turchese", blocco & (np.mod(y, 7) < 1.2))
    for s, a in ((-1, 12), (1, 43)):          # i coperchi cromati
        k = q.forma((a - 9, 88 + s * 0), (a - 6, 80), (a + 6, 80), (a + 9, 88), (a + 6, 93), (a - 6, 93), dritta=True)
        q.posa(k, "acciaio", 4.4 - 0.26 * (y - 80) + 1.8 * campana((y - 83) / 1.2))
        for c_ in (-4, 0, 4):
            q.posa(k & (np.abs(x - a - c_) < 0.5), "acciaio", 1.6)
    q.posa(rett(q, 19, 74, 36, 84), "acciaio", 2.4 + 0.14 * (x - 19)), q.posa(q.tondo(27.5, 73, 10.4, 3.6), "acciaio", 2.6 + 0.16 * (x - 18)), q.posa(q.tondo(27.5, 71.4, 10.4, 2.6), "acciaio", 5.4)
    q.posa(q.tondo(27.5, 112, 8.4), "acciaio", 2.4 + 0.18 * (x - 20)), q.posa(q.tondo(27.5, 112, 3), "buio", 0.8)
    for a in (0, 1, 2, 3):          # i collettori
        q.tratto([(47, 94 + a * 5), (55, 98 + a * 5), (54, 112 + a * 4)], 2.8, "ambra", 1.4 + 0.3 * a), q.tratto([(47, 93.2 + a * 5), (55, 97.2 + a * 5)], 0.9, "ambra", 4.0)
    for b in (58, 96, 134):          # gli scaffali
        q.ombra_di(rett(q, 126, b, 168, b + 3), 0, 4, 1.4, 1.8, "muro"), q.posa(rett(q, 126, b, 168, b + 3), "muro", 4.4), q.posa(rett(q, 126, b, 168, b + 1), "muro", 7.0)
    def coppa_(a, b, r_):
        q.posa(q.tondo(a, b, r_), "acciaio", 1.6 + 0.20 * (x - a + r_) - 0.06 * (y - b)), q.posa(q.tondo(a, b, r_ * 0.62), "acciaio", 5.4 - 0.16 * (x - a)), q.posa(q.tondo(a, b, r_ * 0.26), "fuoco", 3.0)
    coppa_(138, 47.6, 10), coppa_(159, 48.6, 9)
    for a, l, h, mat, t in ((128, 10, 15, "fuoco", 1.6), (140, 8, 11, "ambra", 2.6), (150, 14, 19, "turchese", 1.4)):
        q.posa(rett(q, a, 96 - h, a + l, 96), mat, t + 1.6 * np.clip((x - a) / l, 0, 1)), q.posa(rett(q, a, 96 - h, a + l, 97.4 - h), "acciaio", 4.8), q.posa(rett(q, a, 96 - h * 0.66, a + l, 96 - h * 0.36), "ambra" if mat != "ambra" else "buio", 4.0 if mat != "ambra" else 1.2)
    for i in range(4):          # pistoni in attesa
        a = 130 + i * 9.6
        q.posa(rett(q, a, 122, a + 7.4, 134), "acciaio", 2.4 + 0.44 * (x - a)), q.posa(rett(q, a, 124, a + 7.4, 125) | rett(q, a, 126.4, a + 7.4, 127.4), "buio", 1.0), q.posa(q.tondo(a + 3.7, 130.6, 1.5), "buio", 0.8)


@luogo("dottore")
def _(q):          # lo studio: i volumi in ordine d'altezza, la laurea, la lampada verde
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "muro", 1.0)
    rg = np.random.default_rng(31)
    for riga in range(4):
        b = 37 + riga * 38
        a = -1.0
        while a < 168:
            l, h = rg.uniform(3.4, 7.2), rg.uniform(22, 31)
            mat, t = (("fuoco", 1.0), ("lavagna", 3.4), ("muro", 4.0), ("ambra", 1.0), ("aria", 2.4), ("turchese", 0.8), ("muro", 2.8))[rg.integers(7)]
            k = rett(q, a, b - h, a + l - 0.5, b)
            q.posa(k, mat, t + 1.5 * campana((x - a - l * 0.6) / (l * 0.3)))
            if l > 4.4:
                q.posa(k & ((np.abs(y - b + h - 4) < 0.6) | (np.abs(y - b + 5) < 0.6)), "ambra", 3.0)
                if rg.random() < 0.6:
                    q.posa(rett(q, a + 1.2, b - h + 7, a + l - 1.6, b - h + 12), "ambra", 2.6)
            a += l
        q.posa(rett(q, 0, b, 168, b + 5), "muro", 3.6), q.posa(rett(q, 0, b, 168, b + 1), "muro", 6.2), q.ombra_di(rett(q, 0, b, 168, b + 5), 0, 3, 1.2, 1.4)
    q.tocca(1.7 * campana(np.hypot((x - 144) / 28, (y - 98) / 26)))
    k = rett(q, 4, 44, 52, 80)          # la laurea
    q.ombra_di(k, -2, 3, 1.4, 1.8), q.posa(k, "ambra", 1.6), q.posa(rett(q, 4, 44, 52, 45.2) | rett(q, 50.8, 44, 52, 80), "ambra", 4.4), q.posa(rett(q, 7, 47, 49, 77), "ambra", 5.3)
    q.posa(scritta(q, "M.D.", 28.5, 50, 0), "buio", 1.4)
    for i, l in enumerate((30, 34, 22)):
        q.posa(rett(q, 28 - l / 2, 60 + i * 4, 28 + l / 2, 61 + i * 4), "muro", 5.0)
    q.posa(q.tondo(42, 72, 3.4), "fuoco", 2.6), q.posa(q.tondo(42.4, 71.6, 1.6), "fuoco", 4.0), q.tratto([(12, 74), (18, 71.6), (24, 74)], 0.9, "buio", 2.0)
    q.posa(rett(q, 0, 140, 168, 170), "muro", 2.6), q.posa(rett(q, 0, 140, 168, 141.4), "muro", 6.6)
    q.posa(rett(q, 142, 104, 145, 136), "ambra", 1.8), q.posa(rett(q, 144, 104, 145, 136), "ambra", 4.8), q.posa(q.tondo(143.6, 138, 12, 3.4), "ambra", 2.4 + 0.09 * (x - 132))          # la lampada da scrivania
    k = q.forma((124, 104), (128, 92), (138, 88), (152, 88), (162, 92), (166, 104), dritta=True)
    q.posa(k, "turchese", 0.8 + 1.8 * campana((y - 92) / 3) + 0.03 * (x - 124)), q.posa(rett(q, 124, 103, 166, 105.4), "ambra", 5.4)


@luogo("maestra")
def _(q):          # l'aula, a lezione finita: l'alfabeto, i disegni della terza B, il mappamondo
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "muro", 5.2 + 1.4 * campana(np.hypot((x - 140) / 60, (y - 30) / 60)) - 0.008 * y)
    q.posa(rett(q, 0, 0, 168, 24), "lavagna", 2.4), q.posa(rett(q, 0, 22, 168, 25), "muro", 3.0), q.posa(rett(q, 0, 22, 168, 23), "muro", 8.0)
    for i, k in enumerate("ABCDEFGH"):
        a = 3 + i * 21
        q.posa(rett(q, a, 4, a + 16, 19), "ambra", 5.2), q.posa(rett(q, a, 17.6, a + 16, 19), "ambra", 3.4), q.posa(scritta(q, k, a + 5.5, 8, 0), ("fuoco", "aria", "turchese")[i % 3], (2.4, 2.0, 0.6)[i % 3])
        q.posa(q.tondo(a + 12, 13, 2.0), ("turchese", "fuoco", "rosa")[i % 3], 2.0)
    def foglio(a, b, l, h, gira):
        k = q.forma((a, b), (a + l, b + gira), (a + l - gira, b + h + gira), (a - gira, b + h), dritta=True)
        q.ombra_di(k, -1.4, 2.0, 1.0, 1.6), q.posa(k, "acciaio", 5.5), q.posa(q.tondo(a + l / 2, b + 1.6 + gira / 2, 1.2), "fuoco", 3.4)
        return k
    k = foglio(5, 34, 42, 30, 1.6)          # casa, albero, sole
    q.posa(k & (y > 57), "lavagna", 4.6), q.posa(rett(q, 13, 48, 25, 58), "fuoco", 2.6), q.posa(q.forma((11, 49), (19, 41), (27, 49), dritta=True), "aria", 2.4), q.posa(rett(q, 17, 52, 20.6, 58), "ambra", 3.4), q.posa(q.tondo(39, 42, 3.6), "ambra", 3.6), q.posa(rett(q, 34, 51, 36, 59), "muro", 3.0), q.posa(q.tondo(35, 49, 4.6), "turchese", 1.0)
    for i in range(8):
        q.tratto([(39 + 4.6 * cos(i * pi / 4), 42 + 4.6 * sin(i * pi / 4)), (39 + 6.4 * cos(i * pi / 4), 42 + 6.4 * sin(i * pi / 4))], 0.9, "ambra", 3.0, su="acciaio")
    k = foglio(8, 74, 38, 28, -1.6)          # la sua automobile, vista da otto anni
    q.posa(q.forma((13, 93), (14, 87), (20, 86), (23, 80), (33, 80), (36, 86), (42, 87), (42, 93), dritta=True), "rosa", 2.4), q.posa(rett(q, 24.4, 82, 28, 86), "aria", 8.0), q.posa(rett(q, 29.4, 82, 32.4, 86), "aria", 8.0), q.posa(q.tondo(20, 94, 3.2) | q.tondo(36, 94, 3.2), "buio", 1.0)
    k = foglio(122, 34, 38, 28, -1.4)          # una figura con la gonna e gli occhiali: lei
    q.posa(q.tondo(134, 42, 3.8), "muro", 4.6), q.posa(q.tondo(134, 38.4, 4.2, 2.6), "buio", 1.0), q.posa(q.forma((134, 45), (140, 57), (128, 57), dritta=True), "turchese", 1.2), q.tratto([(131, 42), (137, 42)], 1.2, "fuoco", 3.0), q.tratto([(131, 49), (126, 46)], 1.0, "muro", 4.0), q.tratto([(137, 49), (142, 45)], 1.0, "muro", 4.0), q.posa(q.tondo(150, 45, 2.4) | q.tondo(153.4, 45, 2.4) | q.forma((147.8, 46), (155.8, 46), (151.8, 51), dritta=True), "fuoco", 3.0)
    q.posa(rett(q, 0, 126, 168, 170), "muro", 2.6), q.posa(rett(q, 0, 126, 168, 127.4), "muro", 7.0)          # la cattedra
    g_ = q.tondo(144, 94, 19)          # il mappamondo
    q.ombra_di(g_, -2.6, 3, 1.8, 1.4), q.posa(g_, "turchese", 0.6 + 2.8 * Tela.luce(q.gonfia(g_, 19, 19, 1.0))[0])
    q.posa(g_ & (q.forma((134, 82), (142, 78), (150, 82), (148, 88), (143, 92), (140, 97), (136, 92)) | q.forma((143, 98), (150, 97), (153, 103), (148, 110), (145, 106)) | q.forma((156, 84), (164, 88), (164, 100), (158, 98), (155, 90))), "ambra", 2.6 + 0.06 * (x - 134))
    q.tratto([(150, 74), (163, 80), (167, 95), (160, 109), (146, 116)], 1.6, "ambra", 3.0), q.posa(rett(q, 142, 113, 147, 122), "ambra", 2.4), q.posa(q.tondo(144.6, 124, 12, 3), "ambra", 2.2 + 0.08 * (x - 132))
    q.posa(q.tondo(14, 120, 5.8, 6) | q.tondo(20, 120, 5.8, 6), "fuoco", 1.8 + 0.14 * (x - 10)), q.tratto([(17, 115), (18, 110)], 1.3, "muro", 1.0), q.posa(q.tondo(21.4, 117, 1.5), "ambra", 5.0), q.posa(rett(q, 28, 118, 52, 126), "turchese", 1.4), q.posa(rett(q, 30, 111, 50, 118), "fuoco", 2.0), q.posa(rett(q, 28, 124, 52, 125.4) | rett(q, 30, 116, 50, 117), "acciaio", 5.4)

@luogo("dick")
def _(q):          # il ferramenta: cento cassettini, le seghe appese, le latte di vernice
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "muro", 2.4)
    q.posa(rett(q, 0, 0, 168, 34), "muro", 1.4), q.posa(rett(q, 0, 4, 168, 6.4), "acciaio", 2.4)
    for a, t in ((8, 0), (40, 1), (126, 0), (152, 1)):          # le seghe
        q.tratto([(a, 4), (a, 10)], 1.0, "acciaio", 4.0)
        q.posa(q.forma((a - 4, 9), (a + 5, 9), (a + 6, 16), (a - 5, 16), dritta=True) & ~q.tondo(a, 12.6, 2.2, 1.8), "ambra" if t else "fuoco", 2.2)
        lama = q.forma((a - 5, 16), (a + 6, 16), (a + 2, 36), (a - 3, 36), dritta=True)
        q.posa(lama, "acciaio", 3.0 + 0.24 * (x - a)), q.posa(lama & (x < a - 4 + (y - 16) * 0.1 + 1.0) & (np.mod(y, 2) < 1), "muro", 1.0)
    for i in range(8):          # i cassettini
        for j in range(5):
            a, b = i * 21 + 0.5, 38 + j * 17
            k = rett(q, a, b, a + 20, b + 16)
            q.posa(k, "ambra", 1.3 + 0.5 * ((i * 3 + j * 5) % 3) * 0.6 + 0.012 * x), q.posa(rett(q, a, b, a + 20, b + 1), "ambra", 3.4), q.posa(rett(q, a, b + 15, a + 20, b + 16) | rett(q, a + 19, b, a + 20, b + 16), "muro", 1.6)
            q.posa(rett(q, a + 4, b + 3, a + 16, b + 8), "ambra", 5.0), q.posa(rett(q, a + 5.5, b + 4.6, a + 14 - (i + j) % 4, b + 5.6), "buio", 2.0), q.posa(q.tondo(a + 10, b + 11.6, 1.9), "acciaio", 2.4), q.posa(q.tondo(a + 10.5, b + 11, 1.0), "acciaio", 5.8)
    q.posa(rett(q, 0, 124, 168, 170), "muro", 1.4), q.posa(rett(q, 0, 123, 168, 127), "muro", 5.0), q.posa(rett(q, 0, 123, 168, 124), "muro", 7.6)
    for a, b, mat, t in ((10, 123, "turchese", 1.2), (31, 123, "fuoco", 1.4), (20, 103, "ambra", 2.6), (138, 123, "fuoco", 1.8), (158, 123, "turchese", 1.8)):
        k = rett(q, a - 9, b - 19, a + 9, b)
        q.ombra_di(k, -2, 2, 1.2, 1.6), q.posa(k, "acciaio", 2.0 + 0.20 * (x - a + 9)), q.posa(rett(q, a - 9, b - 15, a + 9, b - 3), mat, t + 0.12 * (x - a + 9)), q.posa(rett(q, a - 5, b - 12, a + 5, b - 6), "ambra" if mat != "ambra" else "fuoco", 5.0 if mat != "ambra" else 2.4), q.posa(q.tondo(a, b - 19, 9, 1.8), "acciaio", 5.2)


@luogo("john")
def _(q):          # il cancello della base al tramonto: le baracche, la sbarra, la bandiera ammainata a metà
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "aria", 1.6 + 8.8 * np.clip(y / 116, 0, 1) ** 1.35)
    for a, b, h, t in ((0, 52, 40, 5.4), (104, 168, 58, 7.4), (118, 168, 62, 8.4), (0, 34, 72, 9.0)):
        q.posa(q.tondo((a + b) / 2, h, (b - a) / 2, 1.5), "aria", t)
    for a, w in ((22, 30), (140, 34)):          # le baracche di lamiera
        k = q.tondo(a, 122, w, 32) & (y < 122)
        q.posa(k, "sera", 3.0 + 2.6 * np.clip((x - a) / w, -0.4, 1)), q.tocca(-0.9, "sera", k & (np.mod(np.arctan2(y - 122, (x - a) * 32 / w), 0.20) < 0.05))
        q.posa(q.tondo(a - 4, 122, w * 0.72, 25) & (y < 122), "buio", 1.6), q.posa(rett(q, a - 11, 106, a + 1, 122), "ambra", 2.6), q.posa(rett(q, a - 16, 104, a - 13, 112) | rett(q, a + 4, 104, a + 8, 112), "ambra", 4.0)
    q.posa(rett(q, 160, 8, 162, 124), "acciaio", 3.0), q.posa(rett(q, 161.2, 8, 162, 124), "acciaio", 5.6), q.posa(q.tondo(161, 7, 2.2), "ambra", 4.6)          # l'asta
    u = 160 - x
    onda = 1.7 * np.sin(u * 0.26)
    k = (u > 0) & (u < 34) & (y - onda > 11) & (y - onda < 33)
    q.posa(k, "acciaio", 5.2 + 0.7 * np.cos(u * 0.26)), q.posa(k & (np.mod(y - onda - 11, 3.4) < 1.7), "fuoco", 2.6 + 0.8 * np.cos(u * 0.26)), q.posa(k & (u < 14) & (y - onda < 22.6), "aria", 1.6)
    for i in range(3):
        for j in range(3):
            q.posa(q.tondo(157 - i * 4, 14 + j * 3.4 + 1.7 * sin((3 + i * 4) * 0.26), 0.7), "acciaio", 6.0)
    q.posa(y > 121, "sera", 1.8), q.posa(rett(q, 0, 121, 168, 122.4), "sera", 5.0)
    q.posa(q.forma((104, 128), (168, 100), (168, 105), (104, 133), dritta=True), "acciaio", 5.4)          # la sbarra
    q.posa(q.forma((104, 128), (168, 100), (168, 105), (104, 133), dritta=True) & (np.mod(x, 13) < 6.5), "fuoco", 2.8)
    q.posa(rett(q, 5, 134, 8, 168) | rett(q, 34, 134, 37, 168), "buio", 0.6), q.posa(rett(q, 1, 112, 41, 135), "buio", 0.6), q.posa(rett(q, 2.4, 113.4, 39.6, 133.6), "fuoco", 1.6), q.posa(scritta(q, "HALT", 21.5, 120, 0), "ambra", 5.0)
    q.tratto([(3, 56), (7, 112)], 1.6, "buio", 1.0), q.tratto([(19, 56), (15, 112)], 1.6, "buio", 1.0), q.tratto([(4, 74), (17, 90)], 1.0, "buio", 1.0), q.tratto([(18, 74), (5, 90)], 1.0, "buio", 1.0), q.posa(rett(q, -1, 42, 23, 57), "buio", 1.0), q.posa(rett(q, 2, 46, 20, 53), "ambra", 3.0), q.posa(q.forma((-4, 43), (11, 34), (26, 43), dritta=True), "buio", 1.4)          # la torretta


@luogo("clyde")
def _(q):          # l'hangar aperto sulla pista: un motore stellare grande così e il bimotore della posta che aspetta
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "sera", 1.6)
    ap = rett(q, 0, 26, 96, 124)
    q.posa(ap, "aria", 2.6 + 8.4 * np.clip((y - 20) / 92, 0, 1) ** 1.2), q.posa(ap & (y > 108), "sera", 2.4)
    for i in range(12):
        q.posa(q.tondo(3 + i * 8, 110 + (i % 2) * 0.6, 1.1), "turchese" if i % 2 else "ambra", 4.6)
    k = q.forma((4, 100), (10, 90), (24, 86), (44, 88), (52, 82), (56, 82), (55, 94), (40, 99), (18, 102), dritta=True)          # il bimotore
    q.posa(k, "acciaio", 1.6 + 0.30 * np.clip(96 - y, 0, 14)), q.posa(q.forma((0, 95), (38, 91), (38, 94), (0, 99), dritta=True), "acciaio", 5.0), q.posa(rett(q, 12, 90, 17, 93), "aria", 9.0), q.posa(q.tondo(21, 96, 4.6, 3.6), "acciaio", 3.0), q.tratto([(16.4, 88), (16.4, 104)], 1.0, "acciaio", 5.0), q.posa(q.tondo(22, 105, 3), "buio", 0.6), q.posa(q.tondo(51, 100, 1.8), "buio", 0.6)
    for a in range(0, 170, 14):          # la copertura
        q.tratto([(a, 0), (a + 7, 13)], 1.2, "sera", 4.4), q.tratto([(a + 7, 13), (a + 14, 0)], 1.2, "sera", 4.4)
    q.posa(rett(q, 0, 13, 168, 16), "sera", 5.0), q.posa(rett(q, 0, 22, 100, 27), "buio", 1.0), q.posa(rett(q, 0, 26, 100, 27), "aria", 7.0), q.posa(rett(q, 95, 22, 102, 128), "sera", 3.4), q.posa(rett(q, 95, 22, 96.4, 128), "aria", 6.6)
    q.posa(y > 124, "sera", 3.0 - 0.02 * (y - 124)), q.tocca(1.6 * sfuma(q.forma((0, 124), (96, 124), (70, 168), (-20, 168), dritta=True), 3), "sera", y > 124)
    cx, cy = 141, 84          # nove cilindri a stella
    a, d = np.arctan2(y - cy, x - cx), np.hypot(x - cx, y - cy)
    q.tocca(-0.8 * campana(d / 36), "sera")
    q.posa((d < 39) & (d > 35.6), "acciaio", 2.0 + 0.045 * (x - cx + 38) - 0.02 * (y - cy)), q.posa(d < 35.6, "buio", 0.8)
    for i in range(9):
        h = i * 2 * pi / 9 - pi / 2
        u, v = (x - cx) * cos(h) + (y - cy) * sin(h), -(x - cx) * sin(h) + (y - cy) * cos(h)
        k = (u > 11) & (u < 32) & (np.abs(v) < 5.4 - 0.05 * np.abs(u - 22))
        q.posa(k, "acciaio", 1.8 + 1.4 * campana((v + 1.5) / 2.4) + 1.0 * np.sign(np.sin(u * 2 * pi / 2.7)) * (u < 27) + 1.0 * cos(h)), q.posa((u > 28) & (u < 34) & (np.abs(v) < 3.4), "acciaio", 4.0 + cos(h)), q.posa((np.abs(v - 4.8) < 0.8) & (u > 9) & (u < 30), "ambra", 2.6)
    q.posa(d < 12.4, "turchese", 0.8 + 0.10 * (x - cx + 12)), q.posa(d < 7, "acciaio", 3.0 + 0.24 * (x - cx)), q.posa(d < 3, "acciaio", 6.0)
    for h in (0.62, 0.62 + 2 * pi / 3, 0.62 + 4 * pi / 3):          # l'elica
        u, v = (x - cx) * cos(h) + (y - cy) * sin(h), -(x - cx) * sin(h) + (y - cy) * cos(h)
        k = (u > 4) & (u < 58) & (np.abs(v) < 2.0 + 3.2 * np.abs(np.sin(np.clip((u - 4) / 54, 0, 1) * pi)) ** 0.7)
        q.ombra_di(k, -2.4, 3, 1.4, 1.6, ("acciaio", "buio", "ambra")), q.posa(k, "sera", 2.6 + 2.6 * campana((v + 1.4) / 1.6)), q.posa(k & (u > 50), "ambra", 4.0)
    q.posa(d < 4.4, "fuoco", 2.6 + 0.3 * (x - cx))


@luogo("robert")
def _(q):          # l'ufficio dopo le cinque: le veneziane, gli schedari, l'orologio che ha sempre ragione
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "lavagna", 3.0)
    q.posa(rett(q, 58, 8, 168, 100), "acciaio", 2.0), q.posa(rett(q, 61, 11, 165, 97), "aria", 5.0 + 0.075 * (y - 11))
    q.posa(rett(q, 61, 11, 165, 97) & (y > 66 + 9 * np.sign(np.sin(x * 0.21)) + 5 * np.sign(np.sin(x * 0.53))), "buio", 2.4)          # la città, dietro
    for i in range(16):          # le lamelle
        b = 11 + i * 5.4
        q.posa(rett(q, 61, b, 165, b + 2.9), "acciaio", 3.2 + 0.012 * (x - 61)), q.posa(rett(q, 61, b, 165, b + 0.9), "acciaio", 5.4)
    for a in (80, 113, 146):
        q.posa(rett(q, a, 11, a + 1, 97), "acciaio", 5.8)
    q.tratto([(158, 12), (158, 112)], 1.0, "acciaio", 5.0), q.posa(rett(q, 156.6, 110, 159.4, 116), "ambra", 4.0)
    for i in range(9):          # le righe di luce sul muro
        b = 58 + i * 8.6
        q.tocca(2.0 * sfuma(q.forma((0, b + 9), (54, b), (54, b + 4), (0, b + 13), dritta=True), 0.5), "lavagna", x < 56)
    k = q.m == q.nomi.index("lavagna")
    q.t[k] = np.minimum(q.t[k], 5.3)
    k = q.tondo(27, 32, 18.4)          # l'orologio: le cinque e uno
    q.ombra_di(k, -2, 3, 1.4, 1.6), q.posa(k, "buio", 1.0), q.posa(q.tondo(27, 32, 16.4), "ambra", 5.3)
    for i in range(12):
        a = i * pi / 6
        q.tratto([(27 + 13 * cos(a), 32 + 13 * sin(a)), (27 + (10.6 if i % 3 == 0 else 11.8) * cos(a), 32 + (10.6 if i % 3 == 0 else 11.8) * sin(a))], 1.4 if i % 3 == 0 else 1.0, "buio", 1.0)
    q.tratto([(27, 32), (31.4, 39.8)], 2.0, "buio", 1.0), q.tratto([(27, 32), (28.2, 20.4)], 1.5, "buio", 1.0), q.tratto([(25, 35.6), (33, 22)], 0.8, "fuoco", 3.0), q.posa(q.tondo(27, 32, 1.7), "fuoco", 2.6)
    for i, a in enumerate((-4, 24, 120, 148)):          # gli schedari
        b0 = 104 if a < 100 else 112
        q.posa(rett(q, a, b0, a + 27, 170), "acciaio", 1.6 + 0.035 * (x - a)), q.posa(rett(q, a, b0, a + 27, b0 + 1), "acciaio", 5.0), q.posa(rett(q, a + 26, b0, a + 27, 170), "buio", 1.0)
        for j in range(4):
            b = b0 + 3 + j * 17
            q.posa(rett(q, a + 2, b, a + 25, b + 15) & ~rett(q, a + 3, b + 1, a + 24, b + 14), "buio", 1.6), q.posa(rett(q, a + 8, b + 3, a + 19, b + 7), "ambra", 5.0), q.posa(rett(q, a + 9, b + 10, a + 18, b + 11.6), "acciaio", 5.6)
    for i in range(6):          # le pratiche di oggi, già in ordine
        q.posa(rett(q, 4, 101 - i * 3, 32 - i % 2, 103.4 - i * 3), ("ambra", "rosa", "turchese")[i % 3], 3.2), q.posa(rett(q, 4, 101 - i * 3, 32 - i % 2, 101.8 - i * 3), "acciaio", 5.4)


@luogo("chris")
def _(q):          # la stazione all'ora di chiusura: il globo che gira, la baia con la luce accesa, la pila dell'olio
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "aria", 1.0 + 9.4 * np.clip(y / 126, 0, 1) ** 1.5)
    rg = np.random.default_rng(41)
    for _ in range(18):
        q.posa(q.tondo(rg.uniform(0, 168), rg.uniform(0, 44), 0.5), "ambra", rg.uniform(2.0, 4.6))
    q.posa(rett(q, 144, 46, 149, 132), "acciaio", 2.4), q.posa(rett(q, 147.4, 46, 149, 132), "acciaio", 5.4)          # il globo sul palo
    g_ = q.tondo(146, 34, 19)
    q.tocca(2.0 * campana(np.hypot(x - 146, y - 34) / 27), "aria"), q.posa(g_, "ambra", 1.8 + 3.0 * Tela.luce(q.gonfia(g_, 19, 19, 1.0))[0]), q.posa(g_ & (np.abs(y - 34 - 0.004 * (x - 146) ** 2) < 7.4), "acciaio", 5.4)
    q.posa(scritta(q, "OIL", 146.5, 31, 0), "fuoco", 2.6)
    q.posa(q.forma((-2, 50), (54, 58), (54, 66), (-2, 60), dritta=True), "fuoco", 2.6), q.posa(q.forma((-2, 60), (54, 66), (54, 68), (-2, 63), dritta=True), "ambra", 4.8)          # l'officina
    q.posa(q.forma((-2, 63), (54, 68), (54, 134), (-2, 140), dritta=True), "acciaio", 3.4)
    q.posa(q.forma((3, 78), (45, 80), (45, 134), (3, 138), dritta=True), "ambra", 3.6 + 0.9 * campana(np.hypot((x - 24) / 16, (y - 90) / 16)))
    neon(q, scritta(q, "LUBE", 25, 68.6, 0), "turchese", 2.4, 1.6, 0.8)
    for a in (12, 26, 39):
        q.posa(rett(q, a, 80, a + 1.6, 86), "buio", 1.0), q.posa(rett(q, a - 4, 86, a + 6, 88), "ambra", 5.4)
    k = q.forma((5, 136), (5, 120), (11, 117), (14, 108), (34, 108), (38, 117), (43, 119), (43, 135), dritta=True)          # il muso di una muscle car, di notte
    q.posa(k, "aria", 1.4), q.posa(q.forma((14, 116), (16, 110), (32, 110), (35, 116), dritta=True), "buio", 1.0), q.posa(rett(q, 8, 122, 40, 128), "buio", 0.8), q.posa(q.tondo(12, 125, 2.4) | q.tondo(36, 125, 2.4), "acciaio", 5.6), q.posa(rett(q, 5, 130, 43, 132), "acciaio", 4.6), q.tratto([(5, 120), (11, 117), (38, 117), (43, 119)], 0.9, "aria", 6.6)
    q.posa(y > 133 + 0.02 * np.abs(x - 84), "sera", 2.2), q.tocca(2.0 * sfuma(q.forma((3, 137), (45, 134), (70, 168), (-10, 168), dritta=True), 3), "sera")
    for j in range(4):          # la piramide dell'olio
        for i in range(4 - j):
            a, b = 122 + i * 11 + j * 5.5, 132 - j * 14
            q.posa(rett(q, a, b - 13, a + 10, b), "fuoco" if (i + j) % 2 else "turchese", 1.6 + 0.20 * (x - a)), q.posa(rett(q, a, b - 13, a + 10, b - 12), "acciaio", 5.6), q.posa(rett(q, a, b - 9, a + 10, b - 5), "ambra", 5.0), q.posa(rett(q, a + 9.2, b - 13, a + 10, b), "buio", 1.0)


@luogo("jill")
def _(q):          # la villa sulla collina: la piscina accesa e tutta Pacific ai suoi piedi
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "aria", 0.6 + 6.4 * np.clip(y / 84, 0, 1) ** 1.4)
    rg = np.random.default_rng(51)
    for _ in range(30):
        q.posa(q.tondo(rg.uniform(0, 168), rg.uniform(0, 50), 0.5), "ambra", rg.uniform(1.8, 4.6))
    q.posa(y > 82, "buio", 1.6)          # la città a griglia
    for i in range(-14, 15):
        for t in np.linspace(0, 1, 13):
            a, b = 60 + i * (4 + 15 * t), 83 + 36 * t ** 1.3
            if rg.random() < 0.72:
                q.posa(q.tondo(a, b, 0.5 + 0.35 * t), "ambra" if rg.random() < 0.8 else "rosa", rg.uniform(2.6, 5.4))
    for j in range(7):
        b = 84 + 36 * (j / 7) ** 1.4
        q.tocca(1.0, "buio", np.abs(y - b) < 0.4)
    q.posa(rett(q, 108, 26, 168, 32), "acciaio", 5.0), q.posa(rett(q, 108, 31, 168, 33), "sera", 3.0)          # la casa: un tetto piatto e tanto vetro
    q.posa(rett(q, 118, 33, 168, 124), "ambra", 2.6 + 1.4 * campana(np.hypot((x - 146) / 20, (y - 52) / 24))), q.tocca(-0.9, "ambra", rett(q, 118, 33, 168, 124) & (y > 96))
    for a in (118, 142, 166):
        q.posa(rett(q, a, 33, a + 1.8, 124), "buio", 1.0)
    q.posa(rett(q, 147, 33, 148, 48), "buio", 1.0), q.posa(q.tondo(147.5, 54, 8.4, 8.4) & (y < 56), "fuoco", 3.0), q.posa(q.tondo(147.5, 56, 6, 1.6), "ambra", 5.4), q.posa(q.forma((146, 124), (146, 104), (152, 98), (168, 98), (168, 124), dritta=True), "muro", 2.0), q.posa(rett(q, 125, 60, 138, 82), "rosa", 2.0), q.posa(q.tondo(131, 70, 4.4), "turchese", 2.6), q.posa(rett(q, 129, 74, 137, 80), "ambra", 5.0)
    palma(q, 14, 30, 100, 23, 4, 0.8), palma(q, 38, 54, 74, 14, 7, 1.0)
    q.posa(rett(q, 0, 121, 168, 128), "acciaio", 4.4), q.posa(rett(q, 0, 121, 168, 122.2), "acciaio", 5.8), q.posa(rett(q, 0, 127, 168, 129), "acciaio", 2.0)
    q.posa(y > 128.6, "turchese", 2.0 + 1.6 * campana(np.hypot((x - 60) / 60, (y - 146) / 14)))
    for i in range(80):          # i riflessi sull'acqua
        a, b = rg.uniform(0, 168), rg.uniform(130, 166)
        q.tratto([(a, b), (a + 4, b - 1.0), (a + 8, b + 0.4)], 1.0, "turchese", rg.choice((1.0, 4.6)), sfila=(0.4, 0.4))


# di giorno, e all'aperto: due materie che agli altri sfondi non servono
LUOGHI = {**LUOGHI, "giorno": rampa((MARE, 7), (MARE, 8), (MARE, 9), (MARE, 10), (MARE, 11), (MARE, 12), (CROMO, 11), (NEUTRO, 12), (NEUTRO, 13)), "siepe": rampa((CIPRESSO, 3), (CIPRESSO, 5), (VERDE, 5), (VERDE, 6), (VERDE, 7), (VERDE, 8), (VERDE, 9), (VERDE, 10)), "pietra": rampa((TERRA, 6), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14))}
GRANA_LUOGHI = {**GRANA_LUOGHI, "giorno": 0.9, "siepe": 0.6}


@luogo("ralph")
def _(q):          # la carrozzeria: la lampada sul tetto abbassato, ancora in fondo grezzo, e un cofano con le fiamme appeso ad asciugare
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "sera", 2.4)
    q.tocca(-0.9, "sera", np.mod(x, 11) < 1), q.tocca(0.5, "sera", (np.mod(x, 11) > 1) & (np.mod(x, 11) < 2))
    q.posa(rett(q, 0, 8, 168, 11), "acciaio", 1.6), q.posa(rett(q, 0, 8, 168, 9), "acciaio", 3.6)
    q.posa(y > 121, "sera", 1.4), q.posa(rett(q, 0, 121, 168, 122), "sera", 4.6)
    q.tocca(3.6 * sfuma(q.forma((14, 34), (36, 34), (66, 124), (-16, 124), dritta=True), 4) * np.clip(1.15 - (y - 34) / 130, 0, 1), "sera"), q.tocca(2.2 * campana(np.hypot((x - 24) / 40, (y - 126) / 8)), "sera", y > 121)
    q.posa(rett(q, 24.4, 0, 25.6, 22), "buio", 0.6), q.posa(q.forma((22, 20), (28, 20), (30, 25), (39, 33), (11, 33), (20, 25), dritta=True), "turchese", 1.0 + 0.09 * (x - 11)), q.posa(q.tondo(25, 33.4, 12, 2.4), "ambra", 5.6)
    # l'auto: parafanghi pieni, vetri a feritoia
    corpo = q.forma((-34, 101), (-16, 98.6), (0, 98), (23, 98), (35, 98.2), (45, 99.6), (51, 103.6), (53, 111), (52.4, 118), (49.6, 122), (20, 123), (-34, 123))
    tetto = q.forma((-26, 100), (-19, 92.4), (-8, 88), (8, 87.6), (17, 90), (23.4, 95), (27, 100))
    q.posa(tetto | corpo, "acciaio", 1.8 + 1.9 * np.clip((117 - y) / 20, 0, 1.3)), q.tocca(1.0 * campana((y - 101) / 1.6), "acciaio", corpo), q.tocca(1.3 * campana((y - 89.6) / 1.2), "acciaio", tetto), q.tocca(-0.9, "acciaio", (np.abs(y - 98.6) < 0.6) & (x < 25) & corpo)
    q.posa(q.forma((-14, 97), (-9, 92.6), (-1, 91.8), (-1, 97), dritta=True), "ambra", 2.8), q.posa(q.forma((2.4, 91.8), (11, 91.8), (16.4, 93.4), (20, 97), (2.4, 97), dritta=True), "ambra", 3.4)          # la carta da mascheratura sui vetri
    q.posa(q.tondo(-8, 100, 5, 2.4), "muro", 4.6), q.posa(q.tondo(23, 103.4, 5, 2.6), "muro", 4.8), q.tocca(1.4, "muro", q.tondo(24, 102.2, 3, 1.0))          # l'antiruggine dove ha lavorato
    q.tratto([(-34, 107), (-6, 107.4), (10, 110), (22, 116)], 1.0, "acciaio", 4.6, sfila=(0.1, 0.5)), q.tratto([(26, 100.6), (38, 100.2), (46, 102), (50.4, 106)], 1.0, "acciaio", 5.8, sfila=(0.3, 0.2)), q.tratto([(0.6, 99), (0.6, 119)], 0.8, "buio", 1.0)          # la linea del parafango che muore nella porta
    q.posa(q.tondo(33.6, 119, 9.4, 8.6) & (y < 123.4), "buio", 0.4), q.posa(q.tondo(33.6, 120.4, 7.6), "buio", 0.2), q.posa(q.tondo(33.6, 120.4, 5.6) & ~q.tondo(33.6, 120.4, 3.9), "acciaio", 6.0), q.posa(q.tondo(33.6, 120.4, 2.6), "fuoco", 2.6), q.posa(q.tondo(50.4, 106, 2.2, 3.2), "ambra", 5.2), q.posa(q.tondo(50.4, 106, 2.2, 3.2) & (x < 49.2), "acciaio", 6.0)
    q.posa(rett(q, 43.4, 114.6, 55.4, 118), "acciaio", 4.6), q.posa(rett(q, 43.4, 114.6, 55.4, 115.6), "acciaio", 6.4)
    # il cofano con le fiamme
    q.tratto([(134, 11), (134, 30)], 1.0, "acciaio", 4.0), q.tratto([(160, 11), (160, 30)], 1.0, "acciaio", 4.0)
    c_ = q.forma((127, 37), (131, 29), (147, 26.6), (163, 29), (168.6, 37), (170, 74), (168, 112), (147, 115), (128, 112), (125.6, 74))
    q.ombra_di(c_, -3, 4, 2.0, 2.0), q.posa(c_, "buio", 0.8 + 1.0 * campana((x - 158) / 5)), q.posa(c_ & ~q.forma((128.4, 38), (132, 30.6), (147, 28.2), (162, 30.6), (167, 38), (168.4, 74), (166.6, 110.6), (147, 113.4), (129.4, 110.6), (127, 74)), "acciaio", 3.4)
    dentro = q.forma((128.6, 38), (132.4, 31), (147, 28.6), (161.6, 31), (166.6, 38), (168, 74), (166.2, 110), (147, 113), (129.8, 110), (127.4, 74))
    fi = np.zeros_like(dentro)
    for pt, w in (([(131, 114), (129, 96), (134, 80), (131, 64), (134, 51)], 8.4), ([(139, 114), (143, 94), (138, 76), (142.6, 58), (140, 41)], 9.4), ([(149, 114), (147, 98), (152, 82), (148, 66), (152, 48), (150, 35)], 9.0), ([(158, 114), (162, 94), (157, 78), (161, 62), (158.4, 47)], 9.0), ([(168, 114), (165, 98), (169, 82), (165.6, 68), (167, 56)], 7.4)):
        fin, k, *_ = q.nastro(pt, lambda t_, w=w: w / 2 * (1.25 - 1.12 * t_ ** 1.1))
        fi[fin] |= k
    fi &= dentro
    giro_ = sfuma(fi, 0.55) > 0.16
    q.posa(giro_ & dentro, "turchese", 2.2), q.posa(fi, "fuoco", 1.6 + 3.6 * np.clip((y - 40) / 44, 0, 1)), q.posa(fi & (y > 84 + 3 * np.sin(x * 0.9)), "ambra", 2.4 + 0.10 * (y - 84))
    q.tocca(1.2 * campana((x - 159 + (y - 60) * 0.06) / 1.4), ("buio", "fuoco", "ambra"), dentro)


@luogo("eddie")
def _(q):          # la bottega: lo specchio con le lampadine, i flaconi in fila, il palo che gira
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "lavagna", 3.0)
    q.tocca(-0.8, "lavagna", (np.mod(y, 12) < 1) | (np.mod(x + 9 * np.mod(np.floor(y / 12), 2), 18) < 1)), q.tocca(0.6, "lavagna", (np.mod(y, 12) > 1) & (np.mod(y, 12) < 2))
    q.tocca(1.9 * campana(np.hypot((x - 90) / 46, (y - 52) / 60)), "lavagna")          # la luce della poltrona
    q.posa(rett(q, -2, 8, 49, 96), "muro", 2.4), q.posa(rett(q, -2, 8, 49, 9.4), "muro", 6.0), q.posa(rett(q, 47.4, 8, 49, 96), "muro", 5.0)          # lo specchio
    sp = rett(q, 0, 17, 40, 88)
    q.posa(rett(q, 0, 16, 41, 89), "buio", 0.6), q.posa(sp, "acqua", 1.2 + 0.020 * (y - 17))
    q.posa(sp & rett(q, 5, 28, 22, 62), "aria", 4.0 + 0.16 * (y - 28)), q.posa(sp & (rett(q, 13, 28, 14, 62) | rett(q, 5, 44, 22, 45)), "acqua", 1.4), q.posa(sp & (y > 78), "acqua", 1.0)          # nello specchio, la finestra sul viale
    q.posa(sp & q.forma((5, 62), (5, 54), (9, 54), (9, 50), (12, 50), (12, 56), (17, 56), (17, 52), (22, 52), (22, 62), dritta=True), "buio", 1.6)
    q.tocca(0.9, "acqua", sp & (np.abs(x + y * 0.7 - 62) < 4.5)), q.tocca(0.7, "acqua", sp & (np.abs(x + y * 0.7 - 72) < 1.4)), q.tocca(0.9, "aria", sp & (np.abs(x + y * 0.7 - 62) < 4.5))
    for a, b in [(44.4, 15 + i * 14.6) for i in range(6)] + [(4 + i * 13.4, 12.6) for i in range(3)]:
        q.tocca(2.0 * campana(np.hypot(x - a, y - b) / 6), ("muro", "lavagna")), q.posa(q.tondo(a, b, 2.9), "ambra", 4.4), q.posa(q.tondo(a + 0.3, b - 0.3, 1.8), "ambra", 5.6)
    q.ombra_di(rett(q, -2, 116, 58, 121), 0, 4, 1.6, 1.8), q.posa(rett(q, -2, 116, 58, 121), "acciaio", 2.8), q.posa(rett(q, -2, 116, 58, 117.2), "acciaio", 5.8)          # la mensola e i flaconi
    def flacone(a, w, h, col, mat, t, tappo="acciaio"):
        b = 116
        k = q.forma((a - w, b), (a - w, b - h * 0.62), (a - w * 0.86, b - h * 0.72), (a - w * 0.34, b - h * 0.80), (a - w * 0.34, b - h), (a + w * 0.34, b - h), (a + w * 0.34, b - h * 0.80), (a + w * 0.86, b - h * 0.72), (a + w, b - h * 0.62), (a + w, b), dritta=True)
        q.posa(k, mat, t + 0.9 * np.clip((x - a) / w, -1, 1)), q.posa(k & (np.abs(x - a - w * 0.5) < 0.6) & (y > b - h * 0.62), mat, t + 2.4), q.posa(k & (y > b - h * 0.48) & (y < b - h * 0.16), "ambra" if col else "acciaio", 5.0), q.posa(k & (np.abs(y - b + h * 0.32) < 0.6) & (np.abs(x - a) < w * 0.6), "buio", 1.6)
        q.posa(rett(q, a - w * 0.42, b - h - 3, a + w * 0.42, b - h), tappo, 4.4)
    flacone(5, 4.6, 21, 1, "turchese", 2.0), flacone(16, 4.4, 25, 0, "fuoco", 2.0), flacone(26.6, 4.2, 19, 1, "siepe", 3.8), flacone(36.4, 4.0, 23, 0, "ambra", 2.4, "fuoco")
    g_ = rett(q, 43, 98, 54, 116)          # il vaso azzurro con i pettini a bagno
    for a, h in ((45.6, 90), (48.6, 88), (51.6, 91)):
        q.posa(rett(q, a - 1.1, h, a + 1.1, 112), "buio", 1.0), q.posa(rett(q, a + 0.2, h, a + 1.1, 112), "acqua", 4.0)
    q.posa(g_ & (y > 101) & (np.mod(x - 44.5, 3) > 1), "turchese", 2.6), q.posa(g_ & (y > 101) & (np.mod(x - 44.5, 3) <= 1), "turchese", 1.0), q.posa(rett(q, 43, 98, 44, 116) | rett(q, 53, 98, 54, 116) | rett(q, 43, 115, 54, 116), "acciaio", 5.4), q.posa(rett(q, 42.4, 97.4, 54.6, 98.8), "acciaio", 6.0)
    # il palo
    cx, w = 146.0, 11.0
    q.tocca(1.7 * campana(np.hypot((x - cx) / 24, (y - 66) / 52)), "lavagna")
    luce = np.clip(0.55 + 0.5 * np.sin(np.clip((x - cx) / w, -1, 1) * 1.4 + 0.5), 0, 1) + 0.35 * campana((x - cx - 4.4) / 1.3)
    vet = rett(q, cx - w, 34, cx + w, 104)
    q.ombra_di(rett(q, cx - w - 2, 14, cx + w + 2, 120), -3, 3, 2, 1.8, "lavagna")
    f = np.mod(y + 0.95 * (x - cx) + 5.0 * np.clip((x - cx) / w, -1, 1) ** 3, 28)
    q.posa(vet, "acciaio", 2.6 + 3.6 * luce), q.posa(vet & (f < 7), "fuoco", 1.0 + 2.8 * luce), q.posa(vet & (f > 14) & (f < 21), "acqua", 0.4 + 2.4 * luce)
    q.tocca(1.0, ("acciaio", "fuoco", "acqua"), vet & (np.abs(x - cx - 4.6) < 0.9))
    for a, b, l in ((27, 34, 13), (104, 111, 13), (111, 117, 9.4), (22, 27, 9)):
        q.posa(rett(q, cx - l, a, cx + l, b), "acciaio", 1.0 + 4.6 * luce), q.posa(rett(q, cx - l, a, cx + l, a + 1), "acciaio", 6.0), q.posa(rett(q, cx - l, b - 1, cx + l, b), "buio", 1.4)
    q.posa(q.tondo(cx, 22, 8.6, 9) & (y < 22.4), "ambra", 4.6 + 0.10 * (x - cx)), q.tocca(1.8 * campana(np.hypot(x - cx, y - 17) / 11), "lavagna"), q.posa(q.tondo(cx, 119, 5.4, 5), "acciaio", 1.4 + 3.6 * luce), q.posa(rett(q, 160, 56, 169, 60) | rett(q, 160, 92, 169, 96), "acciaio", 3.0)
    k = q.m == q.nomi.index("lavagna")
    q.t[k] = np.minimum(q.t[k], 5.0)          # più su la lavagna diventa gesso


@luogo("bill")
def _(q):          # il giardino di un cliente contento: la piscina a fagiolo, il trampolino, l'insegna piantata nella siepe
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "giorno", 1.8 + 4.0 * np.clip(y / 84, 0, 1) ** 1.2)
    for a, b, l, h in ((18, 26, 26, 4.4), (8, 23, 13, 5.0), (30, 22.6, 11, 5.4), (120, 62, 24, 3.6), (132, 59, 11, 4.6)):          # due nuvole buone
        q.posa(q.tondo(a, b, l, h) & (y < b + 2.4), "giorno", 6.6 - 0.22 * (y - b + 4))
    for i in range(24):          # la siepe, e dietro il tetto del vicino
        a = i * 7.4 - 2
        q.posa(q.tondo(a, 80 + 2.4 * sin(i * 2.3), 6.4, 8.4), "siepe", 2.6)
    q.posa(rett(q, 0, 80, 168, 98), "siepe", 2.4)
    r = np.random.default_rng(341)
    for _ in range(260):
        a, b = r.uniform(0, 168), r.uniform(73, 97)
        q.posa(q.tondo(a, b, r.uniform(0.8, 1.9), 1.0) & (q.m == q.nomi.index("siepe")), "siepe", r.uniform(1.0, 3.0) + 2.8 * np.clip((88 - b) / 14, 0, 1))
    q.posa(y > 96, "pietra", 4.2 - 0.02 * (y - 96)), q.posa(rett(q, 0, 96, 168, 97.4), "pietra", 2.0)
    for j, b in enumerate((103, 112, 124, 139)):
        q.tocca(-0.8, "pietra", np.abs(y - b) < 0.5)
    for i in range(-9, 26):
        q.tocca(-0.8, "pietra", np.abs(x - 84 - (i * 13 - 104) * (0.55 + (y - 96) / 70)) < 0.5)
    v = [(3, 122), (6, 111), (20, 104), (42, 103), (66, 107), (92, 108), (114, 109.6), (130, 107.4), (146, 102.6), (163, 104), (173, 114), (172, 132), (150, 146), (110, 150), (60, 150), (20, 142)]
    orlo_, acqua = q.forma(*v), q.forma(*[(a + (2.6 if a < 84 else -2.6) * abs(a - 84) / 84, b + (2.2 if b < 118 else -2.0)) for a, b in v])
    q.ombra_di(orlo_, 0, 1.4, 0.6, 1.2, "pietra"), q.posa(orlo_, "acciaio", 5.6), q.posa(acqua, "turchese", 2.2 + 0.035 * (y - 104))
    q.posa(acqua & ~np.roll(acqua, round(3.4 * K), 0), "acqua", 3.6)          # la fascia di piastrelle
    u_, w_ = x * 0.9 + 3 * np.sin(y * 0.6), (y - 100) * 2.2 + 3 * np.sin(x * 0.35)
    rete = np.abs(np.sin(u_ * 0.36 + w_ * 0.11) + np.sin(w_ * 0.30 - u_ * 0.10)) < 0.20
    q.posa(acqua & rete & (y > 109), "turchese", 4.4)
    for a, b, l in ((14, 118, 6), (34, 126, 8), (140, 113, 6), (158, 122, 5)):
        q.posa(rett(q, a, b, a + l, b + 1) & acqua, "acciaio", 6.0)
    # il trampolino
    q.posa(q.forma((12, 121.4), (44, 118.4), (44, 121), (12, 124.4), dritta=True) & acqua, "turchese", 1.0)
    for a in (3, 12):
        q.tratto([(a, 116), (a, 100), (a + 6, 98.6)], 1.7, "acciaio", 3.4), q.tratto([(a + 0.5, 116), (a + 0.5, 100), (a + 6, 98.2)], 0.8, "acciaio", 6.0)
    q.posa(q.forma((-2, 105.4), (44, 102), (45, 104), (45, 106), (-2, 110), dritta=True), "acqua", 1.4), q.posa(q.forma((-2, 105), (44, 101.6), (44.6, 103.4), (-2, 107.4), dritta=True), "acciaio", 5.8), q.posa(q.forma((26, 103.2), (44, 101.8), (44.6, 103.2), (26, 105), dritta=True), "fuoco", 3.4)
    # l'ombrellone
    q.tratto([(17, 58), (17, 96)], 1.8, "acciaio", 4.0)
    om = q.forma((-12, 68), (-4, 54), (17, 45), (38, 54), (46, 68), (39, 66), (31.6, 68.6), (24, 66.6), (17, 69), (10, 66.6), (2.4, 68.6), (-5, 66), dritta=True)
    ang = (x - 17) / np.maximum(1.5, (y - 43) * 1.24)
    q.posa(om, "acciaio", 5.0 + 0.03 * (x - 17)), q.posa(om & (np.mod(ang * 3.0 + 0.5, 2) < 1), "fuoco", 2.8 + 0.03 * (x - 17)), q.tocca(-0.8, ("acciaio", "fuoco"), om & (y > 63)), q.posa(q.tondo(17, 44.6, 1.5), "ambra", 4.6)
    # l'insegna
    q.tocca(-1.4, "pietra", q.forma((130, 101.4), (147, 98), (149, 99.4), (133, 103), dritta=True)), q.posa(rett(q, 145, 40, 149, 99), "acciaio", 2.6), q.posa(rett(q, 147.6, 40, 149, 99), "acciaio", 5.0)
    def fagiolo(d):
        return q.forma((124 + d, 32), (127 + d, 20 + d), (138, 14 + d), (148, 17.6 + d), (157, 15 + d), (167 - d, 21 + d), (169 - d, 33), (164 - d, 45 - d), (150, 50 - d), (134, 48.4 - d), (126 + d, 42 - d))
    q.ombra_di(fagiolo(0), -2.4, 3, 1.4, 1.2, "giorno"), q.posa(fagiolo(0), "acciaio", 5.8), q.posa(fagiolo(2.0), "turchese", 1.8), q.posa(fagiolo(3.2), "turchese", 3.0 - 0.03 * (y - 32))
    q.posa(rett(q, 129, 26, 165, 39) , "acciaio", 5.8), q.posa(scritta(q, "POOLS", 147.5, 29, 0), "fuoco", 2.4)


def autobus(q, a, b, l, numero, tinta, tono, fari):
    """Un muso tondo di città: la scatola del numero, il parabrezza in due pezzi, quattro fari."""
    x, y = q.x, q.y
    s = l / 28.0
    k = q.forma((a - l, b + 92 * s), (a - l - 0.6, b + 40 * s), (a - l + 1.6, b + 10 * s), (a - l * 0.80, b + 2.4 * s), (a - l * 0.4, b), (a + l * 0.4, b), (a + l * 0.80, b + 2.4 * s), (a + l - 1.6, b + 10 * s), (a + l + 0.6, b + 40 * s), (a + l, b + 92 * s))
    k = (k & (y < b + 60 * s)) | rett(q, a - l + 0.2, b + 40 * s, a + l - 0.2, b + 92 * s)
    q.posa(rett(q, a - l, b + 90 * s, a + l, b + 97 * s), "buio", 0.2)
    for d in (-1, 1):
        q.posa(rett(q, a + d * 19 * s - 5 * s, b + 90 * s, a + d * 19 * s + 5 * s, b + 102 * s), "buio", 0.0)
    q.ombra_di(k, -2, 3, 2, 1.6)
    q.posa(k, "acciaio", 2.8 + 0.055 * (x - a) / s - 0.012 * (y - b)), q.posa(k & (y > b + 55 * s), tinta, tono + 0.030 * (x - a) / s - 0.016 * (y - b - 55 * s)), q.posa(k & (np.abs(y - b - 55 * s) < 1.0), "acciaio", 5.6), q.posa(k & (np.abs(y - b - 57.4 * s) < 0.6), "buio", 1.0)
    q.posa(rett(q, a - 15 * s, b + 4 * s, a + 15 * s, b + 23 * s), "buio", 0.4), q.posa(rett(q, a - 15 * s, b + 4 * s, a + 15 * s, b + 5 * s), "acciaio", 5.0)
    neon(q, scritta(q, numero, a + 0.5, b + 7 * s, 1), "ambra", 4.6, 2.4, 1.6)
    for d in (-1, 1):
        ve = q.forma((a + d * 1.4, b + 27 * s), (a + d * 20 * s, b + 27.6 * s), (a + d * 25 * s, b + 31 * s), (a + d * 25.4 * s, b + 46 * s), (a + d * 21 * s, b + 51.6 * s), (a + d * 1.4, b + 52.4 * s), dritta=True)
        q.posa(ve, "buio", 1.2 + 0.05 * (y - b - 27 * s)), q.tocca(1.5, "buio", ve & (np.abs((x - a) + (y - b) * 0.55 - d * 12 * s - 20 * s) < 2.6)), q.tratto([(a + d * 3, b + 52 * s), (a + d * 14 * s, b + 38 * s)], 1.0, "acciaio", 1.6)
        for e, r_ in ((12.4, 4.4), (21.6, 4.4)):
            fx, fy = a + d * e * s, b + 71 * s
            if fari:
                q.tocca(1.3 * campana(np.hypot(x - fx, y - fy) / 9), ("sera", "acciaio", "buio")), q.tocca(1.0 * campana(np.hypot(x - fx, y - fy) / 7), tinta)
            q.posa(q.tondo(fx, fy, (r_ + 1.2) * s), "acciaio", 5.6), q.posa(q.tondo(fx, fy, r_ * s), "ambra", (5.6 if fari else 2.0) - 0.05 * np.hypot(x - fx, y - fy) ** 2), q.posa(q.tondo(fx + 0.4, fy - 0.4, 1.7 * s), "acciaio", 6.4 if fari else 5.0)
        q.posa(q.tondo(a + d * 24 * s, b + 61.6 * s, 1.8 * s, 1.4 * s), "ambra", 3.4), q.posa(q.tondo(a + d * l * 0.62, b + 3.6 * s, 1.5), "ambra", 4.0)
    q.posa(rett(q, a - 6 * s, b + 65 * s, a + 6 * s, b + 71 * s), "acciaio", 3.0), q.posa(q.tondo(a, b + 68 * s, 2.6 * s), "acciaio", 5.8)
    pa = rett(q, a - l - 1.6, b + 83 * s, a + l + 1.6, b + 91 * s)
    q.posa(pa, "acciaio", 5.6 - 0.36 * (y - b - 83 * s)), q.posa(pa & (np.abs(y - b - 84 * s) < 0.6), "acciaio", 6.6), q.posa(rett(q, a - 7 * s, b + 84.6 * s, a + 7 * s, b + 89.6 * s), "ambra", 3.4)


@luogo("charlie")
def _(q):          # il deposito dopo l'ultima corsa: due musi in fila, i fari che lei sta provando, l'olio per terra che li rimanda
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "sera", 1.4 + 1.2 * (y / 164))
    for a in range(-10, 180, 24):          # le capriate
        q.tratto([(a, 0), (a + 12, 14)], 1.3, "sera", 3.8), q.tratto([(a + 12, 14), (a + 24, 0)], 1.3, "sera", 3.8)
    q.posa(rett(q, 0, 13, 168, 16), "sera", 4.2), q.posa(rett(q, 0, 13, 168, 14), "sera", 6.0)
    for a in (22, 150):
        q.posa(rett(q, a - 14, 17, a + 14, 20), "turchese", 4.4), q.tocca(2.4 * campana(np.hypot((x - a) / 26, (y - 19) / 14)), "sera")
    q.posa(y > 124, "sera", 2.4), q.posa(rett(q, 0, 124, 168, 125), "sera", 4.4)
    autobus(q, 18, 30, 29, "38", "fuoco", 1.8, True), autobus(q, 152, 36, 26, "7", "siepe", 3.6, True)
    for a, w in ((3, 6), (33, 6), (139, 5), (165, 5)):          # i fari sul pavimento bagnato
        q.tocca(3.0 * campana((x - a) / w) * np.clip((168 - y) / 44, 0, 1) * (0.7 + 0.3 * np.sign(np.sin(y * 1.3))), "sera", y > 125)


@luogo("lawrence")
def _(q):          # il salone di papà: la vetrina sul viale, l'auto sotto il telo, i palloncini, il cartello
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "aria", 3.6 + 7.0 * np.clip(y / 100, 0, 1) ** 1.3)
    r = np.random.default_rng(351)
    a = -4
    while a < 170:          # il viale, di là dal vetro
        w, h = r.integers(10, 20), r.integers(66, 88)
        q.posa(rett(q, a, h, a + w, 110), "buio", 2.6)
        for i in range(int(w) // 4):          # chi lavora ancora
            for j in range(6):
                if r.random() < 0.34:
                    q.posa(rett(q, a + 2 + i * 4, h + 3 + j * 5, a + 4 + i * 4, h + 6 + j * 5) & (x < a + w - 1), "ambra", r.uniform(1.6, 4.4))
        a += w
    palma(q, 108, 44, 66, 15, 4, 2.0)
    q.posa(rett(q, 0, 104, 168, 106), "acciaio", 4.4)
    for a in (-1, 55, 120):
        q.posa(rett(q, a, 0, a + 3, 106), "acciaio", 2.4), q.posa(rett(q, a + 2, 0, a + 3, 106), "acciaio", 5.4)
    q.posa(rett(q, 0, 0, 168, 6), "sera", 3.4), q.posa(rett(q, 0, 5, 168, 6), "acciaio", 5.0)
    q.tocca(0.9, ("aria", "buio"), (np.abs(x + y * 0.8 - 176) < 5) & (y < 104) & (y > 6)), q.tocca(0.7, ("aria", "buio"), (np.abs(x + y * 0.8 - 188) < 1.6) & (y < 104) & (y > 6))
    q.posa(y > 106, "muro", 2.4 + 0.02 * (y - 106)), q.tocca(1.5 * campana((x - 142) / 20), "muro", y > 106)
    for b in (109, 113.4, 119.6, 128, 140):          # il pavimento lucido, a lastre
        q.tocca(-1.1, "muro", (np.abs(y - b) < 0.5) & (y > 106))
    for i in range(-7, 8):
        q.tocca(-1.1, "muro", (np.abs(x - 84 - i * 13 * (1 + (y - 106) / 26)) < 0.5) & (y > 106))
    for a in (60, 121):
        q.tocca(1.4, "muro", (np.abs(x - a) < 1.6) & (y > 106) & (y < 136))
    # l'auto sotto il telo
    t_ = q.forma((-30, 128), (-28, 112), (-14, 105), (-6, 92), (4, 84), (22, 83), (33, 87), (42, 99), (56, 103), (64, 109), (66, 124), (52, 122.4), (41, 120.6), (30, 124), (10, 129.4), (-6, 127), dritta=False)
    q.posa(q.tondo(18, 130, 48, 5), "buio", 0.8), q.posa(q.tondo(41, 126, 8.6), "buio", 0.2), q.posa(q.tondo(41, 126, 6.6) & ~q.tondo(41, 126, 5.0), "acciaio", 6.0), q.posa(q.tondo(41, 126, 3.4), "acciaio", 4.6)
    z = q.gonfia(t_, 12, 11, 1.4)
    for a, b, d, e, h in ((-2, 114, 1.7, 15, 0.25), (10, 112, 1.8, 18, 0.10), (21, 114, 1.7, 16, -0.05), (32, 113, 1.8, 17, -0.16), (44, 116, 1.6, 12, -0.10), (55, 117, 1.6, 11, -0.10)):
        k_, s_ = cos(h), sin(h)
        z += 1.8 * campana(np.hypot(((x - a) * k_ + (y - b) * s_) / d, ((y - b) * k_ - (x - a) * s_) / e))
    s, _ = q.luce(z, giro=0.3)
    q.posa(t_, "acciaio", 1.6 + 4.6 * s), q.tratto([(-26, 112), (0, 107), (30, 104.6), (56, 107)], 1.0, "acciaio", 2.2, su="acciaio", sfila=(0.2, 0.4))
    # i palloncini
    for a, b, mat, t in ((40, 44, "ambra", 2.6), (12, 36, "turchese", 1.6), (27, 25, "fuoco", 1.8)):
        q.tratto([(a, b + 14), (a - 1 + (26 - a) * 0.3, b + 30), (25, 84)], 0.8, "acciaio", 4.4)
        k = q.tondo(a, b, 10.4, 12.6)
        s, n = q.luce(q.gonfia(k, 10, 10, 0.8), giro=0.3)
        q.posa(k, mat, t - 0.8 + 3.0 * s), q.posa(q.forma((a - 2, b + 14.6), (a + 2, b + 14.6), (a, b + 11.8), dritta=True), mat, t), q.posa(q.tondo(a + 4, b - 5, 1.7, 2.6, 0.5), "acciaio", 6.0)
    # il cartello
    for a in (133, 159):
        q.posa(rett(q, a, 6, a + 1, 18), "acciaio", 5.0)
    q.ombra_di(rett(q, 125, 17, 168, 56), -2, 3, 1.6, 1.6), q.posa(rett(q, 125, 17, 168, 56), "ambra", 4.8), q.posa(rett(q, 126.6, 18.6, 166.4, 54.4), "fuoco", 1.7 + 0.012 * (x - 126))
    q.posa(scritta(q, "NEW", 146.5, 21.4, 1), "ambra", 5.0), q.posa(scritta(q, "67", 149.5, 37.6, 1), "acciaio", 6.0), q.posa(rett(q, 133, 38, 136, 41) | rett(q, 134, 41, 136, 42) | rett(q, 133, 42, 135, 43), "acciaio", 6.0)


@luogo("johnny")
def _(q):          # la cabina dopo mezzanotte: i quarantacinque giri di costa, la spia rossa, gli aghi che ballano
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "buio", 1.6)
    q.tocca(-0.8, "buio", (np.mod(x, 6) < 1) | (np.mod(y, 6) < 1)), q.tocca(1.4 * campana(np.hypot((x - 146) / 40, (y - 26) / 36)), "buio")          # il muro fonoassorbente
    q.posa(rett(q, 0, 2, 52, 126), "muro", 1.0)          # lo scaffale
    r = np.random.default_rng(361)
    for j, b in enumerate((33, 64, 95, 126)):
        a = 0
        while a < 49:
            w, h = int(r.choice((1, 2, 2, 3))), int(r.integers(21, 26))
            mat = str(r.choice(("fuoco", "ambra", "turchese", "acciaio", "rosa", "acqua", "buio", "muro", "ambra", "acciaio")))
            t = r.uniform(1.4, 3.6) + (1.2 if mat == "acciaio" else 0)
            k = rett(q, a, b - h, a + w, b)
            q.posa(k, mat, t), q.posa(rett(q, a, b - h, a + w, b - h + 1), mat, t + 1.4)
            if w > 1:
                q.posa(rett(q, a, b - h + 4, a + w - 1, b - h + 7 + int(r.integers(0, 5))), "acciaio" if mat != "acciaio" else "fuoco", 4.6), q.tocca(-0.9, dove=rett(q, a + w - 0.5, b - h, a + w, b))
            a += w
        q.posa(rett(q, 0, b, 52, b + 3), "muro", 3.4), q.posa(rett(q, 0, b, 52, b + 1), "muro", 6.2), q.tocca(-1.4 * sfuma(rett(q, 0, b - 30, 52, b - 25), 1.6))
    q.posa(rett(q, 49, 2, 52, 129), "muro", 4.4)
    for a, b, mat in ((14, 53, "fuoco"), (33, 115, "turchese")):          # due di faccia, fuori busta
        q.ombra_di(q.tondo(a, b, 11), -1.6, 2, 1.2, 1.8), q.posa(q.tondo(a, b, 11), "buio", 0.4), q.posa(q.tondo(a, b, 11) & (np.abs(np.mod(np.hypot(x - a, y - b), 2.4) - 1.2) < 0.4) & (np.abs(np.arctan2(y - b, x - a) + 0.8) < 0.5), "acciaio", 3.4), q.posa(q.tondo(a, b, 11) & ~q.tondo(a, b, 10.2) & (x > a), "acciaio", 2.4)
        q.posa(q.tondo(a, b, 5.0), mat, 2.6), q.posa(q.tondo(a, b, 2.2), "buio", 0.4), q.posa(rett(q, a - 3, b - 4, a + 3, b - 3), "ambra", 5.0)
    # la spia
    q.posa(rett(q, 125, 12, 168, 32), "acciaio", 2.0), q.posa(rett(q, 125, 12, 168, 13), "acciaio", 5.0)
    q.tocca(2.6 * campana(np.hypot((x - 147) / 26, (y - 22) / 17)), "buio"), q.posa(rett(q, 127, 14, 167, 30), "fuoco", 2.6 + 0.8 * campana(np.hypot((x - 147) / 16, (y - 22) / 6))), q.posa(scritta(q, "ON AIR", 147.5, 18.6, 0), "ambra", 6.0)
    # il banco: due vu-meter, le manopole, le spie
    q.posa(rett(q, 122, 42, 170, 126), "sera", 3.4), q.posa(rett(q, 122, 42, 170, 43), "sera", 6.4), q.posa(rett(q, 122, 42, 123, 126), "sera", 5.0)
    for j, (b, ago) in enumerate(((47, 0.42), (75, -0.18))):
        q.posa(rett(q, 126, b, 167, b + 25), "buio", 0.4), q.posa(rett(q, 127.4, b + 1.4, 165.6, b + 23.6), "ambra", 4.3 + 1.0 * campana(np.hypot((x - 146.5) / 18, (y - b - 20) / 12)))
        cx, cy = 146.5, b + 26
        d, an = np.hypot(x - cx, y - cy), np.arctan2(x - cx, cy - y)
        q.posa((np.abs(d - 18) < 0.6) & (np.abs(an) < 0.80), "buio", 1.0), q.posa((np.abs(d - 18.4) < 1.0) & (an > 0.36) & (an < 0.80), "fuoco", 2.8)
        for i in range(9):
            h = -0.8 + i * 0.2
            q.tratto([(cx + 18 * sin(h), cy - 18 * cos(h)), (cx + 20.6 * sin(h), cy - 20.6 * cos(h))], 0.9, "buio" if h < 0.36 else "fuoco", 1.0 if h < 0.36 else 2.6)
        q.tratto([(cx, cy - 3), (cx + 19.4 * sin(ago), cy - 19.4 * cos(ago))], 1.2, "buio", 0.4)
        q.posa(q.tondo(cx, b + 23.6, 4.4, 3.4) & (y < b + 23.6), "buio", 0.6)
    for i in range(4):          # le manopole
        a = 129 + i * 11.4
        q.posa(q.tondo(a, 111, 4.4), "buio", 0.4), q.posa(q.tondo(a, 111, 3.4), "acciaio", 2.6 + 0.4 * (x - a)), q.tratto([(a, 111), (a + 3 * sin(i * 1.3 - 1.6), 111 - 3 * cos(i * 1.3 - 1.6))], 1.0, "ambra", 5.4), q.posa(q.tondo(a, 103.4, 1.2), ("fuoco", "turchese", "ambra", "turchese")[i], 4.2)


# --------------------------------------------------------------------------------------------------------------------------- i sei della quarta ondata

def jeb_dietro(q, p):
    q.posa(q.forma((50, 46), (45, 66), (44, 88), (49, 104), (62, 104), (64, 50)), "capelli", 1.0)
    q.chioma([[(52, 50), (46, 72), (50, 104)], [(61, 52), (55, 76), (60, 104)]], 11, 4.4, "capelli", 2.4, seme=401, disordine=1.2, rilievo=1.8)


def jeb_davanti(q, p):
    x, y = q.x, q.y
    q.posa(q.forma((112, 50), (112.6, 66), (113.6, 82), (116, 90), (121, 86), (122, 66), (120, 50)), "capelli", 2.6)
    q.chioma([[(54, 52), (50, 72), (52, 98)], [(62, 52), (59, 68), (59.6, 92)]], 10, 3.8, "capelli", 2.8, seme=402, disordine=0.9, punta=0.6, riga=0.5), q.chioma([[(114, 50), (117, 64), (117, 84)], [(119, 50), (121, 64), (120, 80)]], 6, 3.2, "capelli", 3.8, seme=403, disordine=0.8, punta=0.6)
    # il cappellaccio: feltro bagnato e asciugato mille volte, la tesa va dove vuole lei
    tesa = q.forma((17, 58), (24, 47), (42, 41), (64, 37), (88, 35), (112, 36), (134, 34), (151, 37), (157, 45), (146, 53), (128, 56), (108, 53), (88, 52), (66, 55), (47, 62), (30, 67))
    ombra_sopra(q, tesa, 8, 3.2)
    z = 5.0 * campana((y - 47 - 0.0016 * (x - 84) ** 2 + 2.4 * np.sin(x / 17)) / 7)
    stoffa(q, tesa, "feltro", z, 0.4, 4.8, giro=0.3)
    q.tratto([(19, 60.4), (32, 65), (48, 60), (66, 53.6), (88, 50.6), (108, 51.6), (128, 54.4), (146, 51.4), (155, 45.4)], 1.4, "feltro", 0.2, su="feltro", sfila=(0.2, 0.2))
    cupola = q.forma((49, 46), (47.4, 30), (52, 15), (63, 6.4), (77, 8.6), (88, 13.6), (99, 7), (111, 6.6), (120, 16), (123.4, 31), (122, 45), (104, 48), (84, 48.6), (64, 48.6))
    q.ombra_di(cupola, -2.2, 1.8, 1.2, 2.2, "feltro")
    z = q.gonfia(cupola, 18, 16, 1.8) - 4.0 * campana(np.hypot((x - 87) / 8, (y - 13) / 13)) - 1.6 * campana(np.hypot((x - 60) / 3, (y - 26) / 12))
    stoffa(q, cupola, "feltro", z, 0.6, 4.8, giro=0.3), q.tocca(0.55 * nd_grana(np.random.default_rng(404), q), "feltro")
    na = q.forma((47.4, 35), (64, 38.6), (86, 39.4), (108, 38), (123.4, 34), (122.6, 44.6), (106, 48.4), (84, 49), (64, 49), (48.6, 46))
    q.posa(na, "nero", 0.6 + 1.9 * np.clip((x - 50) / 70, 0, 1)), q.tratto([(48, 37), (64, 40), (86, 40.8), (108, 39.4), (123, 35.4)], 0.9, "nero", 3.6, su="nero")
    # la chiazza di sudore, il buco (di tarma, dice) e l'esca infilata nel nastro
    macchia(q, 74, 33, 10, 1.1, "feltro", 405), q.posa(q.tondo(107, 23, 2.4, 2.1), "nero", 0.0), q.tratto([(105.4, 25), (108.6, 25)], 0.8, "feltro", 5.4)
    q.tratto([(60, 43.6), (66, 38.4), (64, 31)], 1.0, "metallo", 5.4), q.tratto([(60, 43.8), (55, 35), (50, 30)], 3.4, "rosso", 2.8, sfila=(0.1, 0.8)), q.tratto([(60, 43.8), (57, 33), (55.6, 25)], 2.8, "oro", 4.6, sfila=(0.1, 0.8))


def tuta_jeb(q, p):
    """La maglia rossa a tre bottoni e, sopra, la salopette: una bretella sola, l'altra è appesa da dopo la guerra."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 0.8, 4.4, pieghe=pieghe_camicia(), larga=p.get("larga", 0))
    q.tocca(-0.6, "stoffa", m & (np.mod(x, 4.0) < 0.9)), pelle_da(q, (58, 108), (63, 130), (72, 139), (88, 144), (101, 138), (107.5, 129), (112, 108))
    q.tratto([(62.4, 128), (72, 138.6), (88, 144.6), (101.4, 138.2), (108, 128)], 3.2, "stoffa", 2.8), q.tratto([(62.8, 127), (72, 137.4), (88, 143.4), (101, 137), (107.6, 127)], 1.0, "stoffa", 5.0)
    for s, cx in ((-1, 58), (1, 114)):
        b = q.forma((cx + s * 22, 133), (cx + s * 32.6, 138), (cx + s * 7, 161), (cx - s * 5, 157), dritta=True)
        q.ombra_di(b, -1.4, 2.0, 0.9, 1.8, "stoffa"), stoffa(q, b, "jeans", q.gonfia(b, 2.4, 1.8, 0.6), 1.4 + 0.9 * (s > 0), 4.2)
        cucitura(q, [(cx + s * 24, 135.6), (cx - s * 2.6, 156.4)], "filo", 4.6), cucitura(q, [(cx + s * 30.6, 138.6), (cx + s * 5.6, 160)], "filo", 4.6)
    pett = q.forma((53, 155), (119, 155), (123, 176), (49, 176), dritta=True)
    q.ombra_di(pett, -1, -1.6, 0.9, 1.6, "stoffa"), stoffa(q, pett, "jeans", q.gonfia(pett, 3, 2.4, 0.7), 1.6, 4.2), q.tocca(0.5 * nd_grana(np.random.default_rng(406), q), "jeans"), cucitura(q, [(54, 157.6), (118, 157.6)], "filo", 5.0)
    return m


@luogo("jeb")
def _(q):          # nel bosco, di notte: l'alambicco di rame, la serpentina nel barile, le damigiane, e la luna che fa finta di niente
    x, y = q.x, q.y
    r = np.random.default_rng(407)
    q.posa(np.ones_like(q.m, bool), "aria", 1.0 + 4.6 * np.clip(y / 120, 0, 1) ** 1.2)
    for _ in range(34):
        q.posa(q.tondo(r.uniform(0, 168), r.uniform(0, 60), 0.6), "acciaio", r.uniform(3, 6))
    q.tocca(2.4 * campana(np.hypot(x - 24, y - 24) / 26), "aria"), q.posa(q.tondo(24, 24, 11), "ambra", 5.6), q.posa(q.tondo(20, 21, 2.6) | q.tondo(27, 29, 2.0) | q.tondo(28, 19, 1.4), "ambra", 4.2)
    for giro, (quanti, alto, tono) in enumerate(((13, 84, 2.6), (8, 108, 1.2))):          # gli abeti, due file
        for i in range(quanti):
            a, h = (i + 0.5) * 168 / quanti + r.uniform(-4, 4), alto * r.uniform(0.62, 1.0)
            for k in range(7):
                b0, w = 134 - h + k * h / 7.6, 2.4 + k * (1.7 + giro * 0.7)
                q.posa(q.forma((a, b0 - 6), (a + w, b0 + h / 7), (a - w, b0 + h / 7), dritta=True), "lavagna" if giro == 0 else "buio", tono)
    q.posa(y > 126, "buio", 1.0)
    q.tocca(2.8 * campana(np.hypot((x - 138) / 34, (y - 122) / 32)), ("buio", "lavagna", "aria"))          # il fuoco sotto
    for i in range(9):
        a = 124 + i * 3.6
        q.tratto([(a, 126), (a + 1.2 * (-1) ** i, 120), (a + 0.4, 126 - 6 - 6 * abs(sin(i * 2.1)))], 3.4, "ambra" if i % 2 else "fuoco", 4.0, sfila=(0, 0.8))
    luce = lambda a, w: 1.2 + 3.6 * np.clip(0.5 + 0.55 * np.sin(np.clip((x - a) / w, -1, 1) * 1.4 + 0.4), 0, 1) + 1.4 * campana((x - a - w * 0.4) / 2.0)
    cald = q.forma((119, 116), (117, 96), (121, 84), (131, 77), (145, 77), (155, 84), (159, 96), (157, 116))
    q.posa(cald, "ambra", 0.7 * luce(138, 21) - 0.2), q.posa(cald & (np.abs(y - 98) < 1.2), "ambra", 1.0), q.posa(q.forma((128, 78), (131, 66), (145, 66), (148, 78)), "ambra", 0.7 * luce(138, 10))
    for i in range(7):
        q.posa(q.tondo(121 + i * 5.8, 98, 0.9), "ambra", 5.6)
    q.tratto([(138, 67), (140, 52), (154, 48), (163, 58), (164, 84)], 5.6, "ambra", 1.6), q.tratto([(138.8, 66), (141, 53), (154, 49.4), (162, 58.6)], 1.6, "ambra", 5.0)          # il collo di cigno
    q.posa(rett(q, 150, 112, 170, 134), "muro", 1.6)
    for a, h in ((13, 27), (36, 22)):          # le damigiane
        k = q.forma((a - 9.6, 134), (a - 10, 134 - h * 0.5), (a - 5, 134 - h * 0.78), (a - 3, 134 - h), (a + 3, 134 - h), (a + 5, 134 - h * 0.78), (a + 10, 134 - h * 0.5), (a + 9.6, 134))
        q.posa(k, "acciaio", 0.8 + luce(a, 11)), q.posa(k & (y < 134 - h * 0.62), "muro", 0.6 + luce(a, 8)), q.posa(rett(q, a - 2.4, 131 - h, a + 2.4, 134.6 - h), "muro", 5.0), q.posa(scritta(q, "XXX", a, 134 - h * 0.44), "buio", 0.6)
    q.posa(rett(q, 0, 134, 54, 138), "muro", 3.4), q.posa(rett(q, 0, 138, 54, 170), "muro", 1.4)


def tom_dietro(q, p):
    q.posa(q.forma((52, 48), (49.4, 62), (50, 78), (54, 88), (60, 88), (62, 54)), "capelli", 1.0)


def tom_davanti(q, p):
    x, y = q.x, q.y
    for k, g_, n, w, t in ((q.forma((56.6, 82), (52, 70), (50, 56), (56, 48), (64, 50), (62, 62), (60, 72), (59, 80)), [[(55, 50), (52.6, 66), (57, 81)], [(62.6, 50), (60, 64), (59.4, 78)]], 9, 3.2, 2.4), (q.forma((114, 70), (113.6, 56), (117, 50), (119.4, 56), (118, 68)), [[(114.6, 50), (115.4, 60), (115.4, 69)], [(118, 50), (118.6, 58), (117, 67)]], 5, 2.6, 3.4)):
        ombra_capelli(q, k, 1.0), q.posa(k, "capelli", 1.2), q.chioma(g_, n, w, "capelli", t, seme=411, disordine=0.2, riga=0.6)
    # il feltro: la tesa giù davanti e su dietro, il nastro, la piuma. Se lo toglie davanti a ogni porta
    tesa = q.forma((26, 48), (34, 41.6), (54, 38), (84, 36), (114, 37), (134, 41), (144, 47.6), (134, 55), (112, 58.6), (90, 59), (68, 58), (46, 56), (32, 54))
    ombra_sopra(q, tesa, 8, 3.2)
    z = 5.4 * campana((y - 47.4 - 0.0010 * (x - 86) ** 2) / 6.4)
    stoffa(q, tesa, "feltro", z, 0.8, 5.0, giro=0.3)
    q.tratto([(28, 50), (46, 54.8), (68, 56.8), (90, 57.8), (112, 57.4), (133, 53.8), (142, 48.4)], 1.5, "feltro", 0.6, su="feltro", sfila=(0.15, 0.15)), q.tratto([(29, 47.4), (46, 51.4), (68, 53.4), (90, 54.4), (112, 54), (132, 50.8), (141, 46.6)], 0.9, "feltro", 6.2, su="feltro", sfila=(0.3, 0.3))
    cupola = q.forma((52, 47), (53.4, 30), (59, 15.6), (70, 9), (81, 12.4), (91, 14), (101, 9), (111, 12), (117.4, 26), (120.6, 46), (104, 50), (86, 51), (68, 50))
    q.ombra_di(cupola, -2.2, 1.8, 1.2, 2.2, "feltro")
    z = q.gonfia(cupola, 17, 15, 1.6) - 4.4 * campana(np.hypot((x - 91) / 5.4, (y - 15) / 16)) - 2.6 * campana(np.hypot((x - 70) / 4, (y - 26) / 10)) - 2.6 * campana(np.hypot((x - 110) / 4, (y - 25) / 9))          # i due pizzichi e la piega
    stoffa(q, cupola, "feltro", z, 0.8, 5.0, giro=0.3), q.tocca(0.3 * nd_grana(np.random.default_rng(412), q), "feltro")
    na = q.forma((52.6, 36), (68, 40), (86, 41), (104, 40), (119, 36), (121, 46.4), (104, 50.4), (86, 51.4), (68, 50.4), (51.8, 47))
    stoffa(q, na, "nastro", q.gonfia(na, 4, 3, 0.8), 0.8, 4.2), q.tratto([(53, 37), (68, 41), (86, 42), (104, 41), (119, 37)], 0.9, "nastro", 5.4, su="nastro")
    pezza(q, "nastro", 1.6, 4.6, (58, 38), (66, 37), (67, 50), (59, 49), ombra=1.6)
    q.tratto([(62, 46), (56, 33), (48, 18)], 6.4, "rosso", 2.2, sfila=(0.1, 0.7)), q.tratto([(62.6, 45), (57.6, 32), (50, 17)], 2.6, "oro", 4.8, sfila=(0.1, 0.7)), q.tratto([(62, 46), (56, 32), (47.6, 16)], 0.8, "bianco", 6.0, sfila=(0, 0.4))


def principe(q, m):
    """Il quadro grande della giacca sportiva: si vede da due isolati, ed è il suo mestiere."""
    xx = q.x + np.sign(q.x - 85) * (q.y - 126) * -0.12
    for passo, l, d, t in ((13.0, 1.4, 0, -1.3), (13.0, 0.6, 6.5, 1.5)):
        q.tocca(t, "stoffa", m & (np.abs(np.mod(xx + d, passo) - passo / 2) < l)), q.tocca(t, "stoffa", m & (np.abs(np.mod(q.y + d, passo) - passo / 2) < l))


def ombrelli(q, m):
    """La cravatta della ditta: un ombrellino ogni tre dita."""
    for i in range(5):
        for j in range(5):
            a, b = 72 + i * 8.4 + (j % 2) * 4.2, 139 + j * 7.6
            q.posa(m & q.tondo(a, b, 2.9, 2.7) & (q.y < b + 0.3), "bianco", 6.0), q.posa(m & rettangolo(q, a - 0.5, b, a + 0.5, b + 3.0), "bianco", 6.0)


def penne_tom(q, p):
    for a, mat, t in ((119, "oro", 3.6), (123.4, "nero", 1.6), (127.8, "metallo", 3.4)):
        q.posa(rettangolo(q, a, 146, a + 3, 160), mat, t), q.posa(rettangolo(q, a + 2, 146, a + 3, 160), mat, t + 1.8)
    pezza(q, "stoffa", 1.8, 4.4, (113, 157.6), (137, 156), (137.6, 178), (113, 178), orlo=0.9, ombra=1.4)
    k = q.tondo(46, 153, 5.4)
    q.ombra_di(k, -0.8, 1.4, 0.6, 1.6, "stoffa"), q.posa(k, "oro", 3.0 + 0.2 * (q.x - 46)), q.posa(q.tondo(46, 153, 4.2), "bianco", 6.0), scrivi(q, "1", 46.5, 153.4, "rosso", 2.0)


@luogo("tom")
def _(q):          # il giro del quartiere alle sei di sera: villette in fila, lo steccato, la cassetta della posta, il cane che lo conosce già
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "giorno", 3.4 - 2.6 * np.clip(y / 100, 0, 1))
    q.posa(np.ones_like(q.m, bool) & (y > 30), "aria", 3.0 + 8.6 * np.clip((y - 10) / 92, 0, 1) ** 1.1), q.posa(y <= 30, "aria", 3.0 + 1.8 * np.clip(y / 30, 0, 1))
    for a, b, h, t in ((110, 168, 32, 6.4), (126, 160, 28, 7.6), (0, 34, 24, 5.6)):
        q.posa(q.tondo((a + b) / 2, h, (b - a) / 2, 2.2), "aria", t)
    q.posa(q.tondo(6, 84, 20, 26) | q.tondo(164, 78, 18, 30), "siepe", 1.0), q.posa(y > 118, "siepe", 2.6 - 0.02 * (y - 118))
    for a, tinta, t in ((17, "turchese", 2.0), (152, "pietra", 3.4)):          # due case, stesso progetto, colore diverso: decide il geometra
        q.posa(rett(q, a - 27, 78, a + 27, 120), tinta, t), q.tocca(-0.7, tinta, rett(q, a - 27, 78, a + 27, 120) & (np.mod(y, 4) < 0.9))
        q.posa(q.forma((a - 32, 80), (a - 20, 58), (a + 20, 58), (a + 32, 80), dritta=True), "fuoco", 1.0), q.tocca(-0.5, "fuoco", (np.mod(y, 4) < 1) & (y < 80)), q.posa(rett(q, a - 32, 78.6, a + 32, 81), "acciaio", 5.6), q.posa(rett(q, a + 10, 50, a + 17, 66), "fuoco", 1.8)
        for d in (-21, 7):
            q.tocca(1.4 * campana(np.hypot(x - a - d - 7, y - 95) / 9), ("turchese", "pietra")), q.posa(rett(q, a + d, 87, a + d + 14, 103), "acciaio", 6.0), q.posa(rett(q, a + d + 1.4, 88.4, a + d + 12.6, 101.6), "ambra", 4.8), q.posa(rett(q, a + d + 6.4, 88, a + d + 7.6, 102), "acciaio", 6.0), q.posa(rett(q, a + d + 1.4, 88.4, a + d + 12.6, 92), "ambra", 3.4)
        q.posa(rett(q, a - 5, 90, a + 5, 120), "fuoco", 2.6), q.posa(q.tondo(a + 3, 106, 0.9), "ambra", 5.6)
    for i in range(22):          # lo steccato
        a = i * 8
        q.posa(q.forma((a, 144), (a, 124), (a + 2.6, 120.6), (a + 5.2, 124), (a + 5.2, 144), dritta=True), "acciaio", 5.0), q.posa(rett(q, a + 4, 124, a + 5.2, 144), "acciaio", 3.4)
    q.posa(rett(q, 0, 127, 168, 129.4) | rett(q, 0, 137, 168, 139.4), "acciaio", 4.4)
    q.posa(rett(q, 21, 116, 25, 168), "muro", 2.6), q.posa(q.tondo(23, 111, 13, 8) | rett(q, 10, 111, 36, 118), "acciaio", 3.0), q.posa((q.tondo(23, 111, 13, 8) & (y < 107)), "acciaio", 5.4), q.posa(rett(q, 33, 98, 35, 112) | rett(q, 33, 98, 41, 103), "fuoco", 2.6), q.posa(scritta(q, "214", 23, 111), "buio", 1.0)


def juan_dietro(q, p):
    q.posa(q.forma((52, 44), (49, 60), (50, 78), (54, 90), (60, 90), (62, 50)), "capelli", 0.8)


def juan_davanti(q, p):
    L = np.clip(fascia(q, [(52, 48), (62, 31), (80, 21), (100, 20), (116, 32)], 3.0) + 0.8 * fascia(q, [(70, 40), (84, 32), (100, 31), (112, 41)], 2.0), 0, 1)
    m = q.forma((57.6, 80), (52.6, 66), (49.6, 50), (52, 34), (62, 21), (78, 14), (97, 13), (112, 19), (120, 32), (120, 50), (117.4, 66), (114.6, 66), (113.6, 54), (109, 45), (101, 39), (90, 37.6), (79, 40), (70, 45), (64, 54), (60.8, 74))
    ombra_capelli(q, m, 2.0), q.posa(m, "capelli", 1.2)
    q.chioma([[(66, 46), (60, 33), (54, 46), (52, 62), (57, 80)], [(76, 41), (70, 25), (60, 28), (53, 42), (52, 56)], [(88, 38), (84, 20), (72, 17), (60, 25), (53, 40)], [(99, 39), (100, 20), (90, 14), (76, 16), (64, 23)], [(108, 45), (114, 28), (106, 18), (92, 14), (80, 16)], [(113, 55), (119.4, 42), (116, 28), (106, 18), (96, 14)]], 44, 4.0, "capelli", 3.0, seme=421, lustro=L, forza=4.6, disordine=0.4, riga=0.9, punta=0.25, radice=0.06, ordine="fila")
    # le tempie: il filo grigio che non ha cucito lui
    q.chioma([[(63, 52), (57, 58), (55, 68), (58, 80)], [(66, 50), (62, 58), (60, 68), (59.6, 77)]], 8, 2.0, "grigi", 4.2, seme=422, disordine=0.5, riga=0.5, punta=0.5), q.chioma([[(113, 51), (116, 58), (116, 66)], [(116, 47), (118.6, 56), (117.4, 64)]], 4, 1.8, "grigi", 5.0, seme=423, disordine=0.4, punta=0.5)
    # il gessetto da sarto dietro l'orecchio
    k = q.forma((43.6, 66), (47, 61.6), (62, 67.6), (59, 72.6), dritta=True)
    q.ombra_di(k, -0.8, 1.8, 0.7, 1.8), q.posa(k, "celeste", 2.4 + 0.1 * (q.x - 44) - 0.2 * (q.y - 66)), q.tratto([(47.6, 62.6), (61, 68)], 0.9, "celeste", 5.6, su="celeste")


def baffi_juan(q, p, u):
    """Folti, pettinati all'ingiù e poi appena in su: tagliati con le forbici da stoffa."""
    d = {"ride": -1.8, "parla": -1.8, "storto": 0.6}.get(u, 0)
    for s, cx in ((-1, 90.8), (1, 92.2)):
        l = 15.0 - 1.4 * (s > 0)
        a, b = [(cx, 99.8 + d), (cx + s * l * 0.5, 100.0 + d), (cx + s * l * 0.92, 104.6 + d * 1.4), (cx + s * l * 1.14, 103.4 + d * 1.4)], [(cx, 105.4 + d), (cx + s * l * 0.5, 106.6 + d), (cx + s * l * 0.96, 107.6 + d * 1.3), (cx + s * l * 1.16, 104.0 + d * 1.4)]
        k = q.forma(*a, *b[::-1])
        q.ombra_di(k, -0.6, 1.8, 0.8, 1.6, ("pelle", "bianco")), q.posa(k, "capelli", 0.9)
        q.chioma([a, b], 13, 2.4, "capelli", 2.4 + 1.0 * (s > 0), seme=424 + s, disordine=0.2, rilievo=2.0, radice=0.3, punta=0.4, riga=0.6)


def gilet_juan(q, p):
    """Camicia bianca, gilet di panno con le spille appuntate, il metro giallo al collo."""
    x, y = q.x, q.y
    m = camicia_aperta(q, dict(p, apre=152))
    for s, pt in ((-1, [(34, 140), (52, 132), (62, 147), (72, 158), (85, 170), (85, 180), (24, 180), (29, 160)]), (1, [(136, 139), (118, 132), (112, 147), (103, 158), (88, 170), (88, 180), (146, 180), (141, 159)])):
        k = q.forma(*pt)
        q.ombra_di(k, -0.8, 1.8, 0.9, 2.0, "stoffa"), stoffa(q, k, "panno", q.gonfia(k, 5, 4, 0.8), 1.2 + 0.6 * (s > 0), 4.2)
        q.tocca(0.8, "panno", k & (np.mod(x * s + y * 0.12, 7) < 0.8)), cucitura(q, [(pt[1][0] - s * -2.0, 135), (pt[2][0] + s * 2.6, 149), (pt[3][0] + s * 2.6, 160)], "panno", 6.0)
        q.tratto([pt[1], pt[2], pt[3], pt[4]], 1.2, "panno", 5.0 if s > 0 else 3.6, su="panno")
    for i, (mat, a, b) in enumerate((("rosso", 124, 146), ("celeste", 129, 149), ("oro", 126.6, 154), ("bianco", 132, 156))):          # le spille
        q.tratto([(a, b), (a - 3.4, b + 7)], 0.8, "metallo", 5.6), q.posa(q.tondo(a, b, 1.7), mat, 3.4), q.posa(q.tondo(a + 0.5, b - 0.5, 0.8), mat, 6.0)
    for s, pt in ((-1, [(63, 123), (54, 132), (49, 146), (46, 166)]), (1, [(108, 122), (115, 131), (113, 146), (112, 168)])):          # il metro
        from pennello import curva
        c_ = curva(pt, False, 14)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c_, axis=0), axis=1))])
        q.ombra_di(q.forma(*[(a - 3.6, b) for a, b in pt], *[(a + 3.6, b) for a, b in pt[::-1]]), -1.2, 1.8, 0.8, 1.8)
        q.tratto(pt, 7.0, "oro", 3.6 + 0.9 * (s > 0)), q.tratto([(a + 2.8, b) for a, b in pt], 0.9, "oro", 6.0, su="oro")
        for i, v in enumerate(np.arange(2, d[-1], 2.6)):
            a, b = np.interp(v, d, c_[:, 0]), np.interp(v, d, c_[:, 1])
            q.tratto([(a - 3.2, b), (a - (0.4 if i % 4 else -1.6), b)], 0.8, "nero", 0.8, su="oro")
    return m


@luogo("juan")
def _(q):          # la tappezzeria: il pannello trapuntato a rombi, i rotoli di finta pelle, la macchina da cucire con la lampada
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "muro", 2.0 + 2.0 * campana(np.hypot((x - 138) / 50, (y - 70) / 60)))
    p_ = rett(q, 0, 8, 62, 92)          # il pannello, rosso come certe idee
    q.ombra_di(p_, 3, 4, 2, 1.8, "muro"), q.posa(rett(q, -2, 5, 65, 95), "ambra", 1.0)
    u, v = np.mod(x + y, 15.6) / 15.6 - 0.5, np.mod(x - y, 15.6) / 15.6 - 0.5
    q.posa(p_, "fuoco", 1.2 + 2.6 * (1 - 4 * np.minimum(0.25, u * u + v * v)) + 1.6 * (u + 0.1) - 0.8 * v), q.posa(p_ & ((np.abs(u) > 0.46) | (np.abs(v) > 0.46)), "fuoco", 0.6)
    for i in range(12):
        for j in range(14):
            a, b = i * 7.8 + 0.2, j * 7.8 + 0.2
            if (i + j) % 2 == 1:
                q.posa(p_ & q.tondo(a, b, 1.3), "ambra", 5.0)
    for i, (mat, t) in enumerate((("turchese", 2.6), ("acciaio", 4.6), ("fuoco", 2.0), ("ambra", 3.4), ("acqua", 2.4), ("rosa", 2.8))):          # i rotoli in piedi
        a, h = 112 + i * 10.4, (22, 14, 26, 18, 30, 12)[i]
        k = rett(q, a - 4.6, h, a + 4.6, 84)
        q.ombra_di(k, -1.4, 1, 1, 1.4, "muro"), q.posa(k, mat, t - 0.8 + 1.5 * np.clip(0.5 + (x - a) / 9, 0, 1)), q.posa(k & (np.abs(x - a - 2.0) < 0.6), mat, t + 2.0), q.posa(q.tondo(a, h, 4.6, 1.8), mat, t + 1.4), q.posa(q.tondo(a, h, 2.0, 0.9), "buio", 0.8)
    q.posa(rett(q, 100, 84, 170, 88), "muro", 5.4), q.posa(rett(q, 100, 88, 170, 90), "muro", 0.8)
    q.tocca(2.4 * campana(np.hypot((x - 128) / 26, (y - 118) / 22)), "muro")
    q.posa(rett(q, 0, 126, 168, 130), "ambra", 2.4), q.posa(rett(q, 0, 126, 168, 127), "ambra", 4.4), q.posa(y > 130, "buio", 1.4)
    k = q.forma((114, 126), (114, 119), (150, 119), (150, 104), (126, 104), (124, 114), (117, 114), (117, 100), (122, 95), (150, 95), (162, 99), (163, 126), dritta=True)          # la macchina
    q.ombra_di(k, -2, 2, 1.4, 1.6, ("muro", "ambra")), q.posa(k, "buio", 1.8 + 0.9 * (y < 98)), q.posa(k & (np.abs(y - 100) < 0.7) & (x > 124), "ambra", 4.8), q.posa(q.tondo(163, 106, 7) & ~q.tondo(163, 106, 3.4), "acciaio", 4.4), q.tratto([(119.6, 113), (119.6, 119)], 1.0, "acciaio", 6.0), q.posa(rett(q, 134, 88, 140, 95), "fuoco", 3.0), q.posa(rett(q, 133, 87, 141, 88.4) | rett(q, 133, 94, 141, 95.4), "ambra", 4.4)
    for i in range(3):          # le rocchette
        q.posa(rett(q, 6 + i * 13, 114, 14 + i * 13, 126), ("turchese", "rosa", "ambra")[i], 3.0 + 0.2 * (x - 10 - i * 13)), q.posa(rett(q, 4.6 + i * 13, 112.6, 15.4 + i * 13, 114.6) | rett(q, 4.6 + i * 13, 124, 15.4 + i * 13, 126), "ambra", 4.6)


def phyllis_dietro(q, p):
    crespi(q, q.forma((86, 6), (66, 10), (50, 22), (42, 40), (40, 60), (43, 78), (52, 90), (62, 88), (108, 84), (120, 82), (128, 66), (128, 46), (120, 26), (106, 12)), 0.8, 4.2, 431, 520, 14, 15, 1.9)


def phyllis_davanti(q, p):
    x, y = q.x, q.y
    m = q.forma((56.6, 80), (50, 74), (45, 60), (46, 42), (54, 27), (68, 16), (86, 11.6), (104, 15), (118, 27), (125, 44), (124, 62), (118, 76), (115.8, 72), (114, 62), (108, 54), (98, 50), (86, 50.4), (75, 54), (66, 61), (60.6, 71))
    ombra_capelli(q, m, 2.2)
    crespi(q, m, 1.6, 5.0, 432, 560, 18, 17, 1.8)
    # la matita: prima o poi le servirà un numero
    a, b = (45, 60), (72, 38)
    q.tratto([(a[0] - 0.6, a[1] + 1.8), (b[0] - 0.6, b[1] + 1.8)], 3.4, "capelli", 0.4), q.tratto([a, b], 3.4, "oro", 2.6), q.tratto([(a[0] + 0.4, a[1] - 0.6), (b[0] + 0.2, b[1] - 0.6)], 1.2, "oro", 5.6), q.tratto([(41.6, 62.8), (45, 60)], 3.6, "rosso", 3.4), q.tratto([(44.4, 60.4), (46.4, 58.8)], 3.6, "metallo", 5.0)
    for x_, y_ in ((54.6, 97),):          # gli orecchini
        q.posa(q.tondo(x_, y_, 3.2), "bianco", 3.4), q.posa(q.tondo(x_ + 0.6, y_ - 0.7, 1.7), "bianco", 7.0)


def mezze_lenti(q, p, u):
    """Mezze lune sulla punta del naso: sopra ci guarda te, sotto ci legge i numeri di telaio."""
    x, y = q.x, q.y
    for s, (x0, x1) in ((-1, (62.0, 87.4)), (1, (93.4, 116.0))):
        w = x1 - x0
        def lente(d):
            return q.forma((x0 + d, 87.4 + d), (x0 + w * 0.5, 86.8 + d), (x1 - d, 87.4 + d), (x1 - w * 0.10 - d * 0.6, 94.4 - d * 0.4), (x0 + w * 0.5, 98.4 - d), (x0 + w * 0.10 + d * 0.6, 94.4 - d * 0.4))
        f, d_ = lente(0), lente(1.7)
        q.ombra_di(f & ~d_, -0.8, 2.0, 0.7, 1.7, "pelle"), q.tocca(0.7, "pelle", d_), q.posa(f & ~d_, "oro", 2.2 + 0.09 * (x - x0) - 0.10 * (y - 92)), q.tocca(1.9, "pelle", d_ & (np.abs((x - x0) + (y - 88) * 0.9 - w * 0.70) < 1.2))
    q.tratto([(86.8, 90), (90.4, 87.6), (94, 89.6)], 1.8, "oro", 4.6), q.tratto([(62.6, 88.6), (56, 85), (49, 82)], 1.8, "oro", 2.0)
    q.tratto([(50, 83), (47, 98), (50, 116), (56, 130)], 1.2, "oro", 2.6)          # la catenella
    for i in range(9):
        t = i / 8
        q.posa(q.tondo(50 - 4.6 * sin(pi * t * 0.8) + 5 * t, 84 + 46 * t, 1.1), "oro", 5.4)


def golfino(q, p):
    """Golfino senape a coste sulle spalle, camicetta con il fiocco."""
    x, y = q.x, q.y
    m = spalle(q, "maglia", 1.8, 4.8, pieghe=pieghe_camicia(), larga=p.get("larga", 0))
    pelle_da(q, (60, 106), (65, 124), (74, 132), (88, 135), (100, 131), (106, 122), (112, 106))
    for s, pt in ((-1, [(-20, 180), (-20, 150), (12, 143), (38, 137), (54, 128), (62, 134), (66, 150), (70, 180)]), (1, [(190, 180), (190, 150), (158, 143), (134, 137), (117, 127), (110, 134), (108, 150), (105, 180)])):
        k = q.forma(*pt)
        q.ombra_di(k, -s * 1.0, 1.8, 0.9, 2.0, "maglia")
        z = q.gonfia(k, 10, 8, 1.2)
        for cx, cy, sx, sy, h, al in pieghe_camicia():
            z += al * campana(np.hypot(((x - cx) * cos(h) + (y - cy) * sin(h)) / sx, ((y - cy) * cos(h) - (x - cx) * sin(h)) / sy))
        stoffa(q, k, "stoffa", z, 1.0, 4.8), q.tocca(-0.8, "stoffa", k & (np.mod(x + s * y * 0.3, 3.4) < 1.0))
        b_ = [(pt[4][0], pt[4][1]), (pt[5][0], pt[5][1]), (pt[6][0], pt[6][1]), (pt[7][0], pt[7][1])]
        q.tratto(b_, 5.0, "stoffa", 2.8 + 1.0 * (s > 0)), q.tratto([(a - s * 1.8, b) for a, b in b_], 1.0, "stoffa", 5.8)
    for b in (146, 157):
        bottone(q, 109.4 - (b - 146) * 0.1, b, 2.2, "bianco", 3.0, 7.0)
    for pt in ([(86, 138), (74, 133), (66, 138), (69, 147), (80, 145)], [(88, 138), (100, 132), (107, 137), (104, 146), (94, 144)], [(84, 141), (78, 154), (74, 170), (84, 170), (88, 154), (88, 142)], [(88, 141), (94, 153), (98, 168), (90, 168), (87, 154)]):          # il fiocco
        k = q.forma(*pt)
        q.ombra_di(k, -0.8, 1.8, 0.8, 1.7, ("maglia", "pelle", "stoffa")), stoffa(q, k, "maglia", q.gonfia(k, 4, 4, 0.7), 1.8, 4.6)
    k = q.tondo(87, 140, 4.0, 4.4)
    q.ombra_di(k, -0.4, 1.2, 0.6, 1.6, "maglia"), stoffa(q, k, "maglia", q.gonfia(k, 3, 3, 0.6), 2.2, 4.4)
    return m


def timbro_phyllis(q, p):
    k = q.forma((26, 148), (54, 145), (55.6, 159), (27.6, 162), dritta=True)          # la scheda del catalogo, appuntata
    q.ombra_di(k, -1.0, 2.0, 0.8, 1.8, "stoffa"), q.posa(k, "bianco", 6.0), q.tratto([(27, 151), (54.4, 148)], 1.0, "rosso", 3.0, su="bianco")
    for i, l in enumerate((21, 15)):
        q.tratto([(30 + i * 0.4, 154.6 + i * 3.4), (30 + l, 154.6 + i * 3.4 - l * 0.11)], 1.0, "nero", 2.4, su="bianco")
    q.posa(q.tondo(40.6, 147, 1.5), "rosso", 3.4)


@luogo("phyllis")
def _(q):          # la biblioteca dopo la chiusura: gli scaffali, il catalogo a cassettini, la lampada verde, e appesa la targhetta di un telaio
    x, y = q.x, q.y
    r = np.random.default_rng(433)
    q.posa(np.ones_like(q.m, bool), "muro", 1.2)
    for a0, a1 in ((0, 53), (112, 168)):          # gli scaffali
        q.posa(rett(q, a0 - 2, 0, a1 + 3, 170), "muro", 3.0)
        for j in range(3):
            b0, b1 = 3 + j * 29, 28 + j * 29
            q.posa(rett(q, a0, b0, a1, b1), "buio", 0.7)
            a = a0 + 0.6
            while a < a1 - 3:
                w, h = r.uniform(3.0, 6.2), r.uniform(15, 23)
                mat, t = [("fuoco", 1.8), ("lavagna", 3.4), ("ambra", 2.4), ("siepe", 2.0), ("acqua", 2.0), ("pietra", 3.6), ("rosa", 2.0)][r.integers(7)]
                k = rett(q, a, b1 - h, min(a1, a + w), b1)
                q.posa(k, mat, t), q.posa(k & (x < a + 1), mat, t - 1.0), q.posa(k & (x > a + w - 1.2), mat, t + 1.0)
                q.posa(k & ((np.abs(y - b1 + h - 3.4) < 0.6) | (np.abs(y - b1 + 5) < 0.6)), "ambra", 4.6)
                a += w + 0.4
            q.posa(rett(q, a0 - 2, b1, a1 + 3, b1 + 4), "muro", 4.4), q.posa(rett(q, a0 - 2, b1, a1 + 3, b1 + 1), "muro", 6.0)
    q.posa(rett(q, 55, 0, 110, 90), "lavagna", 2.4)
    for a0 in (0, 116):          # il catalogo
        for i in range(4):
            for j in range(4):
                k = rett(q, a0 + i * 14, 96 + j * 12, a0 + i * 14 + 12.6, 106.6 + j * 12)
                q.posa(k, "ambra", 1.8), q.posa(k & (y < 97 + j * 12), "ambra", 3.6), q.posa(rett(q, a0 + i * 14 + 3, 98.4 + j * 12, a0 + i * 14 + 9.6, 101.6 + j * 12), "acciaio", 5.8), q.posa(q.tondo(a0 + i * 14 + 6.3, 104 + j * 12, 1.0), "ambra", 5.6)
    t_ = rett(q, 117, 9, 166, 25)          # la targhetta: il pezzo più bello della collezione
    q.ombra_di(t_, -2, 3, 1.4, 2.0), q.posa(t_, "acciaio", 4.2 + 0.02 * (x - 117)), q.posa(rett(q, 118.4, 10.4, 164.6, 23.6), "buio", 0.8), q.posa(scritta(q, "338176M", 142, 13), "acciaio", 6.0)
    for a, b in ((120, 12), (163, 12), (120, 22), (163, 22)):
        q.posa(q.tondo(a, b, 0.8), "acciaio", 5.0)
    q.tocca(2.6 * campana(np.hypot((x - 22) / 26, (y - 96) / 18)), ("ambra", "muro", "buio"))          # la lampada
    q.posa(rett(q, 20.6, 76, 23.4, 97), "ambra", 4.4), q.posa(q.tondo(22, 78, 19, 11) & (y < 80), "siepe", 3.4 + 0.10 * (x - 22) - 0.16 * (y - 74)), q.posa(rett(q, 3, 79.4, 41, 81), "ambra", 5.6)


def patty_dietro(q, p):
    q.posa(q.forma((58, 30), (45, 46), (40, 68), (42, 90), (36, 104), (30, 110), (38, 117), (52, 116), (64, 104), (104, 100), (112, 112), (126, 116), (137, 110), (129, 102), (125, 86), (127, 62), (120, 40), (106, 28)), "capelli", 1.0)
    L = np.clip(fascia(q, [(38, 78), (52, 74), (66, 76)], 4) + fascia(q, [(112, 74), (128, 72)], 4), 0, 1)
    q.chioma([[(60, 36), (45, 62), (45, 92), (31, 110)], [(62, 42), (51, 70), (52, 98), (40, 115)], [(64, 50), (58, 78), (59, 100), (52, 114)]], 17, 5.0, "capelli", 2.6, seme=441, lustro=L, forza=3.6, disordine=0.4, riga=0.7), q.chioma([[(110, 36), (124, 62), (122, 92), (136, 109)], [(110, 44), (119, 70), (117, 96), (127, 114)], [(110, 50), (114, 78), (112, 98), (117, 112)]], 13, 4.8, "capelli", 3.6, seme=442, lustro=L, forza=3.6, disordine=0.4, riga=0.7)


def patty_davanti(q, p):
    x, y = q.x, q.y
    L = np.clip(fascia(q, [(48, 58), (62, 42), (84, 35), (106, 38), (120, 54)], 3.4), 0, 1)
    m = q.forma((57, 96), (50, 88), (46.6, 70), (47, 50), (55, 34), (70, 25), (90, 22), (108, 27), (120, 40), (124, 58), (122, 78), (118, 88), (116.8, 78), (114.6, 67), (109, 60), (102, 57), (94, 58), (84, 61), (73, 63), (64, 67), (60, 78))
    ombra_capelli(q, m, 2.2), q.posa(m, "capelli", 1.4)
    q.chioma([[(90, 30), (70, 34), (54, 50), (50, 72), (56, 94)], [(90, 34), (76, 41), (62, 54), (55, 70), (57.6, 88)], [(92, 40), (84, 50), (73, 59), (63, 67), (59.8, 79)]], 21, 4.8, "capelli", 2.9, seme=443, lustro=L, forza=3.8, disordine=0.35, riga=0.8, punta=0.25), q.chioma([[(90, 30), (108, 34), (120, 50), (122, 68), (118.4, 86)], [(90, 36), (103, 42), (114, 56), (118, 70), (117.6, 82)], [(91, 40), (99, 46), (108, 56), (114, 65), (116.6, 76)]], 14, 4.6, "capelli", 3.8, seme=444, lustro=L, forza=3.8, disordine=0.35, riga=0.8, punta=0.25)
    q.chioma([[(108, 31), (99, 45), (85, 55), (68, 62)], [(110, 34), (104, 48), (93, 57), (77, 63)], [(111, 38), (109, 50), (102, 57), (91, 60.6)]], 15, 4.6, "capelli", 3.3, seme=446, lustro=L, forza=3.6, disordine=0.35, riga=0.8, punta=0.3)          # la frangia, di traverso
    # il cappellino a scatola, tre spilli e nessuna turbolenza
    lato = q.forma((58, 30), (57, 14), (72, 7.4), (92, 5.6), (110, 9), (116, 16), (116, 31), (100, 26.4), (84, 25.4), (70, 27))
    q.ombra_di(lato, -1.8, 2.6, 1.2, 2.4, "capelli"), stoffa(q, lato, "stoffa", q.gonfia(lato, 12, 9, 1.2), 1.2, 5.0, giro=0.3)
    sopra = q.forma((57, 14), (70, 7), (90, 4.6), (108, 7.6), (116, 15), (102, 15.4), (86, 15), (70, 16.4))
    q.posa(sopra, "stoffa", 5.2 + 0.02 * (x - 86)), q.tratto([(57.4, 15), (70, 17), (86, 15.8), (102, 16), (115.8, 15.8)], 1.1, "stoffa", 1.6, su="stoffa")
    q.tratto([(58, 28), (70, 24.6), (84, 23), (100, 24), (116, 28.6)], 2.4, "seta", 3.6)
    for s in (-1, 1):          # le ali
        for i, l in enumerate((9.6, 7.4, 5)):
            q.tratto([(88 + s * 2, 19 + i * 1.3), (88 + s * l, 17.6 + i * 1.9)], 1.4, "oro", 4.0 + 0.8 * (s > 0), sfila=(0, 0.5))
    q.posa(q.tondo(88, 19.8, 2.4), "oro", 5.4)
    q.posa(q.tondo(55.4, 98, 2.8), "oro", 2.6), q.posa(q.tondo(56, 97.4, 1.5), "oro", 6.0)


def divisa_patty(q, p):
    """Corallo, taglio dritto, colletto bianco; il foulard annodato di lato e le ali guadagnate a forza di notti."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.0, 5.0, pieghe=((22, 150, 3, 14, -0.55, 1.6), (148, 150, 3, 14, 0.55, 1.6), (52, 141, 2, 9, -0.9, 1.1), (120, 140, 2, 9, 0.9, 1.1)), larga=p.get("larga", 0))
    q.tratto([(88, 150), (87.4, 176)], 1.2, "stoffa", 0.6)
    for s in (-1, 1):
        a = 87 + s * 24
        q.tratto([(a + s * 3, 137), (a - s * 2, 152), (a - s * 4, 176)], 1.0, "stoffa", 1.4), q.tratto([(a + s * 4, 137), (a - s * 1, 152), (a - s * 3, 176)], 0.8, "stoffa", 5.8)
    for b in (156, 163):
        bottone(q, 94.6, b, 2.4, "oro", 2.4, 6.0), bottone(q, 80.6, b, 2.4, "oro", 2.4, 6.0)
    f = q.forma((61, 121), (65, 130), (76, 137), (90, 138.6), (102, 133), (108, 121), (113, 127), (112, 139), (100, 149), (86, 152), (70, 148), (59, 138), (56.6, 128))
    q.ombra_di(f, -1.2, 2.4, 1.0, 2.2)
    z = q.gonfia(f, 6, 6, 0.9)
    for a, b, h in ((66, 136, 0.7), (78, 143, 0.35), (92, 144, -0.05), (104, 138, -0.6)):
        z -= 1.8 * campana(np.hypot(((x - a) * -sin(h) + (y - b) * cos(h)) / 1.2, ((x - a) * cos(h) + (y - b) * sin(h)) / 9))
    stoffa(q, f, "seta", z, 1.2, 4.8, lucido=1.6)
    for pt in ([(108, 134), (122, 126), (131, 131), (126, 141), (112, 142)], [(108, 138), (118, 148), (126, 161), (115, 163), (107, 150)]):
        k = q.forma(*pt)
        q.ombra_di(k, -1.0, 2.2, 0.9, 2.0), stoffa(q, k, "seta", q.gonfia(k, 5, 5, 0.8), 1.4, 4.8, lucido=1.6)
    k = q.tondo(109, 138, 4.6, 5.0)
    q.ombra_di(k, -0.6, 1.4, 0.6, 1.8, "seta"), stoffa(q, k, "seta", q.gonfia(k, 4, 4, 0.6), 1.8, 4.6)
    r = np.random.default_rng(445)
    for i in range(70):          # i pois
        a, b = 56 + (i % 14) * 5.8 + (i // 14 % 2) * 2.9, 122 + (i // 14) * 6.6
        q.posa(q.tondo(a, b, 1.2) & (q.m == q.nomi.index("seta")), "bianco", 6.0)
    return m


def ali_patty(q, p):
    for s in (-1, 1):
        for i, l in enumerate((13, 10.4, 7.4)):
            q.tratto([(44 + s * 2, 152 + i * 1.6), (44 + s * l * 0.6, 151.2 + i * 1.8), (44 + s * l, 149.6 + i * 2.2)], 1.6, "oro", 3.4 + 0.9 * (s > 0) + 0.4 * (2 - i), sfila=(0, 0.5))
    q.posa(q.tondo(44, 153.4, 3.8), "oro", 2.0), q.posa(q.tondo(44, 153.4, 2.8), "rosso", 3.4), q.posa(q.tondo(44.6, 152.8, 1.1), "bianco", 6.6)


@luogo("patty")
def _(q):          # il volo delle sette di sera: tre oblò sopra le nuvole, la cappelliera, due poltrone, la spia delle cinture
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "pietra", 3.6 + 1.6 * np.clip((y - 20) / 80, 0, 1) - 0.8 * np.clip((60 - x) / 60, 0, 1))
    q.posa(rett(q, 0, 0, 168, 27), "pietra", 2.4 + 0.08 * y), q.posa(rett(q, 0, 25, 168, 27), "pietra", 6.0), q.posa(rett(q, 0, 27, 168, 30), "pietra", 0.8)          # la cappelliera
    for a in (46, 112):
        q.posa(rett(q, a, 0, a + 1.2, 25), "pietra", 0.8), q.posa(rett(q, a - 16, 18, a - 6, 20.4), "acciaio", 5.6)
    q.posa(rett(q, 119, 4, 165, 17), "buio", 0.6), neon(q, scritta(q, "BELTS", 142, 7), "ambra", 5.4, 2, 0.8, ("buio",))
    for a in (24, 84, 144):          # gli oblò
        f, v = q.tondo(a, 63, 18.6, 24.6), q.tondo(a, 63, 14.2, 20)
        q.posa(f, "acciaio", 4.4 + 0.07 * (x - a) + 0.05 * (y - 63)), q.posa(q.tondo(a, 63, 16, 22), "acciaio", 2.0)
        q.posa(v, "aria", 2.6 + 8.0 * np.clip((y - 43) / 34, 0, 1))
        for i, (d, b, l, t) in enumerate(((-6, 71, 12, 9.6), (7, 74, 11, 10.8), (-2, 79, 16, 11.8), (9, 81, 9, 12.4))):
            q.posa(v & q.tondo(a + d, b, l, 4.0), "aria", t - 0.24 * (y - b)), q.posa(v & q.tondo(a + d + 2, b - 2.2, l * 0.55, 1.4), "aria", 13.4)
        if a == 144:
            q.posa(v & q.tondo(150, 60, 4.6), "ambra", 6.0), q.tocca(1.4 * campana(np.hypot(x - 150, y - 60) / 9), "aria", v)
        if a == 24:          # la punta dell'ala
            q.posa(v & q.forma((8, 66), (40, 57), (40, 59.6), (8, 72), dritta=True), "acciaio", 5.0), q.posa(v & q.tondo(36, 57.6, 1.3), "fuoco", 4.6)
        q.tocca(1.0, "aria", v & (np.abs((x - a) + (y - 63) * 0.7 + 6) < 1.4)), q.posa(v & (y < 47), "pietra", 5.0)
    q.posa(rett(q, 0, 95, 168, 97), "acciaio", 5.0)
    for a in (17, 151):          # le poltrone, a scacchi come usa quest'anno
        k = q.forma((a - 24, 170), (a - 24, 112), (a - 18, 102), (a + 18, 102), (a + 24, 112), (a + 24, 170))
        q.ombra_di(k, -2, 0, 2, 1.4, "pietra"), q.posa(k, "turchese", 1.8 + 0.03 * (x - a) + 0.8 * (np.mod(np.floor(x / 6) + np.floor(y / 6), 2))), q.posa(q.forma((a - 16, 116), (a - 16, 103), (a + 16, 103), (a + 16, 116), dritta=True), "acciaio", 5.8), q.posa(rett(q, a - 16, 114.6, a + 16, 116), "acciaio", 4.0)


def sarge_dietro(q, p):
    q.posa(q.forma((53, 50), (50.4, 62), (51, 76), (54.6, 86), (60, 86), (62, 54)), "capelli", 1.0)


def sarge_davanti(q, p):
    x, y = q.x, q.y
    r = np.random.default_rng(451)
    for k in (q.forma((57, 80), (53, 68), (51.6, 54), (58, 48), (64, 52), (61.6, 66), (59.6, 78)), q.forma((114, 68), (113.6, 54), (118, 50), (119, 58), (117, 67))):          # tagliati a un numero di macchinetta
        ombra_capelli(q, k, 0.8), q.posa(k, "capelli", 2.4)
        yy, xx = np.nonzero(k)
        for i in r.choice(len(yy), 90 if xx.mean() < 86 * K else 34, replace=False):
            a, b = xx[i] / K, yy[i] / K
            q.tratto([(a, b), (a + 0.4, b + 1.9)], 0.9, "capelli", r.uniform(1.0, 6.4), su="capelli")
    # il berretto da fatica, stirato a scatola: la piega è regolamentare, l'altezza no
    cassa = q.forma((49.6, 50), (47.6, 30), (49, 20), (68, 15), (90, 13.4), (110, 15.6), (124, 21), (124.4, 34), (121.6, 51), (106, 46), (88, 44.4), (70, 46), dritta=False)
    ombra_sopra(q, cassa, 3, 2.2)
    z = q.gonfia(cassa, 16, 11, 1.4)
    for a, b, d, e, h in ((60, 34, 1.8, 11, 0.2), (104, 32, 1.8, 11, -0.2), (74, 32, 1.6, 9, 0.1)):
        z += 1.4 * campana(np.hypot(((x - a) * cos(h) + (y - b) * sin(h)) / d, ((y - b) * cos(h) - (x - a) * sin(h)) / e))
    stoffa(q, cassa, "berretto", z, 1.0, 4.8, giro=0.3), q.tocca(0.3 * nd_grana(np.random.default_rng(452), q), "berretto")
    tondo_ = q.forma((49, 20), (62, 11), (86, 7.6), (110, 10), (124, 21), (108, 24), (88, 22.6), (66, 24))
    stoffa(q, tondo_, "berretto", q.gonfia(tondo_, 8, 5, 1.0), 2.6, 3.6), cucitura(q, [(50.6, 22), (66, 25.8), (88, 24.4), (108, 25.8), (122.6, 23)], "berretto", 1.0)
    vis = q.forma((52, 56), (60, 49), (74, 45), (90, 43.6), (107, 45.4), (120, 50), (126, 59), (116, 61), (100, 57.6), (84, 57.6), (68, 61), (56, 65))
    ombra_capelli(q, vis, 3.0), q.tocca(-1.4 * sfuma(np.roll(vis, 5 * K, 0), 1.7), ("pelle", "peli")), stoffa(q, vis, "berretto", q.gonfia(vis, 6, 5, 1.0), 1.4, 4.4, giro=0.3)
    for d in (2.6, 5.4):
        cucitura(q, [(57 + d * 0.3, 61.6 - d), (69, 58 - d), (84, 55.6 - d), (100, 55.6 - d), (115, 58.6 - d)], "berretto", 1.2)
    for i in range(3):          # i galloni, di metallo brunito
        b = 27.6 + i * 3.8
        q.tratto([(79.6, b + 5), (88, b), (96.6, b + 5)], 2.2, "nero", 1.0, su="berretto"), q.tratto([(80, b + 4.2), (88, b - 0.6), (96.2, b + 4.2)], 0.9, "oro", 5.0, su="nero")
    solco(q, [(108.4, 98), (111, 103), (110, 108)], 1.7, 1.5)


def fatica_sarge(q, p):
    """La tela verde da lavoro, stirata con l'amido, il cordone del cronometro intorno al collo."""
    return camicia_kaki(q, p)


def cronometro(q, p):
    x, y = q.x, q.y
    for pt in ([(62, 124), (64, 138), (74, 150), (84, 155)], [(108, 124), (108, 138), (98, 150), (90, 155)]):
        q.tratto([(a - 0.8, b + 1.6) for a, b in pt], 2.4, "nero", 0.4), q.tratto(pt, 2.0, "rosso", 2.6), q.tratto([(a + 0.4, b - 0.4) for a, b in pt], 0.8, "rosso", 5.0)
    k = q.tondo(87, 153, 13.0)
    q.ombra_di(k, -1.6, 2.4, 1.0, 2.4)
    q.posa(rettangolo(q, 84.4, 135.4, 89.6, 141), "metallo", 4.4), q.posa(rettangolo(q, 88, 135.4, 89.6, 141), "metallo", 6.0), q.posa(rettangolo(q, 76, 139, 79, 143), "metallo", 4.0)
    q.posa(k, "metallo", 2.6 + 0.16 * (x - 87) - 0.10 * (y - 153)), q.posa(q.tondo(87, 153, 10.8), "nero", 0.8), q.posa(q.tondo(87, 153, 10), "bianco", 6.0)
    for i in range(12):
        a = i * pi / 6
        q.tratto([(87 + 7.4 * sin(a), 153 - 7.4 * cos(a)), (87 + 9.4 * sin(a), 153 - 9.4 * cos(a))], 0.95, "nero", 0.8, su="bianco")
    q.tratto([(87, 153), (92.8, 148.4)], 1.4, "rosso", 2.6), q.posa(q.tondo(87, 153, 1.5), "nero", 1.0)
    targhetta(q, "SUPPLY", 130, 151, "nero", 0.8, "oro", 5.6, 3, 11)


@luogo("sarge")
def _(q):          # il magazzino della base: casse numerate fino al soffitto, i fusti, la lampada in gabbia, il cartello che nessuno discute
    x, y = q.x, q.y
    r = np.random.default_rng(453)
    q.posa(np.ones_like(q.m, bool), "lavagna", 1.6)
    q.tocca(2.4 * campana(np.hypot((x - 30) / 44, (y - 20) / 50)) + 1.8 * campana(np.hypot((x - 144) / 40, (y - 22) / 40)), "lavagna")
    q.tocca(-0.6, "lavagna", np.mod(x, 9) < 1.2)
    def cassa(a, b, w, h, testo, mat="siepe", t=2.2):
        k = rett(q, a, b, a + w, b + h)
        q.ombra_di(k, -2, 2, 1.4, 1.4), q.posa(k, mat, t + 0.5 * np.sin(np.floor((y - b) / 6.4) * 2.1)), q.posa(k & (np.mod(y - b, 6.4) < 0.9), mat, t - 1.6)
        for u in (a, a + w - 4):
            q.posa(rett(q, u, b, u + 4, b + h), mat, t + 0.9), q.posa(q.tondo(u + 2, b + 3, 0.7) | q.tondo(u + 2, b + h - 3, 0.7), "acciaio", 5.4)
        q.posa(k & (y < b + 1), mat, t + 2.2), q.posa(scritta(q, testo, a + w / 2, b + h / 2 - 3), "ambra", 5.0)
    cassa(-6, 104, 58, 34, "M-37"), cassa(-10, 72, 52, 32, "HOSE", "muro", 3.0), cassa(2, 44, 46, 28, "7-B")
    cassa(116, 98, 58, 40, "413-M"), cassa(122, 64, 50, 34, "PLUGS", "muro", 3.0)
    q.posa(rett(q, 0, 138, 168, 170), "lavagna", 1.0)
    q.posa(rett(q, 128, 6, 165, 34), "buio", 0.6), q.posa(rett(q, 129.4, 7.4, 163.6, 32.6), "ambra", 4.4), q.posa(scritta(q, "SIGN", 146.5, 10) | scritta(q, "HERE", 146.5, 21), "buio", 0.8)
    q.posa(rett(q, 28.6, 0, 30.4, 12), "buio", 0.8), q.posa(q.forma((16, 22), (24, 11), (35, 11), (43, 22), dritta=True), "siepe", 3.0), q.posa(q.tondo(29.6, 24, 6, 5.6), "ambra", 6.0)          # la lampada
    for d in (-4, 0, 4):
        q.tratto([(29.6 + d, 20), (29.6 + d * 1.3, 26), (29.6 + d * 0.5, 31)], 0.8, "buio", 1.4)


# --------------------------------------------------------------------------------------------------------------------------- i sei della quinta ondata

def etichetta(testo, x=129, y=155.4, larga=18):
    """Il nome ricamato sul petto, nell'ovale rosso delle officine."""
    def cuci(q, p):
        q.posa(q.tondo(x, y, larga, 7.6), "rosso", 1.2), q.posa(q.tondo(x, y, larga - 1.2, 6.4), "bianco", 5.0 + 0.05 * (q.x - x)), scrivi(q, testo, x + 0.5, y + 0.2, "rosso", 1.8)
    return cuci


def basette(q, seme, basso=84, tono=2.4, grosse=3.4):
    """I capelli che un cappello lascia fuori: sopra l'orecchio e, di là, un filo."""
    for k, g_, n, w, t in ((q.forma((57, basso), (52.4, basso - 12), (50, 56), (56, 47), (64, 48), (62, 62), (60.4, basso - 10), (59.6, basso - 1)), [[(55, 49), (52.8, 66), (57.4, basso - 1)], [(62.6, 49), (60, 64), (59.6, basso - 4)]], 9, grosse, tono), (q.forma((114, 70), (113.6, 55), (117, 48), (119.6, 55), (118.4, 69)), [[(114.6, 49), (115.4, 60), (115.4, 69)], [(118, 49), (118.8, 58), (117.4, 68)]], 5, 2.8, tono + 1.0)):
        ombra_capelli(q, k, 1.0), q.posa(k, "capelli", tono - 1.2), q.chioma(g_, n, w, "capelli", t, seme=seme, disordine=0.4, riga=0.6)


def wally_dietro(q, p):
    q.posa(q.forma((52, 48), (46, 62), (46, 82), (50, 96), (60, 98), (63, 54)), "capelli", 0.9)
    q.chioma([[(53, 50), (47, 72), (49, 95)], [(61, 52), (55, 76), (58, 97)]], 11, 4.2, "capelli", 2.2, seme=501, disordine=1.2, rilievo=1.7)


def wally_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 502, 96, 2.6, 4.0)
    # il berretto da macchinista, a righine: gonfio, floscio, con la visiera corta mangiata dal grasso
    cassa = q.forma((47, 52), (42, 36), (45, 22), (58, 12.6), (78, 9), (100, 10), (118, 17), (127, 30), (125, 46), (121, 53), (104, 47), (86, 45.6), (66, 48))
    ombra_sopra(q, cassa, 4, 2.6)
    z = q.gonfia(cassa, 20, 17, 1.8)
    for a, b, d, e, h in ((56, 40, 1.9, 10, 0.3), (67, 37, 1.9, 11, 0.12), (79, 35, 1.8, 11, 0.05), (92, 35, 1.8, 11, -0.05), (105, 37, 1.9, 11, -0.15), (117, 41, 1.8, 9, -0.3), (84, 17, 9, 2.0, 0.1)):
        z += 1.7 * campana(np.hypot(((x - a) * cos(h) + (y - b) * sin(h)) / d, ((y - b) * cos(h) - (x - a) * sin(h)) / e))
    stoffa(q, cassa, "tela", z, 1.0, 4.6, giro=0.3)
    lum = q.t.copy()
    riga = np.mod((x - 85) * (1 + 0.0026 * (y - 48)) + 0.6 * np.sin(y / 8), 7.0)
    q.posa(cassa & (riga < 2.7), "righino", 0.5 + lum * 0.9)
    fascia_ = q.forma((47.6, 46), (64, 41.6), (86, 39.4), (106, 41), (124.4, 46), (123, 55), (106, 49.6), (86, 47.8), (66, 50), (49, 55.6))
    q.ombra_di(fascia_, -0.8, -1.6, 0.8, 1.4, ("tela", "righino")), stoffa(q, fascia_, "tela", q.gonfia(fascia_, 4, 4, 0.8), 1.6, 4.0)
    lum = q.t.copy()
    q.posa(fascia_ & (np.mod(x - 85, 5.4) < 2.0), "righino", 0.8 + lum * 0.85)
    vis = q.forma((55, 58), (63, 51), (76, 47.4), (91, 46.6), (106, 48.4), (118, 53), (122.6, 60), (112, 61.6), (98, 59.4), (83, 59.8), (69, 62.4), (59, 64.6))
    ombra_capelli(q, vis, 3.0), q.tocca(-1.3 * sfuma(np.roll(vis, 5 * K, 0), 1.7), ("pelle", "peli")), stoffa(q, vis, "tela", q.gonfia(vis, 6, 5, 1.0), 1.4, 4.2, giro=0.3)
    lum = q.t.copy()
    q.posa(vis & (np.mod(x - 85, 6.2) < 2.4), "righino", 0.6 + lum * 0.85)
    macchia(q, 74, 56, 6.0, 1.9, ("tela", "righino"), 503), macchia(q, 104, 55, 4.6, 1.6, ("tela", "righino"), 504), macchia(q, 60, 28, 5.0, 1.5, ("tela", "righino"), 505)
    # gli occhiali da saldatore, tirati su: due oblò verdi e la fascia di gomma
    q.tratto([(45, 38), (62, 32.4), (86, 30), (108, 32), (125, 38)], 5.0, "nero", 1.0), q.tratto([(46, 36.8), (62, 31.2), (86, 28.8), (108, 30.8), (124, 36.6)], 1.0, "nero", 3.6, su="nero")
    for s, a, w in ((-1, 73, 11.4), (1, 99, 10.6)):
        f = q.tondo(a, 30, w, 10.6)
        q.ombra_di(f, -1.6, 2.4, 1.0, 2.2, ("tela", "righino"))
        q.posa(f, "metallo", 2.4 + 0.18 * (x - a) - 0.18 * (y - 30)), q.posa(q.tondo(a, 30, w - 2, 8.6), "nero", 0.8)
        v = q.tondo(a, 30, w - 3.2, 7.4)
        q.posa(v, "lente", 1.4 + 0.16 * (x - a) - 0.24 * (y - 30)), q.posa(v & (np.abs((x - a) + (y - 30) * 0.8 - 2.4) < 1.2), "lente", 6.0), q.posa(v & (np.abs((x - a) + (y - 30) * 0.8 - 5.4) < 0.5), "lente", 5.0)
        for h in range(8):
            q.posa(q.tondo(a + (w - 0.9) * cos(h * pi / 4 + 0.4), 30 + 9.7 * sin(h * pi / 4 + 0.4), 0.6), "nero", 1.0)
    q.tratto([(84, 30), (89, 28.8)], 3.0, "metallo", 4.2)
    striscia(q, [(60, 92), (67, 97), (76, 98.6)], 5.4, 2.0), striscia(q, [(103, 104), (109, 100), (113, 95)], 4.0, 1.6), macchia(q, 92, 89, 2.4, 1.3, "pelle", 506)


def baffi_wally(q, p, u):
    """Grigi e corti, con il grasso da una parte sola: quella della mano che li liscia."""
    baffi_sam(q, p, u), macchia(q, 82, 104, 4.4, 2.2, "capelli", 507)


def moneta_wally(q, p):
    """Il mezzo dollaro che sta in piedi sulla testata, con il motore al minimo: lo porta appeso a una catenella da lavandino."""
    etichetta("WALLY", 129, 155.4, 19)(q, p)
    for a, b, n in (((68, 132), (84, 149), 9), ((104, 131), (89, 149), 8)):
        for i in range(n):
            u = i / (n - 1)
            x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + 2.4 * sin(pi * u)
            q.posa(q.tondo(x, y, 1.1), "metallo", 2.6), q.posa(q.tondo(x + 0.3, y - 0.3, 0.6), "metallo", 6.0)
    k = q.tondo(86.6, 154.4, 6.4)
    q.ombra_di(k, -1.0, 1.8, 0.8, 2.0), q.posa(k, "metallo", 3.0 + 0.24 * (q.x - 86.6) - 0.2 * (q.y - 154.4)), q.posa(k & ~q.tondo(86.6, 154.4, 5.2), "metallo", 5.8)
    q.posa(q.tondo(86.4, 152.8, 2.0, 2.4) | q.forma((83.6, 158.4), (84.6, 155.4), (88.6, 155.4), (90, 158.4), dritta=True), "metallo", 1.2)


@luogo("wally")
def _(q):          # il retro dell'officina: il paranco, un motore a mezz'aria, e gli altri in fila con il cartellino di qualcun altro
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "muro", 2.4 - 0.012 * y), q.tocca(2.6 * campana(np.hypot((x - 26) / 46, (y - 34) / 54)), "muro")
    for b in range(0, 170, 9):          # i mattoni
        q.tocca(-0.9, "muro", np.abs(y - b) < 0.5), q.tocca(-0.9, "muro", (np.abs(np.mod(x + (b // 9 % 2) * 9, 18) - 9) < 0.5) & (y > b) & (y < b + 9))
    q.posa(rett(q, 0, 7, 168, 14), "acciaio", 2.0 + 0.3 * (y < 9)), q.posa(rett(q, 0, 12.6, 168, 14), "acciaio", 0.6)          # la trave
    q.posa(rett(q, 16, 3, 34, 18), "ambra", 3.0), q.posa(rett(q, 16, 3, 34, 5), "ambra", 4.8), q.posa(q.tondo(25, 11, 4), "buio", 1.0), q.posa(q.tondo(25, 11, 2), "acciaio", 5.0)
    for i in range(9):          # la catena
        q.posa(q.tondo(25, 21 + i * 4.4, 1.7, 2.6) & ~q.tondo(25, 21 + i * 4.4, 0.7, 1.5), "acciaio", 4.8 - i % 2)
    q.tratto([(25, 58), (28, 62), (25, 66), (21, 63)], 1.8, "acciaio", 5.0), q.tratto([(24, 66), (8, 78)], 1.2, "acciaio", 3.6), q.tratto([(25, 66), (44, 78)], 1.2, "acciaio", 4.6)
    def otto(a, b, mat, t, cartello):          # un otto in linea visto di fianco: lungo come un vagone
        q.posa(rett(q, a, b, a + 52, b + 9), mat, t + 1.0), q.posa(rett(q, a, b, a + 52, b + 1.4), mat, t + 3.0), q.posa(rett(q, a - 2, b + 9, a + 54, b + 26), mat, t), q.posa(rett(q, a + 2, b + 26, a + 48, b + 33), "acciaio", 1.6), q.posa(rett(q, a + 2, b + 26, a + 48, b + 27), "acciaio", 4.0)
        for i in range(8):
            q.posa(rett(q, a + 3 + i * 6.2, b - 3.4, a + 4.6 + i * 6.2, b), "acciaio", 5.6), q.posa(q.tondo(a + 4 + i * 6.2, b + 14, 2.0), "buio", 0.8), q.posa(q.tondo(a + 4.4 + i * 6.2, b + 13.6, 0.8), "acciaio", 3.0)
        q.posa(q.tondo(a - 3, b + 18, 6.6), "acciaio", 1.4), q.posa(q.tondo(a - 3, b + 18, 5.0) & ~q.tondo(a - 3, b + 18, 2.0), "acciaio", 3.0)
        k = rett(q, a + 14, b + 15, a + 14 + 6 * len(cartello) + 4, b + 25)
        q.posa(k, "ambra", 5.0), q.posa(scritta(q, cartello, a + 16 + 3 * len(cartello), b + 17), "buio", 0.8)
    otto(0, 80, "turchese", 1.4, "268")
    q.posa(rett(q, 112, 60, 168, 63), "acciaio", 3.6), q.posa(rett(q, 112, 103, 168, 106), "acciaio", 3.6), q.posa(rett(q, 122, 40, 125, 150), "acciaio", 2.0)          # lo scaffale degli altri
    def testa(a, b, mat, t):
        q.posa(q.forma((a, b), (a + 3, b - 13), (a + 27, b - 13), (a + 30, b), dritta=True), mat, t + 0.04 * (x - a)), q.posa(q.forma((a + 3, b - 13), (a + 27, b - 13), (a + 26, b - 11), (a + 4, b - 11), dritta=True), mat, t + 2.4)
        for i in range(4):
            q.posa(q.tondo(a + 6 + i * 6, b - 5.4, 2.0), "buio", 0.8)
        q.posa(q.tondo(a + 15, b - 18, 7, 5.6), "acciaio", 2.6), q.posa(q.tondo(a + 15, b - 21, 8.6, 2.4), "acciaio", 5.0)
    testa(126, 60, "fuoco", 1.0), testa(130, 103, "ambra", 1.4)
    for a, b, s in ((144, 74, "NOT"), (144, 85, "MINE")):
        if s == "NOT":
            q.posa(rett(q, 128, 69, 162, 96), "acciaio", 5.8)
        q.posa(scritta(q, s, a + 1, b - 1), "fuoco", 1.8)
    q.posa(y > 142, "buio", 1.0), q.tocca(1.0 * campana((x - 34) / 30), "buio", y > 142)


def erica_dietro(q, p):
    q.posa(q.forma((58, 34), (48, 48), (46, 70), (50, 90), (60, 96), (66, 60)), "capelli", 1.0)
    # la coda alta: scappa da sotto la bustina e scende dietro la spalla
    m = q.forma((52, 36), (40, 30), (28, 38), (21, 56), (20, 78), (25, 98), (20, 116), (30, 113), (37, 118), (43, 102), (43, 82), (41, 64), (45, 52), (55, 48))
    L = np.clip(fascia(q, [(18, 62), (30, 58), (44, 62)], 5) + 0.7 * fascia(q, [(22, 92), (34, 88), (44, 92)], 4), 0, 1)
    q.posa(m, "capelli", 1.0), q.chioma([[(54, 38), (36, 36), (25, 58), (24, 84), (22, 113)], [(54, 42), (39, 43), (31, 62), (31, 88), (30, 112)], [(54, 46), (45, 50), (38, 66), (39, 92), (37, 115)]], 20, 4.8, "capelli", 2.8, seme=511, lustro=L, forza=3.8, disordine=0.5, riga=0.7)
    k = q.forma((46, 35), (52, 33), (55, 47), (49, 50))
    q.posa(k, "rosso", 2.6 + 0.2 * (q.x - 50))


def erica_davanti(q, p):
    x, y = q.x, q.y
    L = np.clip(fascia(q, [(50, 52), (62, 40), (84, 34), (106, 37), (119, 50)], 3.2), 0, 1)
    m = q.forma((58, 86), (52, 72), (49.6, 54), (55, 36), (70, 26), (90, 23), (108, 28), (118.6, 40), (120, 56), (117.6, 72), (115.4, 78), (114.6, 64), (111, 56), (103, 60), (95, 62), (86, 62.6), (76, 62), (67, 62), (62, 66), (60, 78))
    ombra_capelli(q, m, 2.0), q.posa(m, "capelli", 1.3)
    q.chioma([[(66, 30), (56, 44), (52, 60), (57.4, 84)], [(70, 34), (62, 48), (58, 62), (59.4, 78)]], 10, 4.2, "capelli", 2.7, seme=512, lustro=L, forza=3.4, disordine=0.4, riga=0.7, punta=0.4), q.chioma([[(106, 30), (116, 42), (118.6, 58), (116.4, 76)], [(104, 34), (112, 46), (115.6, 58), (115.6, 70)]], 7, 3.8, "capelli", 3.6, seme=513, lustro=L, forza=3.4, disordine=0.4, riga=0.7, punta=0.4)
    q.chioma([[(72, 32), (66, 48), (66, 62)], [(80, 30), (75, 47), (76, 62.6)], [(88, 30), (86, 47), (87, 63)], [(96, 31), (97, 47), (98, 62)], [(104, 34), (107, 48), (110, 57.6)]], 25, 4.4, "capelli", 3.1, seme=514, lustro=L, forza=3.6, disordine=0.45, riga=0.7, punta=0.35)          # la frangia
    # la bustina da maschera, di traverso, con il gallone d'oro
    lato = q.forma((49, 41), (52, 25), (64, 14), (82, 7.6), (102, 6), (117, 10), (119, 22), (115.4, 33), (100, 30), (84, 30.4), (66, 34))
    q.ombra_di(lato, -1.8, 2.8, 1.2, 2.4, "capelli")
    z = q.gonfia(lato, 12, 10, 1.2) - 2.6 * campana(((y - 17) + 0.22 * (x - 86)) / 1.6)
    stoffa(q, lato, "stoffa", z, 1.0, 4.8, giro=0.3)
    q.tratto([(50.4, 38.4), (66, 31.6), (84, 28), (100, 27.6), (116, 30.6)], 2.6, "oro", 2.2), q.tratto([(50.4, 37.6), (66, 30.8), (84, 27.2), (100, 26.8), (116, 29.8)], 1.1, "oro", 5.6, su="oro")
    q.tratto([(55, 26), (68, 18), (84, 12.6), (102, 11), (118, 14.6)], 1.0, "oro", 4.0)
    k = q.tondo(101, 19.6, 5.0)
    q.ombra_di(k, -0.6, 1.2, 0.6, 1.4, "stoffa"), q.posa(k, "oro", 2.6 + 0.3 * (x - 101)), q.posa(q.forma(*[(101 + (4.0 if i % 2 == 0 else 1.7) * sin(i * pi / 5), 19.6 - (4.0 if i % 2 == 0 else 1.7) * cos(i * pi / 5)) for i in range(10)], dritta=True), "bianco", 6.4)
    q.posa(q.tondo(55.4, 97, 2.4), "bianco", 3.6), q.posa(q.tondo(56, 96.4, 1.2), "bianco", 6.8)


def giacca_maschera(q, p):
    """Rossa come la poltrona numero uno: colletto dritto, alamari e due file di bottoni."""
    m = spalle(q, "stoffa", 0.9, 4.9, pieghe=((22, 150, 3, 14, -0.55, 1.6), (148, 150, 3, 14, 0.55, 1.6), (52, 141, 2, 9, -0.9, 1.1), (120, 140, 2, 9, 0.9, 1.1)), larga=p.get("larga", 0))
    pelle_da(q, (60, 106), (65, 122), (76, 131), (88, 134), (99, 130), (106, 121), (112, 106))
    for s, cx in ((-1, 63), (1, 107)):
        pezza(q, "stoffa", 1.2 + 0.9 * (s > 0), 4.2, (cx - s * 2, 117), (cx + s * 5, 123), (cx + s * 3, 134), (cx - s * 9, 143), (cx - s * 21, 146.6), (cx - s * 20.6, 136), (cx - s * 11, 131), raggio=2.4, alto=2.2, orlo=1.0)
        q.tratto([(cx - s * 1.6, 118), (cx - s * 10, 129.6), (cx - s * 20.4, 135)], 1.6, "oro", 3.0 + 1.4 * (s > 0)), q.tratto([(cx + s * 3, 134), (cx - s * 9, 143), (cx - s * 20.6, 146.6)], 1.0, "oro", 2.4 + 1.4 * (s > 0))
        # le spalline con la frangia
        k = q.forma((87 + s * 47, 138), (87 + s * 66, 144), (87 + s * 71, 151), (87 + s * 62, 155), (87 + s * 45, 147), dritta=False)
        q.ombra_di(k, -1.0, 2.0, 0.8, 1.8, "stoffa"), stoffa(q, k, "oro", q.gonfia(k, 4, 4, 0.8), 1.2, 4.2)
        for i in range(8):
            a, b = 87 + s * (50 + i * 2.8), 150 + i * 0.9
            q.tratto([(a, b), (a + s * 0.6, b + 7.4)], 1.5, "oro", 1.6 + 3.0 * (i % 2))
    q.tratto([(87, 146), (87, 176)], 1.2, "stoffa", 0.4)
    for i in range(3):
        b = 152 + i * 7.4
        q.tratto([(72, b + 1.0), (102, b + 0.2)], 2.4, "oro", 1.6), q.tratto([(72, b + 0.4), (102, b - 0.4)], 1.0, "oro", 5.2, su="oro")
        bottone(q, 71, b, 2.7, "oro", 2.2, 6.0), bottone(q, 103, b - 0.4, 2.7, "oro", 2.6, 6.0)
    return m


@luogo("erica")
def _(q):          # il botteghino del cinema all'aperto: le lampadine, la macchina del popcorn, il rotolo dei biglietti, i prezzi
    x, y = q.x, q.y
    r = np.random.default_rng(515)
    q.posa(np.ones_like(q.m, bool), "aria", 1.6 + 7.4 * np.clip(y / 124, 0, 1) ** 1.3)
    for _i in range(26):
        q.posa(q.tondo(r.uniform(0, 168), r.uniform(22, 62), 0.5), "acciaio", r.uniform(3, 6))
    q.posa(q.forma((118, 58), (168, 50), (168, 92), (118, 88), dritta=True), "buio", 0.4), q.posa(q.forma((120, 60.4), (168, 53), (168, 89.6), (120, 86), dritta=True), "acciaio", 5.0 - 0.03 * (x - 120))          # lo schermo, il bacio finale
    for a, l in ((139, 1), (152, -1)):
        q.posa(q.tondo(a, 72, 6.4, 8.0) | q.tondo(a - l * 1.6, 87, 10, 9) & (y < 88.6), "acciaio", 1.4), q.posa(q.forma((a + l * 5, 70), (a + l * 7.8, 73.4), (a + l * 5, 75), dritta=True), "acciaio", 1.4)
    q.posa(q.tondo(140, 67, 7.2, 5.0), "acciaio", 0.8)
    q.posa(q.forma((0, 104), (40, 100), (168, 100), (168, 170), (0, 170), dritta=True), "buio", 1.2)
    for a in range(112, 172, 19):          # le auto in platea
        q.posa(q.tondo(a, 108, 8.4, 6) | rett(q, a - 11, 108, a + 11, 114), "buio", 2.6), q.posa(q.tondo(a - 9, 111, 1.2) | q.tondo(a + 9, 111, 1.2), "fuoco", 4.0)
    q.posa(rett(q, 0, 0, 168, 20), "fuoco", 1.2), q.posa(rett(q, 0, 18, 168, 21), "ambra", 2.0), q.posa(rett(q, 0, 18, 168, 19), "ambra", 4.6)          # il cornicione con le lampadine
    for i in range(15):
        q.posa(q.tondo(5 + i * 11.6, 15, 2.0), "ambra", 5.2 if i % 2 else 3.6), q.tocca(1.6 * campana(np.hypot(x - 5 - i * 11.6, y - 15) / 5), ("fuoco", "aria"))
    q.posa(scritta(q, "TICKETS", 27, 4), "ambra", 5.4), q.posa(scritta(q, "$1", 144, 4), "ambra", 5.4)
    # la macchina del popcorn
    q.posa(rett(q, 0, 48, 44, 54), "fuoco", 2.6), q.posa(rett(q, 0, 48, 44, 49.4), "fuoco", 4.8), q.posa(rett(q, 0, 54, 42, 104), "ambra", 2.0 + 1.8 * campana((x - 18) / 20)), q.posa(q.tondo(18, 57, 3.2), "ambra", 6.0)
    q.posa(q.forma((8, 60), (28, 60), (25, 70), (11, 70), dritta=True), "acciaio", 3.6), q.posa(q.forma((8, 60), (28, 60), (27.4, 62), (8.6, 62), dritta=True), "acciaio", 6.0)
    for i in range(150):
        a = r.uniform(0, 41)
        b = r.uniform(84 + 5 * np.sin(a / 7), 104)
        q.posa(q.tondo(a, b, 1.7), "ambra", r.uniform(3.6, 4.4)), q.posa(q.tondo(a + 0.4, b - 0.5, 1.0), "ambra", 5.6)
    for i in range(14):
        a, b = r.uniform(10, 38), r.uniform(68, 84)
        q.posa(q.tondo(a, b, 1.3), "ambra", 5.4)
    q.tocca(1.0, "ambra", (np.abs(x + y * 0.7 - 92) < 2.4) & (x < 42) & (y > 54) & (y < 104)), q.posa(rett(q, 41, 54, 44, 104), "fuoco", 3.0), q.posa(rett(q, 0, 104, 46, 124), "fuoco", 1.6), q.posa(rett(q, 0, 104, 46, 105.6), "fuoco", 4.6), q.posa(scritta(q, "POP", 11, 110), "ambra", 5.0)
    # il rotolo dei biglietti
    q.posa(q.tondo(146, 124, 13), "ambra", 2.2 + 0.08 * (x - 146) - 0.08 * (y - 124))
    for g in (10.4, 7.6, 5):
        q.tocca(-1.0, "ambra", np.abs(np.hypot(x - 146, y - 124) - g) < 0.5)
    q.posa(q.tondo(146, 124, 3), "buio", 0.6), q.posa(rett(q, 118, 131, 147, 137), "ambra", 4.4)
    for a in (125, 133, 141):
        q.posa(rett(q, a, 131, a + 0.8, 137), "ambra", 1.6)


def betty_dietro(q, p):
    q.posa(q.forma((54, 30), (45, 48), (44, 70), (50, 88), (60, 92), (66, 56)), "capelli", 1.0)
    q.chioma([[(56, 34), (46, 58), (52, 88)], [(62, 40), (55, 62), (59, 90)]], 11, 4.4, "capelli", 2.2, seme=521, disordine=0.5, forza=3.2)


def betty_davanti(q, p):
    x, y = q.x, q.y
    # l'alveare: tre giri di lacca, alto quanto la soddisfazione
    torre = q.forma((57, 84), (51, 70), (46.6, 54), (44, 38), (47, 20), (58, 6), (76, 1.4), (96, 1.6), (113, 8), (123, 22), (125, 40), (122.6, 56), (118.6, 72), (115.6, 78), (114.8, 66), (110, 55), (100, 48.6), (88, 47.6), (76, 51), (66, 58), (61, 68), (59.6, 78))
    ombra_capelli(q, torre, 2.4), q.posa(torre, "capelli", 1.2)
    L = np.clip(fascia(q, [(48, 26), (66, 13), (90, 9), (112, 15), (122, 28)], 4) + 0.8 * fascia(q, [(50, 54), (66, 44), (90, 38), (112, 43), (121, 55)], 3), 0, 1)
    q.chioma([[(50, 40), (52, 22), (66, 8), (86, 3)], [(56, 36), (60, 22), (72, 11), (90, 6)], [(66, 32), (72, 21), (84, 13), (98, 9)]], 17, 5.4, "capelli", 2.7, seme=522, lustro=L, forza=3.6, disordine=0.35, riga=0.8, punta=0.4), q.chioma([[(122, 40), (120, 22), (108, 9), (92, 4)], [(114, 36), (110, 22), (100, 12), (84, 8)], [(104, 32), (100, 22), (92, 15), (80, 13)]], 15, 5.2, "capelli", 3.6, seme=523, lustro=L, forza=3.6, disordine=0.35, riga=0.8, punta=0.4)
    q.chioma([[(52, 36), (68, 27), (90, 24), (112, 28), (121, 36)], [(51, 32), (68, 22), (90, 18), (111, 22), (120, 31)]], 9, 4.6, "capelli", 3.1, seme=524, lustro=L, forza=3.4, disordine=0.3, riga=0.8, punta=0.5, radice=0.5)          # la fascia che lo tiene su
    q.chioma([[(92, 46), (74, 47), (60, 58), (56, 72), (58, 84)], [(90, 41), (70, 43), (55, 55), (52, 70), (56.6, 82)]], 13, 4.6, "capelli", 2.7, seme=525, lustro=L, forza=3.4, disordine=0.3, riga=0.8, punta=0.3), q.chioma([[(88, 46), (102, 47), (112, 54), (117, 64), (116, 76)], [(90, 41), (106, 43), (117, 52), (120, 62), (117.6, 74)]], 9, 4.2, "capelli", 3.6, seme=526, lustro=L, forza=3.4, disordine=0.3, riga=0.8, punta=0.3)
    # la crestina di pizzo
    c_ = q.forma((60, 40), (57, 27), (64, 19), (75, 14), (88, 12.4), (101, 14), (112, 19), (117, 28), (113.4, 39), (101, 34), (87, 32.4), (73, 34.4))
    for i in range(11):
        h = -1.25 + i * 0.25
        c_ |= q.tondo(87 + 29 * sin(h), 33 - 20 * cos(h), 4.0)
    q.ombra_di(c_, -1.4, 2.4, 1.0, 2.2, "capelli"), stoffa(q, c_, "bianco", q.gonfia(c_, 7, 5, 1.0) + 0.9 * np.sin(np.arctan2(x - 87, 46 - y) * 26), 3.0, 3.4, giro=0.3)
    for i in range(11):
        h = -1.25 + i * 0.25
        q.posa(q.tondo(87 + 28 * sin(h), 33.4 - 19 * cos(h), 1.0), "capelli", 2.2)
    q.tratto([(59.6, 38), (73, 31.6), (87, 29.6), (101, 31), (114, 36.6)], 2.6, "stoffa", 2.4), q.tratto([(60, 37.2), (73, 30.8), (87, 28.8), (101, 30.2), (113.6, 35.8)], 0.9, "stoffa", 5.6, su="stoffa")
    for a, b, k in ((56, 97, 3.4), (55.4, 103.6, 2.2)):          # orecchini di vetro
        q.posa(q.tondo(a, b, k), "stoffa", 2.0), q.posa(q.tondo(a + 0.6, b - 0.8, k * 0.5), "bianco", 6.4)


def divisa_betty(q, p):
    """Verde acqua, colletto bianco con le punte tonde, le bretelle del grembiule con le ruche e il cartellino."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.0, 4.8, pieghe=((22, 150, 3, 14, -0.55, 1.6), (148, 150, 3, 14, 0.55, 1.6), (52, 141, 2, 9, -0.9, 1.1), (120, 140, 2, 9, 0.9, 1.1)), larga=p.get("larga", 0))
    q.tocca(-0.7, "stoffa", m & (np.abs(np.mod(x + np.sign(x - 86) * (y - 126) * -0.12, 5.0) - 2.5) < 0.6))
    pelle_da(q, (60, 106), (65, 126), (75, 142), (87.6, 152), (98.6, 141), (106, 124), (112, 106))
    for s in (-1, 1):          # le ruche
        pt = [(87 + s * 33, 134), (87 + s * 29, 148), (87 + s * 24, 176)]
        fin, k, u, t, _ = q.nastro(pt, 7.2)
        mm = np.zeros_like(m)
        mm[fin] = k
        for i in range(7):
            mm |= q.tondo(87 + s * (37.6 - i * 1.35), 137 + i * 6.2, 4.2)
        q.ombra_di(mm, -1.0, 2.0, 0.9, 1.9, "stoffa"), stoffa(q, mm, "bianco", q.gonfia(mm, 4, 4, 0.8) + 1.2 * np.sin(y * 1.05), 2.8, 3.6)
        cucitura(q, [(a - s * 2.2, b) for a, b in pt], "stoffa", 2.8)
    q.tratto([(87.6, 152), (87.4, 176)], 1.2, "stoffa", 0.4)
    for b in (158, 166):
        bottone(q, 91.6, b, 2.2, "bianco", 3.0, 6.8)
    for s, cx in ((-1, 63), (1, 107.6)):
        k = pezza(q, "bianco", 2.4 + 0.9 * (s > 0), 3.8, (cx - s * 1, 119), (cx + s * 8, 125), (cx + s * 15, 136), (cx + s * 14, 146), (cx + s * 6, 152), (cx - s * 4, 149), (cx - s * 14, 150), (cx - s * 21, 152), (cx - s * 12, 139), (cx - s * 6, 129), raggio=2.6, alto=2.2, orlo=0.8, dritta=False)
        q.tratto([(cx + s * 13.4, 137), (cx + s * 12, 145), (cx + s * 5, 149.8), (cx - s * 4, 147), (cx - s * 14, 148)], 1.0, "stoffa", 3.0 + s)
    return m


@luogo("betty")
def _(q):          # la tavola calda alle tre di notte: la vetrinetta delle torte, la caffettiera sulla piastra, il neon, e fuori l'autocisterna
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "turchese", 0.7 + 0.6 * np.clip(y / 100, 0, 1))
    q.tocca(-0.6, "turchese", (np.mod(x, 10) < 0.9) | (np.mod(y, 10) < 0.9))          # le piastrelle
    q.posa(rett(q, 0, 10, 45, 84), "acciaio", 3.6), q.posa(rett(q, 0, 13, 42, 81), "aria", 1.0 + 3.0 * np.clip((y - 30) / 50, 0, 1))          # la finestra
    q.posa(rett(q, 0, 66, 42, 81), "buio", 0.8), q.posa(q.tondo(34, 24, 5), "ambra", 5.0), q.posa(q.tondo(31.6, 23, 4.4), "aria", 1.4)
    q.posa(q.forma((0, 54), (22, 54), (26, 58), (26, 69), (0, 69)), "acciaio", 4.6 - 0.12 * (y - 54)), q.posa(rett(q, 27, 58, 38, 71), "fuoco", 2.4), q.posa(rett(q, 32, 60, 37, 64.6), "ambra", 4.0), q.posa(q.tondo(38, 68, 1.3), "ambra", 5.6)
    for a in (7, 17, 32):
        q.posa(q.tondo(a, 71.6, 3.6), "buio", 0.2), q.posa(q.tondo(a, 71.6, 1.4), "acciaio", 4.0)
    q.posa(rett(q, 0, 46, 42, 47.4), "acciaio", 3.6)
    neon(q, scritta(q, "OPEN", 21, 16), "fuoco", 4.8, 3, 1.4, ("aria",)), neon(q, scritta(q, "ALL", 21, 27), "turchese", 4.4, 3, 1.4, ("aria",)), neon(q, scritta(q, "NIGHT", 21, 36), "turchese", 4.4, 3, 1.4, ("aria",))
    # la vetrinetta delle torte
    q.posa(rett(q, 122, 24, 168, 92), "acciaio", 5.0), q.posa(rett(q, 124.6, 27, 168, 90), "ambra", 2.6 + 0.8 * campana((y - 30) / 20)), q.posa(rett(q, 122, 24, 168, 25.4), "acciaio", 6.4)
    for b, mat, t in ((46, "fuoco", 2.6), (67, "ambra", 1.0), (88, "rosa", 4.0)):
        q.posa(rett(q, 124, b, 168, b + 1.6), "acciaio", 5.6), q.posa(q.forma((130, b - 1), (134, b - 9), (168, b - 9), (168, b - 1), dritta=True), "ambra", 3.8)
        for i in range(9):
            q.posa(q.tondo(134 + i * 4.6, b - 9, 2.8, 2.2), "ambra", 4.6)
        q.posa(q.forma((135, b - 10), (142, b - 13.6), (168, b - 14.6), (168, b - 10), dritta=False), mat, t + 0.6 * np.sin(x * 1.3))
        q.posa(rett(q, 129, b - 1, 168, b), "acciaio", 4.0)
    q.tocca(0.9, ("ambra", "fuoco", "rosa"), (np.abs(x + y * 0.8 - 190) < 3) & (x > 124))
    q.posa(scritta(q, "PIE", 146, 11), "ambra", 5.2), q.posa(rett(q, 0, 100, 168, 170), "fuoco", 1.2), q.posa(rett(q, 0, 100, 168, 107), "acciaio", 3.0), q.posa(rett(q, 0, 100, 168, 101.4), "acciaio", 6.2)          # il banco, con il filo cromato
    for b in (102.6, 104.6):
        q.posa(rett(q, 0, b, 168, b + 0.8), "acciaio", 1.6)
    # la caffettiera
    q.posa(rett(q, 126, 97, 160, 101), "acciaio", 2.2)
    k = q.forma((130, 122), (127, 113), (131, 105), (137, 100), (150, 100), (156, 105), (160, 113), (157, 122))
    q.posa(rett(q, 130, 122, 158, 126), "acciaio", 2.4), q.posa(k, "acciaio", 4.4), q.posa(k & (y > 107), "muro", 1.2 + 0.05 * (x - 140)), q.posa(k & (np.abs(x - 136 - (y - 110) * -0.2) < 1.2), "acciaio", 6.0), q.posa(rett(q, 137, 97, 150, 100.6), "fuoco", 2.4), q.tratto([(157, 104), (165, 106), (164, 117), (157, 119)], 3.0, "buio", 1.0)
    for a, f in ((139, 0), (147, 2)):          # il fumo
        q.tratto([(a, 96), (a + 2 * sin(f), 88), (a - 1, 80)], 1.2, "acciaio", 5.0, sfila=(0.2, 0.8))


def chip_dietro(q, p):
    q.posa(q.forma((52, 48), (49.4, 62), (50, 78), (54, 88), (60, 88), (62, 54)), "capelli", 1.2)


def chip_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 531, 82, 2.8)
    # la paglietta: piatta, rigida, il nastro del club
    tesa = q.forma((25, 50), (31, 44), (54, 40), (86, 38), (116, 39.4), (138, 43.6), (145, 49), (139, 54), (116, 58), (88, 59.6), (58, 58.6), (32, 55.4))
    ombra_sopra(q, tesa, 7, 3.0)
    stoffa(q, tesa, "paglia", 3.6 * campana((y - 47 - 0.0012 * (x - 86) ** 2) / 8), 1.8, 3.8, giro=0.3)
    r_ = np.hypot((x - 85.6) / 60, (y - 48.6) / 10.6)
    q.tocca(0.8 * np.sin(r_ * 40), "paglia", tesa), q.tocca(-0.4 * np.sign(np.sin(np.arctan2((y - 48.6) * 5.6, x - 85.6) * 56)), "paglia", tesa)
    q.tratto([(27, 51.6), (34, 55), (58, 58), (88, 59), (116, 57.4), (138, 53.4), (143.6, 49.6)], 1.3, "paglia", 1.0, su="paglia"), q.tratto([(29, 49), (54, 53.6), (88, 55.4), (116, 54), (141, 48)], 0.9, "paglia", 7.0, su="paglia", sfila=(0.3, 0.3))
    lato = q.forma((53, 46), (54.6, 19), (118, 17), (120, 45), (104, 49.4), (86, 50.6), (68, 49.8), dritta=True)
    q.ombra_di(lato, -2.4, 1.8, 1.2, 2.4, "paglia")
    curva_ = np.clip(1 - ((x - 92) / 40) ** 2, 0, 1)
    q.posa(lato, "paglia", 1.6 + 4.0 * curva_ + 0.03 * (x - 86)), q.tocca(0.55 * np.sin(y * 2.4), "paglia", lato), q.tocca(-0.4 * np.sign(np.sin(x * 1.5)), "paglia", lato)
    na = q.forma((53.6, 33), (70, 36), (87, 36.8), (104, 35.8), (119.2, 32), (120.2, 45), (104, 49.6), (86, 50.8), (68, 50), (53, 46.4))
    t_ = 1.0 + 3.6 * curva_
    q.posa(na, "nastro", t_)
    centro = 41.4 - 0.0040 * (x - 87) ** 2 + 0.6
    q.posa(na & (np.abs(y - centro) < 2.8), "rosso", t_ + 0.4), q.posa(na & (np.abs(np.abs(y - centro) - 3.4) < 0.7), "bianco", t_ + 1.6)
    k = pezza(q, "nastro", 1.8, 4.4, (57, 34), (68, 33), (69, 49), (58, 48), ombra=1.6)
    q.posa(k & (np.abs(y - 41) < 2.6), "rosso", 2.4), q.tratto([(62.6, 33.6), (63.4, 48.6)], 1.0, "nastro", 0.6)
    cima = q.forma((54.4, 20), (64, 15), (86, 12.6), (108, 13.4), (118.4, 18), (106, 22), (86, 23.6), (66, 23))
    q.posa(cima, "paglia", 5.4 + 0.02 * (x - 86)), q.tocca(0.7 * np.sin(np.hypot((x - 86) / 32, (y - 18) / 5.2) * 26), "paglia", cima), q.tratto([(54.6, 20.4), (66, 23.4), (86, 24), (106, 22.4), (118.2, 18.6)], 1.1, "paglia", 2.0, su="paglia")


def righine(q, m):
    """Il cotone a righine del circolo: azzurro e bianco, un pixel sì e uno no."""
    xx = q.x + np.sign(q.x - 85) * (q.y - 126) * -0.14
    k = m & (np.mod(xx, 4.6) < 2.2) & (q.m == q.nomi.index("stoffa"))
    q.posa(k, "bianco", 1.6 + 0.92 * np.clip(q.t, 0, 7))


def spilla_chip(q, p):
    k = q.tondo(44, 153, 7.4)
    q.ombra_di(k, -0.8, 1.6, 0.6, 1.6), q.posa(k, "oro", 2.6 + 0.2 * (q.x - 44)), q.posa(q.tondo(44, 153, 6.0), "nastro", 2.2)
    for s in (-1, 1):          # due mazze incrociate
        q.tratto([(44 - s * 3.6, 157), (44 + s * 3.4, 149.4)], 1.0, "bianco", 6.4), q.posa(q.tondo(44 - s * 3.8, 157, 1.2), "bianco", 6.4)
    q.posa(q.tondo(44, 149, 1.0), "rosso", 4.0)


@luogo("chip")
def _(q):          # il circolo: la club house accesa, la buca diciotto, il laghetto, e il cartello che lui può ignorare
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "aria", 3.0 + 9.4 * np.clip(y / 96, 0, 1) ** 1.1)
    for a, b, l, t in ((20, 18, 30, 6.4), (132, 32, 36, 7.8), (70, 30, 20, 7.0)):
        q.posa(q.tondo(a, b, l, 2.2) | q.tondo(a + 10, b + 3, l * 0.6, 1.5), "aria", t)
    r = np.random.default_rng(535)
    for a in range(-4, 176, 11):          # gli alberi
        h = r.uniform(12, 24)
        q.posa(q.tondo(a, 84, 9, h), "siepe", 0.7), q.posa(q.tondo(a + 2, 80 - h * 0.3, 6, h * 0.55), "siepe", 1.6)
    # la club house
    q.posa(rett(q, 0, 58, 44, 98), "acciaio", 4.4), q.tocca(-0.7, "acciaio", (np.mod(y, 4) < 0.9) & (x < 44) & (y > 58) & (y < 98)), q.posa(q.forma((0, 60), (0, 42), (36, 42), (50, 60), dritta=True), "fuoco", 0.9 + 0.5 * np.sign(np.sin(y * 1.6))), q.posa(rett(q, 0, 59, 50, 61), "acciaio", 6.0), q.posa(rett(q, 14, 30, 24, 46), "acciaio", 4.4), q.posa(q.forma((11, 32), (19, 22), (27, 32), dritta=True), "fuoco", 1.8), q.posa(q.tondo(19, 38, 3), "ambra", 5.0)
    for a in (4, 18, 32):
        q.posa(rett(q, a, 66, a + 8, 82), "acciaio", 6.0), q.posa(rett(q, a + 1, 67, a + 7, 81), "ambra", 4.6), q.posa(rett(q, a + 3.6, 67, a + 4.4, 81) | rett(q, a + 1, 73.4, a + 7, 74.2), "acciaio", 5.4)
    for a in (0, 14, 28, 42):
        q.posa(rett(q, a, 61, a + 2, 98), "acciaio", 6.2)
    q.posa(y > 94 + 3 * np.sin(x / 26), "siepe", 3.6 - 0.02 * (y - 94) + 0.5 * np.sign(np.sin((x + y * 1.4) / 6.4))), q.posa(q.tondo(140, 118, 40, 9), "siepe", 5.0), q.posa(q.tondo(12, 116, 30, 6), "aria", 6.4), q.posa(q.tondo(14, 114.6, 18, 1.2), "aria", 10.0)
    # la bandierina
    q.posa(rett(q, 133, 58, 134.6, 116), "acciaio", 5.6), q.posa(q.tondo(134, 116, 4, 1.4), "buio", 0.6), q.posa(q.forma((134.6, 59), (160, 65), (134.6, 74), dritta=True), "fuoco", 3.0 + 0.4 * np.sin(x / 3)), q.posa(scritta(q, "18", 142, 63), "acciaio", 6.4), q.posa(q.tondo(148, 118, 1.9), "acciaio", 6.2)
    q.posa(rett(q, 121, 9, 166, 34), "siepe", 0.8), q.posa(rett(q, 122.4, 10.4, 164.6, 32.6), "siepe", 1.8), q.posa(scritta(q, "MEMBERS", 144, 12.6) | scritta(q, "ONLY", 144, 22.6), "ambra", 5.0)
    for a in (126, 160):
        q.posa(rett(q, a, 0, a + 1, 9), "acciaio", 4.4)


def sam_dietro(q, p):
    q.posa(q.forma((53, 48), (50.4, 60), (50.6, 76), (54.6, 86), (60, 86), (62, 52)), "capelli", 0.8)


def sam_davanti(q, p):
    x, y = q.x, q.y
    r = np.random.default_rng(541)
    for k in (q.forma((57, 86), (52.6, 70), (51, 54), (57, 46), (64.4, 50), (62, 66), (60.4, 80)), q.forma((114, 72), (113.6, 54), (118, 48), (119.4, 58), (117.4, 71))):          # corti, ricci stretti
        ombra_capelli(q, k, 0.8), q.posa(k, "capelli", 1.4)
        yy, xx = np.nonzero(k)
        for i in r.choice(len(yy), 110 if xx.mean() < 86 * K else 40, replace=False):
            q.posa(k & q.tondo(xx[i] / K, yy[i] / K, 0.9), "capelli", r.uniform(1.0, 5.4))
    # il berretto della corsa: davanti a scacchi, dietro giallo, e un fascio di spille
    cupola = q.forma((47, 56), (46.6, 40), (54, 24), (69, 14), (87, 11.4), (105, 15), (117.6, 27), (122, 43), (121.4, 54), (104, 49), (86, 47.6), (68, 50))
    ombra_sopra(q, cupola, 4, 2.4)
    z = q.gonfia(cupola, 30, 26, 2.0)
    stoffa(q, cupola, "berretto", z, 0.9, 4.6, giro=0.3)
    lum = np.clip(q.t.copy(), 0, 6)
    fronte = q.forma((62, 54), (62, 34), (70, 20), (87, 13), (104, 19), (113, 33), (115, 52), (100, 48.4), (86, 47.4), (72, 49.6))
    u, v = (x - 88) / np.clip(0.62 + 0.012 * (y - 12), 0.5, 1.1), y + 0.004 * (x - 88) ** 2
    dama = (np.floor(u / 7.6) + np.floor(v / 6.4)) % 2 < 1
    q.posa(fronte & dama, "nero", 0.6 + lum * 0.62), q.posa(fronte & ~dama, "bianco", 1.6 + lum * 0.95)
    q.tratto([(62, 54), (62, 34), (70, 20), (87, 13), (104, 19), (113, 33), (115, 52)], 1.2, "berretto", 1.0)
    k = q.tondo(88, 34, 12.4, 10.6)
    q.ombra_di(k, -0.8, 1.6, 0.8, 1.6, ("nero", "bianco")), q.posa(k, "berretto", 2.6 + 0.08 * (x - 88)), q.posa(q.tondo(88, 34, 11, 9.2), "rosso", 1.8 + 0.10 * (x - 88)), scrivi(q, "17", 88.5, 34.4, "bianco", 6.4)
    vis = q.forma((48, 62), (56, 52), (70, 47.4), (88, 45.6), (106, 47.4), (120, 52), (130, 60), (128, 66), (114, 62.6), (98, 59.8), (82, 60), (66, 64), (54, 68.6))
    ombra_capelli(q, vis, 3.2), q.tocca(-1.4 * sfuma(np.roll(vis, 5 * K, 0), 1.7), ("pelle", "peli")), stoffa(q, vis, "berretto", q.gonfia(vis, 7, 6, 1.0), 1.2, 4.6, giro=0.3)
    for d in (3, 6, 9):
        cucitura(q, [(53 + d * 0.3, 66 - d), (67, 61.6 - d), (84, 57.8 - d), (100, 57.8 - d), (115, 60.8 - d), (127, 64 - d)], "berretto", 1.4)
    q.posa(q.tondo(87, 12, 2.4, 1.6), "berretto", 4.6)
    bottone(q, 54.6, 42, 2.8, "oro", 2.4, 6.0), bottone(q, 57.6, 32.6, 2.4, "metallo", 2.6, 6.0)


def baffi_sam(q, p, u):
    """Folti e corti, spuntati la domenica mattina prima della radiocronaca."""
    d = {"ride": -1.6, "parla": -1.8, "storto": 0.6}.get(u, 0)
    for s, cx in ((-1, 90.4), (1, 92.6)):
        l = 14.0 - 1.2 * (s > 0)
        k = q.forma((cx, 99.6 + d), (cx + s * l * 0.5, 99.4 + d), (cx + s * l, 104 + d * 1.4), (cx + s * l * 0.98, 108 + d * 1.4), (cx + s * l * 0.5, 105.6 + d), (cx, 105.4 + d))
        q.ombra_di(k, -0.8, 1.6, 0.8, 1.6, "pelle"), q.posa(k, "capelli", 1.2)
        q.chioma([[(cx + s * 0.6, 100 + d), (cx + s * l * 0.3, 102 + d), (cx + s * l * 0.4, 105.4 + d)], [(cx + s * l * 0.5, 100 + d), (cx + s * l * 0.8, 103 + d), (cx + s * l, 107.6 + d * 1.4)]], 11, 2.4, "capelli", 2.0 + 1.0 * (s > 0), seme=542 + s, disordine=0.3, punta=0.5)


def camicia_sam(q, p):
    """La camicia del banco ricambi, con le toppe degli sponsor cucite da sua madre, e il fazzoletto a scacchi."""
    x, y = q.x, q.y
    m = camicia_aperta(q, dict(p, maglietta=True, apre=152))
    for a, b, mat, t, s in ((38, 154, "berretto", 3.4, "OIL"),):
        w = 5 + 3.4 * len(s)
        k = q.forma((a - w, b - 5), (a + w, b - 5.6), (a + w, b + 5), (a - w, b + 5.6), dritta=True)
        q.ombra_di(k, -0.8, 1.4, 0.6, 1.5, "stoffa"), q.posa(k, "bianco", 5.4), q.posa(q.forma((a - w + 1, b - 4), (a + w - 1, b - 4.6), (a + w - 1, b + 4), (a - w + 1, b + 4.6), dritta=True), mat, t)
    f = q.forma((60, 122), (66, 133), (78, 140), (92, 140.6), (104, 134), (110, 121), (115, 128), (110, 141), (98, 150), (88, 163), (78, 151), (63, 143), (56, 130))
    q.ombra_di(f, -1.2, 2.6, 1.0, 2.2)
    z = q.gonfia(f, 7, 6, 1.0)
    for a, b, h in ((68, 138, 0.8), (80, 146, 0.4), (96, 146, -0.4), (106, 137, -0.9)):
        z -= 1.8 * campana(np.hypot(((x - a) * -sin(h) + (y - b) * cos(h)) / 1.2, ((x - a) * cos(h) + (y - b) * sin(h)) / 9))
    s_, _ = q.luce(z, giro=0.2)
    u, v = x + 0.4 * (y - 120), y - 0.35 * np.abs(x - 87) * -1
    d = (np.floor(u / 5) + np.floor(v / 5)) % 2 < 1
    q.posa(f & d, "nero", 0.8 + 3.0 * s_), q.posa(f & ~d, "bianco", 2.6 + 4.0 * s_)
    return m


def toppe_sam(q, p):
    scrivi(q, "OIL", 38.5, 154.4, "nero", 0.8), etichetta("SAM", 129, 156, 15)(q, p)


@luogo("sam")
def _(q):          # il banco dei ricambi: gli scaffali di scatole, le cinghie appese, la radio accesa sulla corsa, il manifesto
    x, y = q.x, q.y
    r = np.random.default_rng(545)
    q.posa(np.ones_like(q.m, bool), "sera", 1.4)
    for j, b in enumerate((33, 63, 93, 123)):
        a = -3.0
        while a < 118:
            w, h = r.integers(9, 18), r.integers(12, 24)
            mat, t = (("fuoco", 2.0), ("ambra", 3.0), ("turchese", 1.8), ("acciaio", 4.4), ("rosa", 3.0), ("acciaio", 2.6))[r.integers(0, 6)]
            k = rett(q, a, b - h, a + w - 0.8, b)
            q.posa(k, mat, t + 0.03 * (x - 60)), q.posa(k & (y < b - h + 1.4), mat, t + 1.6), q.posa(rett(q, a + 2, b - h * 0.62, a + w - 3, b - h * 0.28), "acciaio", 5.4), q.posa(rett(q, a + 3, b - h * 0.5, a + w - 5, b - h * 0.42), "buio", 0.8)
            a += w
        q.posa(rett(q, 0, b, 118, b + 2.6), "acciaio", 2.2), q.posa(rett(q, 0, b, 118, b + 0.9), "acciaio", 5.0), q.tocca(-1.6 * np.clip(1 - (y - b - 2.6) / 6, 0, 1), None, (y > b + 2.6) & (y < b + 9) & (x < 118))
    q.posa(rett(q, 118, 0, 168, 170), "muro", 1.8), q.tocca(1.2 * campana(np.hypot((x - 146) / 26, (y - 46) / 50)), "muro")
    for i, a in enumerate((122, 127, 132)):          # le cinghie
        q.tratto([(a, 4), (a - 2.4, 24 + i * 3), (a + 1, 40 + i * 4), (a + 3.6, 24 + i * 3), (a, 4)], 1.7, "buio", 0.8), q.tratto([(a + 0.6, 5), (a + 4, 24 + i * 3), (a + 1.6, 39 + i * 4)], 0.6, "acciaio", 2.6)
    # il manifesto
    q.ombra_di(rett(q, 138, 8, 166, 60), -2, 2, 1.2, 1.4), q.posa(rett(q, 138, 8, 166, 60), "ambra", 4.6), q.posa(rett(q, 139.4, 9.4, 164.6, 40), "fuoco", 1.8 + 0.06 * (y - 10)), q.posa(q.tondo(152, 26, 8.4), "ambra", 4.8)
    q.posa(q.forma((141, 37), (142, 31), (148, 30), (151, 26), (158, 26), (161, 31), (164, 32), (164, 37), dritta=True), "turchese", 2.0), q.posa(q.tondo(146, 37, 2.6) | q.tondo(159.6, 37, 2.6), "buio", 0.2), q.posa(rett(q, 151, 30.6, 157, 35), "acciaio", 6.0)
    q.posa(scritta(q, "500", 152.5, 43, 0), "fuoco", 1.8)
    for i in range(9):
        for j in range(2):
            if (i + j) % 2:
                q.posa(rett(q, 139.4 + i * 2.8, 53 + j * 2.8, 142.2 + i * 2.8, 55.8 + j * 2.8), "buio", 0.4)
    # la radio
    q.posa(rett(q, 118, 108, 168, 112), "muro", 4.6), q.posa(rett(q, 118, 112, 168, 170), "muro", 1.0)
    k = q.forma((128, 108), (128, 90), (131, 86), (161, 86), (164, 90), (164, 108), dritta=False) | rett(q, 128, 90, 164, 108)
    q.posa(k, "fuoco", 1.8), q.posa(k & (y < 88), "fuoco", 4.0), q.posa(q.tondo(138, 97.6, 7), "ambra", 2.4)
    for d in (-4, -1.4, 1.4, 4):
        q.posa(q.tondo(138, 97.6, 6.4) & (np.abs(y - 97.6 - d) < 0.5), "buio", 0.8)
    q.posa(rett(q, 148, 91, 161, 98), "ambra", 5.4), q.posa(rett(q, 155, 91, 156, 98), "fuoco", 2.6), q.posa(q.tondo(151, 103, 2.2) | q.tondo(158, 103, 2.2), "acciaio", 5.4), q.tocca(1.6 * campana(np.hypot(x - 154, y - 95) / 14), ("muro", "fuoco")), q.tratto([(160, 86), (166, 64)], 1.0, "acciaio", 5.6)


def wendell_dietro(q, p):
    q.posa(q.forma((53, 48), (50.6, 62), (51, 78), (55, 87), (60, 87), (62, 54)), "capelli", 1.0)


def wendell_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 551, 83, 2.2, 2.6)
    # la bombetta: spazzolata ogni mattina nello stesso senso
    tesa = q.forma((33, 45), (30, 51), (38, 56), (58, 58.6), (88, 59.6), (116, 58), (134, 54.6), (142, 49), (138, 43.6), (128, 47), (112, 50), (88, 51), (62, 50), (44, 47.6))
    ombra_sopra(q, tesa, 7, 3.0)
    stoffa(q, tesa, "feltro", 4.6 * campana((y - 50 - 0.0004 * (x - 87) ** 2) / 5), 0.8, 4.8, lucido=1.6, giro=0.3)
    q.tratto([(31.6, 50), (40, 55.4), (58, 57.8), (88, 58.8), (116, 57.2), (133, 53.8), (140.6, 48.6)], 1.4, "nastro", 3.0, su="feltro")
    cupola = q.forma((52, 50), (51.4, 34), (57, 19), (70, 9.6), (87, 6.4), (104, 9), (116, 18), (121, 33), (121, 48), (104, 51.4), (86, 52.4), (68, 51.6))
    q.ombra_di(cupola, -2.2, 1.8, 1.2, 2.2, "feltro"), stoffa(q, cupola, "feltro", q.gonfia(cupola, 30, 28, 2.0), 0.7, 4.4, lucido=3.4, quanto=12, giro=0.3), q.tocca(0.25 * nd_grana(np.random.default_rng(552), q), "feltro")
    na = q.forma((51.4, 37), (68, 40.6), (86, 41.6), (104, 40.4), (121.2, 36.6), (121.4, 48), (104, 51.8), (86, 52.8), (68, 52), (51.6, 49.6))
    stoffa(q, na, "nastro", q.gonfia(na, 4, 3, 0.8), 1.0, 3.8, lucido=1.6), q.tratto([(52, 38), (68, 41.4), (86, 42.4), (104, 41.2), (121, 37.6)], 0.9, "nastro", 5.0, su="nastro")
    for pt in ([(58, 39), (66, 43), (58, 50), (54, 44)], [(74, 40.6), (66, 45), (75, 51.4), (78, 46)]):
        pezza(q, "nastro", 1.4, 4.4, *pt, ombra=1.4)
    pezza(q, "nastro", 1.8, 4.4, (64, 42), (68.4, 42.4), (68, 49), (64, 48.6), ombra=1.4)
    solco(q, [(66, 100), (63, 106), (65, 112)], 1.6, 1.4), solco(q, [(111, 97), (112.4, 103), (110.4, 109)], 1.5, 1.3)


def pince_nez(q, p, u):
    """Due lenti e una molla: niente stanghette, e il cordoncino che scende al gilet."""
    x, y = q.x, q.y
    giu = 3.4 if u == "storto" else 0.0
    pt = [(62.4, 82 + giu), (54, 96), (50, 116), (56, 136), (70, 152)]
    q.tratto([(a - 0.6, b + 1.4) for a, b in pt], 1.0, "nero", 0.6), q.tratto(pt, 1.1, "nero", 2.6)
    for s, a, w in ((-1, 73.8, 11.4), (1, 103.2, 10.4)):
        b = 80.4 + giu
        f, d = q.tondo(a, b, w, 9.8), q.tondo(a, b, w - 1.4, 8.4)
        q.ombra_di(f & ~d, -0.8, 2.0, 0.7, 1.5, ("pelle", "bianco")), q.tocca(0.6, "pelle", d)
        q.posa(f & ~d, "metallo", 3.4 + 0.8 * (s > 0) + 0.06 * (x - a) - 0.06 * (y - b)), q.posa((f & ~d) & (y < b - 6) & (x > a), "metallo", 6.0)
        q.tocca(2.0, ("pelle", "bianco", "iride"), d & (np.abs((x - a) + (y - b) * 0.8 - w * 0.36) < 1.0)), q.tocca(1.1, "pelle", d & (np.abs((x - a) + (y - b) * 0.8 - w * 0.64) < 0.5))
    q.tratto([(84.4, 78 + giu), (88, 73.4 + giu), (93.2, 77.4 + giu)], 1.6, "metallo", 5.0)
    for a in (85.6, 93):
        q.posa(q.tondo(a, 81 + giu, 1.4, 2.6), "oro", 3.6)


def orologio_wendell(q, p):
    q.posa(rettangolo(q, 126, 150.6, 128.4, 163), "rosso", 2.0), q.posa(rettangolo(q, 131, 150.6, 133.4, 163), "nero", 2.6), q.posa(rettangolo(q, 126, 150.6, 128.4, 152.4) | rettangolo(q, 131, 150.6, 133.4, 152.4), "oro", 5.4)          # la penna rossa e la nera
    pezza(q, "stoffa", 1.8, 4.4, (117, 158.4), (141, 156.8), (141.6, 178), (117, 178), orlo=0.9, ombra=1.4)
    k = q.forma((36, 149), (52, 148), (53, 158), (37, 159), dritta=True)
    q.ombra_di(k, -0.8, 1.4, 0.6, 1.4, "stoffa"), q.posa(k, "bianco", 6.0), scrivi(q, "0.0", 45, 153.6, "nero", 1.0)


@luogo("wendell")
def _(q):          # lo studio: i registri per anno, la calcolatrice con la sua striscia, il modellino sotto vetro, il quadro perfettamente dritto
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "siepe", 1.8 - 0.004 * y), q.tocca(0.5 * np.sign(np.sin(x * 2 * pi / 9)), "siepe")          # la carta da parati a righe
    q.tocca(2.0 * campana(np.hypot((x - 26) / 40, (y - 20) / 60)), "siepe")
    q.posa(rett(q, 112, 0, 168, 104), "muro", 1.0)
    r = np.random.default_rng(555)
    for j, b in enumerate((31, 65, 99)):          # i registri: stessa altezza, stesso colore, un'annata per uno
        for i in range(5):
            a = 115 + i * 10.6
            k = rett(q, a, b - 27, a + 9.8, b)
            q.posa(k, "fuoco" if (i + j * 5) != 7 else "turchese", 1.0 + 0.10 * (x - a)), q.posa(k & (np.abs(y - b + 23) < 0.9) | k & (np.abs(y - b + 5) < 0.9), "ambra", 4.0), q.posa(rett(q, a + 1.6, b - 19, a + 8.2, b - 9), "ambra", 5.0), q.posa(rett(q, a + 3, b - 16.6, a + 7, b - 15.6) | rett(q, a + 3, b - 13, a + 7, b - 12), "buio", 0.8)
        q.posa(rett(q, 112, b, 168, b + 3), "muro", 4.0), q.posa(rett(q, 112, b, 168, b + 0.9), "muro", 6.6)
    # il quadro: un grafico che non fa una piega
    q.ombra_di(rett(q, 5, 12, 47, 44), -2, 2, 1.2, 1.4), q.posa(rett(q, 5, 12, 47, 44), "ambra", 3.4), q.posa(rett(q, 7.4, 14.4, 44.6, 41.6), "acciaio", 6.0), q.posa(rett(q, 11, 18, 12, 38) | rett(q, 11, 37, 42, 38), "buio", 0.8)
    for i in range(6):
        q.posa(rett(q, 14 + i * 4.8, 27, 17 + i * 4.8, 37), "turchese", 2.0 + 0.3 * i)
    q.posa(rett(q, 13, 23.4, 42, 24.6), "fuoco", 2.6)
    # il modellino dell'auto, sotto la campana di vetro
    q.posa(rett(q, 0, 78, 50, 82), "muro", 4.4), q.posa(rett(q, 0, 78, 50, 79.2), "muro", 7.0)
    q.posa(q.forma((6, 74), (7, 69), (14, 68), (19, 62.6), (31, 62.6), (36, 68), (43, 69), (44, 74), dritta=True), "acciaio", 5.0), q.posa(rett(q, 19.6, 64, 24.4, 68) | rett(q, 25.6, 64, 31, 68), "buio", 2.0), q.posa(rett(q, 6.6, 71, 43.8, 72), "fuoco", 3.4)
    for a in (13.4, 36.6):
        q.posa(q.tondo(a, 74.4, 3.4), "buio", 0.2), q.posa(q.tondo(a, 74.4, 1.5), "acciaio", 5.0)
    v = q.forma((2, 78), (2, 58), (10, 51), (25, 49), (40, 51), (48, 58), (48, 78), dritta=False)
    q.tocca(0.7, None, v & (y < 78)), q.posa(v & ~np.roll(np.roll(v, K, 1), K, 0) & (y < 78), "acciaio", 5.6), q.tocca(1.4, None, v & (np.abs(x + y * 0.4 - 36) < 1.2) & (y < 78))
    # la calcolatrice
    q.posa(rett(q, 0, 126, 168, 170), "muro", 1.8), q.posa(rett(q, 0, 126, 168, 127.4), "muro", 5.6)
    q.posa(q.forma((4, 126), (7, 104), (42, 104), (47, 126), dritta=True), "buio", 2.4 + 0.02 * x), q.posa(rett(q, 7, 102.6, 42, 105), "acciaio", 4.6)
    for j in range(3):
        for i in range(6):
            q.posa(q.tondo(11.4 + i * 5.6 - j * 0.4, 110 + j * 5.4, 1.8), ("acciaio", "fuoco")[i == 5], 5.4 if i < 5 else 3.0)
    q.posa(rett(q, 16, 84, 36, 104), "acciaio", 5.8 - 0.03 * (y - 84)), q.posa(q.tondo(26, 85, 10, 3.2), "acciaio", 4.2), q.posa(q.tondo(26, 86.2, 10, 2.2), "acciaio", 6.2)          # la striscia dei conti, arricciata in cima
    for i in range(4):
        q.posa(rett(q, 25 - (i * 5) % 4, 90 + i * 3, 34, 91 + i * 3), "buio" if i < 3 else "fuoco", 1.0 if i < 3 else 3.0)


# --------------------------------------------------------------------------------------------------------------------------- i sei della sesta ondata

def ricci_stretti(q, k, seme, quanti, grossi=0.95, chiaro=5.2):
    """Corti e fitti: un riccio ogni pixel, chiari dove li prende il sole."""
    r = np.random.default_rng(seme)
    ombra_capelli(q, k, 0.9), q.posa(k, "capelli", 1.2)
    yy, xx = np.nonzero(k)
    for i in r.choice(len(yy), quanti, replace=False):
        a, b = xx[i] / K, yy[i] / K
        q.posa(k & q.tondo(a, b, grossi), "capelli", r.uniform(0.8, chiaro) + 0.012 * (a - 86))


def ernie_dietro(q, p):
    q.posa(q.forma((52, 46), (48, 62), (48, 80), (54, 92), (62, 90), (64, 50)), "capelli", 0.9)


def ernie_davanti(q, p):
    x, y = q.x, q.y
    ricci_stretti(q, q.forma((57, 88), (50, 78), (47.4, 64), (49, 50), (58, 45), (66, 50), (64, 62), (60.6, 72), (60, 82)), 601, 170, 1.15), ricci_stretti(q, q.forma((114, 74), (113, 58), (117, 48), (122.6, 54), (122, 66), (118, 76)), 602, 60, 1.05)
    ciuffo = q.forma((64, 60), (62, 48), (76, 44), (98, 43), (112, 47), (115.4, 57), (109, 61), (102, 56.4), (94, 60), (86, 56.8), (78, 61), (71, 57.6))
    ombra_capelli(q, ciuffo, 1.8), ricci_stretti(q, ciuffo, 603, 170, 1.15)
    # il berretto di lana fatto dalla nonna: costa inglese, risvolto alto
    c_ = q.forma((47.6, 46), (46.6, 32), (53, 17), (67, 7.6), (86, 4.6), (105, 7.6), (118.6, 18), (124, 33), (122.6, 46), (104, 42), (86, 41), (66, 43))
    ombra_sopra(q, c_, 4, 2.0)
    ang = np.arctan2(x - 86, 64 - y)
    z = q.gonfia(c_, 24, 22, 2.0) + 1.5 * np.cos(ang * 21) - 2.0 * campana(np.hypot((x - 62) / 3, (y - 22) / 11)) - 1.6 * campana(np.hypot((x - 110) / 3, (y - 24) / 11))
    stoffa(q, c_, "lana", z, 0.9, 4.8, giro=0.3), q.tocca(0.35 * np.sign(np.sin(y * 2.2 + 1.6 * np.abs(np.sin(ang * 10.5)))), "lana", c_)
    ris = q.forma((44.6, 40), (60, 35.4), (86, 33), (110, 34.6), (125.4, 39), (126, 52), (110, 48.4), (86, 46.8), (62, 49.6), (46, 55))
    q.ombra_di(ris, -0.8, -1.6, 0.8, 1.6, "lana"), stoffa(q, ris, "lana", q.gonfia(ris, 5, 5, 1.2) + 1.5 * np.cos(ang * 31), 1.6, 4.8, giro=0.3), q.tocca(0.35 * np.sign(np.sin(y * 2.2 + 1.6 * np.abs(np.sin(ang * 15.5)))), "lana", ris)
    ombra_capelli(q, ris, 1.8)
    # la spilla: una gomma con la fascia bianca
    k = q.tondo(103, 41, 6.6, 6.4)
    q.ombra_di(k, -0.8, 1.6, 0.7, 1.8, "lana"), q.posa(k, "nero", 1.0), q.posa(q.tondo(103, 41, 5.0, 4.8), "bianco", 6.6), q.posa(q.tondo(103, 41, 3.4, 3.2), "metallo", 2.6 + 0.4 * (x - 103)), q.posa(q.tondo(103.8, 40.2, 1.2), "metallo", 6.0)
    striscia(q, [(62, 94), (68, 98), (76, 99)], 4.4, 1.7), macchia(q, 107, 101, 2.2, 1.2, "pelle", 604)


def tuta_ernie(q, p):
    """Gialla come il cartello dei saldi, le tasche piene, e i filetti che ha dipinto da sé."""
    m = tuta(q, p)
    x, y = q.x, q.y
    for pt in ([(104, 163), (112, 148), (124, 142.6), (140, 145), (152, 152)], [(112, 148), (106, 144), (108, 138.6), (114, 141)], [(124, 142.6), (130, 137.6), (138, 138.6)]):
        q.tratto(pt, 1.3, "rosso", 2.4, su="stoffa", sfila=(0.2, 0.4))
    k = rettangolo(q, 40, 141, 44.4, 160)          # il manometro da taschino
    q.ombra_di(k, -0.8, 1.4, 0.6, 1.8), q.posa(k, "metallo", 1.8 + 1.0 * (x - 40)), q.posa(rettangolo(q, 40, 141, 44.4, 143), "nero", 1.2), q.posa(q.tondo(42.2, 139.4, 3.2, 2.6), "metallo", 4.4 + 0.4 * (x - 42)), q.posa(rettangolo(q, 41, 146, 43.4, 153), "bianco", 6.4)
    for i in range(3):
        q.posa(rettangolo(q, 41, 147 + i * 2, 42.4, 147.8 + i * 2), "nero", 0.8)
    return m


@luogo("ernie")
def _(q):          # il gommista: le pile con la fascia bianca, le bombolette in fila, un cofano che sta diventando un'altra cosa
    x, y = q.x, q.y
    r = np.random.default_rng(605)
    q.posa(np.ones_like(q.m, bool), "turchese", 1.0 - 0.004 * y), q.tocca(-0.5, "turchese", np.mod(x, 12) < 0.9), q.tocca(1.8 * campana(np.hypot((x - 84) / 60, (y - 20) / 50)), "turchese")
    q.posa(rett(q, 0, 2, 168, 19), "fuoco", 2.0), q.posa(rett(q, 0, 17, 168, 19), "ambra", 4.4), q.posa(scritta(q, "WHITEWALLS", 34, 6) | scritta(q, "ALIGN", 146, 6), "acciaio", 6.2)
    for j in range(2):          # le mensole delle bombolette
        b = 46 + j * 27
        for i in range(8):
            a = 124 + i * 6
            mat, t = (("fuoco", 2.4), ("ambra", 4.0), ("turchese", 3.4), ("rosa", 3.6), ("acciaio", 5.0), ("siepe", 3.0), ("aria", 2.4))[(i * 3 + j * 2) % 7]
            q.posa(rett(q, a, b - 15, a + 5, b), mat, t - 0.4 + 0.3 * (x - a)), q.posa(rett(q, a, b - 15, a + 5, b - 13.6), "acciaio", 5.6), q.posa(q.forma((a + 0.4, b - 15), (a + 1.4, b - 18), (a + 3.6, b - 18), (a + 4.6, b - 15), dritta=True), "acciaio", 4.0), q.posa(rett(q, a + 1.6, b - 21, a + 3.6, b - 18), mat, t + 1.0), q.posa(rett(q, a, b - 9, a + 5, b - 5), "acciaio", 6.0)
        q.posa(rett(q, 120, b, 168, b + 2.4), "acciaio", 2.0), q.posa(rett(q, 120, b, 168, b + 0.8), "acciaio", 5.4)
    def gomma(a, b):          # di piatto, una sull'altra
        q.posa(q.tondo(a, b, 23, 6.4) | rett(q, a - 23, b - 5, a + 23, b + 5), "buio", 1.0), q.posa(q.tondo(a, b - 5, 23, 5.4), "buio", 1.9), q.posa(q.tondo(a, b - 5.4, 18.6, 4.0) & ~q.tondo(a, b - 5.2, 14.6, 2.9), "acciaio", 6.4), q.posa(q.tondo(a, b - 5, 11.6, 2.2), "buio", 0.2)
        for i in range(12):
            q.posa(rett(q, a - 22 + i * 3.8, b - 1, a - 20.4 + i * 3.8, b + 5.4), "buio", 0.3)
    for i in range(9):
        gomma(15 + (i % 3 - 1) * 1.4, 156 - i * 12)
    # il cofano sui cavalletti, con le fiamme a metà
    q.posa(q.forma((118, 96), (168, 90), (168, 132), (124, 134)), "aria", 1.0), q.posa(q.forma((118, 96), (168, 90), (168, 93), (120, 99), dritta=True), "aria", 5.4)
    for i in range(4):
        b = 100 + i * 8.4
        q.posa(q.forma((168, b - 3), (150, b - 2), (132 - (i % 2) * 5, b + 1), (150, b + 2.4), (168, b + 5)), "fuoco", 3.0 + 0.03 * (x - 130)), q.posa(q.forma((168, b - 1), (154, b), (144, b + 1), (156, b + 1.6), (168, b + 3)), "ambra", 5.0)
    q.posa(rett(q, 126, 132, 129, 170) | rett(q, 160, 130, 163, 170), "acciaio", 3.0)


def barbara_dietro(q, p):
    m = q.forma((56, 30), (45, 44), (41, 64), (41, 84), (44, 99), (54, 104), (66, 100), (68, 56), (110, 50), (112, 80), (114, 95), (121, 94), (126, 82), (126, 58), (118, 36), (88, 22))
    q.posa(m, "capelli", 0.8)
    q.chioma([[(56, 36), (46, 60), (44, 84), (50, 102)], [(64, 44), (56, 66), (56, 86), (62, 100)]], 14, 5.0, "capelli", 2.2, seme=611, disordine=0.5, riga=0.7), q.chioma([[(114, 46), (121, 64), (122, 80), (115, 94)]], 6, 4.6, "capelli", 3.0, seme=612, disordine=0.4, riga=0.7)


def barbara_davanti(q, p):
    x, y = q.x, q.y
    L = np.clip(fascia(q, [(46, 46), (62, 28), (86, 21), (108, 27), (122, 44)], 4), 0, 1)
    m = q.forma((57, 92), (49, 82), (46, 62), (49, 40), (60, 24), (76, 15.6), (94, 15), (111, 22), (122, 37), (125, 56), (122.6, 74), (117.6, 84), (115.6, 70), (113, 56), (104, 48), (88, 46), (72, 49), (63, 60), (60.4, 76))
    ombra_capelli(q, m, 2.2), q.posa(m, "capelli", 1.2)
    q.chioma([[(84, 17), (64, 27), (51, 48), (50, 70), (57, 90)], [(85, 24), (69, 34), (58, 52), (55, 70), (59.6, 86)], [(86, 32), (74, 40), (64, 54), (60, 72)]], 22, 5.0, "capelli", 2.7, seme=613, lustro=L, forza=3.4, disordine=0.45, riga=0.8, punta=0.4)
    q.chioma([[(84, 17), (104, 22), (119, 38), (123, 58), (118, 82)], [(85, 25), (101, 31), (113, 44), (118.6, 60), (117, 78)], [(86, 33), (98, 38), (108, 47), (114.6, 60)]], 18, 5.0, "capelli", 3.6, seme=614, lustro=L, forza=3.4, disordine=0.45, riga=0.8, punta=0.4)
    q.chioma([[(83, 18), (70, 30), (62, 48), (59.6, 70)]], 3, 3.6, "bianco", 4.4, seme=615, disordine=0.5, riga=0.8, punta=0.5)          # la ciocca bianca
    # la visiera di celluloide verde: quello che c'è sotto si vede ancora
    lum = np.clip(q.t.copy(), 0, 10)
    vis = q.forma((50, 51), (62, 43), (86, 39.6), (108, 42), (122.4, 48), (133, 60), (128, 67.4), (112, 63.6), (92, 62.4), (72, 65), (54, 71.4), (46.4, 66))
    q.ombra_di(vis, 0.4, 4.0, 1.4, 2.0, ("pelle", "peli", "capelli", "bianco"))
    bordo = q.gonfia(vis, 4, 4, 1.0)
    q.posa(vis, "celluloide", 1.2 + 0.36 * lum + 0.012 * (x - 86) - 0.16 * bordo)
    q.tocca(1.7 * campana(((x - 74) + (y - 54) * 0.7) / 3.0) + 1.0 * campana(((x - 83) + (y - 54) * 0.7) / 1.4), "celluloide", vis)
    q.tratto([(47.4, 67), (54, 70.6), (72, 64.2), (92, 61.6), (112, 62.8), (128, 66.6), (132.4, 60.6)], 1.2, "celluloide", 6.8, su="celluloide")
    b = [(48.6, 50.6), (62, 41.6), (86, 37.6), (108, 40), (123.4, 46.6)]
    q.ombra_di(q.forma(*b, *[(a, c_ + 4) for a, c_ in b[::-1]]), -0.4, -1.4, 0.7, 1.4, "capelli"), q.tratto(b, 5.4, "nero", 1.2), q.tratto([(a, c_ - 1.4) for a, c_ in b], 1.0, "nero", 3.8, su="nero")
    for a, c_ in ((62, 41.8), (109, 40.4)):
        q.posa(q.tondo(a, c_, 1.5), "metallo", 5.0)


def gilet_barbara(q, p):
    """Camicia color prugna con le maniche tirate su, e al collo la coda del secondo rullo."""
    x, y = q.x, q.y
    m = camicia_aperta(q, p)
    for s, pt in ((-1, [(63.6, 122), (57, 136), (55, 150), (57.6, 176)]), (1, [(107.4, 121), (113.6, 134), (118, 150), (115.6, 176)])):
        fin, k, u, t, _ = q.nastro(pt, 6.4)
        mm = np.zeros_like(m)
        mm[fin] = k
        q.ombra_di(mm, -1.6, 2.2, 1.0, 2.2), q.posa(mm, "nero", 0.9 + 0.5 * (s > 0))
        P_ = np.array(pt, float)
        L = np.r_[0, np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]
        for i in range(24):          # le perforazioni e i fotogrammi
            d = 2.0 + i * 2.6
            if d + 1.2 > L[-1]:
                break
            a, c_ = np.interp(d, L, P_[:, 0]), np.interp(d, L, P_[:, 1])
            a2, c2 = np.interp(d + 1, L, P_[:, 0]), np.interp(d + 1, L, P_[:, 1])
            tx, ty = a2 - a, c2 - c_
            n = float(np.hypot(tx, ty)) or 1
            tx, ty = tx / n, ty / n
            for lato in (-1, 1):
                q.posa(mm & q.tondo(a - ty * lato * 4.8, c_ + tx * lato * 4.8, 0.78), "bianco", 5.0)
            if i % 3 == 1:
                f = np.abs((x - a) * tx + (y - c_) * ty) < 2.7
                f &= np.abs(-(x - a) * ty + (y - c_) * tx) < 3.2
                q.posa(mm & f, "oro", 2.0 + 0.10 * (x - a) + 0.9 * (i % 2)), q.posa(mm & f & q.tondo(a, c_ - 0.4, 1.4, 2.0), "nero", 1.6)
    return m


@luogo("barbara")
def _(q):          # la cabina: il proiettore acceso, il fascio che esce dalla finestrella, le pizze sullo scaffale, l'orologio del cambio rullo
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "sera", 0.9), q.tocca(1.6 * campana(np.hypot((x - 146) / 40, (y - 76) / 44)), "sera")
    for a in range(0, 170, 14):
        q.tocca(-0.6, "sera", np.abs(x - a) < 0.5)
    for j, b in enumerate((38, 70, 102)):          # le pizze di costa e di piatto
        q.posa(rett(q, 0, b, 46, b + 2.4), "muro", 3.0), q.posa(rett(q, 0, b, 46, b + 0.8), "muro", 5.0)
        for i in range(3 - j % 2):
            a = 8 + i * 15 + (j % 2) * 5
            q.posa(q.tondo(a, b - 9, 8.4), "acciaio", 2.4 + 0.18 * (x - a) - 0.12 * (y - b + 9)), q.posa(q.tondo(a, b - 9, 7.2) & ~q.tondo(a, b - 9, 6.4), "acciaio", 5.4), q.posa(q.tondo(a, b - 9, 2.0), "buio", 0.6)
            for g in range(3):
                q.posa(q.tondo(a + 4.4 * cos(g * 2.1 + i), b - 9 + 4.4 * sin(g * 2.1 + i), 1.5), "buio", 0.8)
    for i in range(4):
        q.posa(rett(q, 4 + i, 126 - i * 6, 40 + i, 131 - i * 6), "acciaio", 2.0 + i * 0.6), q.posa(rett(q, 4 + i, 126 - i * 6, 40 + i, 127 - i * 6), "acciaio", 5.6), q.posa(rett(q, 13 + i, 127.4 - i * 6, 28 + i, 130 - i * 6), "ambra", 4.6)
    # la finestrella e il fascio
    q.posa(rett(q, 118, 24, 136, 40), "buio", 0.2), q.posa(rett(q, 119, 25, 135, 39), "aria", 2.4)
    q.posa(q.forma((141, 62), (134, 38), (120, 26), (120, 38), (138, 68), dritta=True), "ambra", 5.4), q.tocca(1.6 * campana(np.hypot(x - 134, y - 50) / 18), "sera")
    # la testa del proiettore, la lanterna, i due tamburi
    for a, b, g in ((154, 28, 15), (160, 122, 14)):
        q.posa(q.tondo(a, b, g), "acciaio", 1.4), q.posa(q.tondo(a, b, g - 1.4), "acciaio", 3.4 + 0.10 * (x - a) - 0.08 * (y - b)), q.posa(q.tondo(a, b, g * 0.62), "buio", 1.2), q.posa(q.tondo(a, b, 2.4), "acciaio", 6.0)
        for h in range(5):
            q.posa(q.tondo(a + g * 0.78 * cos(h * 1.256), b + g * 0.78 * sin(h * 1.256), 1.7), "buio", 0.6)
    q.posa(q.forma((142, 54), (168, 54), (168, 104), (146, 104), (142, 96), dritta=True), "turchese", 1.4 + 0.04 * (x - 142)), q.posa(rett(q, 142, 54, 168, 56), "turchese", 4.4), q.posa(rett(q, 136, 60, 142, 70), "acciaio", 4.6), q.posa(q.tondo(156, 74, 7.4), "acciaio", 2.4), q.posa(q.tondo(156, 74, 5.8), "ambra", 6.0), q.posa(q.tondo(156, 74, 3), "acciaio", 6.6), q.tocca(1.8 * campana(np.hypot(x - 156, y - 74) / 11), "turchese")
    for i in range(5):
        q.posa(rett(q, 147, 88 + i * 3, 168, 89.2 + i * 3), "buio", 0.4)
    q.tratto([(148, 42), (144, 50), (145, 56)], 1.4, "buio", 0.2), q.posa(rett(q, 142, 136, 168, 170), "acciaio", 1.6)
    q.posa(q.tondo(84, 12, 9.6), "acciaio", 5.0), q.posa(q.tondo(84, 12, 8.2), "ambra", 5.6), q.tratto([(84, 12), (84, 6)], 1.0, "buio", 0.4), q.tratto([(84, 12), (88.4, 14)], 1.0, "buio", 0.4)


def steve_dietro(q, p):
    q.posa(q.forma((53, 48), (48, 62), (48, 82), (53, 93), (61, 92), (63, 54)), "capelli", 1.0)


def steve_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 621, 98, 2.6, 4.0)
    # la coppola: spina di pesce, gonfia di dietro, tirata in avanti sulla visiera
    c_ = q.forma((45, 53), (40.6, 42), (43, 28), (55, 18), (73, 13), (94, 13), (113, 19), (127, 31), (132, 43), (126, 49), (108, 45), (86, 44.4), (65, 47))
    ombra_sopra(q, c_, 5, 2.8)
    z = q.gonfia(c_, 20, 16, 1.8)
    for a in (-1.0, -0.42, 0.12, 0.62, 1.05):          # gli spicchi
        d = (x - 88) * cos(a) - (22 - y) * -sin(a)
        z -= 1.5 * campana(((x - 88) - np.tan(a) * (y - 17) * 1.9) / 1.4) * (y > 17)
    stoffa(q, c_, "tweed", z, 0.8, 4.8, giro=0.3)
    ang = np.floor((x + 200) / 4.0)
    q.tocca(0.62 * np.sign(np.sin((y + (x - ang * 4 + 200) * np.where(ang % 2 < 1, 1, -1) * 0.9) * 2.4)), "tweed", c_)
    vis = q.forma((56, 60), (64, 52), (86, 46), (110, 46.4), (128, 47), (135, 54), (128, 61), (110, 58.6), (90, 58), (72, 61.6), (60, 66.4))
    ombra_capelli(q, vis, 3.0), q.tocca(-1.6 * sfuma(np.roll(vis, 5 * K, 0), 1.7), ("pelle", "peli")), stoffa(q, vis, "tweed", q.gonfia(vis, 6, 5, 1.0), 0.6, 4.0, giro=0.3), q.tocca(0.5 * np.sign(np.sin((y + np.abs(np.mod(x, 8) - 4) * 0.9) * 2.4)), "tweed", vis)
    q.tratto([(57, 60), (66, 52.4), (86, 46.8), (110, 47), (127, 48)], 1.3, "tweed", 0.4, su="tweed"), cucitura(q, [(61, 64), (73, 59.4), (90, 55.8), (110, 56.4), (127, 58.6)], "tweed", 5.4)
    q.posa(q.tondo(88, 14.6, 3.2, 2.0), "tweed", 5.0)
    k = q.tondo(72, 36, 7.0, 6.2)          # la placca numerata dei fattorini
    q.ombra_di(k, -0.8, 1.6, 0.8, 1.8, "tweed"), q.posa(k, "oro", 2.4 + 0.24 * (x - 72) - 0.1 * (y - 36)), q.posa(q.tondo(72, 36, 5.6, 4.8), "oro", 4.4), scrivi(q, "9", 72.5, 36.4, "nero", 0.8)
    # la matita sull'orecchio, consumata a metà
    q.tratto([(37, 64), (46, 67), (56, 70.4)], 3.4, "oro", 3.4), q.tratto([(37, 63), (46, 66), (55, 69.2)], 1.0, "oro", 5.6, su="oro"), q.tratto([(56, 70.4), (59.4, 71.6)], 2.0, "legno", 4.6), q.posa(q.tondo(60, 71.8, 0.8), "nero", 0.6), q.tratto([(35.6, 63.4), (38, 64.4)], 3.2, "rosso", 3.6)


def divisa_steve(q, p):
    """La divisa marrone delle consegne: cravatta corta, la cinghia della borsa di traverso, il taccuino dei galloni."""
    x, y = q.x, q.y
    m = camicia(q, dict(p, cravatta=True))
    b = q.forma((23, 141), (33, 136.6), (62, 158), (80, 176), (62, 176), (44, 160), dritta=True)
    q.ombra_di(b, -1.4, 2.4, 1.0, 2.2), stoffa(q, b, "cuoio", q.gonfia(b, 2.4, 2.2, 0.7), 1.0, 4.6)
    cucitura(q, [(32, 139), (60, 159.4), (76, 175)], "oro", 4.8), cucitura(q, [(25.6, 142.6), (46, 159), (62, 174)], "oro", 4.0)
    f = q.forma((44, 146.4), (55, 154.6), (49, 162.6), (38, 154), dritta=True) & ~q.forma((45, 149.6), (51.6, 154.6), (48.4, 159), (41.6, 154), dritta=True)
    q.ombra_di(f, -0.8, 1.4, 0.7, 1.8, "cuoio"), q.posa(f, "oro", 2.6 + 0.26 * (x - 46))
    pezza(q, "stoffa", 1.6, 4.2, (112, 156), (144, 155), (145, 176), (112, 176), orlo=0.9, ombra=1.6)
    n = q.forma((112, 141), (143, 139.4), (144.4, 158), (113, 159), dritta=True)          # il taccuino
    q.ombra_di(n, -1.0, 1.8, 0.8, 2.0, "stoffa"), q.posa(n, "bianco", 5.6), q.posa(q.forma((112, 141), (143, 139.4), (143.2, 142.8), (112.4, 144.4), dritta=True), "rosso", 2.6)
    for i in range(8):
        q.posa(q.tondo(115 + i * 3.6, 141.4 - i * 0.2, 0.8), "metallo", 6.0)
    return m


def conti_steve(q, p):
    scrivi(q, "19.4", 125, 151, "nero", 1.2)


@luogo("steve")
def _(q):          # il deposito delle consegne: la mappa coi giri, i pacchi, il cartello con i consumi della settimana
    x, y = q.x, q.y
    r = np.random.default_rng(625)
    q.posa(np.ones_like(q.m, bool), "muro", 1.5 - 0.005 * y), q.tocca(2.0 * campana(np.hypot((x - 24) / 42, (y - 30) / 40)), "muro")
    q.ombra_di(rett(q, 2, 8, 48, 66), 2, 2, 1.4, 1.4), q.posa(rett(q, 2, 8, 48, 66), "ambra", 4.6), q.posa(rett(q, 4, 10, 46, 64), "siepe", 5.6)          # la mappa
    q.posa(q.forma((4, 10), (14, 10), (11, 26), (17, 42), (10, 64), (4, 64)), "aria", 5.6)
    for a in range(18, 46, 6):
        q.posa(rett(q, a, 10, a + 1, 64), "acciaio", 6.0)
    for b in range(15, 64, 8):
        q.posa(rett(q, 14, b, 46, b + 1), "acciaio", 6.0)
    q.tratto([(19, 56), (19, 40), (31, 40), (31, 24), (43, 24), (43, 48), (25, 48), (25, 56), (19, 56)], 1.6, "fuoco", 3.0)
    for a, b in ((19, 56), (31, 40), (31, 24), (43, 32), (25, 48)):
        q.posa(q.tondo(a, b, 1.9), "buio", 0.6), q.posa(q.tondo(a, b - 0.6, 1.5), "ambra", 5.4)
    # il cartello dei consumi: sale solo quando guida lui
    q.posa(rett(q, 120, 8, 168, 54), "acciaio", 5.8), q.posa(scritta(q, "MPG", 144, 11), "fuoco", 2.0)
    for i, h in enumerate((9, 13, 12, 18, 22, 27)):
        q.posa(rett(q, 124 + i * 7.2, 50 - h, 129 + i * 7.2, 50), "turchese" if i < 5 else "fuoco", 2.2 + 0.3 * (x - 124 - i * 7.2) / 2)
    q.posa(rett(q, 122, 50, 167, 51), "buio", 0.8)
    def pacco(a, b, w, h, t, nastro):          # carta da pacchi e spago
        k = rett(q, a, b - h, a + w, b)
        q.posa(k, "pietra", t + 0.03 * (x - a)), q.posa(k & (y < b - h + 1.2), "pietra", t + 1.8), q.posa(k & (x > a + w - 1.2), "pietra", t - 0.9)
        q.posa(rett(q, a + w * 0.45, b - h, a + w * 0.45 + 1.6, b) | rett(q, a, b - h * 0.55, a + w, b - h * 0.55 + 1.6), nastro, 3.0)
        q.posa(rett(q, a + w * 0.56, b - h * 0.42, a + w * 0.9, b - h * 0.12), "acciaio", 6.0), q.posa(rett(q, a + w * 0.6, b - h * 0.32, a + w * 0.84, b - h * 0.28), "buio", 0.8)
    pacco(0, 100, 30, 22, 2.2, "fuoco"), pacco(30, 100, 16, 13, 3.0, "acciaio"), pacco(0, 132, 24, 26, 3.0, "acciaio"), pacco(25, 132, 28, 18, 2.0, "ambra")
    pacco(126, 94, 26, 19, 2.8, "ambra"), pacco(150, 94, 22, 30, 1.8, "acciaio"), pacco(120, 130, 32, 28, 2.0, "fuoco"), pacco(152, 130, 20, 20, 3.2, "acciaio")
    for b in (100, 132):
        q.posa(rett(q, 0, b, 56, b + 2.6), "acciaio", 2.4), q.posa(rett(q, 0, b, 56, b + 0.8), "acciaio", 5.0)
    for b in (94, 130):
        q.posa(rett(q, 116, b, 168, b + 2.6), "acciaio", 2.4), q.posa(rett(q, 116, b, 168, b + 0.8), "acciaio", 5.0)


def mitch_dietro(q, p):
    q.posa(q.forma((56, 34), (48, 50), (46, 70), (48, 88), (56, 96), (64, 92), (66, 50)), "capelli", 0.9)
    q.chioma([[(56, 40), (48, 64), (51, 92)], [(63, 44), (56, 66), (59, 92)]], 10, 4.4, "capelli", 2.1, seme=631, disordine=0.5)


def mitch_davanti(q, p):
    x, y = q.x, q.y
    # i basettoni: scendono e si allargano fino alla mascella
    for k, g_, n, w, t in ((q.forma((56, 88), (52, 72), (52, 54), (60, 48), (64, 62), (62, 78), (64, 92), (73, 104), (73.6, 111), (66, 114), (60, 106)), [[(56, 52), (54, 76), (60, 96), (65, 112)], [(62, 52), (60.6, 78), (65, 95), (72.6, 108)]], 17, 3.6, 2.4), (q.forma((113.6, 58), (118.6, 52), (120, 66), (118.6, 86), (115, 102), (110.4, 109), (107, 106.4), (111, 96), (114, 82)), [[(116, 56), (116, 78), (113, 94), (109, 107)], [(119, 56), (118.6, 78), (115, 97), (111, 108)]], 10, 3.0, 3.6)):
        ombra_capelli(q, k, 1.2), q.posa(k, "capelli", 1.4), q.chioma(g_, n, w, "capelli", t, seme=632 + n, disordine=0.8, punta=0.7, riga=0.6)
    # tirati all'indietro con l'acqua, e la punta di vedova in mezzo
    L = np.clip(fascia(q, [(50, 40), (66, 25), (88, 19), (108, 24), (119, 38)], 4), 0, 1)
    m = q.forma((52, 60), (47, 46), (50, 30), (62, 17), (78, 10), (96, 9.6), (111, 16), (121, 29), (122.6, 46), (119, 60), (114.6, 53), (107, 46.4), (98, 46.6), (89, 53.6), (80, 47), (70, 46.6), (63, 52), (60, 62))
    ombra_capelli(q, m, 1.8), q.posa(m, "capelli", 1.2)
    q.chioma([[(86, 50), (84, 30), (80, 15), (70, 12)], [(89, 50), (89, 28), (89, 13), (88, 10)], [(92, 50), (94, 28), (99, 14), (106, 13)]], 16, 5.0, "capelli", 3.2, seme=640, lustro=L, forza=3.6, disordine=0.5, riga=0.8, punta=0.3)
    q.chioma([[(88, 52), (84, 32), (72, 17), (56, 24)], [(80, 47), (74, 31), (62, 24), (51, 38)], [(70, 46), (64, 38), (56, 38), (50.6, 52)], [(62, 48), (58, 48), (54, 52), (52.4, 58)]], 24, 5.0, "capelli", 2.7, seme=635, lustro=L, forza=3.6, disordine=0.5, riga=0.8, punta=0.4)
    q.chioma([[(89, 52), (92, 32), (98, 15), (108, 15)], [(98, 46), (102, 32), (108, 20), (116, 26)], [(107, 46), (111, 36), (117, 32), (121, 42)], [(114.6, 52), (117, 47), (120, 48), (119.4, 56)]], 20, 5.0, "capelli", 3.7, seme=636, lustro=L, forza=3.6, disordine=0.5, riga=0.8, punta=0.4)
    for pt, w in (([(88, 48), (85.6, 57), (90, 62.4), (95, 60.4)], 3.2), ([(91, 48), (92.6, 55), (97.6, 56.6)], 2.4)):          # il ciuffo che scappa sempre
        q.ciocca(pt, w, "capelli", 3.6, rilievo=2.0, lustro=L, punta=0.8, radice=0.2, riga=0.6, seme=637)
    striscia(q, [(98, 108), (104, 105), (108, 100)], 4.0, 1.5), macchia(q, 78, 60, 2.6, 1.3, "pelle", 638)


def divisa_mitch(q, p):
    """La camicia a righe verdi del distributore, il papillon nero d'ordinanza e lo straccio rosso sulla spalla."""
    x, y = q.x, q.y
    m = camicia_aperta(q, dict(p, maglietta=True, apre=146, righe=True))
    k = q.forma((62, 122), (109, 121), (107, 134), (98, 143), (88, 147), (77, 143), (64, 134), dritta=True)          # chiusa fino all'ultimo bottone
    q.posa(k, "maglia", 3.4 + 0.03 * (x - 86)), q.tocca(-1.8 * sfuma(q.forma((58, 114), (112, 114), (107, 128), (90, 134), (68, 130), dritta=True), 1.4), "maglia")
    for s, cx in ((-1, 63), (1, 107.6)):
        pezza(q, "stoffa", 1.6 + 0.9 * (s > 0), 4.4, (cx - s * 1, 119), (cx + s * 8, 125), (cx + s * 15, 138), (cx + s * 8, 151), (cx - s * 14, 139.6), (cx - s * 17, 135), raggio=2.4, alto=2.2, orlo=0.9, dritta=False)
    for s in (-1, 1):          # il papillon
        a = q.forma((87.6, 138.4), (87.6 + s * 6, 134), (87.6 + s * 15.4, 131.6), (87.6 + s * 17, 139), (87.6 + s * 15.4, 147), (87.6 + s * 6, 143.6))
        q.ombra_di(a, -1.0, 2.0, 0.9, 2.2), stoffa(q, a, "nero", q.gonfia(a, 4, 4, 0.8) + 0.9 * np.sin((y - 139) * 1.1), 0.6, 3.4)
    n_ = q.tondo(87.6, 139, 3.8, 4.4)
    q.ombra_di(n_, -0.4, 1.0, 0.6, 1.6, "nero"), stoffa(q, n_, "nero", q.gonfia(n_, 3, 3, 0.7), 1.2, 3.8)
    st = q.forma((14, 146), (26, 139), (40, 135), (46, 140), (45, 152), (49, 168), (34, 176), (16, 172), (10, 158))
    q.ombra_di(st, -1.0, 2.2, 1.0, 2.0, "stoffa"), stoffa(q, st, "rosso", q.gonfia(st, 6, 6, 1.0) + 1.5 * np.sin(x * 0.5 + 0.8 * np.sin(y * 0.18)), 0.5, 4.2), macchia(q, 30, 157, 4.8, 1.6, "rosso", 639)
    return m


@luogo("mitch")
def _(q):          # l'incrocio a mezzogiorno: la pompa, il cartello del prezzo, il semaforo da cui partono tutti
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "giorno", 1.0 + 6.2 * np.clip(y / 108, 0, 1))
    for a, b, l in ((18, 14, 22), (110, 9, 26), (150, 60, 18)):
        q.posa(q.tondo(a, b, l, 3) | q.tondo(a + 6, b - 3, l * 0.5, 3.6), "giorno", 7.6)
    for a, w, h, mat, t in ((-2, 26, 30, "pietra", 2.4), (24, 18, 20, "fuoco", 2.4), (122, 18, 24, "pietra", 3.6), (140, 30, 36, "turchese", 2.4)):          # le botteghe dall'altra parte
        q.posa(rett(q, a, 112 - h, a + w, 112), mat, t), q.posa(rett(q, a, 112 - h, a + w, 114 - h), mat, t + 1.4)
        for i in range(int(w // 9)):
            q.posa(rett(q, a + 3 + i * 9, 118 - h, a + 8 + i * 9, 126 - h), "aria", 3.0), q.posa(rett(q, a + 3 + i * 9, 118 - h, a + 8 + i * 9, 119 - h), "acciaio", 6.0)
    q.posa(y > 111, "buio", 2.6), q.posa((y > 111) & (y < 113), "acciaio", 4.6)
    for a in range(4, 168, 22):
        q.posa(q.forma((a, 128), (a + 11, 128), (a + 10, 130.4), (a - 1, 130.4), dritta=True), "ambra", 5.0)
    q.tratto([(118, 24), (168, 19)], 0.9, "buio", 0.8), q.posa(rett(q, 134, 22, 148, 58), "ambra", 3.8), q.posa(rett(q, 134, 22, 136, 58), "ambra", 5.6), q.posa(rett(q, 134, 56, 148, 58), "ambra", 1.6)          # il semaforo
    for i, (mat, t) in enumerate((("fuoco", 1.0), ("ambra", 2.2), ("siepe", 7.0))):
        q.posa(q.tondo(141.4, 28.4 + i * 11, 4.6), "buio", 0.4), q.posa(q.tondo(141.4, 28.8 + i * 11, 3.7), mat, t)
    q.tocca(1.4 * campana(np.hypot(x - 141.4, y - 51) / 8), ("ambra", "giorno"))
    # il cartello, e la pompa
    q.posa(rett(q, 4, 8, 46, 48), "acciaio", 6.4), q.posa(rett(q, 5.4, 9.4, 44.6, 46.6), "fuoco", 2.4), q.posa(scritta(q, "GAS", 25, 12.6), "acciaio", 6.6), q.posa(rett(q, 8, 24, 42, 44), "acciaio", 6.2), q.posa(scritta(q, "29.9", 25.5, 30), "buio", 0.6), q.posa(rett(q, 23.6, 48, 26.4, 64), "acciaio", 3.0)
    q.posa(q.tondo(22, 74, 11), "acciaio", 5.6 + 0.06 * (x - 22)), q.posa(q.tondo(22, 74, 7.4), "siepe", 3.6), q.posa(q.tondo(22, 74, 3), "ambra", 5.6)
    k = q.forma((6, 90), (9, 85), (35, 85), (38, 90), (38, 160), (6, 160))
    q.posa(k, "siepe", 2.6 + 0.10 * (x - 22)), q.posa(k & (x < 9), "siepe", 1.0), q.posa(k & (y < 88), "acciaio", 5.8), q.posa(rett(q, 11, 93, 33, 110), "acciaio", 6.4), q.posa(rett(q, 13, 95, 31, 100) | rett(q, 13, 103, 31, 108), "buio", 0.6)
    for i in range(4):
        q.posa(rett(q, 14.4 + i * 4.4, 96, 16.6 + i * 4.4, 99.4) | rett(q, 14.4 + i * 4.4, 104, 16.6 + i * 4.4, 107.4), "acciaio", 6.0)
    q.tratto([(38, 104), (47, 108), (48, 130), (40, 144)], 2.6, "buio", 0.4), q.posa(rett(q, 36, 98, 42, 106), "acciaio", 5.0)


def ron_dietro(q, p):
    q.posa(q.forma((54, 48), (50, 62), (50, 80), (54, 90), (61, 90), (63, 54)), "capelli", 0.9)


def ron_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 641, 88, 2.2, 3.4)
    # l'elmetto d'alluminio: tre costole, tesa tutt'attorno, ammaccato da una cassa di sardine
    tesa = q.forma((36, 58), (39, 50), (58, 44), (86, 41.6), (112, 43.4), (131, 48.6), (138, 55), (134, 61.4), (114, 60), (92, 59.6), (70, 62.4), (48, 67), (38, 64))
    ombra_sopra(q, tesa, 6, 3.0)
    q.posa(tesa, "metallo", 1.6 + 2.2 * campana((y - 50 - 0.0022 * (x - 88) ** 2) / 4) + 0.012 * (x - 40)), q.tratto([(38, 63.4), (48, 66.2), (70, 61.6), (92, 58.8), (114, 59.2), (133, 60.6), (137.4, 55.4)], 1.3, "metallo", 5.4, su="metallo"), q.tratto([(37, 59), (48, 63.4), (70, 58.8), (92, 56), (114, 56.4), (134, 58)], 0.9, "metallo", 0.6, su="metallo", sfila=(0.2, 0.2))
    c_ = q.forma((47, 52), (46.6, 36), (53, 21), (67, 9.6), (87, 6), (106, 9), (119.6, 20), (126, 36), (126, 49), (108, 46), (88, 45), (66, 47.4))
    q.ombra_di(c_, -1.6, 2.4, 1.0, 2.0, "metallo")
    z = q.gonfia(c_, 30, 26, 1.4)
    s_, _ = q.luce(z, giro=0.3)
    # il metallo riflette a bande: cielo chiaro, orizzonte scuro, terra calda
    v = np.clip((y - 6) / 44, 0, 1) + 0.0016 * (x - 98) ** 2 / 10
    t = 2.2 + 2.4 * campana((v - 0.26) / 0.18) - 1.6 * campana((v - 0.62) / 0.08) + 1.0 * campana((v - 0.86) / 0.10) + 1.3 * (s_ - 0.5)
    q.posa(c_, "metallo", t)
    for cx, h in ((88, 0.0), (66, -0.26), (110, 0.24)):
        g = [(cx + h * 8, 9 + abs(h) * 14), (cx + h * 26, 26), (cx + h * 40, 45)]
        q.tratto([(a - 2.4, b) for a, b in g], 1.3, "metallo", 1.0, su="metallo", sfila=(0.2, 0.1)), q.tratto(g, 2.2, "metallo", 5.6, su="metallo", sfila=(0.2, 0.1)), q.tratto([(a + 2.6, b) for a, b in g], 1.0, "metallo", 1.6, su="metallo", sfila=(0.2, 0.1))
    for a, b, g, quanto in ((56, 34, 4.2, 1.6), (117, 36, 3.0, 1.4)):          # le botte
        q.tocca(-quanto * campana(np.hypot(x - a, y - b) / g) + quanto * campana(np.hypot(x - a - g * 0.7, y - b - g * 0.7) / (g * 0.6)), "metallo")
    k = q.forma((78, 22), (98, 21.4), (99.4, 38), (78.6, 38.8), dritta=True)
    q.ombra_di(k, -0.6, 1.2, 0.5, 1.4, "metallo"), q.posa(k, "oro", 4.2 + 0.05 * (x - 88)), q.tratto([(78, 22), (98, 21.4)], 1.0, "oro", 6.0), scrivi(q, "R.7", 89, 30.4, "nero", 0.8)
    striscia(q, [(62, 92), (68, 96), (75, 97)], 3.6, 1.2)


def grembiule_ron(q, p):
    """Camicia oliva e, sopra, il grembiule di gomma nera della linea del pesce."""
    x, y = q.x, q.y
    m = camicia_aperta(q, dict(p, maglietta=True, apre=150))
    for s, cx in ((-1, 60), (1, 113)):
        b = q.forma((cx + s * 15, 128), (cx + s * 22, 131), (cx + s * 4, 160), (cx - s * 4, 158), dritta=True)
        q.ombra_di(b, -1.4, 2.0, 0.9, 2.0, "stoffa"), stoffa(q, b, "gomma", q.gonfia(b, 2.4, 1.8, 0.6), 1.0 + 0.9 * (s > 0), 4.0, lucido=1.2)
    g = q.forma((52, 156), (120, 155), (126, 176), (46, 176), dritta=True)
    z = q.gonfia(g, 3, 2.4, 0.7) + 1.3 * np.sin(x * 0.22 + 0.5 * np.sin(y * 0.4))
    q.ombra_di(g, -1, -1.6, 0.9, 2.0, ("stoffa", "maglia")), stoffa(q, g, "gomma", z, 1.0, 4.4, lucido=2.0, quanto=12)
    q.tratto([(52, 156.8), (120, 155.8)], 1.6, "gomma", 5.2, su="gomma")
    for a in (57, 115.6):
        q.posa(q.tondo(a, 161, 3.0), "oro", 2.4), q.posa(q.tondo(a, 161, 1.5), "nero", 0.6), q.posa(q.tondo(a + 0.8, 159.4, 0.8), "oro", 6.0)
    return m


def cartellino_ron(q, p):
    targhetta(q, "DOCK 3", 141, 156, "oro", 4.4, "nero", 0.8, 3, 11)


@luogo("ron")
def _(q):          # la conserviera: le casse, il nastro con le scatolette, e dal portone il molo con i gabbiani
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "muro", 1.2), q.tocca(-0.7, "muro", np.mod(x, 8) < 1.2), q.tocca(1.4 * campana(np.hypot((x - 136) / 40, (y - 40) / 46)), "muro")
    q.posa(rett(q, 116, 14, 168, 98), "acciaio", 2.4), q.posa(rett(q, 119, 17, 168, 98), "giorno", 1.8 + 5.4 * np.clip((y - 17) / 48, 0, 1))          # il portone
    q.posa(rett(q, 119, 66, 168, 98), "turchese", 1.6 + 0.4 * np.sign(np.sin(y * 1.4 + 0.8 * np.sin(x * 0.4))))
    q.posa(q.forma((128, 70), (131, 62), (168, 60), (168, 74), (133, 74), dritta=True), "fuoco", 2.2), q.posa(q.forma((128, 70), (131, 62), (168, 60), (168, 62), (131, 64.4), dritta=True), "acciaio", 6.0), q.posa(rett(q, 146, 46, 158, 61), "acciaio", 5.6), q.posa(rett(q, 148, 49, 156, 54), "aria", 2.4), q.posa(rett(q, 141, 26, 142.4, 62), "muro", 2.0), q.tratto([(142, 28), (168, 52)], 0.8, "buio", 0.8), q.tratto([(142, 28), (130, 62)], 0.8, "buio", 0.8)
    for a, b in ((126, 30), (152, 24), (160, 38)):
        q.tratto([(a - 5, b - 2), (a - 2, b - 3), (a, b), (a + 2, b - 3), (a + 5, b - 2)], 1.2, "acciaio", 6.4)
    for a in (122, 163):
        q.posa(rett(q, a, 78, a + 4, 100), "muro", 1.0), q.posa(rett(q, a, 78, a + 4, 80), "muro", 4.0)
    def cassa(a, b, w, h, s, t):
        k = rett(q, a, b - h, a + w, b)
        q.posa(k, "pietra", t), q.posa(k & (np.mod(y - b, h / 3) < 1), "pietra", t - 1.8), q.posa(k & (y < b - h + 1.2), "pietra", t + 1.6), q.posa(k & ((x < a + 3) | (x > a + w - 3)), "pietra", t + 0.8), q.posa(k & (np.abs(x - a - 3) < 0.5), "pietra", t - 1.4), q.posa(k & (np.abs(x - a - w + 3) < 0.5), "pietra", t - 1.4), q.posa(scritta(q, s, a + w / 2 + 0.5, b - h / 2 - 3), "fuoco", 1.6)
    cassa(-4, 36, 42, 26, "TUNA", 2.8), cassa(2, 64, 44, 27, "PACIFIC", 2.2), cassa(-6, 93, 50, 28, "TUNA", 3.0)
    # il nastro
    q.posa(rett(q, 0, 118, 168, 126), "buio", 1.0), q.posa(rett(q, 0, 118, 168, 119.4), "acciaio", 4.6), q.posa(rett(q, 0, 126, 168, 170), "muro", 0.8)
    for i in range(12):
        a = 5 + i * 15
        q.posa(q.tondo(a, 129, 3.4), "acciaio", 3.6), q.posa(q.tondo(a, 129, 1.4), "buio", 0.6)
        q.posa(rett(q, a - 6, 106, a + 6, 117) | q.tondo(a, 117, 6, 1.8), "turchese" if i % 2 else "fuoco", 2.4 + 0.16 * (x - a)), q.posa(rett(q, a - 6, 109, a + 6, 113.4), "ambra", 5.0), q.posa(q.tondo(a, 106, 6, 2.0), "acciaio", 5.0), q.posa(q.tondo(a, 106, 4.4, 1.3), "acciaio", 3.6)


def phil_dietro(q, p):
    q.posa(q.forma((53, 46), (47, 60), (46, 80), (50, 93), (60, 95), (63, 54)), "capelli", 1.6)
    q.chioma([[(54, 50), (48, 70), (50, 92)], [(61, 52), (56, 74), (58, 94)]], 11, 4.0, "capelli", 3.0, seme=651, disordine=1.2, rilievo=1.7)


def phil_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 652, 92, 3.6, 3.8)
    # il cappello degli imbianchini: il giornale di ieri, piegato a barca
    punta = q.forma((49, 44), (63, 24), (84, 3.4), (90, 3.4), (110, 22), (125, 42), (106, 40), (86, 39.4), (66, 41), dritta=True)
    ombra_sopra(q, punta, 4, 1.6)
    piega_ = np.where(x < 87, 4.2 - 0.030 * (87 - x), 5.8 - 0.02 * (x - 87))
    q.posa(punta, "carta", piega_ - 0.02 * (y - 20)), q.tratto([(87, 4), (86.6, 40)], 1.2, "carta", 2.0, su="carta"), q.tratto([(88.2, 4), (87.8, 40)], 0.9, "carta", 6.8, su="carta")
    for s in (-1, 1):          # le colonne di piombo, storte come la piega
        for i in range(9):
            b = 14 + i * 3.0
            for cx in (13, 27):
                a0, a1 = 87 + s * (cx - 5.4), 87 + s * (cx + 5.4)
                k = q.forma((a0, b + cx * 0.16 - 0.5), (a1, b + (cx + 8) * 0.16 - 0.5), (a1, b + (cx + 8) * 0.16 + 0.5), (a0, b + cx * 0.16 + 0.5), dritta=True)
                q.posa(k & np.roll(punta, 3 * K, 0) & np.roll(punta, -3 * K, 0) & (np.sin(x * 2.3 + i * 1.7) > -0.82), "carta", 2.6)
    ris = q.forma((40, 41), (56, 36.4), (86, 34), (114, 35.4), (132, 39), (127, 56), (108, 51.6), (87, 50.4), (64, 52.4), (46, 58), dritta=False)
    q.ombra_di(ris, -0.6, -2.0, 0.8, 1.8, "carta"), ombra_sopra(q, ris, 4, 2.2), q.posa(ris, "carta", 4.6 + 0.016 * (x - 86) + 0.7 * campana((x - 104) / 14) - 0.8 * campana((x - 56) / 5))
    q.tratto([(40, 41.4), (56, 36.8), (86, 34.4), (114, 35.8), (131.6, 39.4)], 1.1, "carta", 7.0, su="carta"), q.tratto([(46, 57.4), (64, 51.8), (87, 49.8), (108, 51), (127, 55.4)], 1.1, "carta", 1.8, su="carta")
    for a, b in (((50, 38.6), (54, 55.4)), ((121, 37), (117.6, 53.2))):
        q.tratto([a, b], 1.0, "carta", 2.4, su="carta")
    scrivi(q, "EXTRA", 86, 42.4, "nero", 1.0, 0, ris)
    for a0, a1 in ((57, 66), (106, 116)):
        for i in range(3):
            q.posa(rettangolo(q, a0, 40.4 + i * 3, a1 - i % 2 * 2, 41.4 + i * 3) & ris, "carta", 2.6)
    schizzi(q, (punta | ris) & (q.m == q.nomi.index("carta")), (("turchese", 3.2), ("rosa", 3.4), ("oro", 4.0), ("turchese", 2.6)), 15, 653, 2.2)
    # tre gocce anche a lui
    for a, b, g, mat, t in ((67.4, 95, 1.5, "bianco", 6.0), (70.6, 92, 0.9, "bianco", 6.4), (108.6, 97, 1.2, "turchese", 3.6), (77, 60, 1.0, "rosa", 4.2), (59.4, 104, 1.1, "bianco", 5.8)):
        q.posa(q.tondo(a, b, g), mat, t)


def salopette_phil(q, p):
    """Era bianca. Adesso racconta tutte le stanze di Pacific, e dal pettorale spunta il pennello buono."""
    x, y = q.x, q.y
    for c1 in (0,):
        salopette(q, p)
    # il pennello
    man = q.forma((92, 170), (91, 156), (92.6, 150), (97.4, 150), (99, 156), (98, 170))
    q.ombra_di(man, -1.0, 1.8, 0.8, 1.8), stoffa(q, man, "legno", q.gonfia(man, 2, 2, 0.6), 1.6, 4.4)
    f = q.forma((88.6, 151), (87.6, 143), (102.4, 143), (101.4, 151), dritta=True)
    q.ombra_di(f, -1.0, 1.6, 0.8, 1.8), q.posa(f, "metallo", 1.8 + 0.26 * (x - 88)), q.posa(f & (np.abs(y - 147) < 0.6), "metallo", 1.0)
    s_ = q.forma((87.6, 143.4), (86.6, 133), (88.4, 128.6), (92, 130), (95, 127.6), (99, 130), (102.6, 128.8), (103.4, 134), (102.4, 143.4), dritta=True)
    q.ombra_di(s_, -1.2, 1.6, 0.9, 2.0), q.posa(s_, "legno", 2.6 + 0.9 * np.sin(x * 2.6)), q.posa(s_ & (y < 137.6 + 1.2 * np.sin(x * 1.1)), "turchese", 2.8 + 0.7 * np.sin(x * 2.6) + 0.05 * (x - 95))
    pezza(q, "jeans", 2.0, 4.4, (80, 162), (112, 162), (112, 176), (80, 176), orlo=0.8, ombra=1.4)
    schizzi(q, q.m == q.nomi.index("jeans"), (("turchese", 3.0), ("rosa", 3.6), ("oro", 4.0), ("rosso", 3.6), ("turchese", 3.8)), 34, 654, 2.3), schizzi(q, q.m == q.nomi.index("stoffa"), (("bianco", 5.0), ("turchese", 3.2), ("bianco", 5.8)), 22, 655, 1.8)


@luogo("phil")
def _(q):          # una stanza a metà: di qua è già bianca, di là c'è ancora la carta della suocera; la scala, le latte, la finestra col nastro
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "rosa", 1.6)
    for a in range(0, 174, 14):          # la carta a mazzetti
        for j in range(12):
            b = 6 + j * 14 + (a // 14 % 2) * 7
            q.posa(q.tondo(a, b, 2.6), "fuoco", 2.6), q.posa(q.tondo(a + 0.6, b - 0.6, 1.1), "rosa", 5.0), q.posa(q.tondo(a - 3, b + 2.6, 1.8, 0.9) | q.tondo(a + 3, b + 2.6, 1.8, 0.9), "siepe", 3.0)
    fatto = x > 96 + 7 * np.sin(y / 9) + 4 * np.sin(y / 3.6)
    q.posa(fatto, "acciaio", 5.2), q.tocca(0.35 * np.sin(y * 1.8 + x * 0.4), "acciaio", fatto), q.posa(fatto & (x < 102 + 7 * np.sin(y / 9) + 4 * np.sin(y / 3.6)) & (np.sin(y * 3.1) > 0.1), "acciaio", 4.2)
    # la finestra
    q.posa(rett(q, 128, 12, 168, 74), "acciaio", 6.4), q.posa(rett(q, 132, 16, 168, 70), "giorno", 3.0 + 0.07 * (y - 16)), q.posa(rett(q, 132, 41, 168, 44) | rett(q, 149, 16, 152, 70), "acciaio", 6.2), q.posa(rett(q, 126, 72, 168, 77), "acciaio", 3.6), q.posa(q.tondo(166, 66, 12, 15) & rett(q, 152, 44, 168, 70), "siepe", 4.0), q.posa(rett(q, 126, 10, 129, 78), "ambra", 4.0)
    # la scala
    for a, b in (((8, 170), (24, 0)), ((44, 170), (34, 0))):
        q.tratto([a, b], 5.0, "ambra", 1.8), q.tratto([(a[0] + 0.9, a[1]), (b[0] + 0.9, b[1])], 1.6, "ambra", 4.6)
    for i in range(8):
        b = 10 + i * 21
        a0, a1 = 24 - 16 * b / 170, 34 + 10 * b / 170
        q.posa(rett(q, a0, b, a1, b + 4), "ambra", 3.0), q.posa(rett(q, a0, b, a1, b + 1.2), "ambra", 5.4)
    q.posa(rett(q, 13, 74, 39, 92), "acciaio", 3.4 + 0.10 * (x - 26)), q.posa(rett(q, 13, 74, 39, 76), "acciaio", 6.4), q.posa(q.forma((13, 76), (39, 76), (39, 80), (33, 81), (32, 88), (29, 88), (28, 80), (13, 80), dritta=True), "turchese", 4.2), q.tratto([(13, 76), (26, 66), (39, 76)], 0.9, "acciaio", 5.0)          # il secchio appeso
    # le latte
    for a, b, mat, t in ((124, 138, "turchese", 3.0), (146, 138, "acciaio", 6.0), (136, 116, "rosa", 4.0)):
        q.posa(rett(q, a, b - 20, a + 21, b), "acciaio", 2.6 + 0.12 * (x - a)), q.posa(rett(q, a, b - 15, a + 21, b - 4), mat, t), q.posa(rett(q, a, b - 20, a + 21, b - 18.6), "acciaio", 6.4), q.posa(q.forma((a + 3, b - 18.6), (a + 9, b - 18.6), (a + 8, b - 9), (a + 5, b - 9), dritta=False), mat, t + 0.8)
    q.posa(rett(q, 116, 138, 168, 142), "ambra", 3.6), q.posa(rett(q, 116, 138, 168, 139), "ambra", 5.6), q.posa(rett(q, 116, 142, 168, 170), "muro", 1.0)


# --------------------------------------------------------------------------------------------------------------------------- i quattro della settima ondata

def hank_dietro(q, p):
    q.posa(q.forma((54, 48), (49, 62), (49, 80), (54, 92), (62, 91), (64, 52)), "capelli", 1.2)
    q.chioma([[(55, 52), (50, 70), (54, 91)], [(62, 54), (57, 74), (60, 90)]], 9, 3.8, "capelli", 2.2, seme=701, disordine=1.0)


def hank_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 702, 86, 2.4, 3.2)
    # il riporto: parte da sopra l'orecchio, attraversa tutto, e in macchina col finestrino aperto si alza
    L = np.clip(fascia(q, [(52, 44), (68, 31), (90, 25), (112, 30), (120, 42)], 3), 0, 1)
    m = q.forma((51, 62), (47.6, 48), (54, 34), (68, 25), (88, 21.4), (106, 24), (118, 33), (121, 48), (118, 58), (114, 50), (106, 43.6), (92, 39.4), (78, 39.6), (67, 44), (60, 53))
    ombra_capelli(q, m, 1.6), q.posa(m, "pelle", p["chiaro"] - 2.6 + 0.02 * (x - 86))
    q.chioma([[(53, 60), (51, 46), (62, 32), (84, 24), (106, 26), (120, 44)], [(56, 57), (57, 46), (70, 35), (90, 30), (108, 33), (118, 50)], [(60, 53), (66, 43), (80, 37), (96, 36), (108, 42), (114, 51)]], 17, 3.6, "capelli", 2.8, seme=703, lustro=L, forza=3.4, disordine=0.5, riga=0.8, punta=0.4)
    for pt, w in (([(60, 34), (70, 19), (88, 9), (104, 10)], 4.6), ([(66, 30), (80, 17), (97, 15), (111, 20)], 4.2), ([(74, 27), (90, 21), (106, 21), (122, 30)], 3.6), ([(58, 38), (60, 22), (70, 9), (80, 6)], 3.0)):          # quello che il vento ha già vinto
        q.ciocca(pt, w, "capelli", 3.2, rilievo=2.0, lustro=L, punta=0.8, radice=0.2, riga=0.6, seme=704)
    for a, b, g in ((69, 50, 1.4), (104.6, 52, 1.2), (110, 82, 1.1)):          # il sudore di chi è in ritardo
        q.posa(q.tondo(a, b, g * 0.8, g * 1.3), "bianco", 5.0), q.posa(q.tondo(a + 0.3, b - 0.5, 0.6), "bianco", 7.0)
    # la matita degli ordini
    mt = [(36, 84), (46, 78.6), (56, 73)]
    q.ombra_di(q.forma((36, 86), (46, 80.6), (56, 75), (56, 71), (46, 76.6), (36, 82)), -0.6, 2.0, 0.8, 1.6, ("capelli", "pelle"))
    q.tratto(mt, 3.8, "nero", 0.6), q.tratto(mt, 2.7, "rosso", 3.0), q.tratto([(a, b - 0.8) for a, b in mt], 0.9, "rosso", 5.6), q.tratto([(35.4, 84.4), (38.2, 82.8)], 2.8, "bianco", 5.6), q.tratto([(38.4, 82.6), (40.2, 81.6)], 2.8, "metallo", 5.6)


def quadretti_hank(q, m):
    """Il principe di Galles che si vede dall'altro marciapiede."""
    for d in (0, 2.4):
        q.tocca(-1.1, "stoffa", m & (np.mod(q.x + d, 11) < 0.9)), q.tocca(-1.1, "stoffa", m & (np.mod(q.y + d, 10) < 0.9))
    q.tocca(1.3, "stoffa", m & ((np.mod(q.x + 5.6, 11) < 0.8) | (np.mod(q.y + 5.2, 10) < 0.8)))


def vestito_hank(q, p):
    """La giacca color senape e la cravatta che è rimasta sulla spalla dall'ultima corsa."""
    m = completo(q, p)
    x, y = q.x, q.y
    lama = q.forma((82, 142), (91, 141), (99, 147), (113, 141), (128, 137), (145, 143), (150, 153), (139, 158), (128, 150), (113, 155), (98, 160), (86, 154))
    q.ombra_di(lama, -1.6, 2.8, 1.0, 2.6), stoffa(q, lama, "cravatta", q.gonfia(lama, 5, 4, 0.8) + 0.9 * np.sin(x * 0.34), 0.9, 4.2)
    for a in range(92, 152, 11):
        k = lama & (np.abs(x - a + (y - 148) * 0.7) < 2.0)
        q.posa(k, "oro", 3.4 + 0.02 * (x - 90))
    nodo = q.forma((80, 134), (95, 133.6), (93, 146), (83, 146.6))
    q.ombra_di(nodo, -0.6, 1.4, 0.7, 1.8), stoffa(q, nodo, "cravatta", q.gonfia(nodo, 4, 4, 0.7), 1.4, 4.2), q.tratto([(82, 143), (92, 136)], 1.8, "oro", 4.0, su="cravatta")
    return m


def distintivo_hank(q, p):
    """Venditore dell'anno. Di un altro anno."""
    k = q.tondo(39, 151, 9.4)
    q.ombra_di(k, -0.8, 1.6, 0.7, 1.8), q.posa(k, "oro", 3.0 + 0.16 * (q.x - 39)), q.posa(q.tondo(39, 151, 7.8), "bianco", 6.2), scrivi(q, "#1", 39.6, 151.4, "rosso", 1.8)


@luogo("hank")
def _(q):          # sulla soglia di qualcuno: la porta socchiusa, la carta a righe, l'aspirapolvere in posa, l'orologio che dice tutto
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "turchese", 2.4 - 0.006 * y), q.tocca(1.0, "turchese", np.mod(x, 14) < 6), q.tocca(-0.8, "turchese", np.mod(x, 14) < 0.9), q.posa(y > 132, "muro", 1.6), q.posa((y > 124) & (y < 133), "acciaio", 5.6), q.posa((y > 131) & (y < 133), "acciaio", 2.8)
    q.posa(rett(q, 118, 6, 168, 168), "acciaio", 6.0), q.posa(rett(q, 124, 12, 168, 168), "fuoco", 1.8 + 0.018 * (x - 124))          # la porta
    for b0, b1 in ((20, 62), (72, 118)):
        q.posa(rett(q, 132, b0, 162, b1), "fuoco", 1.0), q.posa(rett(q, 134, b0 + 2, 162, b1), "fuoco", 2.8), q.posa(rett(q, 134, b0 + 2, 162, b0 + 3.4), "fuoco", 4.4)
    q.posa(rett(q, 136, 25, 160, 58), "aria", 3.0 + 0.05 * (y - 24)), q.posa(rett(q, 147, 25, 149, 58) | rett(q, 136, 40, 160, 42), "acciaio", 5.6), q.posa(q.tondo(128.6, 92, 3.2), "ambra", 3.0), q.posa(q.tondo(129.4, 91, 1.4), "ambra", 6.0)
    q.posa(rett(q, 139, 80, 158, 88), "ambra", 4.6), q.posa(scritta(q, "214", 149, 80), "buio", 0.6)
    q.posa(q.tondo(26, 28, 19), "ambra", 1.8), q.posa(q.tondo(26, 28, 17.4), "ambra", 4.2), q.posa(q.tondo(26, 28, 14.6), "acciaio", 6.6)          # le nove e un quarto, l'appuntamento era alle otto
    for i in range(12):
        a = i * pi / 6
        q.posa(q.tondo(26 + 11.8 * sin(a), 28 - 11.8 * cos(a), 1.2 if i % 3 == 0 else 0.7), "buio", 0.6)
    q.tratto([(26, 28), (18.4, 29.6)], 2.0, "buio", 0.4), q.tratto([(26, 28), (36, 28.6)], 1.5, "buio", 0.4), q.tratto([(26, 28), (31, 19)], 0.8, "fuoco", 4.0), q.posa(q.tondo(26, 28, 1.6), "fuoco", 3.0)
    # l'aspirapolvere: il sacco gonfio, il manico, la testa cromata col faretto
    q.tratto([(22, 130), (14, 60)], 3.0, "acciaio", 3.0), q.tratto([(22.8, 130), (14.8, 60)], 1.0, "acciaio", 6.4), q.tratto([(14, 62), (12, 54), (18, 51)], 4.0, "buio", 0.8)
    sac = q.forma((16, 66), (26, 70), (38, 92), (40, 118), (32, 132), (21, 130), (17, 100))
    q.posa(sac, "buio", 1.0 + 0.07 * (x - 16)), q.posa(sac & (np.abs(x - 30 + (y - 100) * -0.16) < 1.0), "buio", 3.6), q.posa(rett(q, 23, 98, 38, 112) & sac, "fuoco", 2.6), q.posa(scritta(q, "VAC", 31, 101), "acciaio", 6.4)
    t = q.forma((6, 150), (10, 136), (24, 129), (38, 132), (45, 144), (46, 152), (6, 153))
    q.posa(t, "acciaio", 3.4 + 1.8 * np.sin((y - 128) * 0.32)), q.posa(rett(q, 4, 149, 48, 155), "buio", 0.8), q.posa(q.tondo(40, 143, 3.4), "ambra", 6.4), q.posa(q.tondo(40, 143, 1.6), "acciaio", 6.6)


def otis_dietro(q, p):
    pass


def otis_davanti(q, p):
    x, y = q.x, q.y
    q.tocca(1.5 * campana(np.hypot((x - 100) / 10, (y - 27) / 6)), "pelle"), q.tocca(1.0 * campana(np.hypot((x - 72) / 5, (y - 30) / 4)), "pelle")          # la lampada del banco sulla testa lucida
    ricci_stretti(q, q.forma((56.4, 94), (52, 84), (51, 70), (53.6, 62), (57, 66), (58.6, 80), (61, 92)), 711, 40, 1.0, 5.0), ricci_stretti(q, q.forma((114, 92), (115.6, 78), (116.4, 66), (119, 66), (119, 80), (117, 90)), 712, 20, 0.9, 6.0)


def grembiule_otis(q, p):
    """Camicia bianca a righe di chi sta al banco, le bretelle, il grembiule di cuoio e lo strofinaccio."""
    x, y = q.x, q.y
    m = camicia_aperta(q, dict(p, maglietta=True, apre=150, righe=True))
    for s, cx in ((-1, 60), (1, 113)):
        b = q.forma((cx + s * 15, 128), (cx + s * 23, 131), (cx + s * 5, 160), (cx - s * 5, 158), dritta=True)
        q.ombra_di(b, -1.4, 2.0, 0.9, 2.0, "stoffa"), stoffa(q, b, "cuoio", q.gonfia(b, 2.4, 1.8, 0.6), 1.0 + 0.8 * (s > 0), 4.0), cucitura(q, [(cx + s * 17, 130.4), (cx - s * 3, 157)], "oro", 3.6), cucitura(q, [(cx + s * 21, 132), (cx + s * 3.4, 159)], "oro", 3.6)
    g = q.forma((50, 155), (122, 154), (128, 176), (44, 176), dritta=True)
    q.ombra_di(g, -1, -1.6, 0.9, 2.0, ("stoffa", "maglia")), stoffa(q, g, "cuoio", q.gonfia(g, 3, 2.4, 0.7) + 0.8 * np.sin(x * 0.2 + 0.7 * np.sin(y * 0.4)), 1.2, 4.0), cucitura(q, [(51.4, 157.4), (121, 156.4)], "oro", 4.2)
    for a in (55, 117):
        bottone(q, a, 160.4, 2.6, "oro", 2.2, 5.8)
    for i, (mat, t) in enumerate((("rosso", 3.0), ("oro", 4.0), ("metallo", 4.4))):          # i tappi appuntati in fila
        a = 76 + i * 11
        q.ombra_di(q.tondo(a, 162, 4.0), -0.6, 1.2, 0.6, 1.8, "cuoio"), q.posa(q.tondo(a, 162, 4.2 + 0.35 * np.sign(np.sin(np.arctan2(y - 162, x - a) * 12))), "metallo", 5.0), q.posa(q.tondo(a, 162, 3.0), mat, t)
    st = q.forma((122, 134), (133, 131.4), (147, 139), (151, 150), (150, 176), (133, 176), (130, 156), (123, 146))
    q.ombra_di(st, -1.4, 2.4, 1.0, 2.2), stoffa(q, st, "panno", q.gonfia(st, 6, 6, 1.0) + 1.3 * np.sin(x * 0.5 + 0.7 * np.sin(y * 0.2)), 1.6, 4.6)
    for b in (152, 156, 166):
        q.posa(st & (np.abs(y - b - 0.16 * (x - 140)) < 0.8), "rosso", 3.2)
    return m


@luogo("otis")
def _(q):          # la birreria: le botti sdraiate, la fila delle spine, i boccali appesi, la luce sopra il banco
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "muro", 1.0), q.tocca(-0.6, "muro", np.mod(x, 12) < 1.0), q.tocca(1.7 * campana(np.hypot((x - 84) / 74, (y - 26) / 34)), "muro")
    def botte(a, b, r):
        q.posa(q.tondo(a, b, r), "buio", 0.6), q.posa(q.tondo(a, b, r - 1), "acciaio", 2.0 + 0.10 * (x - a) - 0.06 * (y - b)), q.posa(q.tondo(a, b, r - 3.4), "ambra", 1.7 + 0.05 * (x - a) - 0.03 * (y - b))
        q.posa(q.tondo(a, b, r - 3.4) & (np.mod(x - a + 2.5, 5.4) < 0.8), "ambra", 0.6), q.posa(rett(q, a - r * 0.78, b - 3, a + r * 0.78, b + 3) & q.tondo(a, b, r - 3.4), "ambra", 2.7), q.posa(q.tondo(a, b + r * 0.5, 2.2), "ambra", 5.4), q.posa(q.tondo(a, b + r * 0.5, 1.0), "buio", 0.4)
    for a, b in ((22, 28), (22, 74), (150, 74)):
        botte(a, b, 22)
    for a, b, t in ((22, 28, "LAGER"), (22, 74, "PORTER"), (150, 74, "STOUT")):
        q.posa(scritta(q, t, a + 0.5, b - 3), "buio", 0.4)
    for b in (50.4, 96.4):
        q.posa(rett(q, 0, b, 46, b + 3), "ambra", 1.6), q.posa(rett(q, 0, b, 46, b + 1), "ambra", 3.6)
    q.posa(rett(q, 126, 96.4, 168, 99.4), "ambra", 1.6), q.posa(rett(q, 126, 96.4, 168, 97.4), "ambra", 3.6)
    neon(q, scritta(q, "ON TAP", 146, 12), "fuoco", 5.0, 6), neon(q, rett(q, 124, 8, 168, 9.4) | rett(q, 124, 22, 168, 23.4), "ambra", 5.6, 5)
    for i in range(4):          # i boccali appesi
        a = 126 + i * 11.4
        q.posa(rett(q, a, 34, a + 8, 46), "acciaio", 3.4 + 0.3 * (x - a)), q.posa(rett(q, a + 1.4, 35.6, a + 2.6, 44), "acciaio", 6.6), q.tratto([(a + 8, 36), (a + 10.4, 38), (a + 10.4, 42), (a + 8, 44)], 1.0, "acciaio", 5.0)
    q.posa(rett(q, 122, 31, 168, 33.4), "ambra", 2.4)
    q.posa(rett(q, 0, 126, 168, 168), "ambra", 0.9), q.posa(rett(q, 0, 124, 168, 129), "ambra", 3.0), q.posa(rett(q, 0, 124, 168, 125.4), "ambra", 5.4)          # il banco, e le spine
    for i, (mat, t) in enumerate((("fuoco", 2.8), ("ambra", 4.4), ("turchese", 3.4))):
        a = 8 + i * 13
        q.posa(rett(q, a - 1.6, 110, a + 1.6, 125), "acciaio", 4.6 + 0.8 * (x - a)), q.posa(rett(q, a - 3, 108, a + 6, 111.4), "acciaio", 5.8), q.posa(q.forma((a - 2.6, 108), (a - 3.4, 101), (a + 3.4, 101), (a + 2.6, 108), dritta=True), mat, t + 0.2 * (x - a))
    for a in (131, 152):          # due birre appena servite
        q.posa(rett(q, a, 109, a + 12, 125), "ambra", 4.2 + 0.16 * (x - a)), q.posa(rett(q, a + 2, 111, a + 3.4, 123), "ambra", 6.4), q.posa(q.tondo(a + 3, 108, 3.6) | q.tondo(a + 7, 106.6, 3.8) | q.tondo(a + 10, 108.4, 3.2), "acciaio", 6.6), q.tratto([(a + 12, 112), (a + 15.6, 114), (a + 15.6, 120), (a + 12, 122)], 1.8, "acciaio", 5.0)


def spike_dietro(q, p):
    q.posa(q.forma((55, 46), (50, 60), (50, 76), (54, 88), (61, 88), (64, 50)), "capelli", 0.8)


def spike_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 721, 82, 1.8, 3.2)
    L = np.clip(fascia(q, [(52, 48), (66, 37), (88, 32), (108, 36), (120, 46)], 3), 0, 1)
    m = q.forma((53, 66), (48.6, 52), (51, 39), (62, 29), (80, 24), (100, 25), (114, 33), (120.4, 46), (118.6, 62), (114.6, 58), (110, 48), (100, 43.6), (86, 42.6), (72, 45), (63, 52), (59, 64))
    ombra_capelli(q, m, 1.8), q.posa(m, "capelli", 1.0)
    q.chioma([[(57, 64), (53, 50), (58, 38), (68, 30)], [(63, 54), (62, 44), (68, 36), (78, 28)]], 11, 4.2, "capelli", 1.8, seme=722, lustro=L, forza=3.8, disordine=0.5, riga=0.7), q.chioma([[(116, 60), (117, 48), (110, 36), (100, 28)], [(110, 48), (108, 40), (102, 34), (94, 28)]], 9, 4.2, "capelli", 2.6, seme=723, lustro=L, forza=3.8, disordine=0.5, riga=0.7)
    # gli aculei: brillantina e detersivo dei piatti, tutti verso l'alto; quello in mezzo gli ha dato il nome
    for i, (a, b, c_, d, w) in enumerate(((61, 42, 47, 22, 8.0), (112, 42, 127, 24, 8.0), (67, 38, 58, 11, 9.4), (107, 38, 116, 12, 9.4), (75, 37, 71, 4, 10.4), (99, 37, 104, 4, 10.4), (87, 41, 90, -3, 13.6))):
        pt = [(a, b + 6), (a + (c_ - a) * 0.34, b + (d - b) * 0.4), (c_, d)]
        q.ombra_di(q.forma((a - w * 0.4, b + 4), (c_, d + 4), (a + w * 0.4, b + 4), dritta=True), -1.2, 1.4, 0.9, 1.6, "capelli")
        q.ciocca(pt, w, "capelli", 2.0 + 0.012 * (a - 86), rilievo=2.6, lustro=np.clip(campana((y - b + 9) / 4.5), 0, 1), forza=3.6, punta=0.96, radice=0.15, riga=0.7, seme=724 + i)
    for i in range(11):          # l'attaccatura, a dentini
        a = 64 + i * 4.6
        q.tratto([(a, 40), (a + 0.4, 45.6 + (i * 7 % 3))], 2.6, "capelli", 1.2 + 0.1 * i, sfila=(0, 0.8))
    # il brufolo di sabato sera, e la schiuma sul mento che nessuno gli dice
    q.tocca(-1.6 * campana(np.hypot(x - 76, y - 58) / 2.4), "pelle"), q.posa(q.tondo(76, 58, 1.6), "rosso", 4.8), q.posa(q.tondo(76.4, 57.4, 0.7), "bianco", 6.4)
    q.tocca(-1.2 * campana(np.hypot(x - 107, y - 105) / 1.8), "pelle"), q.posa(q.tondo(107, 105, 1.0), "rosso", 5.0)


def schiuma_(q, posti, mat="bianco"):
    for a, b, g in posti:
        q.posa(q.tondo(a, b, g), mat, 4.8 + 0.4 * (q.x - a) / g - 0.4 * (q.y - b) / g), q.posa(q.tondo(a + g * 0.3, b - g * 0.35, g * 0.3), mat, 7.0)


def grembiule_spike(q, p):
    """Maglietta bianca con le maniche arrotolate, il grembiule di tela cerata, i guanti gialli sulla spalla."""
    x, y = q.x, q.y
    m = spalle(q, "maglia", 2.2, 4.4, pieghe=pieghe_camicia(), larga=p.get("larga", 0))
    pelle_da(q, (58, 108), (63, 130), (72, 139), (88, 144), (101, 138), (107.5, 129), (112, 108))
    q.tratto([(62.4, 128), (72, 138.6), (88, 144.6), (101.4, 138.2), (108, 128)], 3.0, "maglia", 3.6), q.tratto([(62.8, 127), (72, 137.4), (88, 143.4), (101, 137), (107.6, 127)], 1.0, "maglia", 6.4)
    for s, cx in ((-1, 62), (1, 111)):          # il laccio attorno al collo
        q.ombra_di(q.forma((cx + s * 2, 126), (cx + s * 7, 129), (cx - s * 1, 157), (cx - s * 6, 156), dritta=True), -1.2, 1.8, 0.8, 1.6, "maglia"), q.tratto([(cx + s * 4, 126), (cx + s * 1, 142), (cx - s * 3, 157)], 3.4, "stoffa", 2.8 + 0.8 * (s > 0)), q.tratto([(cx + s * 4.6, 126), (cx + s * 1.8, 142), (cx - s * 2.2, 157)], 1.0, "stoffa", 5.6, su="stoffa")
    g = q.forma((54, 154), (119, 153), (124, 176), (48, 176), dritta=True)
    q.ombra_di(g, -1, -1.6, 0.9, 2.0, "maglia"), stoffa(q, g, "stoffa", q.gonfia(g, 3, 2.4, 0.7) + 1.1 * np.sin(x * 0.24 + 0.6 * np.sin(y * 0.4)), 1.2, 4.2, lucido=1.8, quanto=12), q.tratto([(54, 154.6), (119, 153.6)], 1.3, "stoffa", 6.0, su="stoffa")
    # i guanti
    for d, t in ((0, 0.0), (9, 0.8)):
        k = q.forma((20 + d, 141 - d * 0.3), (31 + d, 135.6 - d * 0.3), (39 + d, 138 - d * 0.3), (39 + d, 152), (42 + d, 164), (38 + d, 167), (36 + d, 159), (34.6 + d, 170), (30.6 + d, 170), (30 + d, 160), (27 + d, 169), (23 + d, 167), (24.6 + d, 154))
        q.ombra_di(k, -1.2, 2.2, 0.9, 2.2), stoffa(q, k, "oro", q.gonfia(k, 4, 4, 0.8), 1.4 + t, 4.2, lucido=1.4), q.tratto([(22 + d, 143 - d * 0.3), (31 + d, 138.4 - d * 0.3), (39 + d, 140.6 - d * 0.3)], 1.2, "oro", 1.8, su="oro")
    schiuma_(q, ((128, 140, 4.4), (134, 143.4, 5.2), (126, 145.6, 3.4), (140, 147, 3.8), (131, 149, 3.0), (138, 153, 1.8)))
    return m


@luogo("spike")
def _(q):          # il retro della tavola calda: le pile di piatti, le comande sul filo, il lavello che fuma, la porta con l'oblò
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "acciaio", 3.6), q.tocca(-1.2, "acciaio", (np.mod(x, 9) < 0.9) | (np.mod(y, 9) < 0.9)), q.posa((y > 62) & (y < 71), "fuoco", 2.4), q.tocca(-0.8, "fuoco", (y > 62) & (y < 71) & (np.mod(x, 9) < 0.9)), q.tocca(1.2 * campana(np.hypot((x - 90) / 60, (y - 16) / 34)), "acciaio")
    q.tratto([(0, 11), (168, 9)], 1.4, "buio", 0.8)
    for i, s in enumerate(("BLT", "2 EGG", "PIE", "HASH", "MALT")):          # le comande
        a = 14 + i * 36
        k = q.forma((a - 13, 12), (a + 13, 11.4), (a + 12.4, 32), (a - 12.4, 32.6), dritta=True)
        q.posa(k, "ambra" if i % 2 else "acciaio", 6.6), q.posa(scritta(q, s, a + 0.5, 15), "buio", 0.8), q.posa(k & (np.mod(y, 3.6) < 0.8) & (y > 24) & (np.abs(x - a) < 9), "aria", 3.4), q.posa(rett(q, a - 1.6, 8.6, a + 1.6, 13.4), "ambra", 2.4)
    # i piatti
    for a, w, base_, n in ((20, 21, 122, 17), (150, 19, 122, 12)):
        for i in range(n):
            b = base_ - i * 4.0
            sx = ((i * 5) % 3 - 1) * 0.9
            q.posa(q.tondo(a + sx, b, w, 2.7), "buio", 1.4), q.posa(q.tondo(a + sx, b - 0.8, w, 2.3), "acciaio", 5.6 + 0.05 * (x - a)), q.posa(q.tondo(a + sx, b - 0.8, w, 2.3) & (np.abs(np.abs(x - a - sx) - w * 0.72) < 1.5), "siepe" if i % 4 else "fuoco", 3.4)
        q.posa(q.tondo(a, base_ - n * 4 + 2.4, w * 0.62, 1.4), "acciaio", 4.0)
    q.posa(rett(q, 0, 122, 168, 168), "acciaio", 2.4), q.posa(rett(q, 0, 122, 168, 126), "acciaio", 5.4), q.posa(rett(q, 0, 126, 168, 127.4), "buio", 1.0)
    q.tratto([(126, 122), (126, 96), (118, 90), (112, 96), (112, 102)], 3.6, "acciaio", 2.4), q.tratto([(126.8, 122), (126.8, 96), (118, 89.4)], 1.1, "acciaio", 6.6)
    r = np.random.default_rng(725)
    for _ in range(46):          # la montagna di schiuma
        a, b, g = r.uniform(96, 134), r.uniform(114, 125), r.uniform(1.6, 4.2)
        q.posa(q.tondo(a, b, g), "acciaio", 5.6 + 0.3 * (x - a) / g), q.posa(q.tondo(a + g * 0.3, b - g * 0.3, g * 0.3), "acciaio", 7.0)
    for a, b, g in ((108, 78, 9), (128, 84, 8), (138, 50, 10), (118, 54, 8)):
        q.tocca(1.0 * campana(np.hypot(x - a, y - b) / g))


def george_dietro(q, p):
    q.posa(q.forma((54, 42), (47, 56), (46, 74), (50, 92), (56, 98), (63, 90), (65, 50)), "capelli", 1.0)
    q.chioma([[(55, 46), (47, 66), (53, 96)], [(62, 50), (55, 72), (58, 95)]], 9, 4.8, "capelli", 2.4, seme=731, disordine=1.0, rilievo=2.0)


def george_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 732, 88, 2.4, 3.8)
    # le onde: gliele fa il sale, dice lui; il pettine sta nella tasca di dietro
    L = np.clip(fascia(q, [(49, 44), (62, 27), (84, 17), (106, 17), (123, 30)], 3.4) + 0.8 * fascia(q, [(62, 48), (80, 36), (102, 34), (119, 44)], 2.4), 0, 1)
    m = q.forma((55, 72), (47, 60), (45, 44), (51, 27), (65, 14), (84, 7), (104, 8), (119, 17), (127, 32), (124.6, 48), (119, 60), (114.6, 54), (107, 47), (96, 50), (86, 45), (75, 49), (66, 50), (61, 62))
    ombra_capelli(q, m, 2.0), q.posa(m, "capelli", 1.2)
    q.chioma([[(60, 66), (49, 56), (52, 40), (47, 30), (60, 18)], [(65, 52), (57, 44), (62, 32), (60, 24), (74, 12)]], 12, 6.0, "capelli", 2.4, seme=733, lustro=L, forza=3.8, disordine=0.7, riga=0.7, punta=0.4, rilievo=2.4)
    q.chioma([[(66, 51), (66, 38), (76, 32), (80, 18), (98, 9)], [(78, 48), (80, 37), (92, 32), (96, 20), (112, 13)], [(92, 48), (94, 39), (106, 35), (110, 25), (124, 26)], [(106, 47), (108, 41), (116, 40), (119, 33), (125, 40)]], 26, 6.6, "capelli", 2.8, seme=734, lustro=L, forza=4.2, disordine=0.6, riga=0.7, punta=0.4, rilievo=2.4)
    for pt, w in (([(97, 44), (103, 50), (99, 57), (93, 57.6)], 3.6), ([(103, 43), (110, 49), (109, 55)], 3.0), ([(116, 48), (122, 56), (117, 64)], 3.4)):
        q.ciocca(pt, w, "capelli", 3.8, rilievo=2.2, lustro=L, punta=0.8, radice=0.2, riga=0.6, seme=735)
    # l'ossido di zinco sul naso, la divisa vera dei bagnini
    n = p["naso"]
    k = q.forma((89, 80), (93.6, 80), (97, 91), (99.6, 96.4 + n["giu"]), (94, 99 + n["giu"]), (88.4, 97 + n["giu"]), (89, 90)) & (q.m == q.nomi.index("pelle"))
    q.posa(k, "bianco", 0.92 * q.t - 1.1)


def canotta_george(q, p):
    """Spalle nude da nuotatore, canotta rossa con la croce, il fischietto, e gli occhiali appesi allo scollo."""
    x, y = q.x, q.y
    q.collo_nudo = q.copia()
    spalle(q, "pelle", p["buio"] - 0.4, p["chiaro"] - p["buio"] - 0.2, lucido=1.8, quanto=12, larga=5, pieghe=((16, 158, 13, 15, 0.2, 7.0), (152, 158, 13, 15, -0.2, 7.0), (42, 137, 12, 4, 0.45, 2.4), (128, 136, 12, 4, -0.45, 2.4), (66, 150, 12, 3, -0.15, 1.8), (104, 149, 12, 3, 0.15, 1.8)))
    for a in (((33, 149), (36, 160), (36, 172)), ((135, 148), (132, 160), (133, 172))):
        solco(q, a, 2.2, 1.7)
    m = q.forma((40, 137), (54, 131), (60, 148), (71, 160), (87, 164), (103, 159), (112, 146), (116, 130), (130, 136), (129, 152), (133, 164), (136, 178), (33, 178), (38, 164), (42, 152))
    q.ombra_di(m, -0.8, 1.6, 0.9, 2.0, "pelle"), stoffa(q, m, "stoffa", q.gonfia(m, 3, 2.6, 0.8) + 0.9 * np.sin((x - 86) * 0.16 + (y - 150) * 0.12 * np.sign(x - 86)), 1.4, 4.4)
    for pt in ([(54, 131), (60, 148), (71, 160), (87, 164), (103, 159), (112, 146), (116, 130)], [(40, 137), (42, 152), (38, 164), (34, 176)], [(130, 136), (129, 152), (133, 164), (136, 176)]):
        q.tratto(pt, 2.0, "bianco", 5.4)
    q.posa(q.tondo(122, 162, 8.4), "bianco", 6.4), q.posa((rettangolo(q, 120.2, 156, 123.8, 168) | rettangolo(q, 116, 160.2, 128, 163.8)), "stoffa", 3.4)
    for s in (-1, 1):          # il cordino
        pt = [(87 + s * 22, 125), (87 + s * 17, 142), (87 + s * 3, 156)]
        q.ombra_di(q.forma(*pt, *[(a + 1.6, b) for a, b in pt[::-1]]), -0.8, 1.6, 0.6, 1.4, "pelle"), q.tratto(pt, 1.8, "bianco", 5.4), q.tratto([(a - 0.5, b) for a, b in pt], 0.8, "bianco", 2.8)
    f = q.tondo(88, 160, 5.6) | q.forma((87, 154.6), (100, 154), (100, 159), (90, 160), dritta=True)
    q.ombra_di(f, -1.0, 2.0, 0.8, 2.4), q.posa(f, "metallo", 3.0 + 0.24 * (x - 86) - 0.24 * (y - 158)), q.posa(q.tondo(88, 160, 2.0), "nero", 1.0), q.posa(rettangolo(q, 91.6, 154.4, 94, 156.6), "nero", 0.8), q.posa(q.tondo(86.6, 157, 1.2), "metallo", 6.0)


@luogo("george")
def _(q):          # la torretta numero sette: il mare di mezzogiorno, la bandiera, gli ombrelloni, il salvagente col nome della spiaggia
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "giorno", 1.2 + 5.6 * np.clip(y / 74, 0, 1))
    for a, b, l in ((60, 12, 20), (112, 22, 16), (40, 34, 12)):
        q.posa(q.tondo(a, b, l, 2.6) | q.tondo(a + 5, b - 2.6, l * 0.5, 3.2), "giorno", 7.6)
    q.posa((y > 74) & (y < 118), "turchese", 1.0 + 0.055 * (y - 74)), q.posa((y > 74) & (y < 75.2), "turchese", 0.4)
    r = np.random.default_rng(736)
    for _ in range(60):
        b = r.uniform(77, 112)
        a, l = r.uniform(0, 168), r.uniform(2, 3 + (b - 74) * 0.24)
        q.posa(rett(q, a, b, a + l, b + 0.9), "turchese", r.uniform(3.4, 5.6))
    for b, g in ((104, 2.0), (113, 3.0)):          # i frangenti
        onda = b + 1.6 * np.sin(x * 0.09 + b) + 0.8 * np.sin(x * 0.23)
        q.posa((y > onda) & (y < onda + g), "acciaio", 6.8), q.posa((y > onda + g) & (y < onda + g + 1), "turchese", 1.6)
    q.posa(y > 118 + 1.2 * np.sin(x * 0.07), "ambra", 5.2 - 0.02 * (y - 118))
    for _ in range(90):
        q.posa(q.tondo(r.uniform(0, 168), r.uniform(121, 168), 0.7), "ambra", r.uniform(3.6, 6.4))
    # la torretta
    for a0, a1 in ((4, 0), (44, 50)):
        q.tratto([(a0, 74), (a1, 168)], 4.6, "ambra", 1.8), q.tratto([(a0 + 1, 74), (a1 + 1, 168)], 1.4, "ambra", 4.4)
    q.tratto([(3, 96), (49, 140)], 2.6, "ambra", 1.4), q.tratto([(46, 96), (1, 140)], 2.6, "ambra", 2.2)
    q.posa(rett(q, 0, 40, 47, 76), "acciaio", 6.0), q.posa(rett(q, 0, 40, 47, 76) & (np.mod(y, 6) < 0.9), "acciaio", 4.0), q.posa(rett(q, 5, 45, 40, 62), "aria", 1.6), q.posa(rett(q, 5, 45, 40, 47), "aria", 0.6), q.posa(q.forma((0, 26), (50, 32), (54, 41), (0, 41), dritta=True), "fuoco", 2.8), q.posa(q.forma((0, 26), (50, 32), (50.6, 34), (0, 28), dritta=True), "fuoco", 4.6), q.posa(rett(q, 0, 74, 53, 79), "ambra", 2.4), q.posa(rett(q, 0, 74, 53, 75.4), "ambra", 5.4)
    q.posa(scritta(q, "GUARD 7", 22, 65), "fuoco", 2.6)
    q.posa(q.tondo(24, 100, 13) & ~q.tondo(24, 100, 6.4), "acciaio", 6.6), q.posa(q.tondo(24, 100, 13) & ~q.tondo(24, 100, 6.4) & (np.sin(2 * np.arctan2(y - 100, x - 24)) > 0.35), "fuoco", 3.2)
    q.tratto([(49, 40), (49, 4)], 1.4, "acciaio", 4.6), q.posa(q.forma((49, 5), (58, 7), (66, 4.6), (66, 15), (58, 18), (49, 16)), "siepe", 4.6 + 0.5 * np.sin(x * 0.6))          # verde: oggi si può
    # gli ombrelloni
    for a, b, g, m1, m2 in ((146, 98, 25, "fuoco", "acciaio"), (124, 116, 15, "ambra", "turchese")):
        q.tratto([(a, b - 4), (a + 3, b + 44)], 1.8, "acciaio", 5.0)
        k = q.tondo(a, b, g, g * 0.62) & (y < b + 1.4 * np.abs(np.sin((x - a) * pi * 2.5 / g)))
        fetta = np.floor((np.arcsin(np.clip((x - a) / g, -1, 1)) / pi + 0.5) * 6).astype(int) % 2 == 0
        q.posa(k & fetta, m1, 3.2 + 0.03 * (x - a)), q.posa(k & ~fetta, m2, 5.8 + 0.02 * (x - a)), q.posa(q.tondo(a, b - g * 0.62, 1.6), "acciaio", 6.4)


# --------------------------------------------------------------------------------------------------------------------------- i sei dell'ottava ondata

LUOGHI = {**LUOGHI, "carta": rampa((NEUTRO, 8), (NEUTRO, 9), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12), (NEUTRO, 13), (NEUTRO, 14)), "prato": rampa((VERDE, 4), (VERDE, 5), (VERDE, 7), (VERDE, 8), (VERDE, 9), (VERDE, 10), (VERDE, 11), (VERDE, 12)), "monte": rampa((MARE, 2), (MARE, 4), (MARE, 5), (MARE, 6), (MARE, 7), (MARE, 8), (MARE, 9), (MARE, 11), (MARE, 13)), "alba": rampa((MARE, 9), (MARE, 10), (MARE, 11), (MARE, 12), (LUCI, 14), (NUVOLE, 15), (NUVOLE, 14), (NUVOLE, 13)), "arancio": rampa((TERRA, 5), (TERRA, 7), (TERRA, 8), (TERRA, 9), (TERRA, 10), (TERRA, 11), (TERRA, 12))}
GRANA_LUOGHI = {**GRANA_LUOGHI, "prato": 0.5, "monte": 0.8, "alba": 0.95, "arancio": 0.6}


def dito(q, p, punti, largo, tono=0.0, unghia=0):
    """Un dito: tondo di traverso, con la punta tonda e, se serve, l'unghia (1 o -1: da che parte del tratto guarda)."""
    fin, k, u, t, (tx, ty) = q.nastro(punti, lambda s: largo / 2 * (1 - 0.14 * s))
    m = np.zeros(q.m.shape, bool)
    m[fin] = k
    q.ombra_di(m, -1.0, 1.8, 0.7, 2.2)
    d = -ty * u * 0.62 + tx * u * -0.50 + np.sqrt(np.clip(1 - u * u, 0, 1)) * 0.6
    q.m[fin][k] = q.nomi.index("pelle")
    q.t[fin][k] = (p["buio"] + 0.2 + tono + (p["chiaro"] - p["buio"]) * np.clip(d + 0.12, 0, 1) - 0.9 * campana((t - 0.52) / 0.05) - 1.6 * (np.abs(u) > 0.82))[k]
    if unghia:
        (a, b), (c_, e) = punti[-2], punti[-1]
        g = np.arctan2(e - b, c_ - a)
        k = q.tondo(c_ - 0.4 * cos(g), e - 0.4 * sin(g), largo * 0.36, largo * 0.27, g)
        q.posa(k, "smalto" if "smalto" in q.nomi else "pelle", 3.4 if "smalto" in q.nomi else p["chiaro"] + 0.9)
    return m


def coste(q, m, passo=3.4, quanto=1.1, giro=0.0, su="stoffa"):
    """Il velluto a coste: un solco scuro e un dorso chiaro, e la costa segue il pezzo."""
    f = np.mod(q.x + giro * (q.y - 140), passo) / passo
    q.tocca(quanto * np.where(f < 0.34, -1.0, 0.45), su, m)


# ---- Greta

def greta_dietro(q, p):
    x, y = q.x, q.y
    q.posa(q.forma((55, 48), (50, 62), (50, 80), (54, 93), (62, 92), (65, 52)), "capelli", 0.8)
    q.chioma([[(57, 54), (51, 72), (55, 92)], [(63, 56), (57, 74), (60, 90)]], 9, 3.8, "capelli", 1.8, seme=801, rilievo=1.8)
    # la crocchia fatta in quattro secondi fra due formule
    q.posa(q.tondo(66, 20, 19, 14.6, -0.3), "capelli", 0.8)
    L = fascia(q, [(52, 12), (66, 6), (84, 11)], 4)
    for r_, b_, seme in ((17, 2.2, 0.3), (12, 3.0, 1.4), (6.4, 3.8, 2.2)):
        for i in range(8):
            a = i * pi / 4 + seme
            pt = [(66 + (r_ + 1.6 * sin(j * 1.7 + i)) * cos(a + j * 0.42), 20 + r_ * 0.78 * sin(a + j * 0.42)) for j in range(5)]
            q.ciocca(pt, 6.4, "capelli", b_ - 1.2 * max(0, sin(a + 0.8)) + 0.7 * cos(a), rilievo=2.4, lustro=L, forza=2.2, riga=0.8, seme=i, radice=0.25, punta=0.5)
    for i, pt in enumerate(([(52, 16), (45, 9), (44, 2)], [(60, 8), (57, 2), (60, -3)], [(49, 25), (41, 24), (36, 29)], [(80, 10), (87, 4), (93, 4)])):          # le ciocche scappate
        q.ciocca(pt, 2.8, "capelli", 3.4, rilievo=1.6, punta=0.9, radice=0.1, seme=i)
    a, b = (37, 32), (93, 6.4)          # la matita che regge tutto
    d = lambda u, s=0.0: (a[0] + (b[0] - a[0]) * u + s * 0.48, a[1] + (b[1] - a[1]) * u + s * 0.87)
    for u0, u1 in ((0.0, 0.22), (0.74, 1.0)):
        q.tratto([d(u0, 1.6), d(u1, 1.6)], 3.6, "capelli", 0.2, su="capelli"), q.tratto([d(u0), d(u1)], 4.2, "oro", 1.6), q.tratto([d(u0, -0.7), d(u1, -0.7)], 1.3, "oro", 5.4)
    q.tratto([d(0.92), d(1.0)], 4.2, "metallo", 3.4), q.tratto([d(0.97), d(1.035)], 4.2, "rosso", 4.2)
    q.tratto([d(-0.05), d(0.0)], 2.8, "bianco", 4.6), q.tratto([d(-0.075), d(-0.045)], 1.5, "nero", 0.8)


def greta_davanti(q, p):
    x, y = q.x, q.y
    L = np.clip(fascia(q, [(48, 56), (60, 38), (80, 29), (102, 32), (119, 48)], 3.6), 0, 1)
    m = q.forma((57.6, 86), (52, 74), (48, 58), (50, 42), (60, 29), (76, 22.4), (94, 22.6), (110, 29), (119, 42), (119.6, 58), (117, 73), (114.4, 64), (111, 53), (103, 46), (95, 41.6), (88, 44), (77, 48), (67, 55), (61.6, 66), (59.8, 78))
    ombra_capelli(q, m, 2.0), q.posa(m, "capelli", 1.2)
    q.chioma([[(59, 84), (52, 68), (52, 50), (60, 36), (70, 24)], [(62, 66), (60, 54), (64, 42), (70, 32), (74, 23)], [(74, 50), (74, 42), (76, 33), (78, 27), (78, 21)]], 15, 5.0, "capelli", 2.4, seme=802, lustro=L, forza=3.6, disordine=0.8, riga=0.8, punta=0.25)
    q.chioma([[(117, 70), (119, 54), (113, 40), (100, 29), (84, 22)], [(111, 54), (110, 45), (103, 36), (93, 28), (82, 21)], [(97, 43), (96, 38), (91, 31), (85, 26), (80, 21)]], 14, 5.0, "capelli", 3.2, seme=803, lustro=L, forza=3.6, disordine=0.8, riga=0.8, punta=0.25)
    q.chioma([[(76, 49), (80, 38), (79, 29), (76, 21)], [(94, 43), (91, 36), (86, 28), (79, 21)]], 8, 4.8, "capelli", 2.8, seme=804, lustro=L, forza=3.6, disordine=0.7, riga=0.8, punta=0.25)
    # quelle che non stanno ferme: due ai lati del viso, una sulla fronte
    for i, (pt, w, t) in enumerate((([(61, 52), (55, 68), (55.6, 88), (53, 104), (57, 112)], 5.4, 2.8), ([(63, 50), (59, 64), (59.6, 82), (57, 98)], 3.0, 3.6), ([(113, 50), (118, 66), (117, 84), (119.6, 97), (116, 105)], 5.0, 3.8), ([(111, 47), (115.4, 62), (115.6, 78)], 2.8, 4.4), ([(92, 41), (99, 47), (105, 56), (104, 63)], 2.6, 3.6), ([(90, 41), (84, 47), (74, 51), (69, 59)], 2.6, 3.0))):
        q.ombra_di(q.forma(*pt, *[(a + 1.4, b) for a, b in pt[::-1]]), -1.0, 2.0, 0.8, 1.4, ("pelle", "peli", "bianco"))
        q.ciocca(pt, w, "capelli", t, rilievo=2.2, lustro=L, punta=0.75, radice=0.2, riga=0.7, seme=805 + i)


def tondi_greta(q, p, u):
    """Grandi, tondi, di filo d'acciaio: la montatura della mutua, la sola che costava zero."""
    x, y = q.x, q.y
    for s, a, w in ((-1, 73.2, 14.0), (1, 104.0, 12.4)):
        f, d = q.tondo(a, 80.4, w, 13.6), q.tondo(a, 80.4, w - 1.5, 12.1)
        q.ombra_di(f & ~d, -1.0, 2.2, 0.7, 1.6, ("pelle", "bianco")), q.tocca(0.45, "pelle", d)
        q.posa(f & ~d, "metallo", 2.4 + 0.9 * (s > 0) + 0.05 * (x - a) - 0.07 * (y - 80)), q.posa((f & ~d) & (y < 73) & (x > a - 3), "metallo", 6.0)
        q.tocca(1.7, ("pelle", "bianco", "iride"), d & (np.abs((x - a) + (y - 80) * 0.8 - w * 0.44) < 1.2)), q.tocca(1.0, "pelle", d & (np.abs((x - a) + (y - 80) * 0.8 - w * 0.72) < 0.5))
    q.tratto([(86.4, 78.4), (89.4, 75.8), (92.2, 78)], 1.8, "metallo", 4.6), q.tratto([(60, 77), (56, 76.6), (51, 78)], 1.8, "metallo", 2.4)


def angolo_greta(q, p, u):
    """Sorride solo da una parte: la fossetta di là, e l'angolo della bocca che sale."""
    if u in ("serio", "parla", "chiusi"):
        solco(q, [(105.4, 103), (107.8, 107), (106.8, 111.6)], 1.7, 1.7), q.tocca(1.2 * campana(np.hypot((q.x - 110) / 3, (q.y - 100) / 4)), "pelle")


def velluto_greta(q, p):
    """La giacca di velluto a coste, il collo alto verde bottiglia, la toppa di camoscio e il regolo nel taschino."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 0.9, 4.6, pieghe=((20, 150, 3, 14, -0.55, 1.6), (150, 150, 3, 14, 0.55, 1.6), (136, 160, 2.6, 10, 0.2, 1.2), (34, 160, 2.6, 10, -0.2, 1.2)), larga=p.get("larga", 0))
    coste(q, m & (x < 86), giro=0.16), coste(q, m & (x >= 86), giro=-0.16)
    mg = q.forma((60, 126), (111, 125), (105, 150), (97, 176), (76, 176), (67, 150), dritta=True)
    q.posa(mg, "maglia", 2.6 + 0.04 * (x - 84) - 1.1 * campana((x - 78 - (y - 150) * 0.2) / 1.8) - 0.9 * campana((x - 96 + (y - 150) * 0.2) / 1.6)), q.tocca(-0.7, "maglia", mg & (np.mod(x, 3.0) < 0.9))
    c_ = q.forma((61.4, 111), (66, 121), (76, 128.6), (88, 131.4), (100, 128), (107.6, 119), (110.4, 110), (113.4, 124), (111, 137), (101, 145), (87, 148.4), (72, 145.4), (61.6, 138), (58.6, 124))
    q.ombra_di(c_, -0.8, 2.4, 1.0, 2.0, ("maglia", "stoffa"))
    z = q.gonfia(c_, 7, 6, 1.0)
    stoffa(q, c_, "maglia", z, 1.2, 4.6), q.tocca(-1.0, "maglia", c_ & (np.mod(x - 86 + (x - 86) * (y - 130) * 0.006, 3.2) < 0.95)), q.tocca(-2.0 * sfuma(q.forma((58, 104), (112, 104), (107, 119), (90, 131), (70, 127), dritta=True), 1.6), "maglia")
    q.tratto([(60, 128), (68, 136.4), (87, 141), (103, 136), (112, 126)], 1.2, "maglia", 0.6, su="maglia", sfila=(0.2, 0.2))
    for s, cx in ((-1, 61), (1, 109.6)):          # i revers, coste di traverso
        ch = 0.8 if s > 0 else 0.0
        k = pezza(q, "stoffa", 1.4 + ch, 4.2, (cx + s * 2, 124), (cx + s * 10, 128), (cx + s * 19, 141), (cx + s * 25, 143), (cx + s * 18, 157), (cx + s * 2, 176), (cx - s * 17, 176), (cx - s * 8, 158), (cx + s * 1, 142), raggio=2.4, alto=2.2, orlo=1.0, dritta=True)
        coste(q, k, giro=-s * 0.7), q.tratto([(cx + s * 19, 141), (cx + s * 12, 145)], 1.2, "stoffa", 0.4 + ch)
    t = pezza(q, "cuoio", 2.0, 3.8, (144, 143), (154, 146.6), (161, 153), (158, 163), (147, 165.6), (139, 158), (138, 148), dritta=False, raggio=3, alto=2, ombra=1.4)          # la toppa
    cucitura(q, [(144, 145), (153.4, 148.4), (158.8, 154), (156.4, 161.6), (147, 163.6), (141, 157.4), (140, 149.4), (144, 145)], "oro", 4.8)
    return m


def libro_greta(q, p):
    """Il manuale d'officina: grigio, in tedesco, con i segnalibri di carta millimetrata e un pollice d'olio."""
    x, y = q.x, q.y
    for a, b in ((66, 98), (69, 100), (72, 97), (75, 100), (71, 103), (78, 98), (82, 96), (87, 92), (90, 89), (92, 93), (97, 98), (100, 101), (103, 98), (106, 100), (95, 95), (74, 62), (81, 58), (98, 60)):          # le lentiggini, dove le lenti le lasciano vedere
        if q.m[b * K + 2, a * K + 2] == q.nomi.index("pelle"):
            k = rettangolo(q, a, b, a + 1, b + 1)
            q.t[k] = np.minimum(q.t[k] - 1.8, 4.0)
            q.fermi[b, a] = True
    q.tratto([(120, 156), (133, 154.8)], 1.6, "stoffa", 0.4)          # il regolo calcolatore, nel taschino
    k = rettangolo(q, 121, 131, 131, 156)
    q.ombra_di(k, -1.2, 1.8, 0.8, 1.8), q.posa(k, "bianco", 5.6 + 0.08 * (x - 126)), q.posa(rettangolo(q, 125, 128, 128, 156), "oro", 5.0), q.posa(rettangolo(q, 124, 131, 125, 156) | rettangolo(q, 128, 131, 129, 156), "nero", 3.0)
    q.posa((rettangolo(q, 121, 133, 123, 154) & (np.mod(y, 2) < 1)) | (rettangolo(q, 130, 133, 131, 154) & (np.mod(y, 3) < 1)) | (rettangolo(q, 126, 130, 127, 154) & (np.mod(y, 4) < 1)), "nero", 1.4)
    q.posa(rettangolo(q, 120, 139, 132, 140) | rettangolo(q, 120, 145, 132, 146) | rettangolo(q, 120, 139, 121, 146) | rettangolo(q, 131, 139, 132, 146), "metallo", 3.4), q.posa(rettangolo(q, 121, 142, 131, 143), "rosso", 3.6)
    for a, h, g in ((14, 9, 0.06), (25, 13, -0.04), (33, 7, 0.10), (45, 10, 0.02)):          # i segnalibri
        s = q.forma((a - 3.4, 126), (a - 3.4 + g * h * 4, 120 - h), (a + 3.4 + g * h * 4, 119.4 - h), (a + 3.4, 126), dritta=True)
        q.posa(s, "bianco", 6.2), q.posa(s & ((np.mod(x, 2) < 0.9) & (np.mod(y, 2) < 0.9)), "verdino", 2.4)
    cop = rettangolo(q, 0, 122, 58, 168)
    q.ombra_di(cop, 1.8, 1.6, 1.4, 2.4)
    q.posa(rettangolo(q, 2, 119, 59, 124), "bianco", 5.0), q.tocca(-1.6, "bianco", rettangolo(q, 2, 119, 59, 124) & (np.mod(y, 1.6) < 0.7))
    q.posa(cop, "tela", 3.0 + 0.016 * (x - 28)), q.tocca(0.35 * np.sign(np.sin(x * 3.1) * np.sin(y * 3.1)), "tela"), q.posa(rettangolo(q, 0, 122, 58, 123.2), "tela", 5.4), q.posa(rettangolo(q, 57, 122, 58, 168), "tela", 5.6), q.posa(rettangolo(q, 0, 122, 6, 168), "tela", 1.6), q.posa(rettangolo(q, 6, 122, 7, 168), "tela", 0.6)
    scrivi(q, "HANDBUCH", 32, 132, "nero", 0.8), scrivi(q, "TYP 1", 32, 142, "rosso", 2.2), q.posa(rettangolo(q, 12, 147.6, 52, 148.6), "nero", 1.6)
    r = np.hypot((x - 43) / 5.4, (y - 156) / 6.8)          # il pollice
    q.tocca(-2.0, "tela", (r < 1) & (np.mod(np.hypot((x - 42) / 0.86, y - 158.4), 2.6) < 1.5)), q.tocca(-0.8 * np.clip(1.15 - r, 0, 1), "tela")
    dito(q, p, [(8, 170), (10, 160), (17, 153.6)], 8.4, unghia=1)          # e il suo, che lo tiene


@luogo("greta")
def _(q):          # il laboratorio di sera: il grafico con un punto solo, il pendolo, l'oscilloscopio che disegna da sé
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "lavagna", 2.6 - 0.006 * y), q.tocca(1.5 * campana(np.hypot((x - 146) / 44, (y - 94) / 34)), "lavagna")
    # la finestra
    f = rett(q, 2, 6, 38, 74)
    q.ombra_di(f, -2, 2, 1.4, 1.2), q.posa(f, "carta", 1.4), q.posa(rett(q, 4, 8, 36, 72), "aria", 1.0 + 0.09 * (y - 8)), q.posa(rett(q, 19, 8, 21, 72) | rett(q, 4, 39, 36, 41), "carta", 2.4), q.posa(rett(q, 0, 74, 41, 77.4), "carta", 4.4)
    for a, b in ((9, 16), (14, 28), (28, 13), (32, 24)):
        q.posa(q.tondo(a, b, 0.7), "ambra", 5.6)
    q.posa(q.forma((4, 60), (12, 54), (20, 62), (28, 55), (36, 61), (36, 72), (4, 72), dritta=True) & rett(q, 4, 8, 36, 72) & ~rett(q, 19, 8, 21, 72), "buio", 1.0)
    # la carta millimetrata: due assi, una curva prevista, un punto solo, un punto di domanda
    g = rett(q, 111, 5, 165, 59)
    q.ombra_di(g, -2, 2.4, 1.4, 1.6), q.posa(g, "carta", 5.6), q.posa(g & ((np.mod(x - 111, 4) < 0.9) | (np.mod(y - 5, 4) < 0.9)), "turchese", 3.6), q.posa(g & ((np.mod(x - 111, 16) < 0.9) | (np.mod(y - 5, 16) < 0.9)), "turchese", 2.4)
    q.posa(rett(q, 119, 10, 120.4, 52) | rett(q, 119, 51, 160, 52.4), "buio", 0.6)
    for i in range(9):
        a = 122 + i * 4
        q.tratto([(a, 49 - 0.0225 * (a - 119) ** 2), (a + 2.2, 49 - 0.0225 * (a - 116.8) ** 2)], 1.3, "acqua", 2.4)
    q.posa(q.tondo(143, 34, 3.0), "fuoco", 3.0), q.posa(q.tondo(143.6, 33.4, 1.0), "fuoco", 5.0), q.posa(scritta(q, "?", 154, 12), "fuoco", 2.6)
    for a in (113, 163):
        q.posa(q.tondo(a, 7.4, 1.3), "fuoco", 3.4)
    # la mensola con il pendolo a cinque biglie
    q.posa(rett(q, 0, 112, 60, 116), "muro", 5.0), q.posa(rett(q, 0, 112, 60, 113.2), "muro", 7.4), q.tocca(-1.2 * np.clip(1 - (y - 116) / 7, 0, 1), "lavagna", (y > 116) & (x < 60))
    for a in (7, 45):
        q.tratto([(a, 111), (a, 87)], 1.6, "acciaio", 3.4), q.tratto([(a + 0.6, 111), (a + 0.6, 87)], 0.7, "acciaio", 6.2)
    q.posa(rett(q, 6, 86, 46, 88), "acciaio", 5.0), q.posa(rett(q, 4, 109.6, 48, 112), "buio", 1.0)
    for i in range(5):
        a, b, a0 = (18.6 + i * 5.0, 104, 18.6 + i * 5.0) if i else (9.4, 99.4, 18.6)
        q.tratto([(a0, 88), (a, b)], 0.8, "acciaio", 5.0), q.posa(q.tondo(a, b, 2.6), "acciaio", 3.0 + 0.8 * (x - a) - 0.8 * (y - b)), q.posa(q.tondo(a + 0.8, b - 0.8, 0.8), "acciaio", 6.4)
    # l'oscilloscopio
    q.posa(rett(q, 112, 116, 168, 168), "muro", 2.4), q.posa(rett(q, 112, 116, 168, 118), "muro", 5.4)
    c_ = rett(q, 119, 70, 170, 116)
    q.ombra_di(c_, -2.4, 2, 1.4, 1.6), q.posa(c_, "acciaio", 2.6 + 0.008 * (x - 119)), q.posa(rett(q, 119, 70, 170, 71.4), "acciaio", 5.4), q.posa(rett(q, 119, 70, 120.2, 116), "acciaio", 4.4)
    v = q.tondo(139, 90, 15.6, 15.0)
    q.posa(q.tondo(139, 90, 17.4, 16.8), "buio", 0.6), q.posa(v, "lavagna", 1.0 + 1.6 * campana(np.hypot(x - 139, y - 90) / 9)), q.posa(v & ((np.abs(x - 139) < 0.45) | (np.abs(y - 90) < 0.45)), "siepe", 1.6)
    onda = np.abs(y - 90 + 8.0 * np.sin((x - 139) * 0.42) * np.exp(-0.026 * (x - 123.4)))
    q.tocca(2.2 * campana(onda / 2.6), "lavagna", v), q.posa(v & (onda < 1.15), "turchese", 3.8)
    for i, b in enumerate((77, 88, 99)):
        q.posa(q.tondo(162, b, 3.6), "buio", 0.8), q.posa(q.tondo(162, b, 2.4), "acciaio", 4.6), q.tratto([(162, b), (162 + 2 * cos(i * 2.0), b + 2 * sin(i * 2.0))], 0.9, "buio", 0.6)
    q.posa(q.tondo(162, 109, 1.8), "fuoco", 4.6), q.tocca(1.4 * campana(np.hypot(x - 162, y - 109) / 4), "acciaio")


# ---- Otto

def otto_dietro(q, p):
    q.posa(q.forma((54, 46), (50, 58), (50, 74), (54, 86), (61, 86), (63, 50)), "capelli", 1.6)


def otto_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 811, 83, 2.6, 2.6)
    # la riga si fa con il righello
    L = np.clip(fascia(q, [(50, 46), (62, 32), (84, 25), (104, 28), (119, 42)], 3.4), 0, 1)
    m = q.forma((57, 66), (51, 56), (49, 44), (54, 32), (66, 22.6), (84, 18.6), (102, 20.6), (115, 30), (120, 43), (118.6, 58), (114.6, 54), (111, 44.6), (102, 40), (90, 38.4), (78, 38), (71, 40), (66, 46), (61.4, 56))
    ombra_capelli(q, m, 1.6), q.posa(m, "capelli", 1.6)
    q.chioma([[(71, 41), (72, 27), (90, 21), (108, 26), (119, 42)], [(73, 41), (80, 30), (94, 27), (108, 32), (117, 48)], [(77, 39.6), (88, 34), (100, 34), (110, 39), (115, 52)]], 20, 4.2, "capelli", 3.0, seme=812, lustro=L, forza=3.0, disordine=0.25, riga=0.8, punta=0.3)
    q.chioma([[(69, 40), (62, 31), (53, 40), (52, 54)], [(69, 42), (63, 38), (57, 46), (57, 58)], [(68, 44), (65, 45), (62, 50), (60, 60)]], 11, 3.8, "capelli", 2.4, seme=813, lustro=L, forza=2.8, disordine=0.25, riga=0.8, punta=0.35)
    q.tratto([(70.6, 41.4), (68.6, 32), (70, 24)], 1.3, "capelli", 0.4, su="capelli", sfila=(0.1, 0.5))
    # la seconda montatura, con le lenti da orafo, alzata sulla fronte
    q.ombra_di(q.tondo(76, 48, 11.4, 9.4) | q.tondo(101.6, 47.4, 10.6, 9.2), -1.2, 3.0, 1.2, 2.2, ("pelle", "capelli", "peli"))
    q.tratto([(66, 47), (58, 52), (51.4, 62)], 3.0, "nero", 0.8), q.tratto([(66, 46.2), (58, 51), (51.6, 60.6)], 1.0, "nero", 3.6), q.tratto([(111, 46), (115.4, 50), (118, 57)], 2.6, "nero", 1.4)
    for s, a, b, w in ((-1, 76, 47.4, 11.0), (1, 101.6, 46.6, 10.2)):
        f, a1, v = q.tondo(a, b, w, 9.4), q.tondo(a, b, w - 1.7, 7.7), q.tondo(a, b, w - 3.2, 6.2)
        q.posa(f, "nero", 1.0 + 0.10 * (x - a) - 0.12 * (y - b)), q.posa(a1, "oro", 2.4 + 0.20 * (x - a) - 0.24 * (y - b)), q.posa(v, "lente", 2.0 + 0.16 * (x - a) + 0.42 * (y - b)), q.posa(v & (np.abs((x - a) + (y - b) * 0.8 - 1.4) < 1.2), "lente", 6.4), q.posa(v & (np.abs((x - a) + (y - b) * 0.8 - 4.8) < 0.5), "lente", 5.4)
    q.tratto([(85.6, 46), (91.6, 45.4)], 3.4, "nero", 1.0), q.tratto([(85.6, 45), (91.6, 44.4)], 1.0, "nero", 4.0), q.posa(q.tondo(88.6, 45.6, 1.5), "oro", 5.0)


def tondi_otto(q, p, u):
    """Piccoli, tondi, d'oro sottile: li ha centrati lui, al decimo."""
    x, y = q.x, q.y
    for s, a, w in ((-1, 74.0, 11.4), (1, 103.2, 10.2)):
        f, d = q.tondo(a, 79.4, w, 10.6), q.tondo(a, 79.4, w - 1.5, 9.1)
        q.ombra_di(f & ~d, -0.9, 2.0, 0.7, 1.6, ("pelle", "bianco")), q.tocca(0.7, "pelle", d)
        q.posa(f & ~d, "oro", 2.6 + 0.8 * (s > 0) + 0.08 * (x - a) - 0.10 * (y - 80)), q.posa((f & ~d) & (y < 73) & (x > a), "oro", 6.0)
        q.tocca(2.0, ("pelle", "bianco", "iride"), d & (np.abs((x - a) + (y - 80) * 0.8 - w * 0.5) < 1.0))
    q.tratto([(84.8, 77.4), (88.8, 74.8), (93.4, 77)], 1.7, "oro", 4.4), q.tratto([(63, 77), (57, 76), (50, 77.6)], 1.7, "oro", 2.4)


def maglia_fina(q, m):
    """La cravatta di maglia: punti in fila, orizzontali."""
    q.tocca(0.9 * np.sign(np.sin(q.y * pi)) * 0.5, "cravatta", m), q.tocca(-0.8, "cravatta", m & (np.mod(q.x + (np.floor(q.y) % 2) * 1.0, 2) < 0.8))


def camice_otto(q, p):
    """Il camice, abbottonato fino in alto, e tre penne: la terza è di riserva della seconda."""
    m = completo(q, dict(p, cravatta="sottile", disegno=maglia_fina, revers=0.72))
    x, y = q.x, q.y
    pt = q.forma((116, 153), (142, 151), (143, 178), (116, 178), dritta=True)
    q.ombra_di(pt, -0.8, 1.6, 0.7, 1.3, "stoffa"), stoffa(q, pt, "stoffa", q.gonfia(pt, 2, 1.6, 0.6), 2.2, 4.0), cucitura(q, [(117, 155.4), (141.4, 153.6)], "stoffa", 2.0)
    for a, mat, t in ((121.4, "rosso", 3.2), (128, "nero", 1.2), (134.6, "blu", 2.4)):
        k = q.forma((a - 1.8, 154), (a - 2.2, 142.6), (a + 1.8, 142), (a + 2.2, 153.4), dritta=True)
        q.ombra_di(k, -1.0, 1.4, 0.6, 1.4, "stoffa"), q.posa(k, mat, t + 0.4 * (x - a)), q.posa(k & (y < 144.4), "metallo", 5.4), q.tratto([(a + 0.4, 144), (a + 0.8, 151.6)], 1.1, "metallo", 6.0)
    return m


def calibro_otto(q, p):
    """Il calibro d'acciaio, aperto quanto basta per farci entrare chi guarda."""
    x, y = q.x, q.y
    asta = rettangolo(q, -2, 142, 62, 150)
    def acciaio(k, t=0.0):
        q.ombra_di(k, 1.6, 2.4, 1.0, 2.0), q.posa(k, "metallo", 3.6 + t + 0.018 * (x - 30) - 0.12 * (y - 146) * (y > 141)), q.posa(k & ~np.roll(k, K, 0), "metallo", 6.0), q.posa(k & ~np.roll(k, -K, 0), "metallo", 1.4)
    acciaio(q.forma((4, 152), (4, 104), (6.4, 99), (12.6, 118), (14.6, 141), (15, 152), dritta=True)), acciaio(asta, 0.4)
    q.posa(rettangolo(q, 16, 142.8, 62, 143.8), "metallo", 5.6)
    for i in range(23):          # la scala, che lui legge fino al ventesimo
        a = 17 + i * 2
        q.posa(rettangolo(q, a, 143, a + 1, 148 if i % 5 == 0 else 146) & asta, "nero", 0.8)
    cur = q.forma((49, 152.6), (48.4, 141), (47.6, 121), (52.6, 99), (55, 104), (56.6, 140), (62, 141), (62, 152.6), dritta=True)
    acciaio(cur, 0.3)
    for i in range(6):
        q.posa(rettangolo(q, 51 + i * 2, 148, 52 + i * 2, 151), "nero", 1.0)
    for i, pt in enumerate(([(20, 176), (18, 164), (22, 153.4)], [(29, 176), (28, 162), (31, 151.6)], [(39, 176), (38.4, 162), (40, 151.4)], [(50, 176), (49, 164), (48.6, 153.4)])):
        dito(q, p, pt, 9.2 - 0.6 * (i == 3), 0.2 * i, unghia=1)


@luogo("otto")
def _(q):          # la bottega: la tavola ottotipica illuminata, le montature in fila, la cassetta delle lenti di prova
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "monte", 1.6 - 0.006 * y), q.tocca(0.5 * np.sign(np.sin(x * 2 * pi / 12)), "monte"), q.tocca(1.8 * campana(np.hypot((x - 140) / 40, (y - 44) / 50)), "monte")
    for j, b in enumerate((22, 48, 74)):          # le montature, distanziate con il calibro
        q.posa(rett(q, 0, b, 49, b + 2.6), "acciaio", 3.0), q.posa(rett(q, 0, b, 49, b + 1), "acciaio", 5.8), q.tocca(-1.0 * np.clip(1 - (y - b - 2.6) / 5, 0, 1), "monte", (y > b + 2.6) & (y < b + 8) & (x < 49))
        for i in range(2):
            a = 12 + i * 24
            mat, t = (("ambra", 3.0), ("buio", 0.8), ("fuoco", 2.6), ("turchese", 2.6), ("muro", 4.0), ("ambra", 4.4))[(j * 2 + i) % 6]
            for s in (-1, 1):
                f, d = (q.tondo(a + s * 5, b - 6.4, 4.6, 4.4), q.tondo(a + s * 5, b - 6.4, 3.0, 2.8)) if (i + j) % 2 else (q.forma((a + s * 1, b - 10), (a + s * 10.4, b - 11.4), (a + s * 9.6, b - 2.4), (a + s * 2, b - 2.4), dritta=True), q.forma((a + s * 2.6, b - 8.4), (a + s * 8.4, b - 9.4), (a + s * 8, b - 4), (a + s * 3.4, b - 4), dritta=True))
                q.posa(d, "monte", 6.4 + 0.3 * (x - a - s * 5)), q.posa(f & ~d, mat, t + 0.6 * (s > 0))
            q.posa(rett(q, a - 1.4, b - 8.4, a + 1.4, b - 7.2), mat, t)
    # la tavola: si legge fino alla riga dove comincia il mestiere
    t = rett(q, 121, 3, 166, 98)
    q.tocca(2.0 * np.minimum(1, sfuma(t, 5)), "monte"), q.posa(t, "buio", 0.8), q.posa(rett(q, 122.4, 4.4, 164.6, 96.6), "carta", 6.0)
    q.posa(scritta(q, "E", 144, 8, 2), "buio", 0.4), q.posa(scritta(q, "F P", 144, 41, 1), "buio", 0.4), q.posa(scritta(q, "TOZ", 144, 60), "buio", 0.4), q.posa(scritta(q, "LPED", 144, 72), "buio", 0.4)
    q.posa(rett(q, 126, 68.4, 162, 69.4), "siepe", 5.0), q.posa(rett(q, 126, 80.6, 162, 81.8), "fuoco", 3.0)
    for j, (b, n) in enumerate(((85, 7), (90, 9))):
        for i in range(n):
            q.posa(rett(q, 143.4 - n * 2 + i * 4, b, 145 - n * 2 + i * 4, b + 2), "buio", 1.6)
    # la cassetta delle lenti, in fila per diottria
    q.posa(rett(q, 0, 104, 168, 168), "muro", 2.4), q.posa(rett(q, 0, 104, 168, 106), "muro", 6.0)
    q.posa(rett(q, 112, 107, 168, 134), "muro", 1.0), q.posa(rett(q, 114, 109, 168, 134), "fuoco", 0.8)
    for j in range(2):
        for i in range(8):
            a, b = 118 + i * 7, 117 + j * 12
            q.posa(q.tondo(a, b, 2.9, 5.4), "ambra" if j else "acciaio", 4.0), q.posa(q.tondo(a + 0.3, b, 1.9, 4.4), "monte", 5.0 + 0.5 * (x - a) - 0.3 * (y - b))


# ---- Dottie

def dottie_dietro(q, p):
    q.posa(q.forma((54, 40), (46, 54), (42, 70), (43, 86), (49, 97), (59, 100), (66, 90), (106, 88), (113, 97), (121, 95), (127, 84), (128, 68), (124, 52), (114, 40)), "capelli", 0.8)
    L = np.clip(fascia(q, [(40, 72), (50, 68), (62, 70)], 3.6) + fascia(q, [(114, 66), (128, 68)], 3.6), 0, 1)
    q.chioma([[(57, 50), (46, 66), (44, 84), (52, 97)], [(61, 52), (54, 70), (52, 88), (61, 97)]], 11, 6.0, "capelli", 2.2, seme=821, lustro=L, forza=3.2, disordine=0.9, riga=0.7), q.chioma([[(116, 50), (123, 62), (121, 80), (112, 92)], [(119, 50), (128, 64), (126, 82), (118, 95)]], 8, 5.4, "capelli", 3.2, seme=822, lustro=L, forza=3.4, disordine=0.9, riga=0.7)


def dottie_davanti(q, p):
    x, y = q.x, q.y
    L = np.clip(fascia(q, [(46, 66), (58, 60), (70, 58)], 3.0) + fascia(q, [(104, 58), (120, 64)], 3.0), 0, 1)
    m = q.forma((62, 44), (50, 54), (45, 68), (46, 84), (52, 92), (57.6, 86), (58, 74), (64, 64), (76, 58), (90, 55), (102, 55), (110, 59), (114.6, 68), (117, 82), (122, 86), (125.6, 74), (123, 58), (112, 44))
    ombra_capelli(q, m, 2.0), q.posa(m, "capelli", 1.2)
    q.chioma([[(70, 48), (54, 58), (48, 74), (54, 91)], [(74, 50), (62, 60), (54, 72), (57, 86)]], 11, 5.0, "capelli", 2.6, seme=823, lustro=L, forza=3.4, disordine=0.7, riga=0.8, punta=0.5), q.chioma([[(108, 48), (118, 58), (123, 70), (120, 85)], [(104, 50), (112, 58), (117, 68), (118, 80)]], 8, 4.8, "capelli", 3.6, seme=824, lustro=L, forza=3.4, disordine=0.7, riga=0.8, punta=0.5)
    q.chioma([[(84, 46), (76, 54), (64, 61)], [(96, 46), (92, 54), (80, 59)], [(106, 46), (107, 54), (99, 58)]], 12, 4.8, "capelli", 3.0, seme=825, lustro=L, forza=3.0, disordine=0.7, riga=0.8, punta=0.6)
    for pt, w, t in (([(92, 46), (80, 55), (69, 62), (62, 74), (62, 86)], 5.4, 4.4), ([(95, 47), (85, 57), (74, 63), (66, 73), (65, 82)], 3.8, 5.6), ([(90, 45), (76, 54), (64, 62), (58, 74)], 3.0, 3.6)):          # la ciocca grigia: la chiama ricevuta di ritorno
        q.ciocca(pt, w, "grigi", t, rilievo=2.4, punta=0.7, radice=0.15, riga=0.9)
    # il berretto: tela azzurra floscia, fascia, visierina di pelle lucida
    c_ = q.forma((47, 47), (39.6, 38), (42, 26), (55, 15.6), (74, 9.6), (96, 9), (115, 14.6), (128, 25), (130, 37), (122.6, 46.6), (106, 42), (86, 40.6), (66, 42.6))
    ombra_sopra(q, c_, 4, 2.2)
    z = q.gonfia(c_, 17, 14, 1.8)
    for a, b, d, e, h in ((58, 34, 1.9, 9, 0.7), (72, 31, 1.9, 10, 0.3), (88, 30, 1.8, 10, 0.0), (104, 31, 1.9, 10, -0.3), (117, 35, 1.8, 8, -0.7), (84, 16, 14, 1.8, -0.06)):
        z += 1.5 * campana(np.hypot(((x - a) * cos(h) + (y - b) * sin(h)) / d, ((y - b) * cos(h) - (x - a) * sin(h)) / e))
    stoffa(q, c_, "stoffa", z, 1.0, 4.8, giro=0.3), q.tratto([(44, 32), (57, 21.6), (76, 16), (96, 15.6), (114, 20.6), (126.6, 31)], 1.0, "stoffa", 1.6, su="stoffa")
    f = q.forma((47.6, 41), (66, 36.6), (86, 34.6), (106, 36), (123.6, 41), (122.4, 51), (106, 46), (86, 44.6), (66, 47), (49.4, 52))
    q.ombra_di(f, -0.8, -1.6, 0.8, 1.5, "stoffa"), stoffa(q, f, "blu", q.gonfia(f, 4, 4, 0.8), 1.0, 4.0)
    v = q.forma((56, 55), (64, 48.4), (77, 45), (91, 44), (105, 45.4), (117, 49.6), (122.6, 56), (113, 58.4), (99, 55.8), (84, 56), (70, 58.6), (61, 61))
    ombra_capelli(q, v, 2.8), q.ombra_di(v, -0.8, 2.6, 1.0, 2.4, ("capelli", "grigi")), stoffa(q, v, "nero", q.gonfia(v, 6, 5, 1.0), 0.4, 3.0, lucido=3.0, quanto=10, giro=0.3), q.tratto([(66, 50.6), (80, 47), (96, 46.6), (110, 50)], 1.2, "nero", 4.6, su="nero", sfila=(0.4, 0.4))
    q.tratto([(58, 45.6), (72, 42.6), (90, 41.2), (106, 42.4), (120, 46.4)], 1.5, "oro", 4.0)          # il soggolo
    # il fregio: una busta d'ottone, senza una parola
    b_ = q.forma((78, 24), (98, 23.4), (98.4, 37), (78.4, 37.8), dritta=True)
    q.ombra_di(b_, -1.0, 1.8, 0.8, 2.0), q.posa(b_, "oro", 1.4), q.posa(q.forma((79.2, 25.2), (96.8, 24.7), (97.2, 35.9), (79.5, 36.6), dritta=True), "oro", 3.6 + 0.10 * (x - 88)), q.tratto([(79.4, 25.4), (88.2, 32), (96.8, 24.8)], 1.3, "oro", 1.2), q.tratto([(79.8, 24.8), (88.2, 30.6), (96.4, 24.4)], 0.9, "oro", 6.0)
    # la matita sopra l'orecchio
    a, b = (37, 73), (60.6, 63)
    q.tratto([(a[0], a[1] + 1.8), (b[0], b[1] + 1.8)], 3.2, "capelli", 0.3, su="capelli"), q.tratto([a, b], 3.8, "rosso", 1.8), q.tratto([(a[0], a[1] - 0.8), (b[0], b[1] - 0.8)], 1.1, "rosso", 5.2), q.tratto([(32.4, 75), (37, 73)], 3.0, "bianco", 5.0), q.tratto([(30.8, 75.7), (33, 74.7)], 1.7, "nero", 0.8)
    q.posa(q.tondo(53, 97.4, 2.4), "oro", 2.4), q.posa(q.tondo(53.5, 96.8, 1.2), "oro", 6.0)


def sole_dottie(q, p, u):
    """Metà viso l'ha abbronzata il finestrino: il confine passa per il naso."""
    x, y = q.x, q.y
    q.tocca(0.7 * (x < 88), "pelle", q.viso)


def camicia_dottie(q, p):
    """Camicia azzurra dell'uniforme, foulard rosso a pallini, la tracolla e la borsa gonfia."""
    x, y = q.x, q.y
    m = camicia_aperta(q, dict(p, apre=152))
    f = q.forma((61, 119), (67, 129), (78, 135.4), (91, 136), (103, 130), (109.6, 118), (114, 125), (110, 137.6), (99, 145), (86, 147.6), (72, 144), (61, 136), (57, 126))
    q.ombra_di(f, -1.2, 2.6, 1.0, 2.2)
    z = q.gonfia(f, 7, 6, 1.0)
    for a, b, h in ((66, 133, 0.75), (76, 139.6, 0.4), (97, 139.6, -0.4), (106, 131, -0.9)):
        z -= 1.7 * campana(np.hypot(((x - a) * -sin(h) + (y - b) * cos(h)) / 1.1, ((x - a) * cos(h) + (y - b) * sin(h)) / 9))
    stoffa(q, f, "rosso", z, 0.6, 4.8), q.tocca(-1.8 * sfuma(q.forma((58, 108), (112, 108), (107, 122), (91, 133), (72, 128), dritta=True), 1.4), "rosso")
    punte = [q.forma((90, 142), (82, 150), (75, 163), (84, 165), (90, 156), (93, 146)), q.forma((93, 142), (101, 149), (111, 158), (105, 165), (97, 157), (91, 147))]
    for k in punte:
        q.ombra_di(k, -1.0, 2.2, 0.9, 2.0), stoffa(q, k, "rosso", q.gonfia(k, 4, 4, 0.8), 1.0, 4.6)
    n = q.forma((86.4, 138.6), (95, 137.6), (97.6, 144), (94, 149), (87, 149), (84.4, 144))
    tutto = f | punte[0] | punte[1]
    lum = q.t.copy()
    for i in range(14):
        for j in range(12):
            q.posa(tutto & q.tondo(55 + i * 5.4 + (j % 2) * 2.7, 119 + j * 4.4, 1.05), "bianco", 1.8 + lum * 0.95)
    q.ombra_di(n, -0.6, 1.6, 0.8, 2.0), stoffa(q, n, "rosso", q.gonfia(n, 4, 4, 0.7), 1.0, 4.8)
    # la tracolla, e la borsa
    tr = q.forma((116, 118), (140, 126), (127, 142), (102, 155), (54, 172), (48, 163), (92, 146.6), (111, 136), dritta=False) & m & ~f
    q.ombra_di(tr, -1.4, 2.6, 1.0, 2.2, ("stoffa", "rosso", "bianco")), stoffa(q, tr, "cuoio", q.gonfia(tr, 3, 2.2, 0.6), 1.2, 4.0), cucitura(q, [(119.4, 130.6), (113, 137.6), (93, 148.4), (52, 164.4)], "oro", 4.4), cucitura(q, [(131.6, 135), (125, 141.4), (101, 153), (55, 169.4)], "oro", 4.4)
    return m


def borsa_dottie(q, p):
    x, y = q.x, q.y
    a_ = (q.m == q.nomi.index("pelle")) & (x + 1.6 * np.sin(y * 0.9) + 0.9 * np.sin(y * 2.1) > 91 - 0.04 * (y - 90))          # di qua ha preso il sole, di là no
    q.m[a_] = q.nomi.index("cotta")
    q.t[a_] -= 0.5
    # lettere e la cartina piegata male, prima della patta
    for pt, t in ((((3, 142), (0, 124), (15, 121), (18, 142)), 5.4), (((40, 143), (42, 128), (55, 131), (52, 146)), 4.8)):
        k = q.forma(*pt, dritta=True)
        q.ombra_di(k, -1.4, 1.4, 0.8, 1.6), q.posa(k, "bianco", t)
    q.posa(q.forma((9.6, 123.6), (14, 122.8), (14.8, 127.4), (10.4, 128), dritta=True), "rosso", 3.0)
    lembi = (((12, 144), (9, 117), (20, 111), (24, 144)), ((20, 144), (18.6, 111), (30, 115), (32, 144)), ((28, 144), (29, 114.4), (41, 107), (43, 144)), ((38, 144), (40.6, 107.4), (49, 113), (47, 144)))
    for i, pt in enumerate(lembi):
        k = q.forma(*pt, dritta=True)
        q.ombra_di(k, -1.2, 1.0, 0.7, 1.4), q.posa(k, "carta", 5.0 if i % 2 == 0 else 3.4), q.tocca(0.10 * (x - pt[1][0]) * (1 if i % 2 else -1), "carta", k)
        for a, b, d, e, mat, t in (((-2, 121, 14, 127, "blu", 3.0), (2, 110, 9, 144, "rosso", 3.4), (-2, 137, 14, 131, "blu", 3.6)), ((-2, 118, 14, 122, "blu", 3.6), (-2, 134, 14, 128, "rosso", 3.4), (9, 108, 5, 144, "blu", 3.0)), ((-2, 124, 14, 116, "blu", 3.0), (3, 106, 11, 144, "rosso", 3.4), (-2, 139, 14, 136, "blu", 3.6)), ((-2, 117, 14, 124, "rosso", 3.4), (-2, 132, 14, 134, "blu", 3.0)))[i]:          # i vicoli
            o = pt[1][0]
            q.posa(k & (np.abs((x - o - a) * (e - b) - (y - b) * (d - a)) / np.hypot(d - a, e - b) < 0.6), mat, t)
        q.tratto([pt[1], pt[2]], 0.9, "bianco", 6.4)
    c_ = q.forma((-6, 142), (12, 137.6), (34, 137.6), (50, 142), (56, 154), (56, 172), (-6, 172))
    q.ombra_di(c_, 1.6, 1.0, 1.2, 2.4)
    z = q.gonfia(c_, 12, 10, 1.4)
    for a, b, d, e, h in ((20, 158, 18, 2.0, 0.12), (40, 152, 1.8, 9, -0.4), (6, 152, 1.8, 9, 0.3)):
        z += 1.5 * campana(np.hypot(((x - a) * cos(h) + (y - b) * sin(h)) / d, ((y - b) * cos(h) - (x - a) * sin(h)) / e))
    stoffa(q, c_, "cuoio", z, 1.0, 4.4, lucido=1.6, quanto=10, giro=0.3)
    q.tratto([(-2, 144.6), (12, 140), (34, 140), (48.4, 144), (53.4, 154), (53.6, 166)], 1.0, "cuoio", 0.8, su="cuoio"), cucitura(q, [(-2, 147), (12, 142.4), (34, 142.4), (46.6, 146), (51, 155), (51.2, 166)], "oro", 4.4)
    k = rettangolo(q, 20, 148, 30, 172)
    q.ombra_di(k, -1.0, 1.4, 0.7, 1.6, "cuoio"), q.posa(k, "cuoio", 3.0 + 0.16 * (x - 25)), cucitura(q, [(21.4, 149), (21.4, 166)], "oro", 4.4), cucitura(q, [(28.8, 149), (28.8, 166)], "oro", 4.6)
    q.posa(rettangolo(q, 17.6, 154, 32.4, 162), "oro", 4.2), q.posa(rettangolo(q, 20, 156, 30, 160), "cuoio", 2.4), q.posa(rettangolo(q, 24, 154, 26, 161), "oro", 5.8), q.posa(rettangolo(q, 17.6, 154, 32.4, 155), "oro", 6.0)


@luogo("dottie")
def _(q):          # il vicolo delle undici: muri storti, i panni fra una finestra e l'altra, le cassette della posta, e la Mini che ci passa
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "giorno", 2.2 + 0.05 * y), q.posa(q.tondo(86, 34, 26, 4) | q.tondo(98, 29, 14, 5), "giorno", 7.6)
    sx, dx = q.forma((-2, -2), (47, -2), (45, 118), (-2, 124), dritta=True), q.forma((170, -2), (121, -2), (124, 118), (170, 124), dritta=True)
    q.posa(sx, "ambra", 3.0 - 0.014 * y + 0.012 * x), q.posa(dx, "rosa", 4.2 - 0.016 * y)
    r = np.random.default_rng(826)
    for a0, a1, mat in ((0, 44, "ambra"), (124, 168, "rosa")):          # l'intonaco caduto, e i mattoni sotto
        for _ in range(3):
            a, b = r.uniform(a0 + 4, a1 - 4), r.uniform(6, 104)
            k = (q.tondo(a, b, r.uniform(5, 9), r.uniform(4, 7)) | q.tondo(a + 5, b + 3, 5, 4)) & (sx if a0 == 0 else dx)
            q.posa(k, "muro", 5.4), q.posa(k & ((np.mod(y, 4) < 0.9) | (np.mod(x + 3 * (np.floor(y / 4) % 2), 7) < 0.9)), "muro", 3.0)
    def finestra(a, b, w, h, mat, t):
        q.posa(rett(q, a - 1.6, b - 1.6, a + w + 1.6, b + h + 1.6), "acciaio", 5.4), q.posa(rett(q, a, b, a + w, b + h), "buio", 1.6 + 0.05 * (y - b)), q.posa(rett(q, a + w / 2 - 0.6, b, a + w / 2 + 0.6, b + h) | rett(q, a, b + h / 2 - 0.6, a + w, b + h / 2 + 0.6), "acciaio", 4.6)
        for c0 in (a - 8.6, a + w + 1.6):
            q.posa(rett(q, c0, b - 1, c0 + 7, b + h + 1), mat, t), q.tocca(-1.0, mat, rett(q, c0 + 1, b, c0 + 6, b + h) & (np.mod(y, 2.4) < 1.0))
        q.posa(rett(q, a - 3, b + h + 1.6, a + w + 3, b + h + 4), "acciaio", 5.8)
        for i in range(7):
            q.posa(q.tondo(a - 1 + i * (w + 2) / 6, b + h + (i % 2) * 1.2, 1.9), "siepe", 4.4 + (i % 3)), q.posa(q.tondo(a - 1 + i * (w + 2) / 6, b + h - 1.6 + (i % 2), 1.0), "fuoco", 4.0 + (i % 2))
    finestra(14, 28, 15, 21, "siepe", 3.4), finestra(141, 26, 15, 21, "turchese", 2.4)
    # i panni
    for (a0, b0), (a1, b1), roba in (((44, 5), (124, 3), ((50, 9, 14, "fuoco", 3.6), (62, 11, 11, "acciaio", 6.4), (104, 10, 12, "ambra", 4.4), (115, 7, 13, "turchese", 3.4))),):
        q.tratto([(a0, b0), ((a0 + a1) / 2, b0 + 4), (a1, b1)], 0.9, "buio", 1.0)
        for a, w, h, mat, t in roba:
            b = b0 + 3.6 * (1 - ((a + w / 2 - 84) / 42) ** 2)
            k = q.forma((a, b), (a + w, b), (a + w - 0.6, b + h), (a + w * 0.5, b + h + 1.4), (a + 0.8, b + h - 0.4), dritta=True)
            q.posa(k, mat, t + 0.7 * np.sin((x - a) * 1.1)), q.posa(rett(q, a + 0.6, b - 1.4, a + 1.6, b + 1.6) | rett(q, a + w - 1.6, b - 1.4, a + w - 0.6, b + 1.6), "ambra", 2.6)
    # le cassette, una per famiglia
    for i, (mat, t) in enumerate((("fuoco", 2.8), ("turchese", 2.2), ("ambra", 3.6), ("siepe", 3.6))):
        a, b = 129 + (i % 2) * 19, 66 + (i // 2) * 22
        k = rett(q, a, b, a + 15, b + 16) | q.tondo(a + 7.5, b, 7.5, 4.6)
        q.ombra_di(k, -2, 2, 1.2, 1.6), q.posa(k, mat, t + 0.05 * (x - a)), q.posa(rett(q, a + 2.4, b + 2, a + 12.6, b + 4), "buio", 0.6), q.posa(rett(q, a + 1.4, b + 0.8, a + 13.6, b + 2), mat, t + 1.6), q.posa(rett(q, a + 7, b + 9, a + 8, b + 12), "buio", 1.0)
        if i in (0, 3):
            q.posa(q.forma((a + 4, b + 3.4), (a + 11.6, b + 2.6), (a + 11, b - 3), (a + 4.4, b - 2.4), dritta=True), "acciaio", 6.4)
    # il selciato, e la Mini
    q.posa(y > 114 + 0.02 * np.abs(x - 84), "acciaio", 2.6), q.tocca(0.8 * np.sign(np.sin(x * 0.9 + np.floor(y / 4) * 1.7)), "acciaio", y > 114)
    a, b = 22, 100
    q.posa(q.tondo(a, 117.4, 21, 2.6), "buio", 0.6)
    for s in (-1, 1):
        q.posa(rett(q, a + s * 14 - 3, 108, a + s * 14 + 3, 118), "buio", 0.4)
    q.posa(q.forma((a - 13, b - 6), (a - 10.6, b - 17), (a + 10.6, b - 17), (a + 13, b - 6), dritta=True), "acciaio", 6.4), q.posa(q.forma((a - 11.4, b - 6), (a - 9.4, b - 14), (a + 9.4, b - 14), (a + 11.4, b - 6), dritta=True), "monte", 1.4 + 0.12 * (x - a + 10)), q.posa(q.forma((a + 2, b - 6), (a + 5, b - 14), (a + 7, b - 14), (a + 4, b - 6), dritta=True), "monte", 6.0)
    q.posa(q.forma((a - 17, b + 13), (a - 18, b + 1), (a - 13, b - 6), (a, b - 7), (a + 13, b - 6), (a + 18, b + 1), (a + 17, b + 13)), "fuoco", 2.8 + 0.05 * (x - a) - 0.05 * (y - b)), q.posa(rett(q, a - 4, b - 6, a - 2.4, b + 1) | rett(q, a + 2.4, b - 6, a + 4, b + 1), "acciaio", 6.4)
    q.posa(q.forma((a - 7.6, b + 3), (a + 7.6, b + 3), (a + 6.4, b + 10), (a - 6.4, b + 10)), "acciaio", 5.8), q.posa(q.forma((a - 6, b + 4), (a + 6, b + 4), (a + 5, b + 9), (a - 5, b + 9)), "buio", 0.8), q.posa(rett(q, a - 6, b + 6, a + 6, b + 7), "acciaio", 5.0)
    for s in (-1, 1):
        q.posa(q.tondo(a + s * 12.4, b + 3.6, 4.0), "acciaio", 6.4), q.posa(q.tondo(a + s * 12.4, b + 3.6, 2.8), "ambra", 5.6), q.posa(q.tondo(a + s * 12.6, b + 10, 1.4), "ambra", 3.6)
    q.posa(rett(q, a - 18, b + 11.6, a + 18, b + 14), "acciaio", 4.6), q.posa(rett(q, a - 18, b + 11.6, a + 18, b + 12.4), "acciaio", 6.6)


# ---- Madge

def madge_dietro(q, p):
    q.posa(q.forma((86, 9), (64, 12), (47, 25), (38, 46), (35, 72), (34, 100), (36, 113), (50, 111), (66, 104), (106, 101), (118, 105), (130, 104), (133, 88), (132, 62), (126, 38), (110, 16)), "capelli", 0.6)
    L = np.clip(fascia(q, [(33, 66), (46, 60), (60, 62)], 4.6) + fascia(q, [(112, 58), (132, 62)], 4.6), 0, 1)
    q.chioma([[(60, 26), (44, 48), (39, 78), (36, 111)], [(62, 34), (52, 60), (50, 86), (51, 109)], [(64, 42), (59, 66), (60, 88), (62, 104)]], 19, 5.4, "capelli", 1.6, seme=831, lustro=L, forza=4.4, disordine=0.15, riga=0.8, punta=0.08), q.chioma([[(110, 30), (118, 54), (118, 80), (117, 103)], [(114, 24), (128, 50), (129, 78), (129, 103)]], 11, 5.2, "capelli", 2.4, seme=832, lustro=L, forza=4.6, disordine=0.15, riga=0.8, punta=0.08)


def madge_davanti(q, p):
    x, y = q.x, q.y
    L = np.clip(fascia(q, [(38, 62), (50, 40), (72, 27), (100, 27), (122, 42), (131, 60)], 4.0), 0, 1)
    # il caschetto: tagliato con la squadra, corto di qua e a punta di là
    m = q.forma((88, 10), (66, 13), (49, 26), (40, 46), (37, 72), (36.6, 98), (44, 101), (52, 104), (60, 107.4), (59.4, 92), (58.6, 76), (60.4, 62), (74, 58.6), (90, 53.6), (104, 47.6), (110, 45), (114, 58), (116.6, 74), (117, 92), (116.6, 105.4), (124, 101), (130.6, 97.4), (131, 72), (128, 46), (116, 22), (104, 13), dritta=False)
    ombra_capelli(q, m, 2.6), q.posa(m, "capelli", 0.8)
    q.chioma([[(98, 16), (70, 22), (50, 42), (42, 70), (39, 98)], [(99, 19), (76, 28), (58, 46), (50, 72), (49, 102)], [(100, 22), (82, 34), (66, 50), (58, 72), (58.4, 106)]], 21, 5.0, "capelli", 1.6, seme=833, lustro=L, forza=5.0, disordine=0.12, riga=0.8, punta=0.05, radice=0.15)
    q.chioma([[(100, 16), (118, 28), (127, 52), (128, 76), (128, 98)], [(101, 20), (112, 34), (120, 54), (122, 76), (122, 101)], [(102, 25), (108, 40), (114, 56), (117.6, 76), (117.6, 104)]], 14, 4.8, "capelli", 2.6, seme=834, lustro=L, forza=5.0, disordine=0.12, riga=0.8, punta=0.05, radice=0.15)
    q.chioma([[(102, 18), (80, 32), (66, 48), (61, 61)], [(104, 20), (94, 34), (84, 46), (76, 58)], [(106, 22), (104, 34), (99, 42), (92, 53)], [(107, 24), (111, 34), (110, 40), (108, 46)]], 24, 5.0, "capelli", 2.0, seme=835, lustro=L, forza=4.8, disordine=0.12, riga=0.8, punta=0.08, radice=0.15)
    for d, w, t in ((0, 5.0, 4.4), (3.4, 4.0, 5.4), (-3.0, 3.0, 3.6)):          # la ciocca bianca: l'unica cosa che non ha scelto lei, e adesso la chiedono tutte
        q.ciocca([(103 + d * 0.2, 19), (92 + d * 0.6, 31), (82 + d, 45), (78 + d * 1.1, 58.4 - d * 0.36)], w, "grigi", t, rilievo=2.6, lustro=L, forza=1.6, punta=0.06, radice=0.15, riga=0.9)
    # gli occhiali bianchi spinti sui capelli
    f = [q.forma((a - s * 12, b + 1.4), (a - s * 5, b - 6), (a + s * 6, b - 7.4), (a + s * 13.4, b - 4), (a + s * 12, b + 4.4), (a + s * 3, b + 7.4), (a - s * 7, b + 6)) for s, a, b in ((-1, 71, 29.6), (1, 100.6, 27.6))]
    for i, (s, a, b) in enumerate(((-1, 71, 29.6), (1, 100.6, 27.6))):
        k = f[i]
        q.ombra_di(k, -1.6, 2.8, 1.2, 2.2, ("capelli", "grigi")), stoffa(q, k, "bianco", q.gonfia(k, 3, 3, 0.6), 2.8 + 0.6 * i, 4.2, giro=0.4)
        d = np.roll(q.gonfia(k, 3.0, 1, 0.01) > 0.985, 0)
        q.posa(d, "lente", 1.0 + 0.12 * (x - a) + 0.36 * (y - b + 5)), q.posa(d & (np.abs((x - a) + (y - b) * 0.9 - 3.4) < 1.2), "lente", 6.0), q.posa(d & (np.abs((x - a) + (y - b) * 0.9 - 7) < 0.5), "lente", 5.0)
    q.tratto([(82, 28.6), (85.6, 26.8), (89, 27.6)], 3.0, "bianco", 5.6), q.tratto([(58.6, 30), (51, 37), (46, 47)], 3.0, "bianco", 3.8), q.tratto([(113.4, 24.6), (119.6, 31), (123.6, 41)], 2.8, "bianco", 5.4)
    # gli orecchini a disco
    for a, b, g in ((49, 107, 9.6), (124.4, 105, 8.4)):
        k = q.tondo(a, b, g * 0.94, g)
        q.ombra_di(k, -1.4, 2.6, 1.0, 2.6), q.posa(k, "bianco", 4.8 + 0.12 * (x - a) - 0.12 * (y - b)), q.posa(k & ~q.tondo(a - 0.5, b + 0.6, g * 0.94 - 1.0, g - 1.0), "bianco", 7.0), q.posa(q.tondo(a, b - g + 0.6, 1.4), "metallo", 5.4)


def guancia_madge(q, p, u):
    """L'arancio della parete, che torna sulla guancia in ombra."""
    q.tocca(0.9 * campana(np.hypot((q.x - 60) / 4, (q.y - 100) / 12)), "pelle", q.viso)
    if u in ("serio", "parla", "chiusi"):          # il mezzo sorriso
        solco(q, [(105, 102.4), (107.4, 106.4), (106.4, 111)], 1.6, 1.5)


def tubino_madge(q, p):
    """Il tubino d'argento: niente maniche, collo alto, e una cucitura sola, perché due sarebbero decorazione."""
    x, y = q.x, q.y
    q.collo_nudo = q.copia()
    spalle(q, "pelle", p["buio"] - 0.2, p["chiaro"] - p["buio"] - 0.4, lucido=1.0, larga=p.get("larga", 0), pieghe=((24, 156, 9, 13, 0.3, 3.4), (148, 156, 9, 13, -0.3, 3.4)))
    m = q.forma((60, 112), (66, 122), (78, 129), (89, 131), (100, 128), (107.4, 119), (110.6, 111), (113, 126), (121, 131), (132, 137), (129, 150), (131, 164), (136, 180), (36, 180), (41, 164), (43, 150), (40, 138), (52, 132), (58.6, 126))
    q.ombra_di(m, -0.8, 1.8, 1.0, 2.0, "pelle")
    z = q.gonfia(m, 12, 10, 1.4)
    for a, b, d, e, h, al in ((62, 152, 2.2, 12, 0.35, 1.6), (72, 160, 2.0, 11, 0.15, 1.2), (110, 151, 2.2, 12, -0.35, 1.6), (99, 160, 2.0, 11, -0.15, 1.2), (60, 164, 13, 8, 0, 2.6), (112, 164, 13, 8, 0, 2.6)):
        z += al * campana(np.hypot(((x - a) * cos(h) + (y - b) * sin(h)) / d, ((y - b) * cos(h) - (x - a) * sin(h)) / e))
    stoffa(q, m, "stoffa", z, 0.6, 4.4, lucido=3.6, quanto=9, giro=0.3), q.tocca(1.3 * np.sin(x * 0.30 + 1.2 * np.sin(y * 0.16)) * campana((y - 152) / 14), "stoffa", m)
    q.tocca(-2.0 * sfuma(q.forma((57, 104), (113, 104), (108, 120), (90, 133), (69, 128), dritta=True), 1.5), "stoffa")
    q.tratto([(59, 127), (68, 136), (88, 140.4), (103, 136), (113, 127)], 1.3, "stoffa", 0.6, su="stoffa"), q.tratto([(59.6, 128.4), (68, 137.4), (88, 141.8), (103, 137.4), (112.6, 128.4)], 1.0, "stoffa", 6.0, su="stoffa")
    q.tratto([(61.6, 113), (68, 122.4), (78, 128.4), (89, 130.4), (100, 127.4), (107, 119), (110, 112)], 1.2, "stoffa", 5.6, su="stoffa")
    for pt in ([(40.6, 139), (43.6, 150), (41.6, 164)], [(131.4, 138), (128.6, 150), (130.6, 164)]):
        q.tratto(pt, 1.6, "stoffa", 5.8, su="stoffa")
    return m


def ventaglio_madge(q, p):
    """Il campionario, aperto sull'arancio come una mano di carte."""
    x, y = q.x, q.y
    cx, cy = 143, 176
    tinte_ = (("blu", 2.0), ("blu", 3.6), ("verdino", 2.4), ("verdino", 3.8), ("oro", 4.6), ("arancio", 4.0), ("rosso", 3.6), ("rosso", 2.0), ("viola", 2.4))
    ordine = [0, 8, 1, 7, 2, 6, 3, 4, 5]
    for i in ordine:
        g = (-52 + i * 11.6) * pi / 180
        su = 6.0 if i == 5 else 0.0          # l'arancio lo tira fuori
        ux, uy, vx, vy = sin(g), -cos(g), cos(g), sin(g)
        def p_(l, w):
            return (cx + ux * (l + su) + vx * w, cy + uy * (l + su) + vy * w)
        k = q.forma(p_(10, -5.6), p_(58, -6.8), p_(60, -5.6), p_(60, 5.6), p_(58, 6.8), p_(10, 5.6), dritta=True)
        q.ombra_di(k, -1.2, 1.4, 0.9, 1.8), q.posa(k, "bianco", 6.2)
        l, w = (x - cx) * ux + (y - cy) * uy - su, (x - cx) * vx + (y - cy) * vy
        mat, t = tinte_[i]
        for j, dt in enumerate((0.0, 0.9, -0.9)):
            q.posa(k & (np.abs(w) < 5.0) & (l > 45.4 - j * 12.4) & (l < 57.4 - j * 12.4), mat, t + dt + (0.5 if i == 5 else 0) + 0.06 * w)
    dito(q, p, [(168, 172), (157, 163), (148, 156)], 9.0, 0.3, unghia=1)
    for pt in ([(120, 176), (126, 168), (131, 161)],):
        dito(q, p, pt, 8.0, -0.4, unghia=1)


@luogo("madge")
def _(q):          # il soggiorno del 1985: un arco bianco, l'arancio pieno, la lampada a palla, la poltrona a uovo
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "arancio", 3.0 + 0.010 * x - 0.004 * y)
    def arco(d):
        return (q.tondo(84, 76, 74 - d) & (y <= 76)) | ((np.abs(x - 84) < 74 - d) & (y > 76))
    q.ombra_di(arco(0), -2, 2, 2, 1.4), q.posa(arco(0), "carta", 4.4 + 0.016 * (x - 60)), q.posa(arco(0) & ~arco(1.6), "carta", 6.4), q.posa(arco(9), "carta", 2.0 + 0.012 * (x - 60)), q.posa(arco(12.4), "turchese", 1.7 - 0.007 * (y - 60) + 0.004 * (x - 80))
    q.tocca(1.7 * campana(np.hypot((x - 140) / 30, (y - 40) / 34)), "turchese")
    # la lampada
    q.tratto([(141, -2), (141, 26)], 1.4, "acciaio", 5.0), q.posa(rett(q, 137, 23, 145, 27.4), "acciaio", 5.6)
    b_ = q.tondo(141, 43, 17)
    q.posa(b_, "carta", 5.6 + 0.05 * (x - 141) - 0.06 * (y - 43)), q.posa(q.tondo(143, 40, 10), "ambra", 5.6), q.posa(q.tondo(144, 39, 6), "carta", 6.6), q.tocca(1.2 * campana(np.hypot(x - 141, y - 43) / 20), "arancio")
    # la mensola curva, con un solo vaso
    q.posa(rett(q, 22, 70, 60, 73.6), "carta", 5.8), q.posa(rett(q, 22, 72.6, 60, 73.8), "carta", 2.0)
    q.posa(q.forma((31, 70), (28.4, 60), (32, 54), (33, 46), (38, 46), (39, 54), (42.6, 60), (40, 70)), "arancio", 4.0 + 0.20 * (x - 35))
    for a, b in ((30, 28), (37, 22), (43, 31)):
        q.tratto([(35.6, 46), ((a + 35.6) / 2, 38), (a, b)], 0.9, "siepe", 3.0), q.posa(q.tondo(a, b, 3.2), "carta", 6.0), q.posa(q.tondo(a, b, 1.2), "ambra", 4.4)
    # la poltrona a uovo
    q.posa(rett(q, 0, 126, 168, 168), "carta", 3.4 + 0.012 * (y - 126)), q.posa(rett(q, 0, 126, 168, 127), "carta", 1.6)
    u_ = q.tondo(21, 112, 26, 29)
    q.ombra_di(u_, 2, 2, 1.6, 1.4), q.posa(u_, "carta", 4.4 + 0.05 * (x - 21) - 0.04 * (y - 112)), q.posa(q.tondo(25, 113, 20, 23.4), "fuoco", 1.0 + 0.05 * (x - 10)), q.posa(q.tondo(26, 128, 18, 9), "fuoco", 3.2 - 0.10 * (y - 126)), q.posa(q.tondo(27, 106, 12, 9), "arancio", 4.6 + 0.06 * (x - 27) - 0.07 * (y - 106)), q.posa(q.tondo(27, 106, 1.3), "arancio", 2.0)


# ---- Fergus

def fergus_dietro(q, p):
    q.posa(q.forma((53, 46), (50, 58), (50, 74), (54, 85), (61, 85), (63, 50)), "capelli", 1.2)


def cappello_fergus(q, p, u):
    """Il sole gli arriva fino alla riga del cappello; sopra, la fronte è quella di un impiegato."""
    x, y = q.x, q.y
    riga = 55.4 + 0.0042 * (x - 86) ** 2
    q.tocca(-1.5 * campana(np.hypot((x - 67) / 8, (y - 95) / 7)) * 0.5 - 0.8 * campana(np.hypot((x - 95) / 6, (y - 96) / 5)), "pelle", q.viso)
    k = q.viso & (y < riga) & (q.m == q.nomi.index("pelle"))
    q.posa(k, "fronte", q.t + 0.6), q.tocca(-0.9 * campana((y - riga) / 0.9), "pelle", q.viso)


def fergus_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 841, 82, 3.6, 2.6)
    L = np.clip(fascia(q, [(52, 40), (66, 29), (88, 25), (108, 30), (119, 42)], 2.8), 0, 1)
    # tagliati corti, a spazzola, con le tempie che si sono già ritirate
    m = q.forma((57, 62), (52, 54), (50, 42), (55, 30), (66, 22), (82, 18), (100, 19), (113, 27), (119, 40), (118.6, 56), (114, 57), (112.4, 42), (107, 36), (102, 39.6), (92, 41.4), (81, 40.6), (74, 35.6), (67, 39), (62, 48), (60, 57))
    ombra_capelli(q, m, 1.3), q.tocca(-1.1 * sfuma(np.roll(m, 2 * K, 0), 1.0), "fronte", ~m), q.posa(m, "capelli", 2.4)
    r = np.random.default_rng(842)
    yy, xx = np.nonzero(m)
    for i in sorted(r.choice(len(yy), 420, replace=False), key=lambda i: yy[i]):
        a, b = xx[i] / K, yy[i] / K
        g = (a - 86) / 34
        q.tratto([(a, b + 1.6), (a + g * 1.6 + r.normal(0, 0.4), b - 2.8)], 1.3, "capelli", 4.0 + 0.022 * (a - 86) + 2.0 * float(L[yy[i], xx[i]]) + r.normal(0, 0.9), sfila=(0, 0.6), su=("capelli", "vuoto"))
    q.posa(q.forma((104, 34), (116, 36), (119, 52), (112, 56)) & (q.m == 0), "capelli", 2.4)
    for a in np.arange(56, 117, 2.6):          # il bordo a spazzola
        b = 18.6 + 0.0135 * (a - 88) ** 2
        q.tratto([(a, b + 3), (a + (a - 88) * 0.05, b - 1.8 - r.uniform(0, 1.4))], 1.5, "capelli", 4.6 + 0.03 * (a - 86), sfila=(0, 0.7))
    solco(q, [(112, 84), (116, 87)], 1.2, 1.2)


def lettura_fergus(q, p, u):
    """Da lettura, scesi sul naso: sopra ci controlla te, sotto la nota a piè di pagina."""
    x, y = q.x, q.y
    for s, (x0, x1) in ((-1, (62.6, 87.6)), (1, (94.4, 115.6))):
        w = x1 - x0
        def lente(d):
            return q.forma((x0 + d, 84.6 + d), (x0 + w * 0.5, 83.8 + d), (x1 - d, 84.6 + d), (x1 - d * 0.8, 89), (x1 - w * 0.12 - d * 0.4, 93.6 - d), (x0 + w * 0.5, 94.6 - d), (x0 + w * 0.12 + d * 0.4, 93.6 - d), (x0 + d * 0.8, 89))
        f, d_ = lente(0), lente(1.6)
        q.ombra_di(f & ~d_, -0.8, 2.0, 0.7, 1.8, "pelle"), q.tocca(0.8, "pelle", d_), q.posa(f & ~d_, "corno", 1.8 + 0.09 * (x - x0) - 0.10 * (y - 92)), q.posa(f & ~d_ & (y < 86.2), "corno", 4.4 + 0.6 * (s > 0)), q.tocca(1.8, "pelle", d_ & (np.abs((x - x0) + (y - 88) * 0.9 - w * 0.66) < 1.3)), q.tocca(1.2, "pelle", d_ & (np.abs((x - x0) + (y - 88) * 0.9 - w * 0.86) < 0.5))
    q.tratto([(87, 87.6), (91, 85.2), (95, 87.2)], 2.0, "corno", 4.4), q.tratto([(63, 86.2), (56.6, 83), (50, 80)], 2.0, "corno", 2.0)


def baffi_fergus(q, p, u):
    """Sottili, tagliati con il calibro delle candele."""
    d = {"ride": -1.6, "parla": -1.6, "storto": 0.5}.get(u, 0)
    for s, cx in ((-1, 90.4), (1, 92.8)):
        l = 12.6 - 1.0 * (s > 0)
        k = q.forma((cx, 103.0 + d), (cx + s * l * 0.5, 103.4 + d), (cx + s * l, 107.0 + d * 1.5), (cx + s * l * 0.94, 108.2 + d * 1.5), (cx + s * l * 0.5, 105.6 + d), (cx, 105.4 + d))
        q.ombra_di(k, -0.5, 1.4, 0.6, 1.4, "pelle"), q.posa(k, "capelli", 2.0 + 0.8 * (s > 0))
        for i in range(9):
            t = i / 9
            q.tratto([(cx + s * l * t, 103.2 + d + 3.0 * t * t), (cx + s * (l * t + 1.6), 105.4 + d + 2.6 * t * t)], 0.9, "capelli", 3.4 + (i % 3) * 0.9, su="capelli")


def camicia_fergus(q, p):
    """Cachi, stirata, la cravatta di lana infilata fra il secondo e il terzo bottone: nelle cinghie non ci deve finire."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 0.9, 4.8, pieghe=pieghe_camicia(), larga=p.get("larga", 0))
    q.tocca(0.12 * nd_grana(np.random.default_rng(843), q), "stoffa")
    ab = q.forma((80, 140), (96, 140), (97, 178), (79, 178), dritta=True)
    stoffa(q, ab, "stoffa", q.gonfia(ab, 2, 1.4, 0.5), 2.0, 3.8), cucitura(q, [(81, 143), (80.4, 170)], "stoffa", 1.4)
    sotto = q.forma((60, 122), (111, 121), (104, 139), (88, 146), (70, 140), dritta=True)
    q.posa(sotto, "stoffa", 1.4)
    bottone(q, 93.4, 161.6, 1.7, "bianco", 2.4, 6.0)
    lama = pezza(q, "cravatta", 0.8, 3.8, (83, 145), (91.6, 144.6), (93, 152), (90, 158.4), (84.6, 158.6), (81.6, 152), raggio=3, alto=2.4, ombra=2.0)
    q.tratto([(80.6, 158.2), (87, 160.2), (95.4, 157.8)], 2.0, "stoffa", 0.4), q.tratto([(80.6, 159.8), (87, 161.8), (95.4, 159.4)], 1.0, "stoffa", 5.6)          # dove sparisce
    nodo = pezza(q, "cravatta", 1.3, 4.2, (81.6, 136.6), (94, 136), (91.8, 146.4), (84, 146.8), raggio=3, alto=2.6, ombra=1.6)
    for k in (lama, nodo):
        q.tocca(0.7 * np.sign(np.sin((x + y) * 2 * pi / 3.2)), "cravatta", k)
    colletto(q, 1.7, 4.4, 0.8, 1.0, 1.0)
    for s, cx in ((-1, 62), (1, 108)):
        ch, tx = (0.8 if s > 0 else 0.0), cx + s * 20
        pezza(q, "stoffa", 1.4 + ch, 4.0, (tx - 12, 157), (tx + 12, 156.4), (tx + 12, 178), (tx - 12, 178), orlo=0.6, ombra=1.4)
        pezza(q, "stoffa", 1.6 + ch, 4.2, (tx - 12.6, 155), (tx + 12.6, 154.4), (tx + 12.6, 160.4), (tx, 164.6), (tx - 12.6, 161), orlo=0.8, ombra=1.6)
    for a, mat, t in ((119, "rosso", 2.8), (124.6, "nero", 1.2)):
        k = q.forma((a - 1.8, 157), (a - 2.0, 145.6), (a + 1.6, 145.2), (a + 1.8, 156.6), dritta=True)
        q.ombra_di(k, -1.0, 1.4, 0.6, 1.5, "stoffa"), q.posa(k, mat, t + 0.4 * (x - a)), q.tratto([(a + 0.3, 146.6), (a + 0.5, 154.6)], 1.0, "metallo", 6.0), q.posa(k & (y < 147), "metallo", 5.0)
    return m


def cose_fergus(q, p):
    """Il manuale con le linguette, e la bottiglia di fluido: metà e metà, con il segno a matita."""
    x, y = q.x, q.y
    # il manuale, sotto il braccio
    for i, (mat, t) in enumerate((("rosso", 3.4), ("oro", 4.6), ("verdino", 3.0), ("celeste", 3.4), ("rosso", 4.6), ("oro", 3.4))):
        a = 6 + i * 7.2
        k = q.forma((a, 140), (a, 129.4 - (i % 2) * 2.4), (a + 5.4, 129 - (i % 2) * 2.4), (a + 5.4, 140), dritta=True)
        q.ombra_di(k, -0.8, 0.8, 0.6, 1.0), q.posa(k, mat, t), q.posa(k & (y < 130.6 - (i % 2) * 2.4), mat, t + 1.4)
    pag = rettangolo(q, 2, 134, 51, 139)
    q.posa(pag, "bianco", 5.4), q.tocca(-1.6, "bianco", pag & (np.mod(y, 1.6) < 0.7))
    c_ = rettangolo(q, 0, 137, 50, 170)
    q.ombra_di(c_, 1.8, 1.4, 1.2, 2.2), q.posa(c_, "tela", 2.4 + 0.02 * x), q.posa(rettangolo(q, 0, 137, 50, 138.2), "tela", 4.6), q.posa(rettangolo(q, 48.8, 137, 50, 170), "tela", 4.8), q.posa(rettangolo(q, 2, 141, 47, 153), "bianco", 6.0), scrivi(q, "MANUAL", 25, 147, "nero", 0.8)
    for i in range(3):          # il pollice stilizzato della marca: un razzo piccolo, rosso
        q.posa(rettangolo(q, 14 + i * 7, 157, 19 + i * 7, 159), "rosso", 3.0 + i * 0.6)
    # la bottiglia
    v = q.forma((133, 170), (132.6, 134), (135, 127), (139.6, 122.6), (140, 112), (149, 112), (149.4, 122.6), (154, 127), (156.4, 134), (156, 170), dritta=False)
    q.ombra_di(v, -1.8, 2.0, 1.2, 2.2)
    q.posa(v, "vetro", 3.2 + 0.10 * (x - 144)), q.posa(v & (y > 137.4), "fluido", 2.4 + 0.12 * (x - 144)), q.posa(v & (np.abs(y - 137.4) < 1.0), "fluido", 5.4)
    bordo_ = v & (q.gonfia(v, 1.7, 1, 0.01) < 0.92)
    q.posa(bordo_ & (y <= 137), "vetro", 1.2 + 0.10 * (x - 134)), q.posa(bordo_ & (y > 137), "fluido", 0.6 + 0.07 * (x - 134))
    q.posa(v & (np.abs(x - 137) < 0.9) & (y > 129), "vetro", 6.4), q.posa(v & (np.abs(x - 153) < 0.6) & (y > 131), "vetro", 5.4)
    t_ = rettangolo(q, 138, 104, 151, 114)
    q.ombra_di(t_, -0.8, 1.4, 0.6, 1.4), q.posa(t_, "rosso", 2.0 + 0.22 * (x - 139)), q.tocca(-1.0, "rosso", t_ & (np.mod(x, 2) < 0.9)), q.posa(rettangolo(q, 138, 104, 151, 105.2), "rosso", 5.4)
    e_ = rettangolo(q, 134, 142, 155, 154)
    q.posa(e_, "bianco", 5.4 + 0.05 * (x - 144)), scrivi(q, "1/2", 145, 148.4, "nero", 0.8)
    q.posa(rettangolo(q, 147, 137, 157, 138), "nero", 1.0), q.posa(rettangolo(q, 151, 132, 155, 133) | rettangolo(q, 151, 127, 153.4, 128), "nero", 2.6)          # il livello, a matita
    for i, pt in enumerate(([(172, 158), (163, 157), (152.6, 158.6)], [(172, 167), (163, 166.4), (150.6, 167.6)])):
        dito(q, p, pt, 8.6, 0.2 * i, unghia=1)


@luogo("fergus")
def _(q):          # il campo prova: i filari che corrono dritti, i cartellini delle parcelle, il silo, le nuvole di mezzogiorno
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "giorno", 0.8 + 0.055 * y)
    for a, b, l in ((26, 18, 17), (122, 12, 14), (152, 62, 15), (8, 58, 12)):
        for d, e, g in ((-0.6, 0.6, 0.42), (-0.1, -1.4, 0.56), (0.5, 0.2, 0.46), (0, 2, 0.7)):
            q.posa(q.tondo(a + d * l, b + e * 2.4, g * l, g * l * 0.5), "giorno", 7.2 - 0.28 * (y - b) + 0.04 * (x - a))
    q.posa((y > 88 - 2.6 * np.sin(x * 0.035 + 0.6)), "monte", 5.0), q.posa((y > 93 + 1.4 * np.sin(x * 0.06)), "prato", 1.4)
    # il silo, e la stalla bassa
    s = q.forma((132, 96), (132, 38), (158, 38), (158, 96), dritta=True)
    q.posa(q.tondo(145, 38, 13, 10) & (y < 38.4), "acciaio", 4.0 + 0.16 * (x - 145)), q.posa(s, "carta", 2.6 + 3.6 * np.clip((x - 132) / 22, 0, 1)), q.tocca(-0.9, "carta", s & (np.mod(y, 7) < 1.0)), q.posa(rett(q, 143.4, 28, 146.6, 31), "acciaio", 5.6)
    q.tratto([(136, 36), (136, 95)], 1.0, "acciaio", 2.2), q.tratto([(139, 36), (139, 95)], 1.0, "acciaio", 2.2)
    for b in range(38, 95, 4):
        q.posa(rett(q, 136, b, 139, b + 0.9), "acciaio", 2.2)
    q.posa(rett(q, 150, 80, 170, 97), "fuoco", 1.8), q.tocca(-0.6, "fuoco", rett(q, 150, 80, 170, 97) & (np.mod(x, 3) < 0.8)), q.posa(q.forma((147, 81), (152, 73), (172, 73), (172, 81), dritta=True), "acciaio", 3.4), q.posa(rett(q, 158, 85, 166, 97), "acciaio", 5.8), q.posa(rett(q, 159, 86, 165, 97), "fuoco", 1.0)
    # i filari di soia: scappano tutti verso lo stesso punto
    oriz, fx = 97.0, 60.0
    v = np.clip(y - oriz, 0.01, None)
    q.posa(y > oriz, "muro", 4.6)
    fil = np.mod((x - fx) / v * 3.4 + 0.5, 1.0)
    q.posa((y > oriz) & (fil < 0.66), "prato", 2.4 + 4.0 * np.clip(fil / 0.66, 0, 1) * np.clip(v / 14 + 0.4, 0, 1) + 0.8 * np.sin(y * 1.7 + np.floor((x - fx) / v * 3.4 + 0.5) * 2)), q.posa((y > oriz - 1) & (y < oriz + 2), "prato", 3.0)
    for a, b, h, mat in ((12, 116, 13, "fuoco"), (32, 108, 9, "turchese"), (118, 110, 10, "ambra")):          # i cartellini
        q.posa(rett(q, a - 0.7, b - h, a + 0.9, b + 3), "carta", 3.0), q.posa(rett(q, a - h * 0.52, b - h * 1.3, a + h * 0.52, b - h * 0.55), "carta", 6.0), q.posa(rett(q, a - h * 0.52, b - h * 1.3, a + h * 0.52, b - h * 1.1), mat, 2.8)


# ---- Amos

def amos_dietro(q, p):
    x, y = q.x, q.y
    q.posa(q.forma((52, 50), (48.6, 64), (49, 82), (54, 92), (61, 90), (63, 54)), "capelli", 1.4)
    q.chioma([[(54, 52), (50, 70), (54, 91)], [(61, 54), (56, 72), (59, 90)]], 8, 3.6, "capelli", 2.4, seme=851, rilievo=1.6)
    # il bracco: guarda da un'altra parte, come sempre
    t = q.forma((3, 121), (0.6, 114), (4, 108.6), (14, 106), (20, 100), (28, 92), (39, 90), (49, 96), (54, 110), (56, 132), (52, 152), (28, 152), (25, 136), (17, 131), (8, 128.6))
    z = q.gonfia(t, 12, 11, 1.2)
    z += 2.2 * campana(np.hypot((x - 26) / 5, (y - 101) / 4)) - 1.4 * campana(np.hypot((x - 19) / 5, (y - 107) / 3))
    s_, _ = q.luce(z, giro=0.42)
    q.posa(t, "cane", 1.4 + 4.6 * s_)
    r = np.random.default_rng(852)
    for _ in range(80):          # il mantello trotinato
        a, b = r.uniform(4, 54), r.uniform(92, 150)
        q.posa(t & q.tondo(a, b, r.uniform(0.6, 1.3)), "cane", r.uniform(1.0, 2.4))
    q.posa(q.forma((26, 91.6), (33, 94), (38, 105), (52, 110), (56, 94), (42, 87)) & t, "bruno", 1.6 + 2.4 * s_)
    q.tratto([(5, 122.6), (12, 123.4), (20, 122), (24, 118.6)], 1.3, "nero", 0.8, sfila=(0.1, 0.5)), q.posa(q.forma((15, 124.6), (22, 123), (25, 129), (20, 131)) & t, "cane", 1.2)
    n = q.forma((-0.6, 113), (2, 108), (7, 107.6), (8.6, 111.4), (5, 115.6), (1, 116.4))
    q.posa(n, "nero", 1.0), q.posa(q.tondo(4.6, 109.8, 1.6, 0.9), "bianco", 4.6), q.posa(q.tondo(2.6, 113, 0.9), "nero", 0)
    q.posa(q.tondo(24.6, 103, 2.7, 2.3), "nero", 0.6), q.posa(q.tondo(24.0, 103, 1.8, 1.7), "oro", 2.6), q.posa(q.tondo(23.4, 103, 1.0), "nero", 0.2), q.posa(q.tondo(24.4, 102, 0.6), "bianco", 7.0), q.tratto([(20.6, 101.4), (24, 99.4), (28, 101)], 1.2, "cane", 5.6, sfila=(0.2, 0.3))
    o = q.forma((37, 93), (44, 91), (51, 100), (54, 116), (50, 130), (43, 133), (38, 122), (35.6, 106))          # l'orecchio
    q.ombra_di(o, -1.6, 1.4, 1.2, 2.4), stoffa(q, o, "bruno", q.gonfia(o, 6, 6, 1.0), 0.8, 4.2, giro=0.3), q.tratto([(40, 98), (41, 112), (45, 128)], 1.2, "bruno", 1.0, su="bruno", sfila=(0.2, 0.5))


def amos_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 853, 90, 3.0, 3.2)
    k = q.m == q.nomi.index("peli")          # le sopracciglia non sono invecchiate con il resto
    q.m[k] = q.nomi.index("folte")
    # il feltro da guardia: tesa piatta come un vassoio, quattro bozze, il cordone di cuoio
    tesa = q.forma((10, 45), (16, 40.6), (44, 37.6), (86, 36.4), (128, 37.6), (156, 40.6), (163, 45), (156, 50.4), (128, 54.6), (86, 56.4), (44, 55), (17, 50.6))
    ombra_sopra(q, tesa, 9, 3.0)
    stoffa(q, tesa, "feltro", 3.6 * campana((y - 44) / 6), 2.0, 4.0, giro=0.35), q.tocca(0.25 * nd_grana(np.random.default_rng(854), q), "feltro")
    q.tratto([(12, 46.6), (18, 50), (44, 53.8), (86, 55.2), (128, 53.6), (155, 49.8), (161, 46.4)], 1.9, "feltro", 0.8, su="feltro"), q.tratto([(13, 45), (19, 48.4), (44, 52.2), (86, 53.4), (128, 52), (154, 48.4)], 0.9, "feltro", 5.8, su="feltro"), q.tocca(-1.5 * campana((x - 30) / 14) * (y > 44), "feltro", tesa)
    cup = q.forma((52, 45), (51, 30), (56, 15), (66, 7), (76, 7.4), (87, 3.4), (98, 6.4), (109, 7), (117, 16), (121, 30), (121, 45), (104, 48.6), (86, 49.4), (68, 48.8))
    q.ombra_di(cup, -2.6, 1.8, 1.4, 2.4, "feltro")
    z = q.gonfia(cup, 22, 20, 1.8) - 3.6 * campana(np.hypot((x - 72) / 5.4, (y - 17) / 10)) - 3.6 * campana(np.hypot((x - 102) / 5.4, (y - 16) / 10)) + 2.0 * campana((x - 87) / 4) * (y < 30)
    stoffa(q, cup, "feltro", z, 1.6, 4.4, giro=0.3), q.tocca(0.3 * nd_grana(np.random.default_rng(855), q), "feltro")
    st = q.forma((87, 19.4), (94.6, 21.4), (94, 29), (87.2, 34), (80.4, 29.4), (79.8, 21.6), dritta=True)          # dove c'era lo stemma il feltro è rimasto nuovo
    q.posa(st, "feltro", 6.3), q.tratto([(80, 22), (80.6, 29.6), (87.2, 34), (94, 29.2), (94.4, 21.8)], 1.1, "feltro", 3.2, su="feltro")
    q.posa(rettangolo(q, 83, 24, 84, 25) | rettangolo(q, 91, 24, 92, 25), "nero", 1.0)
    co = [(51.4, 40.4), (68, 44.2), (86, 45), (104, 44), (121, 40)]
    q.tratto([(a, b + 1.6) for a, b in co], 5.0, "feltro", 0.6, su="feltro"), q.tratto(co, 4.8, "cuoio", 1.6), q.tratto([(a, b - 1.0) for a, b in co], 1.1, "cuoio", 5.0, su="cuoio")
    for i in range(18):          # intrecciato
        a = 53 + i * 3.8
        b = 45 - 0.0039 * (a - 86) ** 2
        q.tratto([(a, b + 2.2), (a + 1.8, b - 2.2)], 0.9, "cuoio", 0.4, su="cuoio")
    solco(q, [(66, 97), (63.6, 106), (67.4, 115)], 2.0, 1.8), solco(q, [(111, 95), (112.8, 103), (109.4, 111)], 1.9, 1.7)


def baffi_amos(q, p, u):
    """Bianchi, spioventi: d'inverno ci si ferma la neve."""
    d = {"ride": -2.0, "parla": -2.0, "storto": 0.4}.get(u, 0)
    for s, cx in ((-1, 90.8), (1, 92.6)):
        l = 17.4 - 1.6 * (s > 0)
        a, b = [(cx, 101.0 + d), (cx + s * l * 0.5, 101.6 + d), (cx + s * l * 0.94, 107.6 + d * 1.3), (cx + s * l * 1.02, 117 + d), (cx + s * l * 0.95, 125 + d)], [(cx, 106.6 + d), (cx + s * l * 0.40, 107.6 + d), (cx + s * l * 0.72, 111.6 + d * 1.2), (cx + s * l * 0.80, 118 + d), (cx + s * l * 0.90, 125 + d)]
        q.ombra_di(q.forma(*a, *b[::-1]), -0.9, 2.2, 0.8, 2.2, ("pelle", "bianco")), q.posa(q.forma(*a, *b[::-1]), "capelli", 2.6)
        q.chioma([a, b], 17, 2.8, "capelli", 4.0 + 0.9 * (s > 0), seme=856 + s, disordine=0.45, rilievo=2.4, radice=0.3, punta=0.55, riga=0.7)


def neve_amos(q, p, u):
    """Gli occhi stretti di chi ha guardato la neve per trentun inverni."""
    for a, b, l in ((74, 85.6, 8), (103.4, 85, 7)):
        solco(q, [(a - l, b - 0.6), (a, b + 1.6), (a + l, b - 0.4)], 1.4, 1.5)


def gile_amos(q, p):
    """Flanella verde a quadri e il gilè di tela con quattro tasche: in ognuna c'è uno spago."""
    x, y = q.x, q.y
    m = camicia_aperta(q, dict(p, maglietta=True, apre=150))
    lum = q.t.copy()
    k = q.m == q.nomi.index("stoffa")
    xx, yy = x + np.sign(x - 86) * (y - 130) * -0.2, y + 0.10 * np.abs(x - 86)
    q.posa(k & (np.mod(xx, 13) < 4.6), "scuro", 0.4 + lum * 0.8), q.posa(k & (np.mod(yy, 12) < 4.2), "scuro", 0.2 + lum * 0.75), q.posa(k & (np.mod(xx, 13) < 4.6) & (np.mod(yy, 12) < 4.2), "scuro", -0.8 + lum * 0.6)
    q.posa(k & ((np.abs(np.mod(xx, 13) - 8.8) < 0.5) | (np.abs(np.mod(yy, 12) - 8.2) < 0.5)), "filo", 0.6 + lum * 0.7)
    for s in (-1, 1):
        cx = 86 + s * 24
        g = q.forma((cx + s * 8, 129.6), (cx + s * 30, 138), (cx + s * 34, 152), (cx + s * 37, 180), (cx - s * 14, 180), (cx - s * 12, 164), (cx - s * 3, 146), dritta=True)
        q.ombra_di(g, -1.0, 2.2, 0.9, 2.2)
        z = q.gonfia(g, 5, 4, 0.9)
        for a, b, d, e, h in ((cx + s * 26, 150, 2, 11, 0.4 * s), (cx + s * 2, 158, 2, 10, -0.2 * s)):
            z += 1.4 * campana(np.hypot(((x - a) * cos(h) + (y - b) * sin(h)) / d, ((y - b) * cos(h) - (x - a) * sin(h)) / e))
        stoffa(q, g, "tela", z, 1.2, 4.4), q.tocca(0.3 * nd_grana(np.random.default_rng(857), q), "tela")
        cucitura(q, [(cx + s * 9.4, 132), (cx - s * 1.4, 147.4), (cx - s * 10.2, 165)], "tela", 1.2), cucitura(q, [(cx + s * 28, 139), (cx + s * 31.6, 153), (cx + s * 34, 170)], "tela", 1.2)
        a = cx + s * 14
        pezza(q, "tela", 1.6 + 0.6 * (s > 0), 4.0, (a - 9.6, 153), (a + 9.6, 152.4), (a + 9.6, 180), (a - 9.6, 180), orlo=0.6, ombra=1.4), pezza(q, "tela", 1.8 + 0.6 * (s > 0), 4.2, (a - 10.2, 147.6), (a + 10.2, 147), (a + 10.2, 153), (a, 157), (a - 10.2, 153.6), orlo=1.0, ombra=2.8), bottone(q, a, 153, 1.6, "cuoio", 1.4, 5.0)
    return m


def binocolo_amos(q, p):
    """D'ottone, consumato dove ci vanno le dita."""
    x, y = q.x, q.y
    for pt in ([(60, 124), (62, 132), (68, 140)], [(111, 123), (110, 132), (104, 140)]):
        q.tratto([(a - 0.8, b + 1.6) for a, b in pt], 3.4, "nero", 0.4), q.tratto(pt, 3.0, "cuoio", 2.2), q.tratto([(a + 0.6, b - 0.4) for a, b in pt], 0.9, "cuoio", 5.2)
    y = y + 9.0          # tutto il pezzo sta nove pixel più su di com'è quotato
    su = lambda a, b, w, h=None: ((x - a) / w) ** 2 + ((y - b) / (h or w)) ** 2 < 1
    ret = lambda a, b, c_, d: (x > a) & (x < c_) & (y > b) & (y < d)
    for s in (-1, 1):
        a = 86.6 + s * 13
        c_ = q.forma((a - 7.4, 141), (a + 7.4, 141), (a + 9.6, 160), (a - 9.6, 160), dritta=True)
        q.ombra_di(c_, -2.0, 1.8, 1.2, 2.4), q.posa(c_, "ottone", 1.0 + 4.8 * np.clip(1 - np.abs((x - a - 2.6) / 8.6) ** 1.6, 0, 1))
        q.posa(c_ & (y > 153) & (y < 162), "cuoio", 0.8 + 3.0 * np.clip(1 - np.abs((x - a - 2.6) / 8.0) ** 1.6, 0, 1)), q.tocca(-0.8, "cuoio", c_ & (y > 153) & (y < 162) & (np.mod(x + y, 2) < 0.8))
        o = su(a, 147.6, 8.4, 3.8) | ret(a - 8.4, 147.6, a + 8.4, 151)
        q.posa(o, "ottone", 1.4 + 4.6 * np.clip(1 - np.abs((x - a - 3) / 9.4) ** 1.6, 0, 1)), q.posa(su(a, 146.8, 6.6, 2.5), "nero", 0.6), q.posa(su(a + 1.6, 147, 3.2, 1.2), "lente", 4.4), q.posa(o & (np.abs(y - 150.4) < 0.5), "ottone", 1.0)
        q.posa(su(a - 3, 164.6, 1.6, 0.9), "ottone", 6.0)
    q.posa(ret(80.6, 152, 92.6, 155.4), "ottone", 3.0), q.posa(ret(80.6, 152, 92.6, 153), "ottone", 5.6), q.posa(ret(84.6, 146, 88.6, 164), "ottone", 2.6 + 0.8 * (x - 86.6)), q.posa(ret(83.4, 156.4, 89.8, 161), "ottone", 4.0), q.tocca(-1.6, "ottone", ret(83.4, 156.4, 89.8, 161) & (np.mod(x, 2) < 0.9))


@luogo("amos")
def _(q):          # sopra Bishop, alle sei: il crinale con l'ultima neve, la nebbia nella valle, i pini, il falco
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "alba", 0.4 + 0.094 * y)
    for b, a0, a1 in ((13, 6, 40), (18, 118, 160), (27, 136, 168)):
        q.posa(q.tondo((a0 + a1) / 2, b, (a1 - a0) / 2, 1.5), "alba", 5.6)
    def crinale(punti):
        return y > np.interp(x, [a for a, _ in punti], [b for _, b in punti])
    cime = [(0, 62), (10, 50), (18, 56), (28, 38), (37, 50), (46, 58), (86, 70), (122, 58), (132, 44), (139, 50), (149, 32), (157, 45), (168, 54)]
    m = crinale(cime)
    q.posa(m, "monte", 5.4 - 0.030 * (y - 40))
    r = np.random.default_rng(858)
    for (a, b), l in (((28, 38), 20), ((10, 50), 11), ((149, 32), 24), ((132, 44), 13)):          # la neve sta sul lato in ombra; le creste prendono il sole
        k = m & (y < b + l + 3.0 * np.sin(x * 0.55 + b) + 1.2 * np.sin(x * 1.1)) & (np.abs(x - a) < (y - b) * 0.8 + 1)
        q.posa(k & (x < a + 0.16 * (y - b)), "monte", 7.0), q.posa(k & (x >= a + 0.16 * (y - b)), "alba", 6.0)
    q.posa(m & (y > 66), "monte", 5.6 + 0.05 * (y - 66))
    q.posa(crinale([(0, 84), (20, 78), (46, 88), (120, 86), (146, 76), (168, 82)]), "monte", 3.6 + 0.04 * (y - 80)), q.posa((y > 100) & (y < 112 + 2 * np.sin(x * 0.06)), "monte", 6.6)
    def pino(a, b, h, mat, t):
        q.posa(rett(q, a - h * 0.02 - 0.5, b - h * 0.2, a + h * 0.02 + 0.5, b - h * 0.02), mat, t - 1.4)
        for i in range(7):
            u = i / 6
            b0, w = b - h * (1 - u * 0.80), h * (0.05 + 0.20 * u)
            q.posa(q.forma((a, b0 - h * 0.12), (a + w, b0 + h * 0.13), (a + w * 0.5, b0 + h * 0.10), (a, b0 + h * 0.14), (a - w * 0.5, b0 + h * 0.10), (a - w, b0 + h * 0.13), dritta=True), mat, t + 0.14 * np.clip(x - a, -8, 8) - 0.7 * (u > 0) * np.clip((b0 + h * 0.04 - y) / (h * 0.1), 0, 1))
    for a, b, h in ((4, 112, 26), (17, 110, 20), (31, 112, 24), (44, 110, 19), (120, 110, 21), (133, 112, 25), (146, 110, 20), (160, 112, 27)):
        pino(a, b, h, "monte", 1.6)
    q.posa(y > 120 + 1.6 * np.sin(x * 0.09), "siepe", 1.0)
    pino(150, 136, 82, "siepe", 2.0), pino(127, 134, 52, "siepe", 1.6), pino(166, 138, 60, "siepe", 1.4), pino(-1, 134, 70, "siepe", 1.4)
    q.tratto([(120, 26), (125, 23.4), (128, 25.6)], 1.2, "buio", 1.0, sfila=(0.6, 0)), q.tratto([(128, 25.6), (131.6, 23), (137, 25)], 1.2, "buio", 1.0, sfila=(0, 0.6)), q.posa(q.tondo(128, 26, 1.3, 1.0), "buio", 1.0)          # il falco pellegrino


# --------------------------------------------------------------------------------------------------------------------------- i sei della nona ondata

LUOGHI = {**LUOGHI, "legno": rampa((TERRA, 1), (TERRA, 3), (TERRA, 5), (PAGLIA, 5), (LUCI, 6), (LUCI, 7), (LUCI, 10), (LUCI, 11), (LUCI, 12)), "notte": rampa((SISTEMA, 6), (VETRO, 2), (VETRO, 3), (VETRO, 4), (VETRO, 5), (VETRO, 7), (VETRO, 9), (VETRO, 11), (VETRO, 13)), "crema": rampa((TERRA, 4), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14), (NEUTRO, 13), (NEUTRO, 14))}
GRANA_LUOGHI = {**GRANA_LUOGHI, "legno": 0.3, "notte": 0.8, "crema": 0.3}


def palmo(q, p, *punti, raggio=7, alto=6, tono=0.0, ombra=2.2):
    """Il dorso o il palmo di una mano, il polso, un avambraccio: un cuscino di pelle illuminato come il viso."""
    m = q.forma(*punti)
    if ombra:
        q.ombra_di(m, -1.4, 2.0, 1.0, ombra)
    s, _ = q.luce(q.gonfia(m, raggio, alto, 1.0), giro=0.34)
    q.posa(m, "pelle", p["buio"] - 0.2 + tono + (p["chiaro"] - p["buio"] - 0.2) * s)
    return m


def treccia(q, punti, largo, mat, base_, quante, L=None):
    """Una treccia a tre capi: i lobi si alternano e ognuno passa sopra quello di prima."""
    from pennello import curva
    c_ = curva(punti, False, 16)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c_, axis=0), axis=1))])
    s /= s[-1]
    def dove(t, w):
        t = min(1.0, max(0.0, t))
        a, b = np.interp(t, s, c_[:, 0]), np.interp(t, s, c_[:, 1])
        e = 0.02
        dx, dy = np.interp(min(1, t + e), s, c_[:, 0]) - np.interp(max(0, t - e), s, c_[:, 0]), np.interp(min(1, t + e), s, c_[:, 1]) - np.interp(max(0, t - e), s, c_[:, 1])
        n = max(1e-6, np.hypot(dx, dy))
        k = largo * (1 - 0.30 * t) * w
        return (a + dy / n * k, b - dx / n * k)
    q.tratto(punti, largo * 1.5, mat, 0.6, sfila=(0, 0.1))
    d = 1.0 / quante
    for i in range(quante):
        v = 1 if i % 2 else -1
        t = i * d
        pt = [dove(t - 0.4 * d, v * 0.10), dove(t + 0.1 * d, v * 0.62), dove(t + 0.9 * d, v * 0.62), dove(t + 1.7 * d, v * 0.06), dove(t + 2.1 * d, -v * 0.16)]
        q.ombra_di(q.forma(*pt, *[(a - 1, b + 1) for a, b in pt[::-1]]), -0.4, 1.2, 0.6, 1.0, mat)
        q.ciocca(pt, largo * 0.86, mat, base_ + (0.5 if v < 0 else -0.2), rilievo=3.0, lustro=L, forza=1.6, radice=0.35, punta=0.5, bordo=2.0, riga=0.9, seme=i)


# ---- Maggie

def maggie_dietro(q, p):
    q.posa(q.forma((56, 44), (50, 58), (49, 76), (53, 92), (62, 96), (66, 60)), "capelli", 1.2)
    q.chioma([[(56, 48), (50.6, 66), (53, 88)], [(62, 50), (57, 70), (60, 94)]], 9, 4.0, "capelli", 2.4, seme=901, rilievo=1.8)
    q.posa(q.forma((104, 92), (112, 96), (120, 108), (124, 124), (112, 126), (104, 112)), "capelli", 1.6)          # la treccia parte da qui dietro


def fronte_maggie(q, p, u):
    """Il cappello di tela sta appeso al chiodo; il suo segno no."""
    x, y = q.x, q.y
    riga = 49.6 + 0.0046 * (x - 87) ** 2
    q.tocca(-0.9 * campana(np.hypot((x - 67) / 8, (y - 94) / 6)) - 0.7 * campana(np.hypot((x - 95) / 6, (y - 96) / 5)), "pelle", q.viso)
    k = q.viso & (y < riga) & (q.m == q.nomi.index("pelle"))
    q.posa(k, "fronte", q.t + 0.9), q.tocca(-0.9 * campana((y - riga) / 0.9), "pelle", q.viso)
    for a, b, l in ((74, 86.4, 8), (103.4, 85.6, 7)):          # anni di strizzare gli occhi verso i filari
        solco(q, [(a - l, b - 0.8), (a, b + 1.8), (a + l, b - 0.6)], 1.4, 1.5)
    if u in ("serio", "parla", "chiusi"):          # sorride da una parte sola
        solco(q, [(105.6, 100), (109, 104.6), (108, 110.6)], 2.0, 2.2), solco(q, [(110.6, 98), (113.2, 103), (112, 109)], 1.5, 1.4), q.tocca(1.3 * campana(np.hypot((x - 111) / 3, (y - 97) / 4)), "pelle")


def maggie_davanti(q, p):
    x, y = q.x, q.y
    L = np.clip(fascia(q, [(50, 54), (60, 38), (76, 29), (100, 29), (118, 48)], 3.4), 0, 1)
    m = q.forma((58, 88), (51.6, 76), (48, 62), (49.6, 46), (58, 33), (72, 25), (88, 23), (104, 25.6), (116, 35), (120.6, 48), (120, 62), (117, 75), (114.6, 64), (112, 52), (105, 43), (96, 37.6), (88.6, 35.6), (80, 38), (70, 43.6), (62.6, 53), (60, 66), (59.6, 78))
    ombra_capelli(q, m, 1.6), q.tocca(-1.2 * sfuma(np.roll(m, 2 * K, 0), 1.0), "fronte", ~m), q.posa(m, "capelli", 1.6)
    # la riga in mezzo, e tutto tirato indietro: con le scale e i rami i capelli davanti agli occhi non si portano
    q.chioma([[(88, 24), (68, 30), (54, 46), (50.6, 64), (56, 86)], [(88, 28), (72, 35), (60, 49), (55, 64), (58, 84)], [(88, 33.6), (77, 38.6), (67, 46), (60.6, 57), (59.4, 74)]], 17, 4.6, "capelli", 3.0, seme=902, lustro=L, forza=2.6, disordine=0.6, riga=0.9, punta=0.3)
    q.chioma([[(89, 24), (106, 28), (118, 42), (120, 56), (117.6, 72)], [(89, 28), (102, 33), (113, 44), (117, 56), (116.6, 70)], [(89, 33.6), (99, 37.6), (108, 44.6), (113, 53), (115, 63)]], 13, 4.6, "capelli", 3.9, seme=903, lustro=L, forza=2.6, disordine=0.6, riga=0.9, punta=0.3)
    q.tratto([(88.8, 35.8), (88.4, 29), (88.8, 23.6)], 1.3, "capelli", 0.4, su="capelli", sfila=(0.1, 0.4))
    for i, (pt, w) in enumerate((([(62, 50), (57, 60), (58.6, 72), (55.6, 84)], 1.7), ([(84, 37), (78, 42), (73, 50)], 1.4), ([(112, 50), (117, 60), (116, 72), (119, 82)], 1.8), ([(95, 37), (101, 41), (104, 48)], 1.3))):          # quelli che il vento ha già ripreso
        q.ciocca(pt, w * 1.3, "capelli", 5.0, rilievo=1.4, punta=0.8, radice=0.2, seme=i)


def jeans_maggie(q, p):
    """La camicia di jeans, le bretelle di cuoio, il fazzoletto giallo; e la treccia che scende sulla spalla."""
    x, y = q.x, q.y
    m = camicia_aperta(q, dict(p, apre=156))
    q.tocca(0.35 * np.sign(np.sin((x + y) * 2.2)), "stoffa", m)
    for s, cx in ((-1, 60), (1, 112)):
        for d in (0, 2.2):
            cucitura(q, [(cx + s * 9, 146 + d), (cx + s * 26, 148 + d), (cx + s * 42, 154 + d)], "filo", 4.0 + 0.8 * (s > 0))
        b = q.forma((cx + s * 7, 128.6), (cx + s * 16, 131.6), (cx + s * 8.6, 152), (cx + s * 4.6, 178), (cx - s * 5, 178), (cx - s * 1, 150), dritta=True)
        q.ombra_di(b, -1.4, 2.0, 0.9, 1.8, ("stoffa", "filo")), stoffa(q, b, "cuoio", q.gonfia(b, 3, 2.2, 0.6), 1.2 + 0.8 * (s > 0), 4.0)
        cucitura(q, [(cx + s * 8.6, 131), (cx + s * 1, 151), (cx - s * 3, 172)], "filo", 4.6), cucitura(q, [(cx + s * 14, 133), (cx + s * 6.6, 152), (cx + s * 2.8, 172)], "filo", 4.6)
    # il fazzoletto: arrotolato dietro, la punta davanti
    f = q.forma((59, 118), (66, 128.6), (77, 134.6), (90, 136), (102, 130), (110, 117), (115.4, 126), (110, 138), (101, 147), (92, 158), (87, 162), (81, 157), (71, 146), (60, 137), (55, 127))
    q.ombra_di(f, -1.2, 2.8, 1.0, 2.4)
    z = q.gonfia(f, 8, 7, 1.0)
    for a, b, h, l in ((66, 134, 0.85, 9), (74, 142, 0.7, 10), (86, 146, 1.5, 11), (98, 142, -0.8, 10), (107, 130, -1.0, 8), (83, 137, 0.15, 12)):
        z -= 1.7 * campana(np.hypot(((x - a) * -sin(h) + (y - b) * cos(h)) / 1.2, ((x - a) * cos(h) + (y - b) * sin(h)) / l))
    stoffa(q, f, "oro", z, 0.6, 5.0), q.tocca(-2.0 * sfuma(q.forma((58, 106), (112, 106), (107, 121), (91, 133), (71, 128), dritta=True), 1.5), "oro")
    lum = q.t.copy()
    dentro = f & (q.gonfia(f, 4.0, 1, 0.01) > 0.93)
    for i in range(10):          # la stampa: pallini larghi, stinti dai lavaggi
        for j in range(7):
            q.posa(dentro & q.tondo(56 + i * 6.6 + (j % 2) * 3.3, 121 + j * 6.0, 1.15), "bianco", 1.6 + lum * 0.95)
    # la treccia, legata con lo spago dei cartellini
    pt = [(112, 108), (121, 120), (128, 134), (129.6, 149), (127, 161)]
    q.ombra_di(q.forma(*[(a - 5, b) for a, b in pt], *[(a + 5, b) for a, b in pt[::-1]]), -1.8, 2.2, 1.2, 2.2)
    treccia(q, pt, 11.4, "capelli", 3.0, 9)
    q.chioma([[(124.4, 157), (122, 165), (122, 174)], [(130, 157), (131.6, 165), (130, 174)]], 7, 3.2, "capelli", 3.6, seme=904, disordine=0.6, riga=0.7)
    q.tratto([(122.4, 156.4), (127.4, 158.4), (132.2, 156.6)], 3.6, "rosso", 1.6), q.tratto([(122.8, 155.6), (127.4, 157.4), (131.8, 155.8)], 1.1, "rosso", 4.8)
    return m


def pesca_maggie(q, p):
    """La pesca giusta: rossa attorno al nocciolo. Le altre sono pesche."""
    x, y = q.x, q.y
    # il polso, con la manica rimboccata
    palmo(q, p, (18, 172), (17, 158), (10, 149), (9, 139), (16, 132), (34, 132), (48, 136), (49, 146), (42, 155), (40, 172), raggio=9, alto=9, tono=-0.9)
    solco(q, [(20, 152), (26, 155.4), (34, 155)], 1.4, 1.2)
    r_ = q.forma((12, 157.6), (28, 160.4), (45, 156.4), (47.6, 164), (48, 174), (10, 174), (10.6, 164))
    q.ombra_di(r_, -0.6, -1.4, 0.8, 1.8), stoffa(q, r_, "stoffa", q.gonfia(r_, 5, 5, 0.7), 2.0, 5.0), cucitura(q, [(13, 160.4), (28, 163), (44.6, 159.2)], "filo", 5.0)
    k = q.forma((29, 110), (36, 107.4), (44, 111), (48, 120), (46, 130), (39, 138), (29, 140.6), (19, 138), (12, 130), (10.6, 120), (14.6, 111), (22, 107.6))
    q.ombra_di(k, -1.4, 2.4, 1.2, 2.4)
    s, n = q.luce(q.gonfia(k, 14, 14, 1.2), giro=0.4)
    rosso_ = campana(np.hypot((x - 17) / 11, (y - 128) / 12))          # la guancia che ha guardato il sole
    q.posa(k, "pesca", 1.0 + 6.0 * s - 2.6 * rosso_), q.tocca(0.25 * nd_grana(np.random.default_rng(905), q), "pesca")
    q.tratto([(20, 110), (15.4, 119), (16, 130), (20, 138)], 1.3, "pesca", 0.8, su="pesca", sfila=(0.2, 0.5))
    # il morso
    b_ = np.zeros_like(k)
    for i in range(9):          # i denti, uno per uno
        a = i * 2 * pi / 9 + 0.2
        b_ |= q.tondo(34 + 7.4 * cos(a), 120.6 + 8.2 * sin(a), 4.2)
    b_ = (b_ | q.tondo(34, 120.6, 8)) & k
    d = np.hypot((x - 34.4) / 0.92, y - 121.4)
    q.posa(b_, "oro", 5.4 - 1.5 * np.clip((117 - y) / 6, 0, 1) - 0.7 * np.clip((30 - x) / 6, 0, 1))
    raggi = 7.4 + 1.5 * np.sin(np.arctan2(y - 121.4, x - 34.4) * 11)
    q.posa(b_ & (d < raggi), "pesca", 2.6 - 0.24 * (raggi - d)), q.posa(b_ & (d < raggi) & (d > raggi - 1.2), "pesca", 4.2)
    q.posa(q.tondo(34.6, 121.6, 4.8, 5.8, 0.2), "rosso", 0.8)
    noc = q.tondo(34.8, 121.4, 3.7, 4.7, 0.2)
    q.posa(noc, "cuoio", 3.6 + 0.5 * (x - 34.8) - 0.4 * (y - 121)), q.tocca(-1.6, "cuoio", noc & (np.mod(x * 1.3 + 1.2 * np.sin(y * 1.6), 2.2) < 0.8))
    q.posa(b_ & ~np.roll(b_, 3, 0), "pesca", 1.4)
    q.posa(q.tondo(42, 128, 1.0, 1.5, 0.4) & b_, "bianco", 6.4)
    # le dita: quattro di là, il pollice di qua
    for i, pt in enumerate(([(47, 145), (53.4, 134), (47.4, 124.4)], [(46, 148), (51.4, 140), (43.6, 131.6)], [(43, 151), (47, 146), (38.6, 138)], [(36, 153), (39.6, 150.6), (32, 143.4)])):
        dito(q, p, pt, 7.8 - 0.4 * i, -0.7, unghia=1)
    dito(q, p, [(15, 154), (9.4, 144), (16.4, 132.4)], 9.6, -0.6, unghia=1)


@luogo("maggie")
def _(q):          # il pescheto alle sette: i filari, il camioncino sulla statale, il banco con le cassette
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "alba", 0.6 + 0.090 * y)
    q.tocca(1.6 * campana(np.hypot((x - 34) / 34, (y - 62) / 26)), "alba"), q.posa(q.tondo(34, 60, 8.4), "ambra", 5.2)
    for a0, a1, b, h in ((92, 150, 14, 1.6), (112, 168, 22, 2.0), (4, 30, 26, 1.4)):
        q.posa(q.tondo((a0 + a1) / 2, b, (a1 - a0) / 2, h), "alba", 5.4)
    q.posa(y > 66 - 4 * np.sin(x * 0.034 + 0.4) - 2.0 * np.sin(x * 0.09), "monte", 6.0), q.posa(y > 73 + 2 * np.sin(x * 0.05 + 2), "monte", 4.4)
    # la terra pettinata fra i filari
    fx, oriz = 86.0, 78.0
    v = np.clip(y - oriz, 0.01, None)
    q.posa(y > oriz, "prato", 3.4)
    s_ = np.mod((x - fx) / v * 1.2, 1.0)
    q.posa((y > oriz) & (s_ > 0.34) & (s_ < 0.66), "legno", 4.0 + 1.2 * np.sin(y * 1.9))
    r = np.random.default_rng(906)
    def pesco(a, b, h):
        q.posa(q.tondo(a, b + h * 0.02, h * 0.52, h * 0.09), "siepe", 0.6)
        for d in (-1, 1):
            q.tratto([(a, b), (a + d * 0.5, b - h * 0.26), (a + d * h * 0.24, b - h * 0.56)], max(1.0, h * 0.09), "muro", 2.0 + 0.8 * d)
        for i in range(17):
            g = r.uniform(0, 2 * pi)
            l = r.uniform(0, 0.36) * h
            c0, c1, w = a + l * 1.12 * cos(g), b - h * 0.66 + l * 0.72 * sin(g), h * r.uniform(0.11, 0.18)
            q.posa(q.tondo(c0, c1, w, w * 0.86), "siepe", 2.6 + 0.34 * (x - c0) / max(1, w) * 2 - 0.9 * (y - c1) / max(1, w) - 0.05 * (c1 - b + h * 0.66) * 3)
        for i in range(int(h * 0.42)):
            g, l = r.uniform(0, 2 * pi), r.uniform(0.1, 0.42) * h
            c0, c1, w = a + l * 1.1 * cos(g), b - h * 0.64 + l * 0.7 * sin(g), max(0.7, h * 0.034)
            q.posa(q.tondo(c0, c1, w), "arancio", 3.6), q.posa(q.tondo(c0 + w * 0.3, c1 - w * 0.3, w * 0.5), "arancio", 5.8)
    for d in (9, 6.2, 4.4, 3.1, 2.2, 1.55, 1.05):          # dal più lontano
        for lato in (-1, 1):
            for k_ in (1, 2, 3):
                a, b, h = fx + lato * (k_ * 100 - 34) / d * 0.62, oriz + 40 / d, 66 / d
                if -20 < a < 188 and not (lato < 0 and d < 2.0):
                    pesco(a, b, h)
    # la statale, e il camioncino che porta via il raccolto
    st = (y > 97 + 0.05 * x) & (y < 113 + 0.05 * x) & (x < 90)
    q.posa(st, "acciaio", 2.4 + 0.03 * (y - 97)), q.posa(st & (np.abs(y - 105 - 0.05 * x) < 0.6) & (np.mod(x, 11) < 6), "ambra", 4.6), q.posa((np.abs(y - 97.4 - 0.05 * x) < 0.6) & (x < 90), "crema", 5.0), q.posa((y >= 113 + 0.05 * x) & (y < 118 + 0.05 * x) & (x < 90), "legno", 5.4)
    a, b = 6, 102.6
    q.posa(q.tondo(a + 17, b + 0.6, 18, 1.6), "buio", 0.6)
    q.posa(q.forma((a, b - 9), (a + 16, b - 9), (a + 16, b - 1), (a, b - 1), dritta=True), "turchese", 2.0 + 0.10 * (b - y)), q.posa(q.forma((a + 15, b - 1), (a + 15, b - 15), (a + 24, b - 15), (a + 27, b - 9), (a + 34, b - 8), (a + 35, b - 1), dritta=True), "turchese", 2.4 + 0.10 * (b - y)), q.posa(q.forma((a + 17, b - 9.4), (a + 17, b - 13.4), (a + 23, b - 13.4), (a + 25, b - 9.4), dritta=True), "giorno", 6.4)
    for i in range(5):
        q.posa(q.tondo(a + 2.4 + i * 2.9, b - 10, 1.9), "arancio", 3.4 + (i % 3))
    for c0 in (a + 6, a + 28):
        q.posa(q.tondo(c0, b - 0.6, 3.2), "buio", 0.4), q.posa(q.tondo(c0, b - 0.6, 1.3), "acciaio", 5.4)
    # il banco
    def asse(x0, y0, x1, y1, t):
        k = rett(q, x0, y0, x1, y1)
        q.ombra_di(k, -1.6, 2, 1.2, 1.4), q.posa(k, "legno", t + 0.45 * np.sin(y * 1.7 + 0.8 * np.sin(x * 0.22)) + 0.012 * (x - x0)), q.posa(k & (y < y0 + 1), "legno", t + 2.4), q.posa(k & (y > y1 - 0.9), "legno", t - 2.0)
    asse(124, 58, 127.6, 168, 3.0), asse(163, 58, 166.6, 168, 3.0)
    for i in range(7):          # la tenda a righe
        k = q.forma((121 + i * 7, 48), (128 + i * 7, 48), (128 + i * 7, 60), (124.5 + i * 7, 63), (121 + i * 7, 60), dritta=True)
        q.posa(k, "crema" if i % 2 else "arancio", (6.0 if i % 2 else 3.4) - 0.06 * (y - 48))
    ins = rett(q, 122, 66, 168, 78)
    q.ombra_di(ins, -1.4, 1.8, 1.0, 1.4), q.posa(ins, "crema", 5.6), q.posa(ins & ~rett(q, 123, 67, 168, 77), "legno", 2.6), q.posa(scritta(q, "PEACHES", 146.5, 68), "fuoco", 2.6)
    for j, (b0, n) in enumerate(((92, 6), (114, 6), (138, 6))):
        for i in range(n * 2):
            a, b = 126 + (i % n) * 7.4 + (3.6 if i >= n else 0), b0 - (4.6 if i >= n else 0) + 0.9 * np.sin(i * 2.4)
            q.posa(q.tondo(a, b, 4.0, 3.8), "arancio", 3.6 + 0.42 * (x - a) - 0.42 * (y - b)), q.posa(q.tondo(a - 1.6, b + 0.8, 1.8, 2.2), "fuoco", 3.8), q.posa(q.tondo(a + 1.4, b - 1.4, 0.8), "ambra", 5.0)
        asse(121, b0 + 1, 169, b0 + 7, 4.4), asse(121, b0 + 7.6, 169, b0 + 12.4, 3.6)
        for a in (126, 163):
            q.posa(q.tondo(a, b0 + 4, 0.8) | q.tondo(a, b0 + 10, 0.8), "buio", 1.0)


# ---- Sunny

def sunny_dietro(q, p):
    q.posa(q.forma((58, 40), (47, 54), (43, 72), (43, 90), (48, 101), (58, 104), (66, 90), (106, 88), (114, 100), (123, 98), (129, 86), (129, 68), (122, 50), (112, 38)), "capelli", 1.0)
    L = np.clip(fascia(q, [(40, 70), (52, 66), (62, 70)], 4) + fascia(q, [(112, 66), (130, 70)], 4), 0, 1)
    q.chioma([[(58, 46), (48, 62), (47, 82), (43, 98)], [(62, 48), (55, 66), (55, 86), (52, 103)], [(64, 52), (60, 70), (61, 86), (60, 101)]], 13, 5.4, "capelli", 2.6, seme=911, lustro=L, forza=2.6, disordine=1.3, riga=0.8), q.chioma([[(112, 46), (120, 62), (119, 80), (115, 99)], [(116, 44), (126, 62), (125, 80), (129, 94)]], 9, 5.0, "capelli", 3.6, seme=912, lustro=L, forza=2.6, disordine=1.3, riga=0.8)


def zinco_sunny(q, p, u):
    """Il naso si spella da maggio a ottobre; la striscia di zinco è arrivata quando il danno era fatto."""
    x, y = q.x, q.y
    r = np.random.default_rng(910)
    grana = np.kron(r.random((H, W)).astype(np.float32), np.ones((K, K), np.float32))
    k = q.viso & (q.m == q.nomi.index("pelle")) & (campana(np.hypot((x - 94.6) / 7.6, (y - 96) / 4.2)) + 0.75 * campana(np.hypot((x - 91) / 3.4, (y - 80) / 4.4)) > 0.50 + 0.42 * grana)          # la pelle nuova, rosa, a chiazze
    q.posa(k, "nuova", q.t - 0.2)
    z = q.forma((77.4, 91.4), (81, 88.4), (86, 86.4), (90.4, 83.4), (95.6, 82.6), (99.6, 85.6), (104.6, 87.6), (107, 90.4), (102.4, 91.2), (98.6, 92.8), (93, 92.0), (88, 93.2), (82.6, 92.4), (79, 93.6))
    lum = np.clip(q.t - p["buio"], 0, 7)
    q.tocca(-0.9 * np.minimum(1, sfuma(z, 0.7)), ("pelle", "nuova"), ~z)
    q.posa(z, "bianco", 2.6 + 0.66 * lum + 0.5 * np.sin(x * 0.9 + 1.2 * np.sin(y * 1.1))), q.tocca(-0.8, "bianco", z & (np.mod(y - 0.16 * x, 2.8) < 0.7))
    for a, b in ((75, 93.6), (73, 92), (108.6, 91.6)):          # dove il dito è scappato
        q.posa(q.tondo(a, b, 1.2, 0.7), "bianco", 4.6)
    if u in ("serio", "parla", "chiusi"):
        solco(q, [(76.6, 101), (74, 105), (75, 109.6)], 1.5, 1.2), solco(q, [(106.4, 100), (109, 104), (108, 108.6)], 1.5, 1.2)


def sunny_davanti(q, p):
    x, y = q.x, q.y
    L = np.clip(fascia(q, [(46, 66), (54, 44), (74, 29), (102, 29), (120, 44), (127, 64)], 3.4), 0, 1)
    m = q.forma((80, 20), (66, 23), (54, 31), (47, 45), (44, 62), (44, 80), (48, 93), (54, 96), (57.6, 88), (59, 74), (62, 62), (67, 52), (73, 45), (79, 41), (88, 43), (98, 47.6), (107, 55), (112.6, 66), (115.6, 80), (118, 92), (124, 90), (127.6, 78), (127, 62), (123, 46), (115, 32), (103, 23), (92, 19.4))
    ombra_capelli(q, m, 2.4), q.posa(m, "capelli", 0.8)
    q.chioma([[(80, 21), (62, 30), (51, 48), (50, 70), (45, 90)], [(80, 27), (68, 37), (57, 52), (55, 72), (51, 94)], [(80, 36), (72, 44), (64, 55), (60, 70), (57, 89)]], 17, 5.2, "capelli", 1.8, seme=913, lustro=L, forza=2.4, disordine=1.8, riga=1.0, punta=0.5, radice=0.15)
    q.chioma([[(81, 21), (104, 25), (119, 42), (123, 64), (125, 86)], [(81, 27), (99, 33), (113, 48), (118, 68), (121, 90)], [(81, 36), (93, 42), (105, 51), (113, 66), (117, 86)]], 17, 5.2, "capelli", 2.6, seme=914, lustro=L, forza=2.4, disordine=1.8, riga=1.0, punta=0.5, radice=0.15)
    # il sale li divide in corde, e ogni corda va dove vuole
    for i, (pt, w, t) in enumerate((([(76, 27), (62, 38), (55, 53), (58, 68), (51, 82), (55, 95)], 5.0, 4.4), ([(72, 23), (54, 33), (45, 50), (48, 68), (39, 82), (34, 86)], 5.0, 3.6), ([(66, 27), (50, 36), (40, 49), (42, 62), (35, 70)], 4.4, 4.2), ([(78, 34), (69, 45), (61, 57), (62, 70), (57, 80)], 4.0, 5.6), ([(88, 26), (104, 35), (114, 50), (113, 66), (120, 79), (117, 94)], 5.0, 5.2), ([(92, 22), (112, 31), (125, 49), (123, 66), (132, 79), (138, 82)], 5.0, 4.6), ([(100, 23), (118, 33), (130, 48), (129, 59), (136, 66)], 4.2, 5.4), ([(86, 32), (99, 41), (110, 53), (110, 64), (115, 76)], 3.8, 6.2), ([(82, 32), (86, 42), (96, 50), (103, 53), (106, 62)], 4.4, 5.6), ([(83, 30), (92, 41), (104, 46), (111, 55)], 3.0, 6.8), ([(78, 32), (74, 43), (66, 50), (66, 60)], 3.4, 5.0), ([(80, 24), (74, 16), (64, 13)], 3.4, 4.0), ([(90, 22), (98, 15), (108, 15)], 3.4, 5.0), ([(62, 28), (50, 24), (42, 27)], 3.4, 3.6), ([(110, 27), (122, 27), (129, 33)], 3.4, 4.8))):
        q.ombra_di(q.forma(*pt, *[(a + 1.6, b) for a, b in pt[::-1]]), -1.0, 2.0, 0.8, 1.7, ("pelle", "peli", "bianco", "capelli"))
        q.ciocca(pt, w, "capelli", t, rilievo=2.8, lustro=L, forza=1.0, punta=0.75, radice=0.2, riga=1.0, bordo=2.0, seme=915 + i)
    q.tratto([(80.6, 40), (79.4, 31), (80.6, 21)], 1.6, "capelli", 0.4, su="capelli", sfila=(0.1, 0.5))
    r = np.random.default_rng(916)
    for _ in range(26):          # polvere di schiuma fra i capelli
        a, b = r.uniform(46, 126), r.uniform(20, 92)
        q.posa((q.m == q.nomi.index("capelli")) & q.tondo(a, b, r.uniform(0.5, 1.0)), "bianco", r.uniform(5.0, 7.0))


PALMA = """...##...##...
.#####.#####.
##..#####..##
#..#######..#
..##.###.##..
.##..###..##.
.#...##....#.
.....##......
.....##......
....##.......
....##.......
....##.......
...###......."""


def palmette(q, mat, seme):
    """La stampa: palme crema, disegnate a pixel perché a dodici pixel un ramo non si può sbagliare."""
    s = np.array([[k == "#" for k in r] for r in PALMA.split("\n")])
    r = np.random.default_rng(seme)
    m, lum = q.m == q.nomi.index(mat), np.clip(q.t, 0, 7)
    for i in range(-1, 11):
        for j in range(4):
            a, b = int(i * 18 + (j % 2) * 9 + r.integers(-1, 2)), int(122 + j * 14 + r.integers(-1, 2))
            d = s[:, ::-1] if r.random() < 0.5 else s
            for y, x in zip(*np.nonzero(d)):
                if 0 <= a + x < W and 0 <= b + y < H:
                    z = np.s_[(b + y) * K : (b + y + 1) * K, (a + x) * K : (a + x + 1) * K]
                    k = m[z]
                    q.m[z][k], q.t[z][k] = q.nomi.index("palme"), 1.0 + lum[z][k] * 0.90


def camicia_sunny(q, p):
    """Verde bottiglia con le palme, aperta sulla maglietta; la collanina di conchiglie, e la polvere del pezzo di ieri."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 0.6, 4.8, pieghe=pieghe_camicia(), larga=p.get("larga", 0))
    s_ = q.nomi.index("stoffa")
    mg = q.forma((60, 122), (111, 121), (112, 140), (108, 176), (68, 176), (64, 142), dritta=True)
    q.posa(mg, "maglia", 4.8 + 0.035 * (x - 86) - 1.3 * campana((x - 78 - (y - 150) * 0.24) / 1.8) - 1.1 * campana((x - 98 + (y - 150) * 0.2) / 1.6) - 0.8 * campana((x - 88) / 1.4) * (y > 150))
    pelle_da(q, (58, 108), (62, 130), (71, 141), (88, 146.4), (102, 141), (108.5, 129), (112, 108))
    pt = [(61.6, 128), (71, 141.4), (88, 147), (102.4, 141.2), (109, 128)]
    q.tratto(pt, 3.0, "maglia", 3.4), q.tratto([(a, b - 0.6) for a, b in pt], 1.5, "maglia", 6.2)
    for s, cx in ((-1, 62), (1, 109)):          # i davanti, e il colletto largo da spiaggia
        pezza(q, "stoffa", 1.0 + 0.8 * (s > 0), 4.2, (cx + s * 1, 121), (cx + s * 9, 125), (cx + s * 20, 140), (cx + s * 13, 156), (cx - s * 2, 149), (cx - s * 5, 178), (cx + s * 8, 178), (cx + s * 12, 156), (cx - s * 6, 151), (cx - s * 4, 136), raggio=2.4, alto=2.2, ombra=0)
        pezza(q, "bavero", 1.2 + 0.8 * (s > 0), 4.4, (cx + s * 1, 120), (cx + s * 9, 125), (cx + s * 20, 139), (cx + s * 12, 155), (cx - s * 7, 150), (cx - s * 3, 134), raggio=2.6, alto=2.4, orlo=1.0, ombra=2.2)
        q.tratto([(cx + s * 9, 125.4), (cx + s * 19.6, 139), (cx + s * 11.8, 154.4), (cx - s * 6.4, 149.6)], 1.1, "bavero", 0.4 if s < 0 else 5.4, sfila=(0.1, 0.2))
    from pennello import curva
    c_ = curva([(63, 122), (71, 134), (87.6, 140), (102, 134), (108.6, 121)], False, 20)          # le conchiglie, bucate a mano
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c_, axis=0), axis=1))])
    for i, d in enumerate(np.arange(1.2, s[-1], 2.9)):
        a, b = np.interp(d, s, c_[:, 0]), np.interp(d, s, c_[:, 1])
        k = q.tondo(a, b, 1.5, 2.3, (a - 87) * -0.02)
        q.ombra_di(k, -0.5, 1.4, 0.5, 1.6), q.posa(k, "bianco", 4.0 + 1.6 * (a > 84) + 0.6 * (i % 2)), q.posa(q.tondo(a + 0.3, b - 0.9, 0.8, 0.9), "bianco", 7.0)
    k = q.forma((85, 141), (90.6, 140.8), (91.6, 146), (88, 150.6), (84.2, 146.2))          # e una più grande
    q.ombra_di(k, -0.8, 1.6, 0.6, 1.8), q.posa(k, "nuova", 7.4), q.tocca(-2.0, "nuova", k & (np.mod(np.arctan2(x - 88, 153 - y) * 9, 1.6) < 0.6))
    q.tocca(1.0 * campana(np.hypot((x - 134) / 12, (y - 146) / 7)), "stoffa")
    return m


def pialla_sunny(q, p):
    """La pialla, appoggiata alla spalla come altri portano il fucile, con l'ultimo ricciolo ancora in bocca."""
    x, y = q.x, q.y
    palmette(q, "stoffa", 917), palmette(q, "bavero", 918)
    r = np.random.default_rng(919)
    for _ in range(80):          # la schiuma, dappertutto
        a, b = int(r.uniform(90, 168) if r.random() < 0.7 else r.uniform(0, 168)), int(r.uniform(128, 164))
        if q.nomi[q.m[b * K + 2, a * K + 2]] in ("stoffa", "bavero", "palme"):
            q.posa(rettangolo(q, a, b, a + 1, b + 1), "bianco", r.uniform(5.0, 7.0))
    ox, oy, g = 9.0, 147.0, -0.30
    e, f = (cos(g), sin(g)), (sin(g), -cos(g))          # lungo la suola, e in su
    P = lambda u, v: (ox + u * e[0] + v * f[0], oy + u * e[1] + v * f[1])
    U, V = (x - ox) * e[0] + (y - oy) * e[1], (x - ox) * f[0] + (y - oy) * f[1]
    # il ferro, dietro alla fiancata
    fe = q.forma(P(24, 5), P(28, 5), P(18.4, 27), P(13.6, 25.6), dritta=True)
    # il ricciolo di schiuma
    pt = [P(29, 6), P(30, 14), P(27, 23), P(29, 32), P(36, 36), P(42, 32), P(41, 25.6), P(35.6, 25), P(34.4, 29.4), P(37.4, 30.6)]
    q.ombra_di(q.forma(*pt[:7]), -1.4, 2.2, 1.2, 1.6)
    fin, k, u, t, _ = q.nastro(pt, lambda s: 4.1 - 1.9 * s)
    q.m[fin][k] = q.nomi.index("bianco")
    q.t[fin][k] = (5.2 + 1.9 * u + 1.0 * np.sin(t * 24) - 2.0 * (np.abs(u) > 0.84))[k]
    # la manopola davanti
    for v, w, t_ in ((8, 2.6, 2.0), (11, 2.0, 2.4)):
        k = q.tondo(*P(46, v), w, 2.6, g)
        q.posa(k, "legno", t_)
    k = q.tondo(*P(46, 16), 5.2, 4.8, g)
    q.ombra_di(k, -0.8, 1.8, 0.8, 1.6), q.posa(k, "legno", 2.8 + 0.42 * (x - P(46, 16)[0]) - 0.46 * (y - P(46, 16)[1])), q.posa(q.tondo(P(46, 16)[0] + 1.4, P(46, 16)[1] - 2.0, 1.3, 0.9), "legno", 6.6)
    # l'impugnatura
    im = q.forma(P(3, 5), P(14, 5), P(13.4, 11), P(10.6, 16), P(11, 21), P(13, 25), P(9, 27.4), P(3.6, 25), P(3.4, 18), P(5.4, 11.6))
    q.ombra_di(im, -0.8, 1.8, 0.8, 1.6), stoffa(q, im, "legno", q.gonfia(im, 4, 4, 0.7), 1.0, 4.8, lucido=1.4)
    q.ombra_di(fe, -0.8, 1.2, 0.7, 1.4), q.posa(fe, "metallo", 3.8 + 0.12 * (V - 15)), q.posa(fe & (V > 19), "metallo", 5.4), q.posa(q.tondo(*P(20.4, 18), 1.5), "oro", 4.4)
    # il corpo, con la fiancata lucida che sale a gobba
    co = q.forma(P(-5, 0), P(52, 0), P(53, 3), P(52, 5.4), P(44, 5.8), P(39, 8.4), P(33, 13.6), P(25, 14.2), P(19, 9.6), P(13, 6.2), P(-4, 5.6), P(-6, 3)) & (V > 0)
    q.ombra_di(co, -0.6, 2.8, 1.2, 2.8), q.posa(co, "metallo", 1.8 + 0.20 * V + 0.018 * U), q.posa(co & ~np.roll(co, K, 0), "metallo", 6.0), q.posa(co & (V < 1.4), "metallo", 5.4), q.posa(co & (V > 1.4) & (V < 2.4), "metallo", 1.0), q.tocca(1.6 * campana((U - 0.9 * V - 27) / 1.6), "metallo", co)
    r = np.random.default_rng(921)
    for _ in range(12):
        a, b = P(r.uniform(16, 52), r.uniform(-2, 7))
        q.posa(q.tondo(a, b, r.uniform(0.6, 1.2)), "bianco", r.uniform(6.0, 7.0))
    # la mano sull'impugnatura: il polso viene su da sotto, fuori dalla manica
    palmo(q, p, (-4, 176), (-6, 160), (-5, 142), P(-9, 22), P(-3, 27), P(3, 25), P(4, 14), P(3, 6), (12, 150), (12, 160), (12, 176), raggio=8, alto=7, tono=-0.6)
    for i, (a0, a1) in enumerate(((22.4, 21.4), (17, 16), (11.6, 10.8), (6.6, 6.4))):
        dito(q, p, [P(-6, a0 - 1), P(4, a0 + 1.2), P(13.4 - 0.8 * (i == 3), a1)], 6.4 - 0.7 * (i == 3), -0.5 + 0.1 * i, unghia=1)
    dito(q, p, [P(-7, 24), P(1, 30.6), P(10, 28.8)], 7.4, -0.2, unghia=1)


@luogo("sunny")
def _(q):          # il capanno: la porta aperta sull'onda giusta, la tavola gialla in piedi, la luce al neon radente
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "legno", 2.6 + 0.4 * np.sin(np.floor(x / 11) * 2.4) + 0.25 * np.sin(y * 0.5 + 2.0 * np.sin(x * 0.7))), q.posa(np.mod(x, 11) < 0.9, "legno", 0.4), q.posa((np.mod(x, 11) > 0.9) & (np.mod(x, 11) < 1.7), "legno", 4.6)
    r = np.random.default_rng(922)
    for _ in range(16):
        q.posa(q.tondo(r.uniform(54, 168), r.uniform(4, 130), 1.4, 0.9), "legno", 0.8)
    # la porta
    q.posa(rett(q, -2, 14, 54, 168), "legno", 5.4), q.posa(rett(q, -2, 14, 54, 15.2) | rett(q, 53, 14, 54, 168), "legno", 7.0)
    v = rett(q, -2, 18, 50, 168)
    q.posa(v, "giorno", 1.0 + 0.105 * (y - 18))
    for a, b, l in ((14, 30, 12), (40, 40, 10), (4, 46, 9)):
        q.posa(v & (q.tondo(a, b, l, 1.8) | q.tondo(a + 3, b - 2, l * 0.5, 2.4)), "giorno", 7.8)
    q.posa(v & (y > 58), "turchese", 0.8 + 0.02 * (y - 58)), q.posa(v & (y > 58) & (y < 59), "turchese", 0.0)
    for _ in range(26):
        a, b = r.uniform(-4, 50), r.uniform(60, 74)
        q.posa(v & rett(q, a, b, a + r.uniform(2, 6), b + 0.8), "turchese", 2.6)
    # l'onda: la parete, il labbro che cade, il tubo, la schiuma
    par = q.forma((-6, 78), (4, 70), (14, 63.6), (24, 60), (33, 60.6), (39, 65), (41, 71), (46, 78), (56, 82), (56, 108), (-6, 108)) & v
    q.posa(par, "turchese", 1.3 + 2.5 * np.clip((y - 62) / 34, 0, 1) * np.clip((40 - x) / 26, 0.2, 1) + 0.35 * np.sin((y - 0.5 * x) * 0.9))
    tubo = q.forma((22, 72), (30, 68.6), (36, 71), (38, 79), (35, 88), (27, 92), (20, 88), (18, 79)) & v
    q.posa(tubo, "turchese", 0.2 + 0.13 * (35 - x)), q.tocca(0.7 * np.sign(np.sin(np.hypot(x - 32, (y - 79) * 1.1) * 1.5)), "turchese", tubo)
    lab = q.forma((8, 66), (20, 59.6), (31, 58.6), (39, 62), (43, 70), (43, 80), (39.6, 87), (38, 78), (35.6, 70.6), (29, 66.6), (19, 68)) & v
    q.posa(lab, "turchese", 3.4 + 0.05 * (x - 20)), q.posa(lab & ~np.roll(lab, round(1.2 * K), 0), "acciaio", 6.8)
    for _ in range(80):          # gli spruzzi e il ribollire
        a = r.uniform(30, 54)
        b, w = 90 + r.normal(0, 5) + 0.1 * (a - 40), r.uniform(1.0, 3.4)
        q.posa(v & q.tondo(a, b, w, w * 0.8), "acciaio", 5.6 + 0.5 * (x - a) / w - 0.4 * (y - b) / w)
    for _ in range(26):
        a = r.uniform(10, 44)
        q.posa(v & q.tondo(a, 59 - r.uniform(0, 6) * (0.4 + a / 60), r.uniform(0.4, 1.0)), "acciaio", 6.6)
    q.posa(v & (y > 97 + 1.2 * np.sin(x * 0.3)), "acciaio", 6.4), q.posa(v & (y > 100 + 1.4 * np.sin(x * 0.24 + 1)), "ambra", 5.0 - 0.03 * (y - 100))
    # la tavola: gialla, con la sua anima di legno
    t = q.forma((145, -6), (153, 8), (158.6, 32), (160.4, 66), (158.6, 104), (152, 140), (138, 140), (131.6, 104), (129.6, 66), (131.4, 32), (137, 8))
    q.ombra_di(t, -4, 3, 2.2, 2.0), q.posa(t, "ambra", 3.6 + 0.045 * (x - 130) - 1.8 * np.clip((133.6 - x) / 3, 0, 1)), q.posa(t & (np.abs(x - 145 + 0.0) < 0.9), "legno", 2.0), q.posa(t & (x > 150) & (x < 152.4) & (y < 120), "ambra", 5.2)
    q.posa(t & ((np.abs(y - 100) < 2.4) | (np.abs(y - 107) < 1.2)), "fuoco", 2.6), q.posa(t & (q.tondo(145, 52, 8.4)), "fuoco", 3.0 + 0.06 * (x - 145)), q.posa(t & q.tondo(145, 52, 6.4), "ambra", 5.2), q.posa(q.tondo(145, 53.4, 3.6) & (y < 53.4), "fuoco", 3.4), q.posa(rett(q, 139.6, 53.4, 150.4, 54.6) | rett(q, 141, 55.8, 149, 56.8), "turchese", 1.8)
    # il neon, radente: è così che si vedono le gobbe
    q.posa(rett(q, 62, 7, 122, 11), "acciaio", 4.4), neon(q, rett(q, 64, 9, 120, 11.6), "acciaio", 7.0, 5, 1.6, ("legno", "ambra"))
    # le sagome di compensato appese, la polvere sul banco
    q.posa(rett(q, 56, 128, 168, 168), "legno", 4.4), q.posa(rett(q, 56, 128, 168, 130), "legno", 7.4)
    for _ in range(90):
        a, b = r.uniform(56, 168), 128 - abs(r.normal(0, 2.4))
        q.posa(q.tondo(a, b, r.uniform(0.6, 2.0), r.uniform(0.5, 1.0)), "acciaio", r.uniform(5.6, 7.0))


# ---- Stubby

def stubby_dietro(q, p):
    q.posa(q.forma((52, 44), (47, 58), (48, 78), (52, 89), (60, 90), (63, 50)), "capelli", 0.9)
    for i, (pt, w) in enumerate((([(54, 60), (46, 62), (39, 58)], 4.4), ([(54, 66), (45, 70), (37, 69)], 4.6), ([(54, 72), (46, 78), (40, 80)], 3.8), ([(118, 58), (125, 60), (130, 57)], 3.6))):          # come li ha lasciati il cuscino
        q.ciocca(pt, w, "capelli", 2.0, rilievo=2.0, punta=0.8, radice=0.1, riga=0.7, seme=i)


def sonno_stubby(q, p, u):
    """Il sole fino alla visiera, il naso cotto, e la cucitura del cuscino stampata sulla guancia."""
    x, y = q.x, q.y
    pelle_ = q.nomi.index("pelle")
    r = np.random.default_rng(931)
    grana = np.kron(r.random((H, W)).astype(np.float32), np.ones((K, K), np.float32))
    naso_ = 1.25 * campana(np.hypot((x - 94) / 8.4, (y - 94) / 6.4)) + 0.9 * campana(np.hypot((x - 90.6) / 4, (y - 84) / 7))
    k = q.viso & (q.m == pelle_) & (naso_ > 0.42 + 0.5 * grana)
    q.posa(k, "cotta", q.t - 0.2)
    q.posa(q.tondo(97, 91.6, 1.7, 1.1, -0.5), "cotta", p["chiaro"] + 1.0)
    riga = 57.0 + 0.0040 * (x - 87) ** 2
    k = q.viso & (y < riga) & (q.m == pelle_)
    q.posa(k, "fronte", q.t + 0.6), q.tocca(-0.8 * campana((y - riga) / 0.9), "pelle", q.viso)
    for pt, w, f in (([(59.6, 84), (65, 91), (67.4, 99), (66, 108)], 1.9, 2.6), ([(64, 85.6), (69.4, 92), (71.6, 99), (71, 105)], 1.6, 2.1), ([(66, 97), (71, 96), (75, 93.4)], 1.3, 1.5)):
        solco(q, pt, w, f)
    if u in ("serio", "parla", "chiusi"):          # contento di tutto, ma con calma
        solco(q, [(76.6, 100), (72.6, 104), (73, 110)], 2.0, 2.0), solco(q, [(106, 99), (110, 103), (109.4, 109)], 2.0, 2.0)
        for a in (68, 111.6):
            q.tocca(1.2 * campana(np.hypot((x - a) / 4.4, (y - 97) / 4)), ("pelle", "cotta"), q.viso)
    for a, b, l in ((74, 85.0, 8), (103.4, 84.4, 7)):          # le borse di chi si è alzato adesso
        solco(q, [(a - l, b - 1.6), (a - 1, b + 1.8), (a + l, b - 0.6)], 1.6, 1.7)


def stubby_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 932, 84, 2.0, 3.2)
    for i, (pt, w) in enumerate((([(70, 44), (66, 52), (69, 59)], 5.0), ([(76, 44), (75, 53), (80, 60)], 5.4), ([(82, 44), (83, 52), (89, 56.6)], 4.8), ([(65, 45), (60, 53), (61, 61)], 4.4), ([(104, 44), (108, 51), (107, 57)], 4.0))):
        q.ombra_di(q.forma(*pt, *[(a + 2, b) for a, b in pt[::-1]]), -0.8, 1.8, 0.7, 1.4, ("fronte", "pelle"))
        q.ciocca(pt, w, "capelli", 2.6 + 0.2 * i, rilievo=2.2, punta=0.8, radice=0.1, riga=0.8, seme=i)
    # il berretto da benzinaio, spinto indietro e un po' di traverso
    g = -0.085
    R = lambda *pt: [(87 + (a - 87) * cos(g) - (b - 42) * sin(g), 42 + (a - 87) * sin(g) + (b - 42) * cos(g)) for a, b in pt]
    yr = 42 + -(x - 87) * sin(g) + (y - 42) * cos(g)
    xr = 87 + (x - 87) * cos(g) + (y - 42) * sin(g)
    c_ = q.forma(*R((49, 40), (40, 31), (41, 20), (53, 10), (70, 5.4), (88, 4), (107, 6), (123, 11.6), (133, 22), (133, 32), (124, 40), (106, 35), (87, 33.4), (68, 35)))
    z = q.gonfia(c_, 17, 14, 1.8)
    for a, b, d, e, h in ((57, 28, 1.9, 7, 0.7), (72, 25, 1.9, 7, 0.3), (103, 25, 1.9, 7, -0.3), (118, 28, 1.9, 7, -0.7), (87, 11, 18, 1.6, 0.0)):
        z += 1.5 * campana(np.hypot(((xr - a) * cos(h) + (yr - b) * sin(h)) / d, ((yr - b) * cos(h) - (xr - a) * sin(h)) / e))
    stoffa(q, c_, "blu", z, 0.8, 4.8, giro=0.3), q.tratto(R((43, 24), (55, 14.6), (72, 10), (90, 9), (109, 11), (130, 20.6)), 1.0, "blu", 1.0, su="blu")
    f = q.forma(*R((48, 38), (66, 32), (87, 30), (108, 32), (126, 38), (125, 49), (108, 43.6), (87, 41.6), (66, 43.6), (50, 49)))
    q.ombra_di(f, -0.8, -1.6, 0.8, 1.5, "blu"), stoffa(q, f, "blu", q.gonfia(f, 4, 4, 0.8), 0.6, 3.6)
    v = q.forma(*R((52, 50.6), (60, 43), (73, 39), (88, 37.8), (103, 39), (115, 43), (123.4, 50.6), (114, 51), (101, 48.4), (88, 47.6), (74, 48.4), (61, 51.4)))
    ombra_capelli(q, v, 2.4), q.ombra_di(v, -0.8, 2.4, 0.9, 2.0, ("capelli", "fronte", "blu"))
    stoffa(q, v, "nero", q.gonfia(v, 5, 5, 0.9), 0.4, 3.0, lucido=3.4, quanto=9, giro=0.3), q.tratto(R((64, 43.6), (78, 40.6), (94, 40.2), (109, 43)), 1.5, "bianco", 5.4, su="nero", sfila=(0.5, 0.5)), q.tratto(R((56, 50), (73, 47.4), (88, 46.6), (103, 47.4), (119, 50)), 0.9, "nero", 3.4, su="nero")
    q.tratto(R((50, 45), (67, 38.6), (87, 36.4), (107, 38.4), (124.4, 44.6)), 1.6, "oro", 3.4)
    for a in (53.4, 121.4):
        q.posa(q.tondo(*R((a, 43.6))[0], 1.8), "oro", 5.4)


def camicia_stubby(q, p):
    """Azzurra, della compagnia che l'ha licenziato due volte; e lo straccio, che non ha mai restituito."""
    x, y = q.x, q.y
    m = camicia_aperta(q, dict(p, maglietta=True, apre=152))
    t = pezza(q, "stoffa", 1.8, 4.0, (28, 156), (56, 154.6), (57, 178), (28, 178), orlo=0.6, ombra=1.4)
    # lo straccio: piegato in due, l'angolo che scappa davanti
    for k_, (s_, base_) in enumerate(((q.forma((121, 128), (134, 126.6), (147, 131), (157, 140), (163, 154), (165, 178), (150, 178), (138, 160), (126, 144)), 0.6), (q.forma((115, 130), (124, 126.4), (137, 128), (146, 133), (151, 143), (153, 155), (157, 167), (148, 164), (141, 170), (136, 162), (130, 164), (126, 152), (121, 142)), 1.4))):
        q.ombra_di(s_, -1.8, 2.4, 1.2, 2.8)
        z = q.gonfia(s_, 5, 4, 0.9)
        for a, b, d, e, h in ((130, 146, 1.7, 17, -0.30), (137, 149, 1.9, 19, -0.26), (144, 150, 1.7, 18, -0.22), (155, 156, 1.8, 18, -0.16), (133, 131, 12, 1.5, 0.25)):
            z += 2.1 * campana(np.hypot(((x - a) * cos(h) + (y - b) * sin(h)) / d, ((y - b) * cos(h) - (x - a) * sin(h)) / e))
        stoffa(q, s_, "arancio", z, base_, 5.0)
        lum = q.t.copy()
        bordo_ = s_ & (np.abs(q.gonfia(s_, 6, 1, 0.01) - 0.80) < 0.07) & (y > 134)          # la riga bianca lungo l'orlo, come quelli della lavanderia
        q.posa(bordo_, "bianco", 1.2 + lum * 0.85)
    macchia(q, 146, 143, 4.0, 2.0, "arancio", 933), macchia(q, 137, 139, 2.4, 1.5, "arancio", 934)
    return m


def termos_stubby(q, p):
    """Il termos: è caduto da tre furgoni e tiene ancora caldo fino al verde delle undici."""
    x, y = q.x, q.y
    scrivi(q, "GAS", 86, 36, "oro", 5.0)
    # il nome, cucito su bianco
    k = rettangolo(q, 91, 151, 133, 163)
    q.ombra_di(k, -1.0, 1.6, 0.7, 1.8), q.posa(k, "rosso", 1.6), q.posa(rettangolo(q, 92, 152, 132, 162), "bianco", 5.8 + 0.02 * (x - 112)), q.posa(rettangolo(q, 91, 151, 133, 152) & (np.mod(x, 2) < 1), "rosso", 4.0), scrivi(q, "STUBBY", 112.5, 157.5, "rosso", 2.0)
    cx = 25
    def cil(k, mat, t, forte, s=0.0):
        u = (x - cx) / 14.0
        q.posa(k, mat, t + forte * np.clip(1 - np.abs((u - 0.34) / 1.25) ** 1.5, 0, 1) + s - 0.9 * np.clip(-u - 0.7, 0, 1) * 3)
    dito(q, p, [(32, 150), (42.4, 145), (42.0, 135.6)], 8.0, -0.6, unghia=1)          # il pollice, che gira da dietro
    corpo = q.forma((11, 174), (11, 121), (14, 114.6), (18, 111.6), (32, 111.6), (36, 114.6), (39, 121), (39, 174), dritta=True)
    q.ombra_di(corpo, -2.2, 2.2, 1.4, 2.6), cil(corpo, "smaltato", 1.0, 4.4)
    q.tocca(0.45 * nd_grana(np.random.default_rng(935), q), "smaltato")
    for a, b, w, h_, e in ((31, 126, 5.0, 3.8, 0.4), (17, 122, 3.6, 3.0, -0.3), (33, 160, 4.0, 5.0, 0.2)):          # le ammaccature: buie sopra, chiare sotto
        d = np.hypot(((x - a) * cos(e) + (y - b) * sin(e)) / w, ((y - b) * cos(e) - (x - a) * sin(e)) / h_)
        q.tocca(2.6 * np.clip(1.1 - d, 0, 1) * np.clip(((y - b) / h_ - (x - a) / w * 0.4), -1, 1), "smaltato", corpo & (d < 1.1))
    q.tratto([(20, 150), (24, 144), (23, 139)], 1.1, "metallo", 4.6, su="smaltato", sfila=(0.3, 0.6)), q.tratto([(36, 134), (37.6, 141)], 1.2, "metallo", 5.0, su="smaltato", sfila=(0.4, 0.5))
    col = q.forma((14, 115), (15, 109), (35, 109), (36, 115), dritta=True)
    cil(col, "metallo", 0.8, 5.0), q.posa(col & (np.abs(y - 112.2) < 0.5), "metallo", 1.2)
    taz = q.forma((14.6, 110), (13.4, 92), (15.6, 88.6), (34.4, 88.6), (36.6, 92), (35.4, 110), dritta=True)          # il tappo che fa da tazza
    q.ombra_di(taz, -1.2, 1.6, 0.9, 1.8), cil(taz, "metallo", 0.6, 5.6), q.posa(taz & (y < 91), "metallo", 5.0 + 0.05 * (x - cx)), q.posa(taz & (np.abs(y - 92) < 0.5), "metallo", 1.4)
    for b in (102, 105):
        q.tocca(-1.6, "metallo", taz & (np.abs(y - b) < 0.5))
    d = np.hypot((x - 20) / 3.4, (y - 98) / 3.8)
    q.tocca(2.4 * np.clip(1.1 - d, 0, 1) * np.clip((y - 98) / 3.0, -1, 1), "metallo", taz & (d < 1.1))
    # la mano: grande, le unghie nere di chi pulisce i vetri agli altri
    palmo(q, p, (-8, 174), (-8, 132), (-2, 126), (6, 127), (13, 132), (14, 146), (13, 160), (10, 174), raggio=8, alto=7, tono=-0.5)
    for i, (b, a1) in enumerate(((130, 31), (138.4, 34), (146.8, 33.4), (154.8, 30))):
        dito(q, p, [(-4, b + 2), (8, b - 0.6), (20, b - 0.4), (a1, b + 1.0)], 8.8 - 0.5 * (i == 3), -0.4, unghia=1)


@luogo("stubby")
def _(q):          # sei del mattino, accanto alla pista: il furgone aperto con la brandina rifatta a metà, i fari ancora accesi sulle torri
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "aria", 2.4 + 10.0 * np.clip(y / 122, 0, 1) ** 1.2)
    for a, b, l, t in ((120, 44, 26, 6.6), (150, 58, 22, 8.4), (112, 74, 24, 10.6), (74, 8, 26, 3.4)):
        q.posa(q.tondo(a, b, l, 1.5), "aria", t)
    # la tribuna e il muretto, lontani
    q.posa(rett(q, 128, 100, 168, 110), "buio", 2.6), q.posa(rett(q, 128, 100, 168, 101), "buio", 4.0), q.posa(rett(q, 96, 108, 168, 118), "crema", 3.4 + 0.02 * (x - 96)), q.posa(rett(q, 96, 108, 168, 109.2), "crema", 6.0)
    for i in range(12):
        q.posa(rett(q, 98 + i * 12, 111, 104 + i * 12, 116), "fuoco" if i % 2 else "acciaio", 2.4 if i % 2 else 5.8)
    q.posa(y > 118, "sera", 4.4 - 0.02 * (y - 118)), q.tocca(0.5 * np.sign(np.sin(x * 2.3) * np.sin(y * 2.9)), "sera"), q.posa(rett(q, 90, 124, 168, 126), "ambra", 4.0)
    # le torri dei fari
    def torre(a, b0, b1, w, g):
        for s in (-1, 1):
            q.tratto([(a + s * w * 0.5, b0), (a + s * w, b1)], 1.5 * g, "buio", 0.8)
        n = int((b1 - b0) / (7 * g))
        for i in range(n):
            u0, u1 = i / n, (i + 1) / n
            w0, w1, c0, c1 = w * (0.5 + 0.5 * u0), w * (0.5 + 0.5 * u1), b0 + (b1 - b0) * u0, b0 + (b1 - b0) * u1
            q.tratto([(a - w0, c0), (a + w1, c1)], 0.8 * g, "buio", 1.4), q.tratto([(a + w0, c0), (a - w1, c1)], 0.8 * g, "buio", 1.4)
        lw, lh = 15 * g, 12 * g
        for i in range(3):
            q.posa(rett(q, a - lw, b0 - lh + i * lh * 0.42, a + lw, b0 - lh + i * lh * 0.42 + 1.1 * g), "buio", 0.6)
        q.tocca(2.8 * campana(np.hypot((x - a) / (lw * 1.3), (y - b0 + lh * 0.6) / (lh * 1.5))), "aria")
        for i in range(3):
            for j in range(4):
                c0, c1 = a - lw + (j + 0.5) * lw * 0.5, b0 - lh * 1.05 + i * lh * 0.42
                q.posa(q.tondo(c0, c1, 3.1 * g, 2.6 * g), "buio", 1.0), q.posa(q.tondo(c0, c1 + 0.2, 2.4 * g, 2.0 * g), "ambra", 4.4), q.posa(q.tondo(c0, c1, 1.5 * g, 1.2 * g), "acciaio", 7.0)
    torre(158, 62, 110, 4.4, 0.62), torre(143, 24, 118, 7.0, 1.0)
    # il furgone, color panna
    f = q.forma((-4, 18), (6, 12), (54, 12), (64, 18), (68, 40), (70, 132), (-4, 132), dritta=True)
    q.ombra_di(f, 2, 2, 1.6, 1.4), q.posa(f, "crema", 5.4 - 0.012 * (y - 20) + 0.014 * x), q.posa(f & (y < 17), "crema", 7.0), q.posa(f & (y > 104), "turchese", 2.2), q.posa(f & (np.abs(y - 104) < 0.9), "acciaio", 6.4)
    v = q.forma((3, 30), (6, 26), (43, 26), (46, 30), (46, 118), (3, 118), dritta=True)
    q.posa(q.forma((1, 28), (5, 24), (44, 24), (48, 28), (48, 120), (1, 120), dritta=True), "acciaio", 5.8), q.posa(v, "muro", 1.0 + 0.012 * (y - 26))
    q.tocca(3.4 * campana(np.hypot((x - 14) / 17, (y - 46) / 16)), "muro", v)
    q.tocca(-0.9, "muro", v & (np.mod(x, 8) < 0.8))
    q.tratto([(14, 26), (14, 36)], 0.9, "buio", 0.6), q.posa(rett(q, 10, 36, 18, 38) | rett(q, 10, 48, 18, 50.6), "fuoco", 2.0), q.posa(q.forma((11, 38), (17, 38), (18.4, 43), (17, 48), (11, 48), (9.6, 43)), "ambra", 5.0), q.posa(q.tondo(14, 43.4, 1.8, 3.0), "acciaio", 7.0)          # la lanterna
    # la brandina, il cuscino con la forma della testa, la coperta a rombi
    q.posa(rett(q, 3, 63, 46, 70) & v, "acciaio", 5.6), q.posa(q.forma((25, 63), (27, 54), (36, 51), (45, 53), (48, 63), (38, 66)) & v, "acciaio", 6.4 + 0.10 * (x - 38) - 0.14 * (y - 58)), q.tocca(-1.8 * campana(np.hypot((x - 37) / 5, (y - 59) / 2.6)), "acciaio", v & (y < 66))
    co = q.forma((0, 60), (25, 60.6), (29, 63), (30, 72), (31, 104), (16, 105), (0, 104), dritta=True) & v
    q.ombra_di(co, 1.4, 1.6, 1.0, 1.4), q.posa(co, "fuoco", 2.4)
    fase = np.mod(y - 60, 24)
    zz = np.abs(np.mod(x + 1, 10) - 5)
    q.posa(co & (fase < 2.4), "ambra", 4.6), q.posa(co & (np.abs(fase - 4.4 - zz * 0.8) < 1.1), "acciaio", 6.4), q.posa(co & (fase > 10) & (fase < 12), "ambra", 4.6)
    q.posa(co & (np.abs(fase - 17.4) + zz < 5.0), "turchese", 2.2), q.posa(co & (np.abs(fase - 17.4) + zz < 2.4), "ambra", 5.0)
    q.tocca(0.6 * np.sin(x * 0.42 + 0.02 * y) - 0.8 * (x < 6), ("fuoco", "ambra", "turchese"), co), q.tocca(1.0, ("fuoco", "ambra", "turchese"), co & (y < 64))
    for i in range(16):          # la frangia
        q.posa(v & rett(q, 1.6 + i * 2, 104, 2.6 + i * 2, 108), "ambra", 4.4)
    # il portellone, spalancato
    d = q.forma((48, 22), (60, 16), (62, 126), (48, 121), dritta=True)
    q.ombra_di(d, 1.4, 1.4, 1.2, 1.4), q.posa(d, "crema", 3.4 + 0.05 * (x - 48)), q.posa(q.forma((50.4, 32), (59, 28), (59.6, 58), (50.4, 59), dritta=True), "giorno", 4.6 - 0.05 * (y - 40)), q.posa(rett(q, 51, 74, 53, 82), "acciaio", 6.4)


# ---- Sol

def sol_dietro(q, p):
    q.posa(q.forma((52, 48), (48, 62), (48, 80), (52, 92), (60, 92), (63, 52)), "capelli", 1.6)
    q.chioma([[(54, 52), (50, 70), (54, 91)], [(61, 54), (56, 72), (59, 90)]], 9, 3.6, "capelli", 2.8, seme=941, rilievo=1.8)


def sol_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 942, 88, 3.2, 3.2)
    # paglia a falda corta: due stagioni, sempre dallo stesso lato
    tesa = q.forma((35, 47), (43, 42.6), (60, 39.4), (87, 38), (113, 39), (130, 42), (138.6, 46.4), (133, 51.6), (118, 55.6), (102, 58.6), (87, 59.6), (71, 58.6), (54, 55.6), (41, 52))
    ombra_sopra(q, tesa, 6, 2.8)
    stoffa(q, tesa, "paglia", 3.4 * campana((y - 46 - 0.0016 * (x - 87) ** 2) / 6), 1.4, 4.8, giro=0.3), paglia(q, tesa, 87, 45, True)
    q.tratto([(37, 48.4), (43, 51.6), (56, 55), (72, 57.8), (87, 58.8), (102, 57.8), (118, 54.8), (131, 51), (137, 47.4)], 1.8, "paglia", 0.8, su="paglia"), q.tratto([(40, 49.4), (56, 53.4), (72, 56.2), (87, 57.2), (102, 56.2), (118, 53.2), (133, 48.6)], 0.9, "paglia", 6.6, su="paglia")
    cup = q.forma((52, 47), (52.4, 32), (56, 17), (63, 8), (74, 7), (84, 11.6), (92, 12), (103, 7.4), (113, 9), (119, 19), (122.6, 33), (122.6, 47), (106, 50.6), (87, 51.6), (68, 50.4))
    q.ombra_di(cup, -2.0, 1.6, 1.2, 2.2, "paglia")
    z = q.gonfia(cup, 18, 17, 1.8) - 4.4 * campana(np.hypot((x - 88) / 11, (y - 10) / 7)) - 3.2 * campana(np.hypot((x - 71) / 4.4, (y - 21) / 9)) - 3.0 * campana(np.hypot((x - 106) / 4.4, (y - 21) / 9))
    stoffa(q, cup, "paglia", z, 1.2, 5.0, giro=0.3), paglia(q, cup, 87, 40, False)
    na = q.forma((51.6, 34.6), (68, 38.2), (87, 39.4), (106, 38.2), (123, 34.4), (123.4, 46.6), (106, 50.4), (87, 51.6), (68, 50.4), (51.4, 46.6))
    q.ombra_di(na, -0.4, -1.2, 0.6, 1.0, "paglia")
    s_, _ = q.luce(q.gonfia(na, 5, 4, 1.0), giro=0.3)
    q.posa(na, "bordo", 0.6 + 2.0 * np.clip((x - 50) / 66, 0, 1) + 2.4 * s_), q.tocca(-0.6, "bordo", na & (np.mod(x, 2.4) < 0.7)), q.tratto([(52, 37.4), (68, 41), (87, 42.2), (106, 41), (122.6, 37.4)], 1.0, "bordo", 5.0, su="bordo")
    fi = q.forma((57, 36), (64, 38), (65.6, 44), (64, 50.6), (57, 49), (55.4, 42.6))          # il fiocco piatto, dalla parte del cuore
    for k in (q.forma((57, 42), (47.6, 36.4), (45.4, 43), (47.6, 49.6), (57, 45.6)), fi):
        q.ombra_di(k, -0.8, 1.4, 0.7, 1.6), stoffa(q, k, "bordo", q.gonfia(k, 3, 3, 0.6), 1.0, 4.4)


def oro_sol(q, p, u):
    """Il canino d'oro: si vede quando ride, e ride quando fa il prezzo."""
    if u in ("ride", "parla"):
        b = 109.6 + 0.3 * p["lungo"]
        k = (q.m == q.nomi.index("bianco")) & (np.abs(q.x - 91.3 - (7.9 if u == "ride" else 6.2)) < 1.7) & (q.y > b - 6) & (q.y < b + 6)
        q.posa(k, "oro", 4.2 + 0.5 * (q.x - 98))


def azzurre_sol(q, p, u):
    """Le lenti azzurrate: gli occhi si vedono, ma non quanto guardano l'orologio che hai al polso."""
    x, y = q.x, q.y
    for s, x0, x1 in ((-1, 59.4, 86.6), (1, 92.0, 117.0)):
        w = x1 - x0
        est, inn = (x0, x1) if s < 0 else (x1, x0)
        def lente(d):
            return q.forma((est - s * d, 72.4 + d), (est + (inn - est) * 0.5, 70.8 + d), (inn + s * d, 72.6 + d), (inn + s * d, 80), (inn + s * (w * 0.14 + d * 0.6), 88.6 - d), (est + (inn - est) * 0.46, 91.6 - d), (est - s * (w * 0.12 + d * 0.6), 88.4 - d), (est - s * d, 80))
        f, d_ = lente(0), lente(1.6)
        q.ombra_di(f, -1.2, 2.4, 0.8, 1.8, ("pelle", "bianco"))
        for da, a in (("pelle", "lente"), ("bianco", "chiaro"), ("peli", "lente")):          # quello che c'è sotto resta, ma in azzurro
            k = d_ & (q.m == q.nomi.index(da))
            q.m[k] = q.nomi.index(a)
        q.tocca(1.0 + 0.10 * (y - 80), "lente", d_)
        q.posa(f & ~d_, "oro", 2.6 + 0.8 * (s > 0) + 0.06 * (x - x0) - 0.09 * (y - 80)), q.posa(f & ~d_ & (y < 73.4), "oro", 5.4)
        r_ = (x - x0) + (y - 74) * 0.9
        q.tocca(2.2, ("lente", "chiaro", "iride"), d_ & (np.abs(r_ - w * 0.40) < 1.4)), q.tocca(1.5, ("lente", "chiaro"), d_ & (np.abs(r_ - w * 0.60) < 0.6))
    q.tratto([(86, 76.6), (89.2, 74.4), (92.6, 76.4)], 1.9, "oro", 4.6), q.tratto([(82, 72.0), (89.2, 70.8), (97, 71.8)], 1.3, "oro", 5.4), q.tratto([(60.4, 75), (55, 75.6), (49, 77.6)], 2.0, "oro", 2.4)


def bowling_sol(q, p):
    """Crema, con le bande bordò e il bavero da spiaggia: lega del martedì, mai saltata una partita."""
    x, y = q.x, q.y
    m = camicia_aperta(q, dict(p, apre=160))
    s_ = (q.m == q.nomi.index("stoffa"))
    colli = q.forma((62, 119), (54, 125), (45, 138), (51, 153.6), (67, 147), (77, 149), (71, 131), dritta=True) | q.forma((108.6, 119), (116, 125), (125.6, 138), (119.6, 153.6), (103.6, 147), (94, 149), (100, 131), dritta=True)
    lum = q.t.copy()
    for a, w, mat in ((38, 5.0, "bordo"), (31, 1.1, "bordo"), (134, 5.0, "bordo"), (141.4, 1.1, "bordo")):
        q.posa(s_ & ~colli & (np.abs(x - a - (y - 150) * (0.05 if a > 86 else -0.05)) < w), mat, 0.2 + lum * 0.72)
    r = np.random.default_rng(943)          # un po' di pelo grigio, come tutti i marinai a riposo
    for _ in range(46):
        a = r.uniform(78, 97)
        b = r.uniform(141, 149)
        if q.m[min(H * K - 1, int(b * K)), int(a * K)] == q.nomi.index("pelle"):
            q.tratto([(a, b), (a + r.normal(0, 1.4), b + 2.2)], 0.8, "capelli", r.uniform(2.0, 5.0), su="pelle", sfila=(0, 0.6))
    for i in np.linspace(0, 1, 34):          # la catenina
        a, b = 68.6 + 36.6 * i, 130 + 17 * (1 - (2 * i - 1) ** 2) ** 0.8
        q.ombra_di(q.tondo(a, b, 0.8), -0.4, 1.0, 0.4, 0.6, "pelle"), q.posa(q.tondo(a, b, 0.85), "oro", 2.4 + 3.4 * i + 1.0 * (int(i * 33) % 2))
    return m


def lente_sol(q, p):
    """La lente da orologiaio al collo, e il blocchetto rosa delle ricevute: tutto quello che serve a un banco."""
    x, y = q.x, q.y
    # il taschino e il blocchetto
    bl = q.forma((117, 158), (114.6, 134), (137, 131.6), (139.6, 156), dritta=True)
    q.ombra_di(bl, -1.6, 1.8, 1.0, 2.2)
    for d in (2.0, 1.0, 0.0):
        q.posa(q.forma((117 + d, 158), (114.6 + d, 134 - d * 0.8), (137 + d, 131.6 - d * 0.8), (139.6 + d, 156), dritta=True), "ricevuta", 2.0 if d == 1 else 4.6)
    l = lambda b: 0.106 * -(x - 126) + b
    q.posa(bl & (y < l(137)), "ricevuta", 1.6), q.posa(bl & (np.abs(y - l(137.4)) < 0.5) & (np.mod(x, 2) < 1), "ricevuta", 5.8)
    for i, b in enumerate((141.4, 144.6, 147.8, 151)):
        q.posa(bl & (np.abs(y - l(b)) < 0.5) & (x > 118.6 + i * 0.3) & (x < (134 if i != 1 else 128)), "blu", 2.4)
    pt = pezza(q, "stoffa", 2.6, 3.8, (111, 152), (143, 149), (145, 180), (112, 180), orlo=0.8, ombra=1.8)
    q.posa(q.forma((111, 152), (143, 149), (143.2, 152.4), (111.2, 155.4), dritta=True), "bordo", 2.6), cucitura(q, [(113, 157.6), (113.4, 168)], "stoffa", 1.8)
    # il cordino, e la lente d'ottone
    for a in ([(60, 126), (64, 139), (70, 144)], [(111, 124), (103, 140), (80, 145)]):
        q.tratto([(c0 - 0.8, c1 + 1.4) for c0, c1 in a], 1.8, "nero", 0.2, su=("stoffa", "pelle")), q.tratto(a, 1.5, "nero", 1.4), q.tratto([(c0 + 0.4, c1 - 0.4) for c0, c1 in a], 0.7, "nero", 4.4)
    q.posa(q.tondo(74.6, 145, 3.4) & ~q.tondo(74.6, 145, 1.9), "ottone", 4.6)
    e, f = (cos(0.42), sin(0.42)), (-sin(0.42), cos(0.42))
    U, V = (x - 74) * e[0] + (y - 152.4) * e[1], (x - 74) * f[0] + (y - 152.4) * f[1]
    cono = (np.abs(V) < 6.6 + 0.24 * (U + 9)) & (U > -9) & (U < 8)
    co = cono | ((U + 9) ** 2 / 7 + V ** 2 / 43 < 1)
    q.ombra_di(co, -1.6, 2.2, 1.2, 2.6)
    vol = np.clip(1 - np.abs((V + 2.4) / 9.6) ** 1.5, 0, 1)
    q.posa(co, "ottone", 0.6 + 4.8 * vol)
    for u_, w, t in ((-6, 0.6, -2.2), (-1.4, 0.6, -2.2), (0.4, 0.6, 1.0)):
        q.tocca(t, "ottone", co & (np.abs(U - u_) < w))
    q.tocca(-0.9, "ottone", co & (U > -6) & (U < -1.4) & (np.mod(V, 2) < 0.8))          # la zigrinatura
    og = lambda r_: ((U - 8) / (r_ * 0.62)) ** 2 + (V / r_) ** 2 < 1
    q.posa(og(11.4), "ottone", 3.0 + 0.26 * U - 0.20 * V), q.posa(og(11.4) & ~og(10.4), "ottone", 5.8 - 0.3 * (V > 4)), q.posa(og(9.0), "nero", 0.6), q.posa(og(8.0), "blu", 1.6 + 0.20 * (V + 5) + 0.12 * (U - 8)), q.posa(og(8.0) & (np.abs(U - 8 + V * 0.7 + 1.0) < 1.3), "bianco", 6.0), q.posa(og(8.0) & (np.abs(U - 8 + V * 0.7 - 2.4) < 0.6), "bianco", 4.6)


@luogo("sol")
def _(q):          # la vetrina, dal di dentro: le tre palle, gli orologi che vanno ognuno per conto suo, la tromba, la chitarra di qualcuno che tornerà
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "fuoco", 0.7 + 0.75 * np.sin(x * 2 * pi / 13 + 0.5 * np.sin(y * 0.04)) + 0.9 * campana(np.hypot((x - 128) / 60, (y - 40) / 50)))          # la tenda di velluto
    q.posa(rett(q, 0, 0, 168, 13), "buio", 1.0), q.posa(rett(q, 0, 12.4, 168, 14), "ambra", 2.4)
    neon(q, scritta(q, "CASH LOANS", 82, 3), "rosa", 4.0, 3, 2.4, ("buio", "fuoco"))
    # la chitarra: una archtop, appesa per il collo
    def cassa(d):
        return q.tondo(21, 94, 19.6 - d, 18 - d) | q.tondo(21, 70, 14 - d, 13 - d) | q.forma((9.6 + d, 74), (32.4 - d, 74), (33 - d, 86), (9 + d, 86), dritta=True)
    k = cassa(0) & ~q.tondo(37, 62, 8.6, 9)          # la spalla mancante
    q.ombra_di(k, -3, 3, 2, 1.8), q.posa(k, "ambra", 5.4)
    k1 = (cassa(1.5) & ~q.tondo(37, 62, 10.2, 10.6))
    dd = q.gonfia(k1, 13, 1, 1.4)
    q.posa(k1, "muro", 1.0 + 1.6 * dd), q.posa(k1 & (dd > 0.62), "fuoco", 1.2 + 3.0 * (dd - 0.62) / 0.3), q.posa(k1 & (dd > 0.86), "ambra", 2.0 + 14 * (dd - 0.86)), q.tocca(1.2 * campana(np.hypot((x - 29) / 5, (y - 98) / 9)), ("ambra", "fuoco"))
    for s in (-1, 1):          # le effe
        a = 21 + s * 9.6
        q.tratto([(a - s * 1.6, 84), (a - s * 0.4, 90), (a + s * 1.2, 97)], 1.5, "buio", 0.4), q.posa(q.tondo(a - s * 2.0, 84, 1.3) | q.tondo(a + s * 1.4, 97.4, 1.3), "buio", 0.4)
    q.posa(rett(q, 14, 95, 28, 97.6), "buio", 0.8), q.posa(rett(q, 14, 95, 28, 96), "acciaio", 4.0)
    q.posa(q.forma((17.6, 97), (24.4, 97), (26, 111), (16, 111), dritta=True), "ambra", 3.0), q.posa(q.forma((17.6, 97), (24.4, 97), (26, 111), (16, 111), dritta=True) & (np.mod(y, 3) < 0.8), "ambra", 5.0)
    q.posa(rett(q, 18, 28, 24, 84), "muro", 1.6), q.posa(rett(q, 23, 28, 24, 84), "muro", 5.0)
    for b in range(33, 82, 6):
        q.posa(rett(q, 18, b, 24, b + 0.9), "acciaio", 5.0)
    for b in (42, 54, 66):
        q.posa(rett(q, 19.4, b - 2.6, 22.6, b - 1.0), "acciaio", 6.6)
    q.posa(q.forma((17, 28), (15, 16), (21, 18.4), (27, 16), (25, 28), dritta=True), "muro", 2.6), q.posa(q.tondo(21, 23, 1.8), "ambra", 5.0)
    for b in (18, 22, 26):
        q.posa(q.tondo(13.4, b, 1.7, 1.2) | q.tondo(28.6, b, 1.7, 1.2), "ambra", 4.4)
    for a in (19.4, 20.8, 22.2):
        q.posa(rett(q, a, 27, a + 0.4, 97), "acciaio", 6.0)
    et = q.forma((25, 74), (35, 78), (33, 87), (23, 83), dritta=True)
    q.tratto([(23, 62), (28, 76)], 0.8, "acciaio", 5.4), q.ombra_di(et, -1, 1.6, 0.8, 1.4), q.posa(et, "crema", 6.4), q.posa(et & (np.abs(y - 80 - 0.4 * (x - 29)) < 0.6), "buio", 1.4)
    # le tre palle d'oro, sul loro braccio di ferro
    q.tratto([(168, 17), (150, 17), (132, 17)], 2.0, "buio", 0.4), q.tratto([(168, 16.4), (132, 16.4)], 0.8, "acciaio", 3.4), q.tratto([(132, 17), (128, 20), (131, 23), (134, 21)], 1.4, "buio", 0.6)
    for a, b, g in ((139, 32, 8.4), (158, 32, 8.4), (148.5, 47, 8.4)):
        q.tratto([(a, 17), (a, b - g)], 1.3, "acciaio", 3.0), q.posa(rett(q, a - 2, b - g - 2, a + 2, b - g + 1), "ambra", 2.0)
        k = q.tondo(a, b, g)
        q.ombra_di(k, -2.4, 2.6, 1.6, 1.4)
        l = np.clip(1.06 - np.hypot(x - a - 2.6, y - b + 2.8) / (g * 1.45), 0, 1)
        q.posa(k, "ambra", 0.2 + 5.2 * l), q.posa(k & (np.hypot(x - a, y - b) > g - 1.4) & (x < a) & (y > b), "ambra", 2.6), q.posa(q.tondo(a + 2.8, b - 3.2, 2.0, 1.5, -0.5), "acciaio", 7.0)
    # i ripiani di vetro
    def ripiano(b):
        q.posa(rett(q, 122, b, 168, b + 2), "turchese", 2.6), q.posa(rett(q, 122, b, 168, b + 0.9), "turchese", 4.6), q.tocca(-0.8 * np.clip(1 - (y - b - 2) / 7, 0, 1), "fuoco", (y > b + 2) & (y < b + 9) & (x > 122))
    ripiano(84), ripiano(113), ripiano(143)
    def ora(a, b, g, h, m_):
        q.posa(q.tondo(a, b, g), "crema", 6.6)
        for i in range(12):
            q.posa(q.tondo(a + (g - 1.4) * sin(i * pi / 6), b - (g - 1.4) * cos(i * pi / 6), 0.55), "buio", 1.0)
        q.tratto([(a, b), (a + g * 0.45 * sin(h), b - g * 0.45 * cos(h))], 1.3, "buio", 0.4), q.tratto([(a, b), (a + g * 0.68 * sin(m_), b - g * 0.68 * cos(m_))], 0.9, "buio", 0.4)
    # la pendola da camino, la sveglia, il cipollone
    k = q.forma((126, 84), (126, 80), (130, 79), (130, 66), (134, 60.6), (139, 59), (144, 60.6), (148, 66), (148, 79), (152, 80), (152, 84), dritta=True)
    q.ombra_di(k, -2, 2, 1.4, 1.4), q.posa(k, "legno", 3.0 + 0.10 * (x - 139)), q.posa(rett(q, 126, 80, 152, 81), "legno", 6.4), q.posa(q.tondo(139, 69.6, 8.0), "ambra", 4.0), ora(139, 69.6, 6.8, 5.2, 0.9)
    for s in (-1, 1):
        q.tratto([(160.6 + s * 3, 82), (160.6 + s * 5, 84)], 1.6, "acciaio", 4.0), q.posa(q.tondo(160.6 + s * 4, 67.6, 3.6, 3.0, s * 0.5), "ambra", 4.0 + 0.4 * s)
    q.posa(q.tondo(160.6, 76, 7.4), "turchese", 2.4), q.posa(q.tondo(160.6, 76, 7.4) & (x > 164), "turchese", 3.6), ora(160.6, 76, 5.8, 1.6, 3.6)
    # la tromba
    q.tratto([(134, 97), (150, 97.4), (160, 97), (169, 97)], 2.6, "ambra", 3.6), q.tratto([(140, 107), (150, 107.4), (160, 107), (164, 102), (160, 97.6)], 2.4, "ambra", 2.8), q.tratto([(140, 107), (136.6, 102), (141, 97.6)], 2.4, "ambra", 3.0)
    q.posa(q.forma((143, 95.6), (135, 95), (129, 91.6), (124.6, 86.4), (124.6, 108), (129, 102.6), (135, 99.4), (143, 98.8), dritta=False), "ambra", 3.4 + 0.16 * (97 - y)), q.posa(q.tondo(124.8, 97, 2.0, 10.4), "muro", 1.6), q.posa(q.tondo(124.8, 97, 2.6, 11) & ~q.tondo(124.9, 97, 1.6, 9.6), "ambra", 5.2), q.tratto([(130, 94.6), (138, 96.4), (152, 96.6), (168, 96.2)], 0.9, "acciaio", 7.0)
    for i in range(3):
        a = 148 + i * 4.6
        q.posa(rett(q, a, 93, a + 3.4, 109), "ambra", 2.6 + 0.9 * (x - a)), q.posa(rett(q, a + 1.1, 88.6, a + 2.3, 93), "acciaio", 5.0), q.posa(rett(q, a - 0.2, 87.4, a + 3.6, 89), "acciaio", 6.8)
    # sotto: gli anelli sul velluto, e un cipollone
    for i in range(5):
        a = 128 + i * 8.4
        q.posa(q.tondo(a, 137, 2.9, 3.2) & ~q.tondo(a, 137, 1.7, 2.0), "ambra", 3.6 + 0.6 * (i % 2)), q.posa(q.tondo(a, 133.2, 1.5), ("turchese", "fuoco", "acciaio", "siepe", "acciaio")[i], (4.0, 4.0, 7.0, 5.6, 6.4)[i])
    q.posa(rett(q, 122, 139.6, 168, 143), "buio", 2.0)


# ---- Nigel

def nigel_dietro(q, p):
    q.posa(q.forma((60, 30), (47, 42), (41, 58), (43, 76), (50, 90), (60, 92), (66, 60), (106, 56), (113, 82), (121, 78), (128, 62), (126, 44), (114, 30)), "capelli", 0.8)
    L = np.clip(fascia(q, [(42, 56), (52, 50), (62, 54)], 4), 0, 1)
    q.chioma([[(60, 40), (48, 50), (39, 54)], [(60, 50), (48, 62), (38, 70)], [(60, 62), (52, 76), (44, 88)]], 13, 4.6, "capelli", 2.6, seme=951, lustro=L, forza=2.0, disordine=1.6, riga=0.8, punta=0.7), q.chioma([[(110, 36), (122, 42), (132, 44)], [(112, 46), (124, 54), (132, 60)], [(112, 58), (120, 68), (127, 76)]], 10, 4.2, "capelli", 3.4, seme=952, lustro=L, forza=2.0, disordine=1.6, riga=0.8, punta=0.7)


def nigel_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 953, 90, 2.8, 3.0)
    # pettinati all'indietro, con l'acqua: al terzo respiro tornano dov'erano
    m = q.forma((59, 74), (53, 64), (46, 52), (47, 36), (56, 22), (70, 14), (88, 11), (106, 14), (118, 24), (124, 38), (121, 54), (116, 66), (113.6, 54), (111.4, 44), (104, 38.4), (97, 40.4), (90, 37.6), (82, 40.6), (74, 38.4), (66, 43.6), (62, 54), (60.4, 64))
    ombra_capelli(q, m, 1.6), q.posa(m, "capelli", 1.6)
    L = np.clip(fascia(q, [(50, 44), (62, 28), (84, 21), (106, 25), (119, 40)], 3.6), 0, 1)
    q.chioma([[(63, 54), (53, 50), (47, 44), (45, 34)], [(67, 43), (57, 36), (52, 27), (55, 18)], [(78, 40), (70, 30), (68, 19), (75, 12)], [(90, 39), (89, 28), (89, 17), (90, 10)], [(102, 40), (108, 31), (111, 21), (105, 12)], [(111, 46), (120, 38), (124, 28), (119, 19)], [(114, 58), (122, 54), (127, 46), (126, 36)]], 38, 5.6, "capelli", 2.8, seme=954, lustro=L, forza=2.8, disordine=0.9, riga=0.9, punta=0.45, radice=0.12)
    for i, (pt, w, t) in enumerate((([(72, 40), (62, 28), (57, 16), (47, 11)], 4.6, 4.6), ([(86, 39), (82, 26), (83, 13), (91, 4)], 4.6, 5.2), ([(98, 40), (104, 28), (105, 15), (99, 7)], 4.6, 5.6), ([(108, 42), (118, 33), (123, 22), (133, 17)], 4.2, 5.0), ([(62, 50), (51, 42), (42, 34), (33, 32)], 4.4, 4.0), ([(60, 58), (49, 56), (39, 58), (32, 64)], 4.0, 3.6), ([(115, 54), (124, 50), (133, 50), (138, 54)], 3.8, 4.8), ([(92, 39), (99, 44), (101, 52)], 2.0, 5.4))):          # quelli che non ci stanno
        q.ciocca(pt, w, "capelli", t, rilievo=2.4, lustro=L, forza=1.4, punta=0.8, radice=0.15, riga=0.9, seme=955 + i)
    r = np.random.default_rng(956)
    for i in range(15):          # l'attaccatura, a denti di pettine
        a = 66 + i * 3.2
        q.tratto([(a, 36), (a + (a - 88) * 0.03, 42.4 + r.uniform(-1, 1.6) + 0.004 * (a - 88) ** 2)], 1.7, "capelli", 2.4 + 0.03 * (a - 86) + r.uniform(-0.8, 0.8), sfila=(0, 0.8))
    # sopracciglia che hanno visto molte notti fredde
    for lato, x0, x1, b0 in ((-1, 82.6, 61.6, 66.6), (1, 96.4, 113, 65.6)):
        for i in range(13):
            t = i / 12
            a, b = x0 + (x1 - x0) * t, b0 + 2.4 - 3.0 * sin(pi * min(1, t * 1.1)) + r.uniform(-0.6, 0.6)
            q.tratto([(a, b + 1.6), (a + lato * (0.8 + 1.8 * t), b - 2.0 - r.uniform(0, 1.8))], 1.1, "peli", r.uniform(3.2, 6.6), sfila=(0, 0.7))


def mezzo_nigel(q, p, u):
    """Il mezzo sorriso, solo da questa parte: l'altra metà è rimasta a Cambridge."""
    x, y = q.x, q.y
    if u in ("serio", "parla", "chiusi"):
        solco(q, [(78, 99), (74, 103.6), (74.4, 110)], 2.0, 2.4), solco(q, [(72, 99), (69.6, 104.6), (71, 111)], 1.4, 1.4), q.tocca(1.3 * campana(np.hypot((x - 71) / 3.4, (y - 98) / 4)), "pelle")
    for lato, a in ((-1, 65.6), (1, 111)):          # le guance scavate
        q.tocca(-1.0 * campana(np.hypot((x - a) / 3.4, (y - 106) / 8)), "pelle", q.viso)
    solco(q, [(85.6, 121.6), (91, 119.6), (97, 121.4)], 1.4, 1.2)


def tartaruga_nigel(q, p, u):
    """Tartaruga vera, comprata da un ottico che non c'è più: stanno sulla punta, perché le stelle le guarda da sopra."""
    x, y = q.x, q.y
    for s, a, b, w, h_ in ((-1, 74.6, 91.6, 12.2, 9.8), (1, 105.0, 91.0, 11.0, 9.6)):
        def lente(d):
            return q.forma((a - w + d, b - h_ * 0.62 + d * 0.6), (a - w * 0.5, b - h_ + d), (a + w * 0.5, b - h_ + d), (a + w - d, b - h_ * 0.62 + d * 0.6), (a + w * 0.94 - d, b + h_ * 0.16), (a + w * 0.5, b + h_ * 0.90 - d), (a, b + h_ - d), (a - w * 0.5, b + h_ * 0.90 - d), (a - w * 0.94 + d, b + h_ * 0.16))
        f, d_ = lente(0), lente(2.2)
        q.ombra_di(f & ~d_, -1.0, 2.4, 0.8, 2.2, ("pelle", "bianco")), q.tocca(0.6, "pelle", d_)
        q.posa(f & ~d_, "corno", 2.6 + 1.7 * np.sin(x * 0.85 + 1.4 * np.sin(y * 0.7)) * np.sin(y * 0.6 + x * 0.25) + 0.7 * (s > 0) - 0.05 * (y - b)), q.posa(f & ~d_ & (y < b - h_ + 1.1), "corno", 5.0 + 0.6 * (s > 0))
        r_ = (x - a) + (y - b) * 0.9
        q.tocca(2.2, ("pelle", "bianco"), d_ & (np.abs(r_ - w * 0.30) < 1.3)), q.tocca(1.4, ("pelle", "bianco"), d_ & (np.abs(r_ - w * 0.62) < 0.6))
    q.tratto([(85.4, 88.4), (90, 85.6), (95, 88)], 2.8, "corno", 2.6), q.tratto([(86.2, 87.4), (90, 84.8), (94.4, 87)], 1.0, "corno", 5.4)
    q.tratto([(63.4, 86.6), (56, 82), (49, 78.6)], 2.8, "corno", 1.6), q.tratto([(63.4, 85.6), (56, 81), (49, 77.6)], 1.0, "corno", 4.2)


def lana_nigel(q, m):
    """Lana ai ferri: coste per il lungo e un punto sì e uno no."""
    q.tocca(0.8 * np.sign(np.sin(q.x * 2 * pi / 2.6)), "cravatta", m), q.tocca(0.45 * np.sign(np.sin(q.y * 2 * pi / 2.2 + np.floor(q.x / 1.3) * pi)), "cravatta", m)


def tweed_nigel(q, p):
    m = completo(q, dict(p, cravatta="larga", disegno=lana_nigel, tessuto=spina, revers=0.92))
    x, y = q.x, q.y
    k = q.m == q.nomi.index("maglia")          # la camicia a quadretti
    lum = q.t.copy()
    q.posa(k & (np.mod(x + 0.12 * (y - 140), 4.0) < 1.0), "celeste", lum * 0.86 - 0.6), q.posa(k & (np.mod(y - 0.10 * (x - 86), 4.0) < 1.0), "filo", lum * 0.72 - 0.2)
    t = q.forma((116, 158), (142, 154.6), (142.6, 157.6), (116.4, 161), dritta=True)
    q.posa(t, "stoffa", 5.0), q.tratto([(116, 161.6), (142.4, 158)], 1.0, "stoffa", 0.4)
    return m


def tazza_nigel(q, p):
    """La tazza di sua zia: porcellana, filo blu, una crepa che conosce solo lui. Il termos lo lascia ai meccanici."""
    x, y = q.x, q.y
    px, py = np.floor(x), np.floor(y)
    cx = 123.0
    # il vapore, a retino
    for pt, w in (([(118, 118), (121, 111), (117, 104), (121, 96), (118, 89)], 2.0), ([(126, 117), (130, 109), (125, 101), (130, 92), (127, 82)], 2.2)):
        fin, k, u, t, _ = q.nastro(pt, lambda s: w * (0.55 + 0.45 * sin(pi * min(1, s * 1.2))))
        k = k & (np.mod(px + py, 2)[fin] < 1) & (np.abs(u) < 1.0 - 0.45 * t)
        q.m[fin][k], q.t[fin][k] = q.nomi.index("fumo"), 2.0
        z = np.zeros(q.m.shape, bool)
        z[fin] = k
        q.fermi |= z.reshape(H, K, W, K).any((1, 3))
    # la mano di là: il palmo resta fuori dal quadro, le dita no
    palmo(q, p, (176, 114), (163, 116), (156, 123), (154, 136), (155, 150), (161, 160), (176, 164), raggio=7, alto=6, tono=-1.0)
    pol = q.forma((160, 157), (176, 152), (176, 174), (156, 174), dritta=True)          # il polsino, e la manica
    q.ombra_di(pol, -0.8, -1.4, 0.8, 1.8), stoffa(q, pol, "maglia", q.gonfia(pol, 3, 3, 0.6), 2.4, 3.6)
    man = q.forma((153, 164), (176, 158), (176, 178), (150, 178), dritta=True)
    q.ombra_di(man, -0.8, -1.2, 0.8, 1.6), stoffa(q, man, "stoffa", q.gonfia(man, 4, 4, 0.7), 1.6, 4.2), spina(q, man)
    # il manico
    man_ = [(cx + 13, 128), (cx + 20, 125.4), (cx + 25, 128.6), (cx + 24, 135.6), (cx + 17, 141.4), (cx + 10.4, 142.4)]
    q.ombra_di(q.forma(*man_), -0.8, 1.8, 0.8, 1.4), q.tratto(man_, 3.6, "bianco", 3.8), q.tratto([(a, b - 0.8) for a, b in man_[:4]], 1.3, "bianco", 6.8), q.tratto([(a - 0.6, b + 1.2) for a, b in man_], 0.9, "blu", 3.4)
    # la coppa
    co = q.forma((cx - 17, 122), (cx + 17, 122), (cx + 16, 132), (cx + 11, 142), (cx + 6, 146.6), (cx - 6, 146.6), (cx - 11, 142), (cx - 16, 132), dritta=False) & (y > 122)
    q.ombra_di(co, -2.0, 2.4, 1.4, 2.4)
    u = (x - cx) / 17
    vol = np.clip(1 - np.abs((u - 0.30) / 1.3) ** 1.7, 0, 1)
    q.posa(co, "bianco", 2.6 + 4.0 * vol - 0.05 * (y - 128)), q.tocca(-1.2 * np.clip(-u - 0.5, 0, 1) * 2, "bianco", co)
    arco = lambda b: np.abs(y - b - 3.6 * np.sqrt(np.clip(1 - u * u, 0, 1)))
    q.posa(co & (arco(123.6) < 1.1), "blu", 1.6 + 2.6 * vol), q.posa(co & (arco(126.0) < 0.5), "oro", 2.6 + 2.8 * vol)
    for a, b, g in ((cx - 9.4, 134, 2.2), (cx + 1, 137, 2.8), (cx + 10.6, 133.4, 2.0)):          # le rose, dipinte a mano
        for h in range(4):
            q.posa(co & q.tondo(a + (g + 1.0) * cos(h * 1.6 + 0.6), b + 0.4 + (g + 0.6) * sin(h * 1.6 + 0.6), 1.3, 0.9), "cravatta", 5.4)
        q.posa(co & q.tondo(a, b, g, g * 0.9), "rosso", 3.0), q.posa(co & q.tondo(a + 0.5, b - 0.5, g * 0.55), "rosso", 5.2)
    q.posa(co & (np.abs(x - cx + 14 - 0.5 * np.sin(y * 1.4)) < 0.4) & (y > 128) & (y < 135), "nero", 4.0)
    q.posa(q.forma((cx - 7, 145.6), (cx + 7, 145.6), (cx + 8.4, 150), (cx - 8.4, 150), dritta=True), "bianco", 2.4 + 3.4 * vol), q.posa(rettangolo(q, cx - 8.4, 149, cx + 8.4, 150), "blu", 2.4)
    q.posa(q.tondo(cx, 122, 17, 4.0), "bianco", 6.6), q.posa(q.tondo(cx, 122.4, 15.4, 3.0), "bianco", 3.0), q.posa(q.tondo(cx, 123.2, 14.4, 2.3), "corno", 3.6 + 0.10 * (x - cx)), q.posa(q.tondo(cx + 5, 123.0, 4.4, 0.7), "oro", 5.4)
    # le dita: l'indice dentro il manico, il pollice sopra, il mignolo per conto suo
    dito(q, p, [(172, 159), (163, 156), (155, 150)], 6.4, -1.0, unghia=1), dito(q, p, [(172, 151), (161, 149.4), (149, 145.6)], 7.2, -0.8, unghia=1), dito(q, p, [(172, 142.6), (160, 140.8), (146, 139.4)], 7.6, -0.6, unghia=1)
    dito(q, p, [(172, 132.6), (158, 130.8), (cx + 18.4, 132.4)], 7.4, -0.5), q.tratto(man_[1:4], 3.4, "bianco", 5.4), q.tratto([(a + 0.6, b - 0.6) for a, b in man_[1:4]], 1.2, "bianco", 7.0)
    dito(q, p, [(172, 121), (160, 117.6), (146.4, 121.6)], 8.8, -0.4, unghia=1)


@luogo("nigel")
def _(q):          # l'osservatorio, a mezzanotte passata: la cupola aperta, il telescopio che guarda, le stelle sopra il crinale
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "notte", 0.6 + 5.4 * np.clip(y / 118, 0, 1) ** 1.7)
    r = np.random.default_rng(957)
    d = (x - 40) * 0.66 + (y - 40) * 0.75          # la Via Lattea, di sbieco
    nube = campana(d / 15) * (0.75 + 0.35 * np.sin(x * 0.10 + 1.2 * np.sin(y * 0.07)) + 0.25 * np.sin(y * 0.21 - x * 0.06))
    q.tocca(2.6 * nube * np.clip((112 - y) / 50, 0, 1)), q.tocca(-1.8 * campana((d - 1.5 - 3 * np.sin(x * 0.08)) / 2.8) * campana((y - 40) / 40))
    for _ in range(190):
        a, b = r.uniform(0, 168), r.uniform(0, 104)
        k = campana(((a - 40) * 0.66 + (b - 40) * 0.75) / 13)
        if r.random() < 0.40 + 0.6 * k:
            i, j = int(a), int(b)
            q.posa(rett(q, i, j, i + 1, j + 1), "acciaio" if r.random() < 0.8 else "ambra", r.choice([3.0, 4.0, 5.0, 6.0] if r.random() < 0.9 else [5.0, 5.0, 5.0, 5.0]))
    carro = ((6, 58), (15, 52), (22, 52), (31, 50), (34, 60), (45, 58), (43, 46))
    for (a, b), (e, f) in zip(carro, carro[1:] + (carro[3],)):          # il Grande Carro, con i fili che ci mette lui
        q.tratto([(a + 0.5, b + 0.5), (e + 0.5, f + 0.5)], 0.7, "notte", 6.4)
    for a, b, g in (*((a, b, 1) for a, b in carro), (22, 22, 2), (130, 18, 2), (156, 36, 1), (104, 6, 1), (9, 90, 1)):
        q.tocca(2.4 * campana(np.hypot(x - a - 0.5, y - b - 0.5) / 2.4), "notte")
        q.posa(rett(q, a - g, b, a + g + 1, b + 1) | rett(q, a, b - g, a + 1, b + g + 1), "acciaio", 4.6), q.posa(rett(q, a, b, a + 1, b + 1), "acciaio", 7.0)
    q.tratto([(2, 14), (20, 5)], 1.5, "acciaio", 5.0, sfila=(0.95, 0)), q.posa(q.tondo(20.4, 4.8, 1.1), "acciaio", 7.0)          # una che è caduta mentre versava il tè
    # i crinali
    def crinale(punti):
        return y > np.interp(x, [a for a, _ in punti], [b for _, b in punti]) + 0.8 * np.sin(x * 0.7) + 0.6 * np.sin(x * 1.7)
    q.posa(crinale([(0, 92), (18, 84), (34, 92), (60, 86), (100, 94), (168, 90)]), "monte", 1.0 + 0.03 * (y - 84)), q.posa(crinale([(0, 108), (22, 102), (46, 112), (100, 116), (120, 118), (168, 116)]), "buio", 1.0)
    for a, b, h in ((4, 110, 20), (12, 107, 15), (20, 105, 22), (30, 108, 16), (39, 111, 20), (49, 114, 14), (113, 120, 17)):
        for i in range(6):
            u = i / 5
            b0, w = b - h * (1 - u * 0.86), h * (0.04 + 0.20 * u)
            q.posa(q.forma((a, b0 - h * 0.14), (a + w, b0 + h * 0.12), (a - w, b0 + h * 0.12), dritta=True), "buio", 0.6)
    # la cupola
    cx, cy, g = 143, 100, 27.0
    base_ = rett(q, cx - 24, cy, cx + 24, 132)
    q.posa(base_, "acciaio", 2.2 + 0.05 * (x - cx) + 0.6 * (x > cx + 8)), q.tocca(-0.5, "acciaio", base_ & (np.mod(y, 6) < 0.9))
    cu = q.tondo(cx, cy, g) & (y < cy + 0.6)
    l = np.clip(0.5 + 0.44 * (x - cx) / g - 0.55 * (y - cy + 13) / g, 0, 1)
    q.posa(cu, "acciaio", 2.0 + 4.2 * l)
    az = (x - cx) / np.sqrt(np.clip(g * g - (y - cy) ** 2, 1, None))
    for s in (-0.88, -0.62, -0.28, 0.86):
        q.tocca(-0.9, "acciaio", cu & (np.abs(az - s) < 0.03))
    fe = (az > 0.10) & (az < 0.60) & cu & (y < cy - 3)
    q.posa(cu & (az > 0.03) & (az < 0.67) & (y < cy - 1.6), "acciaio", 5.6), q.posa(fe, "fuoco", 0.2 + 0.055 * (y - cy + g))
    q.tocca(1.8 * campana(np.hypot((x - 151) / 8, (y - 96) / 7)), "fuoco", fe)
    q.posa(rett(q, cx - 28.4, cy - 1, cx + 28.4, cy + 2.4), "acciaio", 4.6), q.posa(rett(q, cx - 28.4, cy + 1.6, cx + 28.4, cy + 2.6), "buio", 0.8)
    # il telescopio, che sporge verso est
    a0, a1, e0, e1 = 147.0, 95.0, 163.0, 58.0
    dx, dy = (e0 - a0) / np.hypot(e0 - a0, e1 - a1), (e1 - a1) / np.hypot(e0 - a0, e1 - a1)
    U, V = (x - a0) * dx + (y - a1) * dy, -(x - a0) * dy + (y - a1) * dx
    tu = (U > 0) & (U < 40) & (np.abs(V) < 4.6) & ~((y > cy - 3))
    q.ombra_di(tu, -1.4, 1.6, 1.0, 1.4, ("acciaio", "fuoco")), q.posa(tu, "crema", 1.6 + 4.6 * np.clip(1 - np.abs((V - 1.6) / 6.0) ** 1.6, 0, 1))
    for u0, u1, w, mat, t in ((38, 42, 5.6, "acciaio", 5.0), (24, 26.4, 5.2, "acciaio", 3.4), (10, 12.4, 5.2, "acciaio", 3.4)):
        k = (U > u0) & (U < u1) & (np.abs(V) < w)
        q.posa(k, mat, t + 0.3 * V)
    ce = (U > 14) & (U < 32) & (V > 5.4) & (V < 8.0)          # il cercatore
    q.posa(ce, "buio", 1.6), q.posa(ce & (V > 7.0), "acciaio", 4.4)
    q.posa(((U - 42) / 1.8) ** 2 + (V / 5.4) ** 2 < 1, "buio", 0.6), q.posa((((U - 42) / 1.2) ** 2 + ((V - 0.6) / 3.6) ** 2 < 1) & (V > 0), "turchese", 2.6)
    q.posa(rett(q, cx - 16, 108, cx - 8, 132), "fuoco", 1.4), q.posa(rett(q, cx + 10, 109, cx + 18, 115), "ambra", 3.0)


# ---- Eugene

def eugene_dietro(q, p):
    q.posa(q.forma((54, 48), (50, 60), (50, 76), (54, 87), (61, 87), (64, 52)), "capelli", 1.0)


def eugene_davanti(q, p):
    x, y = q.x, q.y
    m = q.forma((58, 82), (52.6, 72), (49.6, 60), (50.6, 46), (57, 34), (68, 26), (83, 22.4), (98, 23.4), (111, 30), (118.6, 41), (120, 54), (118, 66), (115, 62), (113.4, 52), (109, 43.6), (102, 38.6), (95, 38), (87.6, 40), (80, 37.6), (71, 39.4), (64.6, 45.6), (61.6, 56), (60, 68))
    ombra_capelli(q, m, 1.3), crespi(q, m, 0.4, 3.0, 961, 420, 13, 12, 1.4)
    tem = [q.forma((57.6, 86), (52, 77), (49.6, 66), (50.4, 56), (56, 54), (60.6, 57), (60.4, 68), (59.6, 78)), q.forma((114.6, 72), (113.6, 60), (114.4, 52), (118.6, 51), (120.4, 58), (118.6, 69))]
    r = np.random.default_rng(962)
    for k, quanti in zip(tem, (170, 60)):          # la spruzzata di grigio: una per ogni sessione d'esame
        q.posa(k & ~m, "capelli", 1.2)
        yy, xx = np.nonzero(k)
        for i in r.choice(len(yy), quanti, replace=False):
            q.posa(k & q.tondo(xx[i] / K, yy[i] / K, 0.8), "grigi", r.uniform(1.4, 6.4))
    # la matita dietro l'orecchio, con la punta in avanti
    a, b = (41.4, 57.6), (64.4, 71.6)
    d = lambda t, s=0.0: (a[0] + (b[0] - a[0]) * t - s * 0.44, a[1] + (b[1] - a[1]) * t + s * 0.90)
    q.tratto([d(0.05, 2.0), d(0.95, 2.0)], 3.6, "capelli", 0.2, su=("capelli", "grigi", "pelle"))
    q.tratto([d(0.0), d(0.88)], 4.2, "oro", 1.8), q.tratto([d(0.0, -0.9), d(0.88, -0.9)], 1.4, "oro", 5.4)
    q.tratto([d(-0.10), d(0.0)], 4.2, "metallo", 3.6), q.tratto([d(-0.20), d(-0.10)], 4.0, "rosso", 4.6), q.tratto([d(0.88), d(0.98)], 3.0, "bianco", 4.4, sfila=(0, 0.5)), q.tratto([d(0.97), d(1.05)], 1.5, "nero", 0.6)


def trattenuto_eugene(q, p, u):
    """Gli viene da ridere, ma prima vuole vedere se ci arrivi da solo."""
    x, y = q.x, q.y
    if u in ("serio", "parla", "chiusi"):
        solco(q, [(77.6, 100), (74, 104.4), (74.6, 110.6)], 1.9, 1.9), solco(q, [(105, 99), (108.4, 103.4), (107.6, 109.6)], 1.9, 1.9)
        for a in (71.4, 110.6):
            q.tocca(1.0 * campana(np.hypot((x - a) / 3.4, (y - 97.6) / 4)), "pelle", q.viso)


def baffi_eugene(q, p, u):
    """Sottili, curati ogni mattina con lo stesso rasoio."""
    d = {"ride": -1.8, "parla": -1.8, "storto": 0.4}.get(u, 0)
    for s, cx in ((-1, 90.2), (1, 92.8)):
        l = 13.0 - 1.0 * (s > 0)
        k = q.forma((cx, 103.4 + d), (cx + s * l * 0.42, 103.0 + d), (cx + s * l * 0.8, 104.2 + d * 1.4), (cx + s * l * 1.10, 104.6 + d * 1.9), (cx + s * l * 0.8, 106.8 + d * 1.4), (cx + s * l * 0.42, 106.0 + d), (cx, 106.0 + d))
        q.ombra_di(k, -0.4, 1.2, 0.5, 1.2, "pelle"), q.posa(k, "capelli", 0.8 + 0.6 * (s > 0))
        for i in range(10):
            t = i / 10
            q.tratto([(cx + s * l * t, 103.2 + d + 1.2 * t * t), (cx + s * (l * t + 1.4), 105.6 + d + 0.8 * t * t)], 0.8, "capelli", 1.6 + (i % 3) * 0.7, su="capelli")


def cerotto_eugene(q, p, u):
    """Tondi, di metallo, rotti sul ponte in un esperimento sulla quantità di moto. Il cerotto è di quell'anno lì."""
    x, y = q.x, q.y
    for s, a, w in ((-1, 73.6, 12.4), (1, 103.6, 11.2)):
        f, d = q.tondo(a, 79.6, w, 11.8), q.tondo(a, 79.6, w - 1.6, 10.2)
        q.ombra_di(f & ~d, -1.0, 2.2, 0.7, 1.7, ("pelle", "bianco")), q.tocca(0.4, "pelle", d)
        q.posa(f & ~d, "metallo", 3.2 + 0.9 * (s > 0) + 0.06 * (x - a) - 0.09 * (y - 80)), q.posa((f & ~d) & (y < 73) & (x > a - 4), "metallo", 6.0)
        r_ = (x - a) + (y - 80) * 0.8
        q.tocca(2.0, ("pelle", "bianco", "iride"), d & (np.abs(r_ - w * 0.46) < 1.2)), q.tocca(1.2, "pelle", d & (np.abs(r_ - w * 0.76) < 0.5))
    q.tratto([(62, 77), (56, 76.6), (49.6, 78.4)], 1.8, "metallo", 2.8)
    c_ = q.forma((82.4, 74.6), (88.4, 71.6), (95, 74), (95.4, 81.4), (89.4, 79), (83, 82), dritta=True)          # tre giri di cerotto
    q.ombra_di(c_, -0.8, 1.8, 0.7, 2.0), stoffa(q, c_, "gesso", q.gonfia(c_, 3, 3, 0.6), 0.8, 3.4)
    for a in (86.2, 89.0, 91.8):
        q.tratto([(a - 0.4, 72.6), (a, 81)], 0.8, "gesso", 0.6, su="gesso")


def camicia_eugene(q, p):
    """Bianca, a maniche corte, con la cravatta corta: quella lunga finiva sempre nel gesso. Anche questa."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.4, 5.0, pieghe=pieghe_camicia(), larga=p.get("larga", 0))
    for s, cx in ((-1, 18), (1, 152)):          # le maniche, cucite basse
        q.tratto([(cx - s * 2, 143), (cx + s * 1, 156), (cx + s * 0, 170)], 1.2, "stoffa", 1.6, su="stoffa"), q.tratto([(cx - s * 2 + 1.2, 143), (cx + s * 1 + 1.2, 156), (cx + 1.2, 170)], 1.0, "stoffa", 6.4, su="stoffa")
    ab = q.forma((79, 142), (96, 142), (97, 178), (78, 178), dritta=True)
    stoffa(q, ab, "stoffa", q.gonfia(ab, 2, 1.4, 0.5), 2.4, 4.0), cucitura(q, [(80.6, 146), (80, 172)], "stoffa", 2.0)
    fa = q.forma((60, 122), (111, 121), (105, 139), (88, 147), (69, 140), dritta=True)
    q.posa(fa, "stoffa", 1.8)
    lama = pezza(q, "cravatta", 0.8, 3.8, (82.6, 145), (92.6, 144.6), (98.6, 157.6), (88, 167), (76.6, 158), raggio=3, alto=2.4, ombra=2.2)
    nodo = pezza(q, "cravatta", 1.4, 4.2, (79.6, 136.4), (96, 136), (93.4, 147.4), (82, 147.8), raggio=3, alto=2.8, ombra=1.8)
    for k in (lama, nodo):
        q.tocca(0.5 * np.sign(np.sin((x - y) * 2 * pi / 3.4)), "cravatta", k)
    q.tocca(-1.0 * campana((x - 86 - (y - 137) * 0.2) / 1.1), "cravatta", nodo)
    r = np.random.default_rng(963)          # il gesso: una ditata, un colpo di cancellino, e la polvere di tutta la lezione
    grana = np.kron(r.random((H, W)).astype(np.float32), np.ones((K, K), np.float32))
    k = (campana(np.hypot((x - 92) / 5.0, (y - 156) / 3.4)) + 0.5 * campana(np.hypot((x - 84) / 3, (y - 151) / 2)) > 0.42 + 0.8 * grana) & (q.m == q.nomi.index("cravatta"))
    q.posa(k, "gesso", 2.0 + 3.0 * grana)
    bottone(q, 88.4, 168, 1.6, "bianco", 2.6, 6.0)
    colletto(q, 2.4, 4.4, 0.8, 1.0, 1.0)
    pezza(q, "stoffa", 2.8, 3.8, (113, 154), (140, 152), (141, 178), (114, 178), orlo=0.8, ombra=1.6)
    for a, b, mat, t in ((119, 147, "bianco", 6.0), (124.6, 144.6, "oro", 5.0), (130.4, 147.4, "rosa_", 4.0)):          # i gessi, nel taschino
        k = q.forma((a - 2.0, 158), (a - 2.2, b), (a + 2.2, b - 0.3), (a + 2.4, 157.6), dritta=True)
        q.ombra_di(k, -0.8, 1.2, 0.6, 1.5, "stoffa"), q.posa(k, mat, t + 0.35 * (x - a)), q.posa(k & (y < b + 0.9), mat, t + 1.4)
    k = q.forma((112.4, 156), (140.4, 153.8), (141, 178), (114, 178), dritta=True)
    stoffa(q, k, "stoffa", q.gonfia(k, 2, 1.6, 0.6), 2.4, 4.0), q.tratto([(113, 157.4), (140, 155.2)], 0.9, "stoffa", 1.8)
    for a, b in ((106, 160), (109.4, 157.6), (112, 158.6)):          # tre dita di gesso, sulla camicia si vedono solo al buio
        q.tocca(-0.7 * campana(np.hypot(x - a, (y - b) / 2) / 1.2), "stoffa")
    return m


def regolo_eugene(q, p):
    """Il regolo: tre cifre buone, e le altre sono vanità."""
    x, y = q.x, q.y
    ox, oy, g = -4.0, 151.0, -0.20
    e, f = (cos(g), sin(g)), (sin(g), -cos(g))
    P = lambda u, v: (ox + u * e[0] + v * f[0], oy + u * e[1] + v * f[1])
    U, V = (x - ox) * e[0] + (y - oy) * e[1], (x - ox) * f[0] + (y - oy) * f[1]
    palmo(q, p, P(8, -30), P(6, -14), P(5, -2), P(10, 5), P(36, 5), P(42, -2), P(38, -14), P(34, -30), raggio=9, alto=8, tono=-0.7)
    reg = (U > 0) & (U < 70) & (np.abs(V) < 7.2)
    q.ombra_di(reg, -1.4, 2.6, 1.2, 2.6), q.posa(reg, "bianco", 5.4 + 0.012 * (U - 30)), q.posa(reg & (V > 6.2), "bianco", 7.0), q.posa(reg & (V < -6.2), "bianco", 2.6), q.posa(reg & (U > 68.8), "bianco", 3.4)
    for v in (2.6, -2.6):
        q.posa(reg & (np.abs(V - v) < 0.55), "metallo", 2.6)
    sc = (np.abs(V) < 2.1) & (U > 4) & (U < 77)          # l'astina, tirata fuori
    q.posa(sc & ~reg, "bianco", 5.0), q.posa(sc, "oro", 5.4), q.posa(sc & (U > 70) & (V < -1.4), "oro", 2.4)
    for i in range(30):          # le scale: logaritmiche, naturalmente
        u_ = 4 + 62 * np.log10(1 + i * 9 / 29)
        l = 2.6 if i % 6 == 0 else 1.5
        if i > 9 and i % 2:
            continue
        q.posa(reg & (np.abs(U - u_) < 0.45) & (V > 2.9) & (V < 2.9 + l), "nero", 0.8), q.posa(reg & (np.abs(U - u_) < 0.45) & (V < -2.9) & (V > -2.9 - l), "nero", 0.8)
        if i % 3 == 0:
            q.posa(sc & (np.abs(U - u_ - 6.4) < 0.45) & (V > 0.2), "rosso", 2.0)
    cu = (U > 48) & (U < 61) & (np.abs(V) < 8.8)          # il cursore
    q.ombra_di(cu, -1.0, 1.6, 0.8, 1.6), q.tocca(0.6, dove=cu), q.posa(cu & ((np.abs(V) > 6.8) | (np.abs(U - 54.5) > 5.4)), "metallo", 3.6 + 0.22 * V), q.posa(cu & (V > 7.9), "metallo", 6.2), q.posa(cu & (np.abs(U - 54.5) < 0.45) & (np.abs(V) < 6.8), "rosso", 2.4)
    q.posa(cu & (np.abs(U - 51.6 + V * 0.4) < 0.7) & (np.abs(V) < 6.8), "bianco", 7.0)
    # quattro dita sopra, il pollice davanti
    for i, u_ in enumerate((9.4, 17.6, 25.8, 33.6)):
        dito(q, p, [P(u_ + 0.4, 13.6 - 0.8 * (i == 3)), P(u_ + 0.2, 10), P(u_ - 0.4, 3.6 + 0.6 * (i == 3))], 7.8 - 0.7 * (i == 3), 0.0, unghia=1)
    dito(q, p, [P(10, -22), P(14, -12), P(24, -4.4)], 9.6, 0.2, unghia=1)


@luogo("eugene")
def _(q):          # l'aula del liceo serale: il piano inclinato con tutte le sue frecce, e fuori i lampioni
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "crema", 2.6 - 0.010 * y), q.posa(y > 112, "siepe", 2.6), q.posa((y > 111) & (y < 113.4), "legno", 5.0)
    q.tocca(1.2 * campana(np.hypot((x - 84) / 80, (y + 4) / 40)), "crema")
    # la lavagna
    k = rett(q, -4, 5, 121, 101)
    q.ombra_di(k, 2, 2, 1.6, 1.2), q.posa(k, "legno", 4.4 + 0.3 * np.sin(x * 0.6)), q.posa(rett(q, -4, 5, 121, 6.2), "legno", 7.0)
    l = rett(q, -4, 8.4, 118, 97.6)
    r = np.random.default_rng(964)
    q.posa(l, "siepe", 1.5 + 0.5 * campana(np.hypot((x - 30) / 34, (y - 40) / 26)))
    for _ in range(9):          # le passate del cancellino
        a, b, h = r.uniform(0, 110), r.uniform(20, 90), r.uniform(-0.4, 0.4)
        q.tocca(0.55 * campana(((y - b) - h * (x - a)) / 3.4) * campana((x - a) / 20), "siepe", l)
    q.posa(scritta(q, "PHYSICS 7 PM", 60, 12), "carta", 5.0)
    def gesso(punti, w=1.2, mat="carta", t=5.4):
        q.tratto(punti, w, mat, t)
    # il piano inclinato: il blocco sta fermo, ed è questo il problema
    A, B, C = (3, 88), (47, 88), (47, 54)
    gesso([A, B]), gesso([B, C]), gesso([A, C], 1.4)
    for i in range(9):
        gesso([(6 + i * 5, 88.6), (3 + i * 5, 92)], 0.8, "carta", 3.6)
    g = np.arctan2(C[1] - A[1], C[0] - A[0])
    e, f = (cos(g), sin(g)), (sin(g), -cos(g))
    P = lambda u, v: (A[0] + u * e[0] + v * f[0], A[1] + u * e[1] + v * f[1])
    bl = q.forma(P(16, 0.8), P(29, 0.8), P(29, 10), P(16, 10), dritta=True)
    q.posa(bl, "siepe", 3.4), q.posa(bl & ((np.mod(x + y, 4) < 0.9)), "carta", 4.0)
    for a, b in ((P(16, 1), P(29, 1)), (P(29, 1), P(29, 10)), (P(29, 10), P(16, 10)), (P(16, 10), P(16, 1))):
        gesso([a, b], 1.2)
    def freccia(a, b, mat, t):
        h = np.arctan2(b[1] - a[1], b[0] - a[0])
        gesso([a, b], 1.4, mat, t)
        for s in (-1, 1):
            gesso([b, (b[0] - 4.2 * cos(h + s * 0.55), b[1] - 4.2 * sin(h + s * 0.55))], 1.3, mat, t)
    c_ = P(22.5, 5.4)
    freccia(c_, P(22.5, 27), "ambra", 4.8), freccia(c_, (c_[0], c_[1] + 24), "fuoco", 4.8), freccia(P(29, 5.4), P(44, 5.4), "turchese", 3.6)
    q.posa(q.tondo(*c_, 1.2), "carta", 6.0)
    q.posa(scritta(q, "N", 14, 40), "ambra", 4.8), q.posa(scritta(q, "W", 32, 80), "fuoco", 4.8), q.posa(scritta(q, "F", 36, 40), "turchese", 3.6)
    fin, k, _, _, _ = q.nastro([(13, 88), (12.6, 84.6), (11, 81.8)], 0.55)
    q.m[fin][k], q.t[fin][k] = q.nomi.index("carta"), 5.0
    # la mensolina: cancellino e gessi
    q.posa(rett(q, -4, 100, 121, 104), "legno", 5.0), q.posa(rett(q, -4, 100, 121, 101), "legno", 7.4), q.posa(rett(q, -4, 104, 121, 105), "legno", 1.4)
    q.posa(rett(q, 6, 94.6, 22, 100), "muro", 4.6), q.posa(rett(q, 6, 97.6, 22, 100), "acciaio", 5.4), q.posa(rett(q, 28, 98.4, 34, 100), "acciaio", 6.6), q.posa(rett(q, 37, 98.6, 41, 100), "ambra", 5.0)
    # la finestra
    q.posa(rett(q, 126, 8, 172, 104), "legno", 3.0), q.posa(rett(q, 126, 8, 172, 9.4) | rett(q, 126, 8, 127.4, 104), "legno", 6.4)
    v = rett(q, 130, 12, 172, 100)
    q.posa(v, "notte", 1.0 + 0.045 * (y - 12))
    q.posa(v & (y > 74 + 0.0 * x) & (x > 148), "buio", 0.8), q.posa(v & (y > 66) & (x < 146), "buio", 0.6), q.posa(v & (y > 63) & (x > 134) & (x < 138), "buio", 0.6)
    for a, b in ((132, 71), (138, 71), (132, 79), (152, 79), (158, 79), (158, 86), (164, 79)):
        q.posa(v & rett(q, a, b, a + 3, b + 4), "ambra", 3.6)
    q.posa(v & (y > 91), "sera", 2.0)
    for a, b, h, s in ((140, 40, 62, 1), (160, 56, 44, 0.7)):          # i lampioni, uno per fila di banchi
        q.tocca(3.6 * campana(np.hypot(x - a - 5 * s, y - b) / (13 * s)), ("notte", "buio"), v), q.tocca(1.8 * campana(np.hypot((x - a - 4 * s) / (12 * s), (y - 95) / 3)), "sera", v)
        q.tratto([(a - 3 * s, b + h), (a - 3 * s, b), (a, b - 3.4 * s), (a + 4 * s, b - 2.6 * s)], 1.5 * s, "buio", 0.2, su=("notte", "buio", "sera")), q.posa(v & q.forma((a + 1 * s, b - 3 * s), (a + 9 * s, b - 3 * s), (a + 10 * s, b + 0.6 * s), (a, b + 0.6 * s), dritta=True), "buio", 1.0), q.posa(v & q.tondo(a + 5 * s, b + 1.2 * s, 4.2 * s, 2.0 * s), "ambra", 5.2), q.posa(v & q.tondo(a + 5 * s, b + 1.2 * s, 2.4 * s, 1.1 * s), "acciaio", 7.0)
    q.posa(rett(q, 148, 10, 150, 102) | rett(q, 128, 53, 172, 55), "legno", 4.4), q.posa(rett(q, 148, 10, 148.8, 102) | rett(q, 128, 53, 172, 53.8), "legno", 6.8)
    q.tocca(1.0, ("notte", "buio"), v & (np.abs((x - 130) + (y - 12) * 0.7 - 26) < 1.6))
    q.posa(rett(q, 123, 100, 172, 105), "legno", 5.4), q.posa(rett(q, 123, 100, 172, 101.2), "legno", 7.6), q.tocca(-1.0 * np.clip(1 - (y - 105) / 6, 0, 1), ("crema", "siepe"), (y > 105) & (x > 123))
    for i, (mat, t) in enumerate((("turchese", 2.0), ("fuoco", 2.4), ("turchese", 2.6), ("ambra", 3.6))):          # i quaderni da correggere
        q.posa(rett(q, 146 + (i % 2) * 1.4, 97.4 - i * 2.6, 165 + (i % 2) * 1.4, 100 - i * 2.6), mat, t), q.posa(rett(q, 146 + (i % 2) * 1.4, 99.2 - i * 2.6, 165 + (i % 2) * 1.4, 100 - i * 2.6), "acciaio", 6.0)
    q.posa(q.tondo(155, 85.6, 4.0, 3.8), "fuoco", 2.6 + 0.3 * (x - 155) - 0.2 * (y - 86)), q.tratto([(155, 82.6), (156, 79.6)], 0.9, "siepe", 2.0)


# --------------------------------------------------------------------------------------------------------------------------- la decima ondata

def tornito(q, ox, oy, g, profilo, mat, base_, forte, ombra=2.2, taglio=None):
    """Un pezzo fatto al tornio: `profilo` sono le coppie (quota lungo l'asse, mezza larghezza); l'asse parte da (ox, oy) e sale, inclinato di g verso destra."""
    ux, uy = sin(g), -cos(g)
    U, V = (q.x - ox) * ux + (q.y - oy) * uy, (q.x - ox) * -uy + (q.y - oy) * ux
    w = np.interp(U, [a for a, _ in profilo], [b for _, b in profilo])
    k = (U > profilo[0][0]) & (U < profilo[-1][0]) & (np.abs(V) < w)
    if taglio is not None:
        k = k & taglio
    if ombra:
        q.ombra_di(k, -1.8, 2.2, 1.1, ombra)
    v = V / np.maximum(w, 0.1)
    q.posa(k, mat, base_ + forte * np.clip(1 - np.abs((v - 0.36) / 1.22) ** 1.5, 0, 1) + 0.9 * campana((v + 0.92) / 0.10))
    return k, U, V


def grana_pixel(seme, alta=H):
    """Un numero a caso per ogni pixel del ritratto, uguale per tutto il pixel."""
    return np.kron(np.random.default_rng(seme).random((alta, W)).astype(np.float32), np.ones((K, K), np.float32))


def tondi(q, punti, r, mat, tono, luce_=1.8):
    """Una fila di palline: perle, borchie, anelli di catena."""
    for a, b in punti:
        q.posa(q.tondo(a, b, r), mat, tono), q.posa(q.tondo(a + r * 0.3, b - r * 0.35, r * 0.5), mat, tono + luce_)


def lungo_la(punti, passo, quanti=24):
    """I punti a distanza regolare lungo una curva."""
    from pennello import curva
    c_ = curva(punti, False, quanti)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c_, axis=0), axis=1))])
    return [(float(np.interp(d, s, c_[:, 0])), float(np.interp(d, s, c_[:, 1]))) for d in np.arange(passo / 2, s[-1], passo)]


# le tinte nuove: pelle d'ebano con la luce calda in cima, pelle di mare
EBANO = rampa((TERRA, 0), (TERRA, 1), (TERRA, 2), (TERRA, 3), (TERRA, 4), (TERRA, 5), (TERRA, 6), (TERRA, 7), (PAGLIA, 6), (LUCI, 7), (LUCI, 10))
RAMATI = rampa((TERRA, 1), (TERRA, 2), (TERRA, 4), (TERRA, 5), (TERRA, 6), (TERRA, 7), (TERRA, 8), (TERRA, 9), (TERRA, 11), (TERRA, 13))
LUOGHI = {**LUOGHI, "petrolio": rampa((CIPRESSO, 3), (CIPRESSO, 5), (CIPRESSO, 6), (CIPRESSO, 7), (CIPRESSO, 8), (CIPRESSO, 9), (CIPRESSO, 10), (CIPRESSO, 11), (CIPRESSO, 12))}
GRANA_LUOGHI = {**GRANA_LUOGHI, "petrolio": 0.3}
# biondo cenere: il grigio e il grano, un tono a testa
COTONATA = rampa((TERRA, 3), (NEUTRO, 7), (LUCI, 10), (LUCI, 11), (NEUTRO, 10), (LUCI, 12), (LUCI, 13), (NEUTRO, 12), (LUCI, 14), (NEUTRO, 14))


# ---- Clem

def clem_dietro(q, p):
    q.posa(q.forma((53, 50), (48.6, 62), (48, 80), (52, 92), (60, 92), (63, 54)), "capelli", 1.6)
    q.chioma([[(54, 52), (49.6, 70), (52, 93)], [(61, 54), (56, 72), (58.6, 92)]], 9, 3.8, "capelli", 2.8, seme=1001, rilievo=1.8, disordine=0.9)


def sole_clem(q, p, u):
    """Settantacinque estati: il collo a crepe, le guance scavate, gli occhi stretti."""
    x, y = q.x, q.y
    for lato, a in ((-1, 65.4), (1, 111.4)):
        q.tocca(-1.0 * campana(np.hypot((x - a) / 3.6, (y - 105) / 8)), "pelle", q.viso)
    for a, b, l in ((74, 86.4, 8), (103.4, 85.8, 7)):
        solco(q, [(a - l, b - 1.0), (a, b + 1.8), (a + l, b - 0.6)], 1.5, 1.6), solco(q, [(a - l * 0.8, b + 1.8), (a, b + 4.4), (a + l * 0.8, b + 1.8)], 1.2, 0.9)
    barba_bianca(q, p, u)
    for pt, w, f in (([(62.4, 84), (59.4, 88.4), (58.6, 94)], 1.4, 1.6), ([(65, 86.6), (62.4, 91.6), (62, 98)], 1.4, 1.5), ([(112.6, 83), (114, 87.6), (113.6, 93)], 1.3, 1.4), ([(68.4, 90), (66, 96), (66.6, 102)], 1.6, 1.7), ([(109, 89), (110.8, 95), (109.6, 101)], 1.6, 1.6), ([(82, 121), (90, 119.4), (99, 120.6)], 1.3, 1.3)):
        solco(q, pt, w, f)
    for a in (69, 109.4):
        q.tocca(-0.8 * campana(np.hypot((x - a) / 5, (y - 94) / 3.6)), "pelle", q.viso)


def baffoni_clem(q, p, u):
    """Bianchi, larghi più della faccia, con le punte che la mano tira su quando pensa."""
    d = {"ride": -2.4, "parla": -2.2, "storto": 0.8}.get(u, 0)
    pu = {"ride": -3.0, "storto": 3.4}.get(u, 0)
    for s, cx in ((-1, 90.8), (1, 92.4)):
        l = 24.0 - 3.0 * (s > 0)
        a = [(cx, 100.6 + d), (cx + s * l * 0.36, 100.8 + d), (cx + s * l * 0.70, 106.4 + d), (cx + s * l * 0.98, 107.4 + d + pu * 0.6), (cx + s * l * 1.18, 102.0 + d + pu)]
        b = [(cx, 107.4 + d), (cx + s * l * 0.30, 110.6 + d), (cx + s * l * 0.66, 114.4 + d), (cx + s * l * 1.00, 111.6 + d + pu * 0.6), (cx + s * l * 1.20, 102.6 + d + pu)]
        k = q.forma(*a, *b[::-1])
        q.ombra_di(k, -0.9, 2.4, 0.9, 2.6, ("pelle", "bianco", "bocca")), q.posa(k, "capelli", 2.2)
        q.chioma([a, b], 21, 3.0, "capelli", 3.8 + 1.0 * (s > 0), seme=1002 + s, disordine=0.35, rilievo=2.6, radice=0.2, punta=0.4, riga=0.8)
        q.tocca(-0.8 * campana((x_ := q.x - cx) / 1.2), "capelli", k)
        for i in range(5):          # i peli che scappano di sotto
            t = 0.2 + 0.16 * i
            q.tratto([(cx + s * l * t, 109.6 + d + 2.4 * sin(t * 3)), (cx + s * l * (t + 0.05), 113.6 + d + 2.2 * sin(t * 3))], 1.1, "capelli", 3.4 + (i % 2), sfila=(0, 0.7))


def occhialini_clem(q, p, u):
    """Tondi, di ferro, del genere che si raddrizza con le pinze: la stanghetta la tiene un giro di filo di rame."""
    x, y = q.x, q.y
    for s, a, b, w in ((-1, 73.8, 80.0, 11.0), (1, 103.4, 79.4, 10.0)):
        f, d = q.tondo(a, b, w, w * 0.98), q.tondo(a, b, w - 1.3, w * 0.98 - 1.3)
        q.ombra_di(f & ~d, -1.0, 2.0, 0.7, 1.7, ("pelle", "bianco")), q.tocca(0.5, "pelle", d)
        q.posa(f & ~d, "ferro", 1.6 + 1.0 * (s > 0) + 0.05 * (x - a) - 0.08 * (y - b)), q.posa((f & ~d) & (y < b - w * 0.55) & (x > a - 3), "ferro", 5.6)
        r_ = (x - a) + (y - b) * 0.8
        q.tocca(1.9, ("pelle", "bianco", "iride"), d & (np.abs(r_ - w * 0.50) < 1.0)), q.tocca(1.1, "pelle", d & (np.abs(r_ - w * 0.80) < 0.5))
    q.tratto([(84.2, 78.6), (89, 75.4), (93.8, 78.2)], 1.8, "ferro", 2.0), q.tratto([(85, 77.6), (89, 74.8), (93, 77.4)], 0.8, "ferro", 5.4)
    q.tratto([(63.4, 78), (56, 77.4), (49, 79)], 1.7, "ferro", 1.8), q.tratto([(63.4, 77.4), (56, 76.8), (49, 78.4)], 0.7, "ferro", 4.8)
    for i in range(3):
        q.tratto([(61.4 - i * 1.3, 76.0), (61.0 - i * 1.3, 79.6)], 1.0, "ottone", 4.2 + 0.6 * (i % 2))


def clem_davanti(q, p):
    x, y = q.x, q.y
    r = np.random.default_rng(1004)
    basette(q, 1005, 92, 2.8, 3.6)
    for i, (pt, w) in enumerate((([(57, 74), (50, 80), (44, 80)], 2.6), ([(57, 82), (50, 89), (45, 91)], 2.6), ([(55, 88), (51, 95), (49, 99)], 2.2))):          # i ciuffi sopra l'orecchio
        q.ciocca(pt, w, "capelli", 4.4, rilievo=2.0, punta=0.8, radice=0.1, riga=0.6, seme=i)
    for lato, x0, x1, b0 in ((-1, 83, 61.0, 67.4), (1, 96, 113.4, 66.8)):          # sopracciglia a spazzola
        for i in range(12):
            t = i / 11
            a, b = x0 + (x1 - x0) * t, b0 + 1.4 - 2.4 * sin(pi * min(1, t * 1.05)) + r.uniform(-0.6, 0.6) + 2.0 * t * t
            q.tratto([(a, b + 1.4), (a + lato * (1.0 + 1.6 * t), b - 1.2 - r.uniform(0, 1.8))], 1.1, "peli", r.uniform(3.6, 7.0), sfila=(0, 0.7))
    # il cappello: la tesa ha perso un morso, e il resto pende dove vuole
    tesa = q.forma((17, 60), (25, 51), (42, 43.6), (62, 39), (87, 37), (112, 38.4), (134, 42.4), (150, 49), (158, 57), (150, 60.6), (138, 57.4), (124, 57.4), (107, 58.6), (88, 59.8), (69, 60), (54, 62.4), (46, 60), (40, 66.4), (28, 66.6))
    ombra_sopra(q, tesa, 6, 2.6)
    for a, b in ((72, 66), (78, 68.4), (84, 64.6), (97, 65), (102, 68), (108, 66)):          # il sole che passa dai buchi
        q.tocca(1.7 * campana(np.hypot(x - a, y - b) / 0.8), "pelle")
    q.posa(q.forma((40, 60), (60, 58), (88, 55.6), (114, 55.4), (136, 58), (114, 61), (88, 62.6), (62, 64)), "paglia", 0.6)          # il sotto
    z = 4.6 * campana((y - 47 - 0.0022 * (x - 87) ** 2) / 6)
    stoffa(q, tesa, "paglia", z, 1.2, 4.8, giro=0.3), paglia(q, tesa, 87, 45, True)
    q.tocca(-1.3 * campana((x - 28) / 13), "paglia", tesa)
    orlo = [(18, 61), (28, 65.6), (40, 65.6), (46, 59.6), (54, 61.6), (69, 59.2), (88, 59), (107, 57.8), (124, 56.6), (138, 56.6), (150, 59.8), (157, 57)]
    q.tratto(orlo, 1.6, "paglia", 0.8, su="paglia"), q.tratto([(a, b - 1.8) for a, b in orlo], 0.9, "paglia", 6.2, su="paglia")
    for a, b in lungo_la(orlo, 2.3):          # la frangia: ogni filo per conto suo
        if r.random() < 0.8:
            l, h = r.uniform(2.0, 6.0), r.uniform(-1.6, 1.6) + (a - 87) * 0.025
            q.tratto([(a, b - 0.6), (a + h * 0.6, b + l * 0.6), (a + h, b + l)], 1.0, "paglia", r.uniform(2.0, 5.8), sfila=(0, 0.5))
    for a, b, e, f in ((18, 58, 9, 60), (20, 55, 12, 53), (24, 63, 15, 68), (156, 55, 164, 53), (155, 58, 163, 62), (43, 61, 41, 71), (47, 60, 49, 68)):
        q.tratto([(a, b), ((a + e) / 2, (b + f) / 2 + 0.6), (e, f)], 1.1, "paglia", 4.8, sfila=(0, 0.6))
    cup = q.forma((53, 48), (53, 34), (57, 19), (65, 9.6), (77, 6.4), (87, 9.6), (97, 10.4), (108, 7.4), (116, 13), (120.6, 27), (123, 47), (106, 50.6), (88, 51.4), (69, 50.6))
    q.ombra_di(cup, -2.4, 1.8, 1.2, 2.4, "paglia")
    z = q.gonfia(cup, 18, 17, 1.8) - 4.0 * campana(np.hypot((x - 91) / 8, (y - 10) / 8)) - 2.6 * campana(np.hypot((x - 70) / 4, (y - 23) / 9))
    stoffa(q, cup, "paglia", z, 1.0, 5.0, giro=0.3), paglia(q, cup, 87, 40, False)
    b_ = q.forma((105, 17), (110, 14.6), (114.4, 18), (113.6, 24), (108, 25), (104.6, 22))          # lo strappo sulla cupola
    q.posa(b_, "paglia", 0.2)
    for i in range(7):
        a, b = 105 + r.uniform(0, 8), 16 + r.uniform(-1, 8)
        q.tratto([(a, b), (a + r.uniform(1.4, 4.4), b + r.uniform(-4.4, 0.6))], 1.0, "paglia", r.uniform(4, 6.6), sfila=(0, 0.5))
    # il nastro: un ritaglio di grembiule, celeste stinto, con il nodo di lato
    na = q.forma((52.6, 37), (69, 40.4), (88, 41.4), (106, 40.6), (121.6, 37), (122.8, 46.6), (106, 50.4), (88, 51.4), (69, 50.4), (52.6, 47))
    q.ombra_di(na, -0.4, -1.0, 0.6, 1.0, "paglia")
    s_, _ = q.luce(q.gonfia(na, 5, 4, 1.0) + 0.5 * np.sin(y * 1.6 + 0.01 * (x - 87) ** 2), giro=0.3)
    q.posa(na, "straccio", 0.4 + 1.6 * np.clip((x - 50) / 70, 0, 1) + 2.8 * s_)
    for k in (q.forma((58, 44), (50, 46), (44, 53), (47.6, 57.6), (53, 53), (59, 47)), q.forma((57, 45), (52, 53), (52.6, 61.6), (57.6, 61), (59.6, 52), (61, 46)), q.tondo(58.6, 44.6, 4.2, 4.8, 0.2)):
        q.ombra_di(k, -0.8, 1.4, 0.7, 1.8), stoffa(q, k, "straccio", q.gonfia(k, 3, 3, 0.6), 0.8, 4.4)


def lana_clem(q, p):
    """La maglia di lana, a coste, anche d'agosto; e sopra la salopette, che ha più toppe che tela."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 0.6, 4.6, pieghe=pieghe_camicia(), larga=p.get("larga", 0))
    xx, yy = x + np.sign(x - 86) * (y - 126) * -0.20, y - 0.28 * np.abs(x - 86)          # il punto a treccine, che segue la spalla
    fase = np.mod(xx, 7.0)
    q.tocca(1.1 * np.where(fase < 3.8, np.sin(yy * 2 * pi / 4.4 + np.where(fase < 1.9, 0, pi)), -0.9), "stoffa", m)
    col = q.forma((60, 113), (66, 124), (78, 131), (89, 132.6), (100, 129), (107.4, 121), (111, 112), (114.6, 124), (110, 136), (100, 144), (88, 147.4), (75, 145), (64, 137), (58, 126))
    q.ombra_di(col, -0.8, 2.0, 1.0, 2.2, "stoffa"), stoffa(q, col, "stoffa", q.gonfia(col, 6, 6, 0.9), 0.8, 4.8)          # il collo, a coste
    q.tocca(0.9 * np.sign(np.sin(np.arctan2(y - 104, x - 86) * 34)), "stoffa", col), q.tocca(-2.0 * sfuma(q.forma((57, 104), (113, 104), (108, 121), (90, 134), (69, 129), dritta=True), 1.4), "stoffa")
    pett = q.forma((55, 153), (117, 152), (121, 178), (51, 178), dritta=True)
    for s, cx in ((-1, 60), (1, 112)):
        b = q.forma((cx + s * 14, 128.6), (cx + s * 24, 133), (cx + s * 7, 160), (cx - s * 4.4, 157), dritta=True)
        q.ombra_di(b, -1.4, 2.0, 0.9, 2.0, "stoffa"), stoffa(q, b, "jeans", q.gonfia(b, 2.4, 1.8, 0.6), 1.2 + 1.0 * (s > 0), 4.2)
        for d in (1.6, 8.0):
            cucitura(q, [(cx + s * (14.4 + d), 130 + d * 0.5), (cx - s * 3.4 + s * d * 1.1, 155.4 + d * 0.3)], "ottone", 4.0 + 0.8 * (s > 0))
    q.ombra_di(pett, -1, -1.6, 0.9, 1.8, "stoffa"), stoffa(q, pett, "jeans", q.gonfia(pett, 3, 2.4, 0.7), 1.4, 4.2), q.tocca(0.55 * nd_grana(np.random.default_rng(1006), q), "jeans")
    cucitura(q, [(56, 155.6), (116, 154.8)], "ottone", 5.0)
    for s, cx in ((-1, 59), (1, 111)):
        f = q.forma((cx - 6, 146), (cx + 6, 146), (cx + 5, 157), (cx - 5, 157), dritta=True) & ~q.forma((cx - 3.6, 148), (cx + 3.6, 148), (cx + 3, 153.6), (cx - 3, 153.6), dritta=True)
        q.ombra_di(f, -0.8, 1.4, 0.6, 1.8, ("jeans", "stoffa")), q.posa(f, "ottone", 2.4 + 0.34 * (x - cx) - 0.10 * (y - 151)), bottone(q, cx, 158.4, 2.4, "ottone", 2.0, 5.8)
    return m


def oliatore_clem(q, p):
    """L'oliatore di suo padre: il becco è lungo perché le cose che cigolano stanno sempre in fondo."""
    x, y = q.x, q.y
    ox, oy, g = 133.0, 159.0, 0.10
    palmo(q, p, (180, 126), (167, 125), (158, 130), (151, 141), (150, 153), (155, 166), (180, 172), raggio=9, alto=8, tono=-0.7)
    corpo, U, V = tornito(q, ox, oy, g, ((0, 17), (3, 19.4), (5, 19), (16, 18), (26, 14.4), (34, 9), (40, 5.0), (42, 4.4)), "ottone", 0.4, 5.4)
    q.tocca(-1.8, "ottone", corpo & (np.abs(U - 5.4) < 0.5)), q.tocca(1.2, "ottone", corpo & (np.abs(U - 4.2) < 0.6)), q.tocca(-1.4, "ottone", corpo & (np.abs(U - 26) < 0.4)), q.tocca(1.0, "ottone", corpo & (np.abs(U - 25) < 0.5))
    q.tocca(0.5 * nd_grana(np.random.default_rng(1007), q), "ottone", corpo), macchia(q, 123, 143, 4.4, 1.7, "ottone", 1008), macchia(q, 134, 130, 2.0, 1.2, "ottone", 1018)
    q.posa(corpo & (np.abs(V - 6.4 + 0.20 * (U - 6)) < 1.0) & (U > 10) & (U < 33), "bianco", 6.4)
    becco, U, V = tornito(q, ox, oy, g + 0.05, ((41, 4.0), (44, 3.6), (64, 2.5), (86, 1.5)), "ottone", 0.2, 5.4, 1.8)
    q.posa(becco & (V < -0.55 * np.interp(U, (41, 86), (4.0, 1.5))), "ottone", 0.6)
    ghi, _, V = tornito(q, ox, oy, g + 0.03, ((38.4, 6.4), (44.4, 5.8)), "ferro", 0.6, 5.4, 1.2)
    q.tocca(-1.8, "ferro", ghi & (np.mod(V, 2) < 0.9))
    a, b = ox + 86.6 * sin(g + 0.05), oy - 86.6 * cos(g + 0.05)          # la goccia, che aspetta
    q.posa(q.tondo(a + 1.6, b + 2.6, 1.7, 2.4), "ottone", 1.0), q.posa(q.tondo(a + 2.0, b + 2.2, 0.7), "bianco", 6.6)
    dito(q, p, [(172, 130), (160, 121.6), (148.6, 125.4)], 9.2, -0.4, unghia=1)          # il pollice, sulla spalla dell'oliatore
    # le dita, da sotto: nodose, l'olio nelle pieghe
    for i, (a0, b0, a1, b1) in enumerate(((158, 143, 139.4, 145.6), (157, 151, 136.4, 153.4), (158, 159, 137, 160.6))):
        dito(q, p, [(174, b0 + 3), (a0, b0 - 1.6), (a0 - 9, b0 - 0.4), (a1, b1)], 9.2 - 0.4 * i, -0.3, unghia=1)
        solco(q, [(a0 - 2, b0 - 5), (a0 - 3, b0 - 1.6), (a0 - 2, b0 + 2)], 1.3, 1.7), solco(q, [(a0 - 11, b0 - 4), (a0 - 12, b0 - 0.6), (a0 - 11, b0 + 3)], 1.2, 1.4)
    macchia(q, 160, 135, 3.0, 1.4, "pelle", 1009), macchia(q, 163, 149, 3.4, 1.4, "pelle", 1010)


@luogo("clem")
def _(q):          # il fienile, alle sei di sera: il portone spalancato sulla valle, il trattore di qualcuno, la gallina sulla trave
    x, y = q.x, q.y
    r = np.random.default_rng(1011)
    # le assi, con il sole che passa dalle fessure
    q.posa(np.ones_like(q.m, bool), "legno", 1.2 + 0.5 * np.sin(np.floor(x / 9) * 2.7) + 0.35 * np.sin(y * 0.5 + 2.0 * np.sin(np.floor(x / 9) * 5) + 0.7 * np.sin(x * 1.1)))
    q.posa(np.mod(x, 9) < 0.9, "buio", 0.4)
    for a, b0, b1 in ((18, 8, 60), (36, 14, 80), (54, 4, 40), (9, 22, 90)):
        q.posa(rett(q, a, b0, a + 1, b1), "ambra", 5.0), q.tocca(1.6 * campana((x - a) / 2.4) * (y > b0) * (y < b1), "legno")
    for a, w in ((18, 5), (36, 6), (9, 4)):          # le lame di luce nella polvere
        k = np.clip(1 - np.abs(x - a + (y - 20) * 0.42) / w, 0, 1) * (y > 20) * np.clip((130 - y) / 80, 0, 1)
        q.tocca(1.5 * k, ("legno", "buio"))
    # il portone
    v = q.forma((94, 170), (94, 12), (172, 6), (172, 170), dritta=True)
    q.posa(v, "alba", 1.6 + 0.052 * y), q.tocca(2.0 * campana(np.hypot((x - 150) / 30, (y - 62) / 26)), "alba", v)
    q.posa(v & q.tondo(148, 58, 9.0), "ambra", 5.4)
    for a, b, l in ((128, 26, 20), (156, 36, 15), (116, 44, 14)):
        q.posa(v & q.tondo(a, b, l, 1.6), "alba", 5.6)
    q.posa(v & (y > 78 - 5 * np.sin(x * 0.05 + 1.0)), "monte", 5.6), q.posa(v & (y > 86 + 2.4 * np.sin(x * 0.07 + 2.4)), "monte", 4.0)
    q.posa(v & (y > 93), "prato", 1.6 + 0.018 * (y - 93) + 0.6 * np.sin(y * 1.1 + 0.4 * np.sin(x * 0.3))), q.posa(v & (y > 93) & (np.abs(np.mod((x - 118) / np.clip(y - 90, 1, None) * 2.0, 1) - 0.5) < 0.14), "prato", 0.2), q.posa(v & (y > 93) & (y < 96.4 + 0.8 * np.sin(x * 0.2)), "ambra", 3.4)
    # il trattore: è qui da martedì, ma adesso parte
    a, b = 116, 112
    q.posa(q.tondo(a + 14, b + 0.6, 24, 2.4), "buio", 0.6)
    q.posa(q.forma((a + 6, b - 16), (a + 32, b - 15), (a + 33, b - 5), (a + 6, b - 4), dritta=True), "fuoco", 2.4 + 0.10 * (b - 6 - y)), q.posa(rett(q, a + 26, b - 24, a + 27.6, b - 15), "buio", 0.6), q.posa(rett(q, a + 31, b - 14, a + 33.4, b - 6), "acciaio", 4.4)
    q.tratto([(a + 8, b - 18), (a + 12, b - 24)], 1.2, "buio", 0.6), q.tratto([(a + 9.6, b - 25), (a + 14.4, b - 22.4)], 1.4, "buio", 0.8)
    q.posa(q.tondo(a + 4, b - 9, 10), "buio", 0.6), q.posa(q.tondo(a + 4, b - 9, 6.2), "fuoco", 2.8), q.posa(q.tondo(a + 4, b - 9, 2), "buio", 0.8), q.posa(q.tondo(a + 28, b - 4, 5), "buio", 0.6), q.posa(q.tondo(a + 28, b - 4, 2.6), "fuoco", 3.4)
    # lo stipite e l'architrave
    for k, t in ((rett(q, 89, 0, 97, 170), 2.4), (q.forma((86, 0), (172, 0), (172, 8), (86, 14), dritta=True), 2.0)):
        q.posa(k, "legno", t + 0.6 * np.sin(y * 0.9 + 1.3 * np.sin(x * 0.6)))
    q.posa(rett(q, 95.8, 12, 97, 170), "ambra", 4.6)
    # il fieno, sotto
    fi = y > 128 + 3.4 * np.sin(x * 0.11) + 2 * np.sin(x * 0.31)
    q.posa(fi & (x < 90), "ambra", 1.8)
    for _ in range(330):
        a, b, h = r.uniform(-4, 88), r.uniform(128, 168), r.uniform(-0.9, 0.9)
        q.tratto([(a, b), (a + 7 * cos(h), b + 7 * sin(h))], 0.9, "ambra", r.uniform(1.0, 4.6), sfila=(0.2, 0.4))
    # la trave, e la gallina che ci abita
    t = rett(q, -4, 109, 92, 118)
    q.ombra_di(t, -1.6, 3, 1.6, 1.8), q.posa(t, "legno", 3.4 + 0.6 * np.sin(y * 1.5 + 1.0 * np.sin(x * 0.17))), q.posa(t & (y < 110.2), "legno", 6.0), q.posa(t & (y > 116.6), "legno", 1.0)
    for a in (12, 40):
        q.posa(q.tondo(a, 113.6, 1.2), "buio", 0.6)
    a, b = 18, 97
    q.ombra_di(q.tondo(a, b, 14, 11), -2.4, 2.4, 1.8, 1.6)
    co = q.forma((a - 13, b - 17), (a - 9, b - 9), (a - 2, b - 6), (a + 5, b - 9), (a + 7, b - 17), (a + 9.4, b - 22), (a + 14, b - 23), (a + 17, b - 19), (a + 15.6, b - 13), (a + 15, b - 4), (a + 11, b + 6), (a + 3, b + 11), (a - 6, b + 9.6), (a - 12, b + 3), (a - 15, b - 6), (a - 17.4, b - 14))
    s_, _ = q.luce(q.gonfia(co, 9, 9, 1.0), giro=0.4)
    q.posa(co, "crema", 1.6 + 5.4 * s_)
    for i in range(11):          # le penne
        a0, b0 = a - 8 + (i % 4) * 4.6 + (i // 4) * 1.6, b - 3 + (i // 4) * 4.4
        q.tratto([(a0 - 2.2, b0), (a0, b0 + 2), (a0 + 2.4, b0 + 0.2)], 0.9, "crema", 2.4, su="crema", sfila=(0.2, 0.3))
    for i in range(4):
        q.tratto([(a - 9 + i * 1.6, b - 5 + i), (a - 13 + i * 0.8, b - 12 + i), (a - 16.4 + i * 1.8, b - 17.6 + i * 1.2)], 1.6, "crema", 3.0 + 0.9 * i, sfila=(0.1, 0.5))
    for i in range(3):
        q.posa(q.tondo(a + 9.4 + i * 2.4, b - 23.6 - (i == 1) * 1.0, 1.6, 2.0), "fuoco", 3.4)
    q.posa(q.forma((a + 16.4, b - 20), (a + 21, b - 18.2), (a + 16.4, b - 16.8), dritta=True), "ambra", 4.2), q.posa(q.tondo(a + 15.4, b - 14.4, 1.3, 2.2), "fuoco", 3.0), q.posa(q.tondo(a + 13.8, b - 19, 0.9), "buio", 0.2)
    for d in (-1, 4):
        q.tratto([(a + d, b + 10), (a + d + 0.4, b + 12.6)], 1.2, "ambra", 3.4)


# ---- Vivian

def vivian_dietro(q, p):
    q.posa(q.forma((56, 42), (49, 54), (47, 70), (49, 86), (55, 95), (62, 94), (66, 56)), "capelli", 0.8)
    q.chioma([[(56, 48), (49.6, 66), (52, 92)], [(62, 52), (57, 72), (59, 94)]], 8, 4.2, "capelli", 1.6, seme=1021, rilievo=1.8, disordine=0.3)


def spalle_nude(q, p, larga=0.0, pieghe=()):
    """Le spalle scoperte: il collo dipinto prima resta, e sotto si aprono le clavicole."""
    x, y = q.x, q.y
    prima = q.copia()
    q.collo_nudo = prima
    m = spalle(q, "pelle", p["buio"] - 0.1, p["chiaro"] - p["buio"] - 0.5, lucido=1.2, larga=larga, pieghe=pieghe)
    peso = np.clip((139 - y - 0.0060 * (x - 87) ** 2) / 9, 0, 1) * (prima.m == q.nomi.index("pelle"))
    q.t = np.where(peso > 0, prima.t * peso + q.t * (1 - peso), q.t).astype(np.float32)
    for s, cx in ((-1, 80), (1, 95)):          # le clavicole: luce sopra, ombra sotto
        a = [(cx, 146), (cx + s * 14, 141.6), (cx + s * 32, 138.6)]
        solco(q, [(u, v + 1.8) for u, v in a], 3.4, 1.5), q.tocca(0.9 * campana((y - np.interp(x * s, sorted(u * s for u, _ in a), [v for _, v in (a if a[0][0] * s < a[-1][0] * s else a[::-1])]) + 1.6) / 1.3) * campana((x - cx - s * 16) / 11), "pelle", m)
    q.tocca(-0.9 * campana(np.hypot((x - 87.4) / 3.4, (y - 148) / 3)), "pelle", m)
    return m


def mezza_vivian(q, p, u):
    """Sorride da una parte: l'altra la tiene per le battute di pausa."""
    x, y = q.x, q.y
    q.tocca(1.3 * campana(np.hypot((x - 60) / 3.6, (y - 92) / 13)), "pelle", q.viso)          # il riflettore, di taglio, da dietro
    for a, b, l in ((74, 85.6, 7.4), (103.4, 85.0, 6.4)):          # le notti, sotto gli occhi: appena
        solco(q, [(a - l, b - 1.0), (a, b + 1.4), (a + l, b - 0.8)], 1.3, 1.0)
    if u in ("serio", "parla", "chiusi"):
        solco(q, [(105.4, 101), (108.4, 105.6), (107.4, 111)], 1.7, 1.7), q.tocca(0.9 * campana(np.hypot((x - 110) / 3, (y - 99) / 4)), "pelle", q.viso)


def vivian_davanti(q, p):
    x, y = q.x, q.y
    L = lustro_onde(q, 13.0, 2)
    # onde corte, fatte con le dita e il pettine: la riga da un lato, e tutto scende da lì
    m = q.forma((58, 90), (51, 82), (47, 70), (46.6, 54), (51, 38), (62, 25), (78, 19), (96, 19), (111, 26), (120.6, 39), (123.4, 54), (121.6, 70), (118.4, 82), (114.6, 78), (115.6, 66), (113.4, 55), (107, 47), (101, 41.6), (92, 47), (80, 53), (69, 56), (62.6, 63), (62, 74), (63.4, 84))
    ombra_capelli(q, m, 2.0), q.posa(m, "capelli", 1.0)
    onde(q, [[(101, 21), (76, 24), (57, 40), (49, 60), (52, 84)], [(102, 25), (82, 32), (65, 46), (56, 62), (58, 86)], [(102, 31), (90, 40), (75, 49), (63, 58), (61, 80)], [(102, 37), (95, 44), (82, 51), (70, 56), (62, 66)]], 24, 5.4, 1.9, 1022, L, ampie=2.6, passo=17.0, disordine=0.2, punta=0.35)
    onde(q, [[(103, 21), (115, 32), (121, 50), (119, 78)], [(103, 27), (111, 38), (117, 54), (117, 76)], [(103, 34), (108, 42), (113, 52), (116, 66)]], 13, 5.0, 2.7, 1023, L, ampie=2.2, passo=17.0, disordine=0.2, punta=0.35)
    # la ciocca d'argento
    for d, w, t in ((0.0, 5.0, 4.6), (3.2, 3.8, 5.6), (-2.8, 3.4, 3.6)):
        c_ = [(102, 24 + d), (92, 30 + d * 1.0), (83, 29.6 + d), (74, 37 + d), (69, 45 + d), (59, 47 + d), (54, 57 + d), (55.4, 67 + d * 0.8)]
        q.ciocca(c_, w, "grigi", t, rilievo=2.8, lustro=L, forza=1.8, punta=0.3, radice=0.12, riga=0.9, seme=d)
    for pt, t_ in (([(50.6, 64), (53, 71), (51.6, 78), (54, 86)], 3.4), ([(54, 66), (56.6, 73), (55, 80)], 2.6), ([(117.6, 58), (119.6, 65), (117.6, 72)], 4.4)):          # e qualche filo alle tempie
        q.ciocca(pt, 1.7, "grigi", t_, rilievo=1.6, punta=0.6, radice=0.3)
    q.tratto([(102.4, 38), (102.6, 29), (103, 21)], 1.2, "capelli", 0.2, sfila=(0.1, 0.4))
    # il ricciolo sulla guancia, disegnato
    c_ = [(57, 74), (54.6, 84), (58, 91.6), (64, 91), (65.4, 86.6), (62.6, 85)]
    q.ombra_di(q.forma(*c_), -0.8, 1.6, 0.7, 1.4, "pelle"), q.ciocca(c_, 4.4, "capelli", 2.2, rilievo=2.4, lustro=L, forza=2.4, punta=0.5, radice=0.2, riga=0.5)
    c_ = [(117, 68), (118.6, 77), (115.6, 83.4), (111.8, 82.6)]
    q.ciocca(c_, 3.6, "capelli", 2.8, rilievo=2.4, lustro=L, forza=2.4, punta=0.5, radice=0.2)
    # gli orecchini: tre gocce, una sotto l'altra
    for cx, b0, g in ((52.8, 96, 1.0), (117.6, 90, 0.9)):
        k = q.forma((cx - 2.6, b0), (cx + 2.6, b0), (cx + 4.4, b0 + 14), (cx + 3, b0 + 34), (cx - 3, b0 + 34), (cx - 4.4, b0 + 14))
        q.ombra_di(k, -1.8, 2.0, 1.2, 1.6, "pelle"), bottone(q, cx, b0, 2.2 * g, "gemma", 3.0, 7.0)
        b = b0 + 2.6
        for l, w in ((8.0, 2.6), (10.0, 3.3), (13.0, 4.0)):
            q.tratto([(cx, b - 1), (cx, b + 2)], 1.0, "gemma", 5.0)
            k = q.forma((cx, b + 1), (cx + w * 0.55 * g, b + l * 0.5), (cx + w * g, b + l * 0.76), (cx, b + l), (cx - w * g, b + l * 0.76), (cx - w * 0.55 * g, b + l * 0.5))
            q.posa(k, "gemma", 3.2 + 0.7 * (x - cx) - 0.10 * (y - b - 6)), q.posa(k & (x > cx) & (y > b + l * 0.6), "gemma", 6.2), q.posa(q.tondo(cx - w * 0.36, b + l * 0.70, 0.8), "gemma", 7.0)
            b += l


def abito_vivian(q, p):
    """Raso blu notte, drappeggiato davanti: si sente, quando si siede."""
    x, y = q.x, q.y
    m0 = spalle_nude(q, p, p.get("larga", 0), ((24, 158, 9, 13, 0.3, 3.0), (148, 158, 9, 13, -0.3, 3.0)))
    m = q.forma((29, 139), (38, 137.4), (50, 145), (66, 153), (86, 157.4), (106, 153), (122, 144), (133, 136.6), (142, 138.6), (140, 152), (142, 182), (28, 182), (31, 154))
    q.ombra_di(m, -0.8, -1.6, 1.0, 1.8, "pelle"), q.ombra_di(m, -1.4, 1.8, 1.0, 1.6, "pelle")
    z = q.gonfia(m, 9, 8, 1.2)
    for b, al, g in ((4.6, 2.6, 0.0), (10.4, 2.4, 0.3), (17.0, 2.2, 0.6)):          # il drappeggio: tre pieghe che pendono dalle spalle
        c_ = 138.4 + b + (19.4 - b * 0.35) * (1 - np.clip(np.abs(x - 86 - g) / 52, 0, 1) ** 1.7)
        z += al * campana((y - c_) / 1.7)
    stoffa(q, m, "stoffa", z, 0.5, 4.4, lucido=3.4, quanto=8, giro=0.3)
    q.tocca(0.8 * np.sin(x * 0.22 + 0.9 * np.sin(y * 0.2)) * (y > 156), "stoffa", m)
    q.tratto([(38, 138), (50, 145.8), (66, 153.8), (86, 158.2), (106, 153.8), (122, 144.8), (133, 137.4)], 1.1, "stoffa", 6.0, su="stoffa")
    # il guanto che ha ancora addosso: l'orlo passa sul braccio
    g_ = q.forma((143, 156), (152, 152.6), (164, 153.4), (184, 160), (184, 184), (142, 184), (141.6, 168))
    q.ombra_di(g_, -1.0, -1.6, 0.9, 1.9, "pelle")
    z = q.gonfia(g_, 8, 7, 1.0)
    for a, b, h, l in ((150, 163, 0.5, 8), (158, 161, 0.2, 9), (164, 166, -0.3, 8)):
        z += 1.4 * campana(np.hypot(((x - a) * -sin(h) + (y - b) * cos(h)) / 1.2, ((x - a) * cos(h) + (y - b) * sin(h)) / l))
    stoffa(q, g_, "raso", z, 1.6, 4.6, lucido=2.4, quanto=9, giro=0.35), q.tratto([(142.4, 157.4), (152, 154), (164, 154.8), (184, 161.4)], 1.2, "raso", 6.4, su="raso"), q.tratto([(142.4, 159.4), (152, 156.2), (164, 157), (184, 163.6)], 0.9, "raso", 1.8, su="raso")
    r = np.random.default_rng(1024)          # le luci sul raso
    for _ in range(16):
        a, b = r.uniform(40, 138), r.uniform(150, 164)
        if q.m[int(b * K), int(a * K)] == q.nomi.index("stoffa"):
            q.posa(q.tondo(int(a) + 0.5, int(b) + 0.5, 0.6), "gemma", r.uniform(3, 6.4))
    return m


def guanto_vivian(q, p):
    """Se n'è sfilato uno: quando si toglie anche l'altro, comincia il pezzo."""
    x, y = q.x, q.y
    def pezzo(punti, base_, pieghe=(), ombra=2.0, raggio=5):
        k = q.forma(*punti)
        q.ombra_di(k, -1.4, 2.0, 1.0, ombra)
        z = q.gonfia(k, raggio, raggio * 0.9, 0.8)
        for a, b, h, l in pieghe:
            z -= 1.5 * campana(np.hypot(((x - a) * -sin(h) + (y - b) * cos(h)) / 1.0, ((x - a) * cos(h) + (y - b) * sin(h)) / l))
        stoffa(q, k, "raso", z, base_, 5.0, lucido=1.6, quanto=9, giro=0.36)
        return k
    # il braccio, nudo
    palmo(q, p, (-8, 180), (-8, 146), (0, 138), (10, 136), (19, 142), (21, 154), (18, 168), (16, 180), raggio=9, alto=8, tono=-0.7)
    # il manicotto, che pende dal pugno
    pezzo(((20, 150), (35, 149), (39, 158), (43, 168), (46, 182), (16, 182), (16, 168), (17, 158)), 1.2, ((27, 164, 1.45, 14), (34, 166, 1.3, 14), (22, 168, 1.7, 10)))
    # le dita vuote, che ricadono da una parte: quattro, e il pollice dall'altra
    for i, (pt, w) in enumerate((([(33, 118), (39, 110), (44.6, 112), (46.4, 120)], 7.6), ([(23, 122), (14, 116), (7, 119), (4, 129)], 8.2), ([(24, 117), (15, 107), (6, 108), (1.6, 117)], 8.6), ([(27, 113), (21, 99), (12, 96), (6, 102)], 8.8), ([(31, 112), (31, 97), (25, 88.6), (17, 88.6)], 8.8))):
        fin, k, u, s, (tx, ty) = q.nastro(pt, lambda v: w / 2 * (1 - 0.08 * v))
        z = np.zeros(q.m.shape, bool)
        z[fin] = k
        q.ombra_di(z, -1.2, 2.0, 0.9, 2.6)
        d = -ty * u * 0.62 + tx * u * -0.50 + np.sqrt(np.clip(1 - u * u, 0, 1)) * 0.6
        q.posa(z, "raso", 0.0)
        q.t[fin][k] = (0.8 + 5.4 * np.clip(d + 0.08, 0, 1) - 1.5 * campana((s - 0.44) / 0.05) - 1.0 * campana((s - 0.70) / 0.04) - 1.6 * (np.abs(u) > 0.84))[k]
    pezzo(((20, 142), (19.6, 128), (21, 117), (27, 110), (34, 111), (38, 119), (37, 130), (35, 142)), 1.4, ((29, 134, 0.2, 5),))
    for a in (24.6, 28.6, 32.6):          # le tre costure sul dorso
        cucitura(q, [(a, 117), (a - 0.6 + (a - 28.6) * 0.1, 128)], "raso", 1.6, 2.0)
    # la mano: dita lunghe, lo smalto dello stesso rosso
    for i, (b0, a1) in enumerate(((136.0, 37.4), (143.0, 39.6), (149.8, 38.8), (156.2, 35.8))):
        dito(q, p, [(3, b0 + 3.4), (13, b0 - 1.4), (25, b0 - 1.6), (a1, b0 + 1.4)], 7.4 - 0.5 * (i == 3), -0.2)
        a, b = a1 + 0.2, b0 + 1.7
        k = q.tondo(a, b, 3.2, 1.8, 0.24)
        q.posa(k, "smalto", 2.6), q.posa(q.tondo(a + 0.6, b - 0.6, 1.6, 0.6, 0.24), "smalto", 5.4)
    dito(q, p, [(3, 143), (9, 132), (18, 127.6), (28, 130.6)], 7.8, 0.0)
    k = q.tondo(28.6, 130.8, 3.1, 1.9, 0.36)
    q.posa(k, "smalto", 2.6), q.posa(q.tondo(29.2, 130.2, 1.6, 0.6, 0.36), "smalto", 5.4)


@luogo("vivian")
def _(q):          # il locale sulla costa, dopo mezzanotte: il coperchio alzato, la tastiera, un riflettore ambra che cerca lei
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "fuoco", 0.4 + 0.55 * np.sin(x * 2 * pi / 15 + 0.6 * np.sin(y * 0.03)) + 0.5 * campana(np.hypot((x - 60) / 60, (y - 70) / 60)))          # il sipario
    # il riflettore, in alto a sinistra, e il suo cono
    a, b = 16, 15
    h = np.arctan2(y - b, x - a)
    d = np.hypot(x - a, y - b)
    cono = np.clip(1 - np.abs(h - 0.86) / 0.44, 0, 1) ** 0.7 * (d > 8) * np.clip(1.15 - d / 170, 0, 1)
    q.tocca(2.0 * cono, "fuoco")
    rr = grana_pixel(1025, H + 2)
    k = (cono > 0.22 + 0.75 * rr) & (d < 130)
    q.posa(k, "ambra", 0.2 + 3.0 * cono * np.clip(1.2 - d / 90, 0.3, 1))
    q.tratto([(6, -2), (12, 8)], 3.0, "buio", 0.6), q.tratto([(3, 4), (20, -2)], 1.6, "buio", 1.4)
    k = q.forma((6.6, 8), (17, 1.6), (27.4, 14), (13, 24), dritta=True)
    q.posa(k, "buio", 1.0 + 0.10 * (x - 6)), q.tocca(1.4, "buio", k & (np.mod((x - y) * 0.7, 3) < 0.8))
    k = q.tondo(20.4, 19.2, 9.0, 4.0, -0.60)
    q.posa(k, "acciaio", 3.6), q.posa(q.tondo(20.8, 19.8, 7.6, 3.0, -0.60), "ambra", 5.0), q.posa(q.tondo(21.2, 20.2, 4.6, 1.7, -0.60), "acciaio", 7.0), q.tocca(2.0 * campana(np.hypot(x - 22, y - 22) / 11), ("fuoco", "ambra", "buio"))
    # il coperchio, alzato: nero, lucido, con dentro tutta la sala
    c_ = q.forma((92, 74), (108, 22), (122, 8), (146, 2), (176, -2), (176, 98), (92, 98), dritta=False) & (y < 96)
    q.ombra_di(c_, -3, 2, 2.2, 1.2)
    q.posa(c_, "buio", 0.7 + 0.5 * campana(np.hypot((x - 150) / 26, (y - 40) / 40)))
    lat = (x - 104) * 0.90 - (y - 40) * -0.36
    q.posa(c_ & ~q.forma((95.4, 76), (111, 25), (124, 11.4), (147, 5.4), (180, 1.4), (180, 104), (95, 104), dritta=False), "ambra", 3.4)          # il filo di luce sull'orlo
    k = np.clip(1 - np.abs(x + y * 0.42 - 172) / 11, 0, 1) * np.clip((y - 6) / 20, 0, 1)
    q.tocca(3.2 * k, "buio", c_)
    for a0, b0, g in ((130, 40, 1.4), (138, 30, 1.0), (126, 56, 1.0), (158, 64, 1.2), (164, 30, 0.9)):          # le candele dei tavolini, riflesse
        q.tocca(2.0 * campana(np.hypot(x - a0, y - b0) / 4), "buio", c_), q.posa(q.tondo(a0, b0, g, g * 1.5), "ambra", 4.4)
    # la cassa: l'oro della tavola armonica, le corde
    k = q.forma((92, 96), (176, 86), (176, 106), (92, 112), dritta=True)
    q.posa(k, "ambra", 1.6 + 0.02 * (x - 92)), q.posa(k & (np.mod((x - 60) * 0.5 + (y - 90) * 1.4, 3.4) < 0.7), "ambra", 4.4), q.tocca(-1.2 * np.clip((96 - y) / 8 + 0.2, 0, 1), "ambra", k)
    q.tratto([(146, 94), (157, 50)], 2.0, "buio", 0.3), q.tratto([(146.8, 94), (157.8, 50)], 0.8, "ambra", 3.0)          # l'asta
    k = q.forma((92, 110), (176, 103), (176, 114), (92, 121), dritta=True)
    q.posa(k, "buio", 0.7), q.posa(k & (y < 112 - (x - 92) * 0.083), "ambra", 4.0)
    q.posa(scritta(q, "PACIFIC", 147, 108), "ambra", 4.0)
    # i tasti
    ta = q.forma((92, 121), (176, 114), (176, 142), (92, 150), dritta=True)
    f = y + (x - 92) * 0.083          # quota lungo il tasto
    q.posa(ta, "acciaio", 5.4 + 0.012 * (x - 92)), q.posa(ta & (f > 146), "acciaio", 3.0), q.posa(ta & (np.mod(x - 92 + (f - 121) * -0.10, 7.6) < 0.8), "buio", 1.4)
    for i in range(12):
        if i % 7 in (2, 6):
            continue
        a0 = 92 + 7.6 * (i + 1) - 2.3
        k = ta & (x > a0) & (x < a0 + 4.8) & (f < 137.6)
        q.ombra_di(k, 1.2, 1.2, 0.6, 1.4, "acciaio"), q.posa(k, "buio", 0.4), q.posa(k & (x < a0 + 1.0) & (f < 135), "buio", 3.4), q.posa(k & (f > 135.6), "buio", 1.8)
    q.tocca(-1.6 * np.clip((124 - f) / 3, 0, 1), "acciaio", ta)
    k = q.forma((92, 150), (176, 142), (176, 170), (92, 170), dritta=True)
    q.posa(k, "buio", 0.6), q.posa(k & (f < 151), "ambra", 3.6)
    # sotto il cono, la sala: i tavolini
    q.posa((y > 126) & (x < 92), "buio", 1.0)


# ---- Marigold

def crespi_lunghi(q, guide, quante, largo, base_, seme, L, passo=9.0, ampie=1.8, disordine=1.2):
    """Capelli lunghi e crespi: tante ciocche sottili che serpeggiano, e fra una e l'altra passa la luce."""
    onde(q, guide, quante, largo, base_, seme, L, ampie=ampie, passo=passo, fase=seme * 1.3, disordine=disordine, punta=0.4)
    onde(q, guide, quante // 2, largo * 0.55, base_ + 1.3, seme + 1, L, ampie=ampie * 1.4, passo=passo * 0.8, fase=seme * 0.7, disordine=disordine * 1.8, punta=0.6)


def chitarra_marigold(q):
    """Il manico della chitarra, che le spunta da dietro la spalla: la paletta con le chiavette, i tasti, sei corde."""
    x, y = q.x, q.y
    a0, b0, a1, b1 = 138.0, 172.0, 156.0, 24.0
    h = np.hypot(a1 - a0, b1 - b0)
    ux, uy = (a1 - a0) / h, (b1 - b0) / h
    U, V = (x - a0) * ux + (y - b0) * uy, (x - a0) * -uy + (y - b0) * ux
    k = (U > 0) & (U < h - 24) & (np.abs(V) < 5.0)
    q.ombra_di(k, -2, 2, 1.4, 1.8), q.posa(k, "legno", 1.4 + 0.10 * V), q.posa(k & (V > 4.0), "legno", 5.6), q.posa(k & (V < -4.0), "legno", 3.4)
    for i in range(18):
        u = (h - 24) * (1 - 2 ** (-i / 9.0)) / (1 - 2 ** (-2.0))
        q.posa(k & (np.abs(U - (h - 24) + u) < 0.55), "metallo", 5.4)
        if i in (3, 5, 7, 9):
            q.posa(k & (np.hypot(U - (h - 24) + u - 5, V) < 1.5), "bianco", 6.0)
    pal = q.forma(*[(a0 + ux * u - uy * v, b0 + uy * u + ux * v) for u, v in ((h - 25, -5.2), (h - 21, -7.0), (h - 4, -8.4), (h, -6.0), (h - 1.4, 0), (h, 6.0), (h - 4, 8.4), (h - 21, 7.0), (h - 25, 5.2))], dritta=True)
    q.posa(pal, "legno", 3.6 + 0.16 * V), q.posa(pal & (V > 6.0), "legno", 6.0), q.posa((np.abs(U - (h - 24.4)) < 1.0) & (np.abs(V) < 5.2), "bianco", 6.0)
    for i in range(3):
        for s in (-1, 1):
            u = h - 19 + i * 6.4
            a, b = a0 + ux * u - uy * s * 10.4, b0 + uy * u + ux * s * 10.4
            q.tratto([(a0 + ux * u - uy * s * 6, b0 + uy * u + ux * s * 6), (a, b)], 1.2, "metallo", 4.0), q.posa(q.tondo(a, b, 1.9, 2.3), "bianco", 4.4 + 1.0 * (s > 0)), q.posa(q.tondo(a0 + ux * u - uy * s * 4.4, b0 + uy * u + ux * s * 4.4, 1.2), "metallo", 6.0)
    for v in (-2.6, 0.0, 2.6):
        q.posa((U > 0) & (U < h - 24) & (np.abs(V - v) < 0.34), "legno", 4.6)


def marigold_dietro(q, p):
    chitarra_marigold(q)
    m = q.forma((86, 14), (64, 17), (48, 30), (40, 50), (35, 74), (31, 98), (28, 120), (32, 142), (44, 152), (62, 146), (66, 110), (106, 110), (110, 146), (126, 152), (138, 140), (141, 118), (137, 94), (134, 70), (129, 48), (120, 29), (106, 17))
    q.posa(m, "capelli", 1.0)
    L = np.clip(fascia(q, [(34, 82), (46, 74), (60, 74)], 6) + fascia(q, [(112, 70), (126, 72), (138, 84)], 6) + 0.7 * fascia(q, [(28, 124), (42, 118), (56, 120)], 5) + 0.8 * fascia(q, [(114, 118), (128, 116), (142, 122)], 5), 0, 1)
    crespi_lunghi(q, [[(62, 26), (46, 50), (37, 84), (31, 116), (34, 146)], [(64, 34), (54, 62), (48, 92), (44, 122), (46, 150)], [(66, 44), (60, 72), (58, 100), (58, 126), (60, 146)]], 40, 3.8, 2.4, 1031, L)
    crespi_lunghi(q, [[(106, 40), (112, 70), (112, 100), (112, 124), (112, 146)], [(110, 32), (122, 60), (126, 92), (127, 120), (126, 149)], [(112, 26), (129, 52), (135, 86), (139, 116), (136, 142)]], 36, 3.8, 3.2, 1033, L)
    r = np.random.default_rng(1035)
    for i in range(46):          # quelli che non stanno con gli altri
        s = 1 if i % 2 else -1
        t = r.uniform(0.1, 1)
        a, b = (np.interp(t, (0, 0.3, 0.7, 1), (118, 132, 138, 139)), 26 + 116 * t) if s > 0 else (np.interp(t, (0, 0.3, 0.7, 1), (54, 38, 32, 30)), 26 + 116 * t)
        q.ciocca([(a - s * 3, b), (a + s * r.uniform(1, 3), b + r.uniform(-1, 3)), (a + s * r.uniform(2, 6), b + r.uniform(2, 7)), (a + s * r.uniform(1, 6), b + r.uniform(7, 11))], 1.5, "capelli", r.uniform(3.0, 5.4), punta=0.6, radice=0.2)


def guance_marigold(q, p, u):
    if u in ("serio", "parla", "chiusi"):          # il sorriso sta lì anche quando non lo usa
        for a, b in (((76.6, 100.6), (73.0, 105)), ((106, 99.6), (109.4, 104))):
            solco(q, [a, b, (b[0] + 0.4, b[1] + 4)], 1.6, 1.3)
        for a in (69, 110.4):
            q.tocca(0.9 * campana(np.hypot((q.x - a) / 4, (q.y - 96) / 4)), "pelle", q.viso)


def efelidi_marigold(q):
    """Lentiggini: tante, piccole, sulle guance, sul naso e sulla fronte. Si mettono alla fine, un pixel per volta."""
    r = np.random.default_rng(1036)
    k_ = q.nomi.index("pelle")
    fatti = set()
    for _ in range(150):
        c0, c1, s0, s1 = ((70, 96, 5.6, 4.0), (105, 95, 4.6, 3.8), (90.6, 91, 5, 4.0), (88, 66, 12, 4))[r.choice(4, p=(0.38, 0.30, 0.22, 0.10))]
        i, j = int(r.normal(c1, s1)), int(r.normal(c0, s0))
        if any((i + a, j + b) in fatti for a in (-1, 0, 1) for b in (-1, 0, 1)):
            continue
        z = (slice(i * K, i * K + K), slice(j * K, j * K + K))
        if (q.m[z] == k_).all():
            fatti.add((i, j))
            v = float(q.t[z].mean())
            q.t[z] = v - (r.choice((1.8, 2.4, 2.8)) if v > 6.4 else 1.3)
            q.fermi[i, j] = True


def calendula(q, a, b, g, seme, giro=0.0):
    """Una calendula: tre giri di petali arricciati, dall'arancio bruciato fuori al giallo dentro."""
    x, y = q.x, q.y
    r = np.random.default_rng(seme)
    k = q.tondo(a, b, g + 0.6)
    q.ombra_di(k, -0.9, 2.0, 0.8, 2.2)
    d, h = np.hypot(x - a, y - b), np.arctan2(y - b, x - a) + giro
    q.posa(d < g + 0.5, "fiore", 0.4)          # il buio fra lei e i capelli
    for raggio, n, t in ((g * 1.06, 9, 2.8), (g * 0.74, 8, 4.4), (g * 0.42, 6, 5.8)):
        fase = r.uniform(0, 6)
        o = raggio * (0.80 + 0.21 * np.abs(np.cos(h * n / 2 + fase)) ** 0.5)
        k = d < o
        q.posa(k, "fiore", t + 0.10 * (x - a) - 0.12 * (y - b)), q.posa(k & (np.abs(np.cos(h * n / 2 + fase)) < 0.22) & (d > raggio * 0.45), "fiore", t - 1.8), q.posa((d < o + 0.1) & (d > o - 0.7) & (y > b), "fiore", t - 1.4)
    q.posa(d < g * 0.16, "fiore", 2.0)


def marigold_davanti(q, p):
    x, y = q.x, q.y
    L = np.clip(fascia(q, [(42, 72), (52, 46), (68, 32), (104, 31), (120, 44), (130, 70)], 5.0) + 0.6 * fascia(q, [(36, 112), (50, 106), (60, 108)], 5), 0, 1)
    m = q.forma((87, 15), (66, 18), (50, 32), (43, 52), (40, 74), (40, 98), (44, 116), (53, 112), (56.6, 96), (56.4, 80), (58.6, 66), (64, 54), (75, 44), (87.6, 38), (98, 43), (107, 52), (112.4, 64), (115, 78), (116.4, 94), (119, 108), (128, 110), (132, 92), (131, 70), (127, 48), (118, 30), (104, 18))
    ombra_capelli(q, m, 2.4), q.posa(m, "capelli", 1.2)
    crespi_lunghi(q, [[(86, 17), (62, 26), (48, 52), (43, 82), (45, 114)], [(86, 24), (66, 34), (54, 58), (49, 84), (49, 112)], [(87, 34), (74, 42), (62, 56), (57, 72), (54, 96)]], 34, 3.8, 2.8, 1037, L, disordine=0.8)
    crespi_lunghi(q, [[(88, 17), (110, 26), (125, 50), (129, 78), (125, 108)], [(88, 24), (106, 34), (119, 56), (123, 80), (121, 106)], [(88, 34), (100, 42), (110, 56), (115.6, 74), (117.4, 96)]], 28, 3.8, 3.6, 1039, L, disordine=0.8)
    for i, (pt, w) in enumerate((([(70, 46), (63, 56), (61, 66), (57, 74)], 1.6), ([(104, 48), (110, 57), (111, 67), (116, 76)], 1.6), ([(82, 38), (76, 44), (75, 51)], 1.3), ([(94, 39), (100, 44), (101, 50)], 1.3))):
        q.ombra_di(q.forma(*pt, *[(a + 1, b) for a, b in pt[::-1]]), -0.6, 1.4, 0.6, 0.9, "pelle"), q.ciocca(pt, w, "capelli", 5.0, punta=0.6, radice=0.2, seme=i)
    # gli occhiali lilla, tirati su
    for s, a, b, w in ((-1, 74.6, 50.6, 10.2), (1, 101.4, 49.8, 9.6)):
        f, d = q.tondo(a, b, w, w * 0.94), q.tondo(a, b, w - 1.5, w * 0.94 - 1.5)
        q.ombra_di(f, -1.4, 3.0, 1.0, 2.4, ("pelle", "capelli", "peli"))
        q.posa(d, "lilla", 2.4 + 0.20 * (y - b) + 0.10 * (x - a)), q.posa(f & ~d, "oro", 2.8 + 0.7 * (s > 0) + 0.08 * (x - a) - 0.14 * (y - b)), q.posa(f & ~d & (y < b - w * 0.5) & (x > a - 4), "oro", 5.8)
        r_ = (x - a) + (y - b) * 0.9
        q.posa(d & (np.abs(r_ + w * 0.30) < 1.6), "lilla", 6.0), q.posa(d & (np.abs(r_ - w * 0.14) < 0.6), "lilla", 5.4)
    q.tratto([(84.4, 48.4), (88, 45.8), (92, 48)], 1.8, "oro", 4.6)
    q.tratto([(64.6, 49.6), (58.6, 54), (53.6, 63)], 1.6, "oro", 3.0), q.tratto([(110.8, 48.6), (115, 53), (118.6, 62)], 1.6, "oro", 4.6)
    # la coroncina: calendule e foglie, legate stamattina
    giro_ = [(47, 58), (50.6, 47), (57, 37.4), (66, 30), (77, 25.4), (88.6, 24), (100, 25.6), (110.6, 30.6), (118.8, 38.6), (124.4, 49), (127, 60)]
    q.tratto(giro_, 3.0, "foglia", 1.0)
    for i, (a, b) in enumerate(lungo_la(giro_, 7.4)):
        h = np.arctan2(b - 70, a - 87) + (0.55 if i % 2 else -0.55)
        pt = [(a, b), (a + 4.6 * cos(h), b + 4.6 * sin(h)), (a + 11.4 * cos(h), b + 11.4 * sin(h))]
        q.ciocca(pt, 4.8, "foglia", 3.6 + 0.8 * (a > 87), rilievo=2.4, punta=0.6, radice=0.4)
    fiori = ((47, 57, 6.0), (127, 58, 5.6), (51.6, 43.6, 7.0), (122.4, 43.6, 6.6), (61, 32.4, 7.6), (114, 32, 7.2), (74.6, 25.4, 8.0), (101.6, 25.2, 7.8), (88, 23, 8.6))
    for i, (a, b, g) in enumerate(fiori):
        calendula(q, a, b, g, 1040 + i, i * 0.7)


def ricami_marigold(q, p):
    """La camicia bianca della nonna: cotone arricciato, e il ricamo a punto pieno che gira intorno al collo."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.6, 5.0, pieghe=((22, 154, 2.4, 14, -0.3, 1.8), (36, 160, 2.0, 11, -0.15, 1.5), (150, 154, 2.4, 14, 0.3, 1.8), (136, 160, 2.0, 11, 0.15, 1.5), (62, 158, 1.8, 10, 0.2, 1.4), (76, 162, 1.6, 9, 0.1, 1.2), (100, 162, 1.6, 9, -0.1, 1.2), (113, 158, 1.8, 10, -0.2, 1.4)), larga=p.get("larga", 0))
    pelle_da(q, (58, 106), (59, 128), (68, 143), (87, 150), (104, 142), (112, 128), (112, 106))
    giro_ = [(57.6, 127), (68, 143), (87, 150.4), (104.4, 142), (113.4, 127)]
    for dy, w, mat, t in ((3.4, 9.0, "stoffa", 4.0),):          # la fascia del collo
        fin, k, u, s, _ = q.nastro([(a, b + dy) for a, b in giro_], w / 2)
        z = np.zeros(q.m.shape, bool)
        z[fin] = k
        q.ombra_di(z, -0.8, 1.8, 0.8, 1.8, "stoffa"), q.ombra_di(z, 0.4, -1.4, 0.8, 1.4, "pelle"), q.posa(z, mat, t + 0.016 * (x - 60))
    q.tratto(giro_, 1.3, "filo_r", 2.8), q.tratto([(a + (a - 87) * 0.05, b + 7.6) for a, b in giro_], 1.2, "filo_r", 2.8)
    for i, (a, b) in enumerate(lungo_la([(a + (a - 87) * 0.02, b + 3.8) for a, b in giro_], 6.4)):
        if i % 2:
            for h in range(5):
                q.posa(q.tondo(a + 1.7 * cos(h * 1.257), b + 1.7 * sin(h * 1.257), 1.1), "filo_r" if i % 4 == 1 else "filo_b", 3.4)
            q.posa(q.tondo(a, b, 0.9), "oro", 5.4)
        else:
            q.tratto([(a - 2, b + 1), (a, b - 1.2), (a + 2, b + 1)], 1.1, "foglia", 3.6)
    for s in (-1, 1):          # i rami di fiori, sulle due spalle
        for i in range(4):
            a, b = 87 + s * (34 + i * 9.6), 139.6 + i * 4.8
            q.tratto([(a - s * 5, b - 2), (a, b + 1.6), (a + s * 5, b + 3)], 1.1, "foglia", 3.0), q.ciocca([(a - s * 1, b + 1), (a - s * 2.6, b + 5.6)], 2.4, "foglia", 3.6), q.ciocca([(a + s * 1, b + 2), (a + s * 2.6, b - 2.6)], 2.4, "foglia", 4.2)
            mat, t = (("filo_r", 3.0), ("oro", 4.2), ("filo_b", 3.0), ("filo_r", 3.4))[i]
            for h in range(6):
                q.posa(q.tondo(a + 2.5 * cos(h * 1.047 + 0.4), b + 2.4 * sin(h * 1.047 + 0.4), 1.4), mat, t + 0.6 * cos(h * 1.047 - 0.4))
            q.posa(q.tondo(a, b, 1.1), "oro" if mat != "oro" else "filo_r", 5.4 if mat != "oro" else 2.4)
    q.tratto([(87, 158), (86, 163), (82, 168)], 1.2, "filo_r", 2.4), q.tratto([(87.6, 158), (90, 163), (91.4, 168)], 1.2, "filo_r", 3.6)          # il laccio
    # la tracolla della chitarra, tessuta a losanghe
    tr = q.forma((116, 128), (127, 131), (112, 148), (96, 178), (82, 178), (100, 148), dritta=True)
    q.ombra_di(tr, -1.6, 2.0, 1.0, 2.2)
    U, V = (x - 121) * -0.52 + (y - 130) * 0.854, (x - 121) * 0.854 + (y - 130) * 0.52
    stoffa(q, tr, "filo_b", q.gonfia(tr, 3, 2, 0.6), 0.8, 2.6)
    zz = np.abs(np.mod(U, 9) - 4.5) + np.abs(V)
    q.posa(tr & (zz < 4.4), "oro", 3.6), q.posa(tr & (zz < 2.4), "filo_r", 2.8), q.posa(tr & (np.abs(np.abs(V) - 5.4) < 0.5), "oro", 4.6)
    return m


def ciocche_marigold(q, p):
    """Due ciocche davanti alle spalle, e il pennacchio di quelle che il vento ha scelto."""
    efelidi_marigold(q)
    L = np.clip(fascia(q, [(30, 128), (44, 122), (60, 126)], 5) + fascia(q, [(112, 126), (128, 122), (142, 128)], 5), 0, 1)
    k = q.forma((40, 100), (34, 120), (35, 144), (41, 162), (50, 158), (55, 138), (56, 116), (54, 100))
    q.ombra_di(k, -1.8, 2.2, 1.2, 2.4, ("stoffa", "pelle", "foglia", "filo_r", "filo_b", "oro"))
    crespi_lunghi(q, [[(42, 98), (36, 120), (36, 144), (42, 164)], [(48, 98), (45, 120), (45, 142), (47, 162)], [(54, 98), (54, 116), (53, 138), (50, 156)]], 17, 3.6, 3.0, 1051, L, disordine=0.6)
    k = q.forma((120, 98), (118, 118), (120, 140), (127, 156), (133, 150), (135, 130), (133, 110), (130, 98))
    q.ombra_di(k, -1.8, 2.2, 1.2, 2.4, ("stoffa", "pelle", "foglia", "filo_r", "filo_b", "oro"))
    r = np.random.default_rng(1057)
    for i in range(54):
        s = 1 if i % 5 < 3 else -1
        b = r.uniform(34, 142)
        a = np.interp(b, (30, 50, 75, 100, 125, 142), (121, 128, 133, 137, 137, 132)) if s > 0 else np.interp(b, (30, 50, 75, 100, 125, 142), (52, 42, 36, 32, 30, 33))
        l = r.uniform(4, 11) * (1.2 if s > 0 else 0.9)
        q.ciocca([(a - s * 3, b - 2), (a + s * l * 0.4, b + r.uniform(-1, 2)), (a + s * l * 0.7, b + r.uniform(1, 5)), (a + s * l, b + r.uniform(-2, 7))], r.uniform(1.1, 2.0), "capelli", r.uniform(3.4, 6.4), punta=0.7, radice=0.2)
    crespi_lunghi(q, [[(119, 96), (118, 118), (121, 140), (127, 157)], [(125, 96), (126, 118), (128, 138), (130, 154)], [(130, 96), (133, 116), (134, 134), (131, 150)]], 14, 3.6, 3.6, 1053, L, disordine=0.6)


@luogo("marigold")
def _(q):          # il furgone, parcheggiato di fianco al raduno: i fiori li ha dipinti lei, uno per ogni posto dove si è fermata
    x, y = q.x, q.y
    r = np.random.default_rng(1055)
    q.posa(np.ones_like(q.m, bool), "giorno", 2.6 + 0.045 * y)
    for a, b, l, h in ((140, 18, 16, 4), (150, 14, 12, 5), (158, 40, 14, 3.4), (132, 44, 10, 2.6)):
        q.posa(q.tondo(a, b, l, h), "giorno", 7.4 - 0.10 * (y - b))
    q.posa(y > 74 - 8 * campana((x - 150) / 16) + 2 * np.sin(x * 0.12), "monte", 5.4), q.posa(y > 86 - 9 * campana((x - 134) / 18) - 6 * campana((x - 172) / 14), "prato", 4.6 - 0.02 * (y - 80)), q.posa(y > 98 - 4 * np.sin(x * 0.08 + 0.6), "prato", 3.0 - 0.012 * (y - 98))
    for i in range(70):          # il prato è già tutto calendule
        a, b = r.uniform(112, 168), r.uniform(100, 140)
        q.posa(q.tondo(a, b, 0.6 + (b - 100) * 0.03, 0.6 + (b - 100) * 0.022), "arancio" if r.random() < 0.7 else "ambra", 4.6)
    for a, b, h in ((146, 84, 9), (152, 86, 7), (160, 82, 10)):
        q.posa(q.tondo(a, b - h * 0.4, h * 0.44, h * 0.5), "siepe", 1.6 + 0.2 * (x - a) - 0.12 * (y - b))
    # il fianco del furgone
    v = q.forma((-6, 10), (112, 10), (122, 15), (126, 26), (127, 70), (127, 172), (-6, 172), dritta=False) & (x < 127)
    q.ombra_di(v, 3, 2, 2, 1.8), q.posa(v & (y < 72), "crema", 5.8 - 0.012 * y), q.posa(v & (y < 16), "crema", 7.0), q.posa(v & (y >= 72), "petrolio", 4.6 - 0.014 * (y - 72)), q.posa(v & (np.abs(y - 72) < 1.5), "acciaio", 6.4), q.posa(v & (np.abs(y - 74) < 0.5), "buio", 1.6), q.posa(v & (np.abs(y - 19) < 0.6), "crema", 3.6)
    for a, w in ((-10, 37), (32, 44), (81, 38)):          # i finestrini, con il cielo dentro e la tendina
        k = q.forma((a, 27), (a + 3, 24), (a + w - 3, 24), (a + w, 27), (a + w, 58), (a + w - 3, 61), (a + 3, 61), (a, 58), dritta=True)
        d = k & (q.gonfia(k, 2, 1, 0.01) > 0.93)
        q.posa(k, "acciaio", 5.6), q.posa(d, "monte", 1.6 + 0.05 * (y - 24)), q.posa(d & (np.abs((x - a) + (y - 24) * 0.7 - w * 0.62) < 3.4), "monte", 5.4)
        q.posa(d & (y < 32 + 1.4 * np.sin(x * 0.9)), "arancio", 3.4 + 0.8 * np.sin(x * 0.9))
    def fiore(a, b, g, mat, t, cu, tc, n=7, giro=0.0):
        d, h = np.hypot(x - a, y - b), np.arctan2(y - b, x - a) + giro
        o = 0.62 + 0.38 * np.abs(np.cos(h * n / 2)) ** 0.6
        q.posa(v & (d < g * o), mat, t + 0.05 * (x - a) - 0.06 * (y - b)), q.posa(v & (d < g * 0.92 * o) & (d > g * 0.3) & (np.abs(np.cos(h * n / 2)) > 0.985), mat, t - 1.4), q.posa(v & (d < g * 0.30), cu, tc)
    q.tratto([(-4, 122), (8, 104), (20, 100), (34, 108)], 1.8, "siepe", 4.0, su="petrolio"), q.tratto([(8, 104), (6, 94), (12, 86)], 1.8, "siepe", 4.0, su="petrolio")
    for a, b, h in ((2, 112, 0.6), (15, 100, -0.8), (26, 102, 0.9), (7, 95, 2.6)):
        q.posa(v & q.tondo(a, b, 5.0, 2.4, h), "siepe", 5.0)
    fiore(13, 88, 11.6, "fuoco", 3.4, "ambra", 5.0, 7), fiore(30, 122, 10, "ambra", 5.0, "fuoco", 2.4, 8, 0.3), fiore(5, 124, 11, "carta", 6.0, "ambra", 4.0, 9), fiore(32, 90, 7.4, "rosa", 4.0, "ambra", 5.2, 6, 0.4), fiore(1, 66, 9, "rosa", 3.4, "ambra", 5.2, 6), fiore(118, 92, 9, "ambra", 4.6, "fuoco", 2.4, 8), fiore(119, 118, 10, "carta", 6.0, "ambra", 4.0, 9), fiore(44, 17, 5, "fuoco", 3.4, "ambra", 5.0, 6), fiore(16, 144, 8, "rosa", 4.0, "ambra", 5.0, 7), fiore(104, 16, 5.4, "rosa", 3.8, "ambra", 5.0, 6)


# ---- Claudette

def claudette_dietro(q, p):
    q.posa(q.forma((52, 40), (45, 60), (42, 88), (44, 104), (60, 108), (66, 100), (106, 98), (112, 106), (125, 100), (127, 60), (118, 36), dritta=True), "capelli", 0.6)


def zigomi_claudette(q, p, u):
    x, y = q.x, q.y
    if u in ("serio", "parla", "chiusi"):          # l'ironia, da una parte
        solco(q, [(105.6, 101), (108.8, 105.4), (107.8, 110.6)], 1.7, 1.7), q.tocca(1.0 * campana(np.hypot((x - 110.4) / 3, (y - 98.6) / 4)), "pelle", q.viso)
    q.posa(q.tondo(79.6, 104.6, 0.62), "nero", 1.0)          # il neo, sopra il labbro
    q.tocca(0.8 * campana(np.hypot((x - 60) / 3.4, (y - 98) / 11)), "pelle", q.viso)          # la luce del vetro


def claudette_davanti(q, p):
    x, y = q.x, q.y
    # il caschetto: frangia a filo di riga, punte a quarantacinque gradi
    m = q.forma((88, 14), (72, 15.4), (59, 21), (50, 31), (45, 45), (42.6, 62), (41.6, 82), (41, 99.4), (62.4, 112.4), (62.8, 57.2), (112, 55.6), (113.6, 106.6), (126.6, 96.4), (127.4, 78), (127, 60), (124.4, 44), (118, 30), (109, 20.4), (100, 15.4), dritta=True)
    ombra_capelli(q, m, 2.8), q.posa(m, "capelli", 0.6)
    L = np.clip(fascia(q, [(40, 60), (52, 45), (70, 35.6), (88, 32.6), (106, 35), (120, 43.6), (130, 58)], 3.4) + 0.55 * fascia(q, [(40, 88), (52, 90), (62, 92)], 2.6) + 0.55 * fascia(q, [(113, 84), (120, 83), (128, 80)], 2.6), 0, 1)
    con = dict(lustro=L, forza=5.4, disordine=0.05, riga=0.7, punta=0.03, radice=0.1)
    q.chioma([[(86, 15), (62, 22), (49, 40), (44.6, 66), (43.4, 100)], [(87, 16), (66, 26), (56, 44), (52.6, 70), (52, 105)], [(88, 17), (72, 30), (63, 46), (60.6, 72), (60.4, 110.6)]], 19, 4.4, "capelli", 1.4, seme=1061, **con)
    q.chioma([[(91, 15), (112, 23), (122, 40), (125.4, 64), (125.4, 97)], [(90, 16), (110, 28), (118.6, 46), (120.4, 70), (120.4, 101)], [(89, 17), (104, 30), (113, 46), (115.4, 72), (115.4, 104.6)]], 12, 4.2, "capelli", 2.4, seme=1062, **con)
    q.chioma([[(88, 16), (76, 26), (67, 40), (63.6, 57)], [(88.4, 16), (84, 28), (81, 42), (79.6, 56.6)], [(89, 16), (92, 28), (95, 42), (96, 56)], [(89.4, 16), (102, 26), (109, 40), (111, 55.4)]], 24, 4.6, "capelli", 1.9, seme=1063, **con)
    for pt in ([(63, 56.8), (88, 56.2), (112, 55.2)], [(42, 99.4), (52, 105.6), (62, 111.8)], [(114, 105.8), (120, 101.4), (126, 96.4)]):          # il taglio
        q.tratto(pt, 1.5, "capelli", 0.2, su="capelli")
    # la matita rossa, infilata sopra l'orecchio
    a, b = (30.0, 78.0), (61.4, 66.0)
    d = lambda t, s=0.0: (a[0] + (b[0] - a[0]) * t + s * 0.36, a[1] + (b[1] - a[1]) * t + s * 0.93)
    q.tratto([d(0.0, 2.2), d(0.86, 2.2)], 3.4, "capelli", 0.0, su=("capelli", "pelle"))
    q.tratto([d(0.0), d(0.82)], 4.6, "rosso", 2.0), q.tratto([d(0.0, -1.0), d(0.82, -1.0)], 1.5, "rosso", 5.0), q.tratto([d(0.0, 1.4), d(0.82, 1.4)], 1.0, "rosso", 0.8)
    q.tratto([d(-0.04), d(0.03)], 4.6, "oro", 4.6), q.tratto([d(0.80), d(0.93)], 3.6, "bianco", 4.6, sfila=(0, 0.6)), q.tratto([d(0.92), d(1.02)], 1.8, "rosso", 2.6)
    q.ciocca([(48.4, 62), (46.6, 72), (46.4, 84)], 5.0, "capelli", 1.6, rilievo=1.8, punta=0.3, radice=0.1)          # la ciocca che la tiene


def bianchi_claudette(q, p, u):
    """Bianchi, grandi, quadrati: due finestre sulla faccia, con l'infisso giusto."""
    x, y = q.x, q.y
    for s, x0, x1 in ((-1, 59.0, 87.4), (1, 91.6, 117.4)):
        y0, y1, g = 66.8, 91.4, 3.4
        def lente(d):
            a0, a1, b0, b1 = x0 + d, x1 - d, y0 + d, y1 - d
            r = max(0.8, g - d * 0.5)
            return rettangolo(q, a0 + r, b0, a1 - r, b1) | rettangolo(q, a0, b0 + r, a1, b1 - r) | q.tondo(a0 + r, b0 + r, r) | q.tondo(a1 - r, b0 + r, r) | q.tondo(a0 + r, b1 - r, r) | q.tondo(a1 - r, b1 - r, r)
        f, d_ = lente(0), lente(2.9)
        an = f & ~d_
        q.ombra_di(an, -1.4, 2.4, 0.8, 2.4, ("pelle", "bianco")), q.tocca(0.5, "pelle", d_)
        stoffa(q, an, "montatura", q.gonfia(an, 1.4, 1.2, 0.35), 2.2 + 0.7 * (s > 0), 3.8, giro=0.35), q.posa(an & (y < y0 + 0.9), "montatura", 6.6)
        q.posa(lente(2.3) & ~d_, "montatura", 1.2 + 0.4 * (s > 0))
        r_ = (x - x0) + (y - y0) * 0.8
        q.tocca(2.0, ("pelle", "bianco", "iride"), d_ & (np.abs(r_ - 31) < 1.5)), q.tocca(1.3, ("pelle", "bianco"), d_ & (np.abs(r_ - 35) < 0.6))
    q.posa(q.forma((86.4, 71.6), (89.4, 70.0), (92.6, 71.6), (92.6, 76.4), (89.4, 74.4), (86.4, 76.4), dritta=True), "montatura", 5.4)
    k = q.forma((59.6, 70.4), (63, 68), (63, 74.6), (54, 74.6), (50, 75), (50, 71.6), dritta=True) & (x < 60)
    q.posa(k, "montatura", 3.4), q.posa(k & (y < 72), "montatura", 5.0)


def ghiaccio_claudette(q, p):
    """Il dolcevita color ghiaccio: coste sottili, dritte, tutte alla stessa distanza."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.0, 5.0, pieghe=((26, 156, 2.2, 13, -0.3, 1.5), (146, 156, 2.2, 13, 0.3, 1.5), (62, 160, 2.0, 11, 0.25, 1.1), (110, 160, 2.0, 11, -0.25, 1.1), (62, 166, 13, 9, 0, 2.2), (112, 166, 13, 9, 0, 2.2)), larga=p.get("larga", 0))
    xx = x + (x - 87) * (y - 150) * -0.006
    q.tocca(0.55 * np.where(np.mod(xx, 3.0) < 1.0, -1.0, 0.5), "stoffa", m)
    c_ = q.forma((61, 108), (66, 117.6), (76, 124.6), (88, 127), (100, 124), (107.6, 116), (111.6, 107), (113.6, 122), (114.4, 133), (104, 141.4), (88, 145.4), (72, 142), (59.6, 134), (60, 122))
    q.ombra_di(c_, -0.8, 2.2, 1.0, 2.2, "stoffa")
    z = q.gonfia(c_, 7, 6, 1.0) + 1.6 * campana((y - 134.4 + 0.0075 * (x - 87) ** 2) / 2.2)
    stoffa(q, c_, "stoffa", z, 1.0, 5.0), q.tocca(0.55 * np.where(np.mod(x + (x - 87) * 0.02 * (y - 130) * 0.2, 3.0) < 1.0, -1.0, 0.5), "stoffa", c_)
    q.tocca(-2.4 * sfuma(q.forma((57, 100), (113, 100), (109, 116), (90, 129.6), (68, 124), dritta=True), 1.4), "stoffa")
    q.tratto([(59.6, 124), (72, 133), (88, 136.4), (103, 132.6), (114, 123)], 1.1, "stoffa", 0.8, su="stoffa", sfila=(0.1, 0.1))
    return m


def rotolo_claudette(q, p):
    """Il progetto, arrotolato; e la mano, nel suo guanto coi buchi: ci guida e ci disegna."""
    x, y = q.x, q.y
    ox, oy, g = 131.0, 178.0, 0.20
    ro, U, V = tornito(q, ox, oy, g, ((0, 8.8), (96, 8.8)), "foglio", 1.8, 4.6)
    q.posa(ro & (np.abs(V + 3.4 - 0.02 * U) < 0.45), "foglio", 1.4), q.posa(ro & (np.abs(V + 2.6 - 0.02 * U) < 0.4), "foglio", 6.6)          # il lembo
    for u0, w in ((72, 0.5), (74.4, 0.5)):
        q.posa(ro & (np.abs(U - u0 - 0.10 * V * V * 0.16) < w) & (V > -2), "inchiostro", 3.0)
    for u0, v0, v1 in ((78, -1, 6.6), (82, 1, 6.6), (86, -1, 5)):
        q.posa(ro & (np.abs(U - u0) < 0.45) & (V > v0) & (V < v1), "inchiostro", 3.6)
    ux, uy = sin(g), -cos(g)
    top = lambda r: ((U - 96) / (r * 0.34)) ** 2 + (V / r) ** 2 < 1
    q.posa(top(8.8), "foglio", 5.4), q.posa(top(7.0), "foglio", 1.6), q.posa(top(5.6), "foglio", 4.4), q.posa(top(4.0), "foglio", 0.8)
    el = ro & (np.abs(U - 66 - 0.03 * V * V) < 1.2)
    q.posa(el, "rosso", 2.4 + 0.2 * V)          # l'elastico
    # la manica
    ma = q.forma((151, 160), (160, 152), (170, 148), (184, 152), (184, 184), (150, 184))
    q.ombra_di(ma, -1.0, -1.0, 0.9, 1.8), stoffa(q, ma, "stoffa", q.gonfia(ma, 6, 6, 0.9), 1.4, 4.8), q.tocca(0.55 * np.where(np.mod(x * 0.6 + y * 0.8, 3.0) < 1.0, -1.0, 0.5), "stoffa", ma)
    # il pollice, lungo il rotolo
    def coperto(pt, w, fino, tono=0.0):
        """Un dito mezzo guantato: cuoio fino a `fino`, poi la pelle e l'unghia."""
        m = dito(q, p, pt, w, tono, unghia=1)
        fin, k, u, t, (tx, ty) = q.nastro(pt, lambda s: w / 2 * (1 - 0.14 * s) + 0.5)
        d = -ty * u * 0.62 + tx * u * -0.50 + np.sqrt(np.clip(1 - u * u, 0, 1)) * 0.6
        k = k & (t < fino)
        q.m[fin][k] = q.nomi.index("cuoio")
        q.t[fin][k] = (0.6 + 4.6 * np.clip(d + 0.12, 0, 1) - 1.2 * (np.abs(u) > 0.84) + 1.6 * (t > fino - 0.07))[k]
        return m
    for i, pt in enumerate(([(146, 153.6), (134, 152.6), (126.6, 154.4), (124.6, 159.4)], [(145, 145.6), (133, 143.6), (125.4, 144.8), (122.6, 149.8)], [(146, 137.6), (135, 134.6), (127.4, 135.4), (124.2, 140)], [(150, 130.6), (140, 126.6), (132, 126.8), (128, 131)])):
        coperto(pt, 9.0 - 0.6 * (i == 0), 0.62, 0.1)
    # il dorso: cuoio cucito a mano, i fori in fila, le finestrelle sulle nocche
    do = q.forma((165, 163), (155, 162), (146, 159.6), (140.4, 153), (139.4, 143), (141.4, 133), (147, 125.4), (155, 124.6), (163, 130), (170, 140), (174, 151))
    q.ombra_di(do, -1.6, 2.0, 1.0, 2.2)
    z = q.gonfia(do, 9, 8, 1.0)
    for a, b in ((143.4, 153.4), (142, 145), (143.6, 136.6), (148.6, 129.6)):
        z += 1.8 * campana(np.hypot(x - a, y - b) / 3.0)
    stoffa(q, do, "cuoio", z, 1.0, 4.8, lucido=1.6, quanto=10)
    for a, b in ((143.6, 153.0), (142.4, 145), (144.2, 137), (149, 130.2)):
        k = q.tondo(a, b, 2.5, 3.0, 0.3)
        q.posa(q.tondo(a, b, 3.3, 3.8, 0.3), "cuoio", 0.8), q.posa(k, "pelle", p["chiaro"] - 1.6 + 0.4 * (x - a) - 0.3 * (y - b))
    for i in range(4):          # i fori
        for j in range(5):
            a, b = 150.6 + i * 4.0 + j * 0.6, 134.6 + j * 4.6 + i * 1.7
            if do[int(b * K), int(min(a, W - 1) * K)]:
                q.posa(rettangolo(q, int(a), int(b), int(a) + 1, int(b) + 1), "pelle", 5.0)
    pol = q.forma((156, 163), (174, 150), (180, 156), (162, 171), dritta=True)          # il cinturino
    q.ombra_di(pol, -0.6, -1.0, 0.7, 1.4), stoffa(q, pol, "cuoio", q.gonfia(pol, 2.4, 2, 0.6), 1.6, 4.0), bottone(q, 164.6, 161.6, 2.0, "metallo", 3.0, 6.0)
    coperto([(156, 128), (151.6, 119), (150, 110), (151.6, 103.6)], 9.2, 0.56, 0.2)


@luogo("claudette")
def _(q):          # lo studio: cemento a vista, il tecnigrafo a sinistra, la casa che sta finendo appesa a destra
    x, y = q.x, q.y
    r = np.random.default_rng(1065)
    q.posa(np.ones_like(q.m, bool), "acciaio", 3.2 + 0.003 * (x - 84) + 0.12 * np.sin(x * 0.07 + 1.4 * np.sin(y * 0.05)))
    for a in (56, 112, 168):          # i casseri: giunti e fori dei tiranti
        q.posa(np.abs(x - a) < 0.5, "acciaio", 2.0), q.posa(np.abs(x - a - 1) < 0.5, "acciaio", 4.4)
    for b in (74, 148):
        q.posa(np.abs(y - b) < 0.5, "acciaio", 2.0), q.posa(np.abs(y - b - 1) < 0.5, "acciaio", 4.4)
    for a, b in ((66, 10), (102, 10), (66, 64), (122, 84), (158, 84), (122, 138), (10, 158), (46, 158)):
        q.posa(q.tondo(a, b, 1.9), "acciaio", 1.6), q.posa(q.tondo(a + 0.5, b + 0.5, 1.1), "acciaio", 0.6)
    # il tavolo, quasi verticale, con il foglio blu della pianta
    ta = q.forma((-6, 22), (46, 14), (50, 132), (-6, 146), dritta=True)
    q.ombra_di(ta, 3, 3, 2, 1.6), q.posa(ta, "legno", 5.4 + 0.3 * np.sin(y * 0.8 + 0.6 * np.sin(x * 0.3))), q.posa(ta & ~q.forma((-6, 24), (44.4, 16.2), (48.4, 130.4), (-6, 144), dritta=True), "legno", 3.0)
    fo = q.forma((-6, 31), (40, 24), (43.4, 122), (-6, 133), dritta=True)
    q.ombra_di(fo, 1, 1.4, 0.8, 1.2), q.posa(fo, "acqua", 2.4 + 0.004 * (x - y))
    pend = -0.145
    R = lambda a, b: (a, b + pend * (a - 20))
    def riga(a0, b0, a1, b1, w=0.9, t=6.4, mat="acciaio"):
        q.tratto([R(a0, b0), R(a1, b1)], w, mat, t, su=("acqua", "acciaio"))
    for a in range(0, 44, 6):
        riga(a, 30, a, 126, 0.5, 3.4, "acqua")
    for b in range(34, 126, 6):
        riga(-4, b, 42, b, 0.5, 3.4, "acqua")
    # la pianta: muri doppi, la scala, la piscina
    for a0, b0, a1, b1 in ((4, 44, 36, 44), (36, 44, 36, 74), (36, 74, 22, 74), (22, 74, 22, 96), (22, 96, 4, 96), (4, 96, 4, 44), (4, 62, 18, 62), (22, 44, 22, 56)):
        riga(a0, b0, a1, b1, 1.6, 6.4)
    for i in range(6):
        riga(24 + i * 2, 64, 24 + i * 2, 72, 0.7, 5.4)
    q.tratto([R(18, 62), R(17, 67), R(13, 70)], 0.7, "acciaio", 5.4)
    k = q.forma(R(26, 82), R(38, 82), R(38, 104), R(26, 104), dritta=True)
    q.posa(k, "turchese", 3.0), riga(26, 82, 38, 82), riga(38, 82, 38, 104), riga(38, 104, 26, 104), riga(26, 104, 26, 82)
    # il tecnigrafo: i due bracci, la testa graduata, le righe in squadra
    def braccio(a, b, w):
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = np.hypot(dx, dy)
        for s in (-1, 1):
            o = (-dy / l * w * s, dx / l * w * s)
            pt = [(a[0] + o[0], a[1] + o[1]), (b[0] + o[0], b[1] + o[1])]
            q.tratto([(u + 1.4, v + 1.8) for u, v in pt], 1.8, "buio", 0.8), q.tratto(pt, 2.0, "acciaio", 5.4), q.tratto([(u + 0.3, v - 0.5) for u, v in pt], 0.7, "acciaio", 7.0)
    braccio((8, -4), (36, 34), 2.6), braccio((36, 34), (13, 106), 2.6)
    for a, b, g in ((36, 34, 5.0),):
        q.posa(q.tondo(a, b, g), "buio", 1.4), q.posa(q.tondo(a, b, g - 1.0), "acciaio", 5.0), q.posa(q.tondo(a + 0.6, b - 0.8, g - 3.0), "acciaio", 7.0)
    h = np.arctan(pend)
    for du, dv, lu, lv in ((6, -2.6, 36, 5.2), (-2.6, 6, 5.2, 52)):
        P = lambda u, v: (13 + u * cos(h) - v * sin(h), 106 + u * sin(h) + v * cos(h))
        k = q.forma(P(du, dv), P(du + lu, dv), P(du + lu, dv + lv), P(du, dv + lv), dritta=True)
        q.ombra_di(k, 1.2, 1.8, 0.8, 1.6), q.posa(k, "ambra", 4.4)
        U, V = (x - 13) * cos(h) + (y - 106) * sin(h), -(x - 13) * sin(h) + (y - 106) * cos(h)
        lungo_, corto = (U, V) if lu > lv else (V, U)
        q.posa(k & (np.mod(lungo_, 3) < 0.8) & (corto < 0.2), "buio", 1.2), q.posa(k & (corto > 1.8), "ambra", 5.4)
    q.ombra_di(q.tondo(13, 106, 9), 1.2, 1.8, 0.9, 1.8), q.posa(q.tondo(13, 106, 9), "acciaio", 4.4), q.posa(q.tondo(13, 106, 8), "acciaio", 6.2)
    for i in range(18):
        q.tratto([(13 + 6.0 * cos(i * pi / 9), 106 + 6.0 * sin(i * pi / 9)), (13 + 7.6 * cos(i * pi / 9), 106 + 7.6 * sin(i * pi / 9))], 0.6, "buio", 1.0)
    q.posa(q.tondo(13, 106, 4.6), "buio", 1.4), q.posa(q.tondo(13.6, 105, 3.0), "fuoco", 3.0), q.posa(q.tondo(14.4, 104, 1.1), "fuoco", 5.0)
    # il prospetto: due lastre, molto vetro, una palma per far contento il cliente
    pr = q.forma((128, 12), (174, 12), (174, 82), (128, 82), dritta=True)
    q.ombra_di(pr, -2, 3, 1.8, 1.8), q.posa(pr, "carta", 5.4), q.posa(pr & (y < 13), "carta", 6.0)
    for a in (131, 166):
        q.posa(q.tondo(a, 14.6, 1.5), "fuoco", 3.4), q.posa(q.tondo(a + 0.4, 14.2, 0.6), "fuoco", 5.0)
    c0 = pr & (x > 130.4) & (y > 18) & (y < 66)
    q.posa(c0, "alba", 3.0 + 0.05 * (y - 18)), q.posa(c0 & q.tondo(158, 30, 4.4), "ambra", 5.0)
    q.posa(c0 & (y > 59), "prato", 3.6)
    q.posa(rett(q, 134, 37, 174, 40.4) & pr, "acciaio", 5.6), q.posa(rett(q, 134, 40.4, 174, 41.6) & pr, "acciaio", 3.0), q.posa(rett(q, 140, 49, 174, 51.6) & pr, "acciaio", 5.0), q.posa(rett(q, 140, 51.6, 174, 52.6) & pr, "acciaio", 2.6)
    q.posa(rett(q, 143, 41.6, 174, 49) & pr, "monte", 3.4), q.posa(rett(q, 147, 52.6, 174, 60) & pr, "monte", 2.4), q.posa(rett(q, 139, 41.6, 143, 60), "acciaio", 4.2)
    for a in (149, 155, 161, 167):
        q.posa(rett(q, a, 41.6, a + 0.8, 60) & pr & ~rett(q, 134, 49, 174, 52.6), "acciaio", 6.0)
    q.posa(rett(q, 156, 53.4, 160, 60), "ambra", 4.6), q.posa(rett(q, 134, 60, 174, 61) & pr, "buio", 1.6), q.posa(rett(q, 146, 61, 174, 63.6) & pr, "turchese", 3.0)
    q.tratto([(135.4, 60), (136, 44), (135, 31)], 1.0, "legno", 2.0)
    for h_ in (0.2, 0.9, 2.2, 2.9, 3.7, 5.6, 4.7):
        q.tratto([(135, 31), (135 + 4 * cos(h_), 31 + 3 * sin(h_) - 1), (135 + 7 * cos(h_), 31 + 6 * sin(h_) + 1.4)], 1.0, "siepe", 2.4, su=("alba", "acciaio", "ambra", "siepe", "monte"), sfila=(0, 0.6))
    for b, l in ((70, 26), (73, 18), (76, 22)):
        q.posa(rett(q, 132, b, 132 + l, b + 0.9), "buio", 2.4)
    q.posa(rett(q, 158, 69, 172, 78), "buio", 2.0), q.posa(rett(q, 159, 70, 171, 77), "carta", 5.4), q.posa(rett(q, 160, 71, 170, 73), "fuoco", 3.0)


# ---- Frisco

def frisco_dietro(q, p):
    q.posa(q.forma((52, 48), (46, 62), (46, 82), (52, 94), (60, 94), (63, 54)), "capelli", 1.6)
    q.chioma([[(54, 52), (47.6, 70), (51, 94)], [(61, 54), (56, 74), (59, 94)]], 9, 4.4, "capelli", 2.8, seme=1071, rilievo=1.9, disordine=1.1)
    for i, (pt, w) in enumerate((([(54, 74), (46, 79), (41, 78)], 3.4), ([(54, 82), (46, 88), (40, 89)], 3.6), ([(55, 90), (49, 96), (44, 98)], 3.0), ([(117, 66), (123, 70), (127, 69)], 2.8))):
        q.ciocca(pt, w, "capelli", 3.6, rilievo=2.0, punta=0.8, radice=0.1, riga=0.6, seme=i)


def pigro_frisco(q, p, u):
    """Sale e sole: le guance piene, il segno della tesa, le righe agli occhi di chi guarda il mare a pagamento."""
    x, y = q.x, q.y
    q.tocca(-1.0 * campana(np.hypot((x - 67) / 7, (y - 95) / 5)) - 0.9 * campana(np.hypot((x - 109) / 5, (y - 94) / 5)) - 0.8 * campana(np.hypot((x - 95) / 6, (y - 95) / 5)), "pelle", q.viso)
    for a, b, l in ((74, 85.6, 8.4), (103.4, 85.0, 7.4)):          # le palpebre pesanti, le borse
        solco(q, [(a - l, b - 1.2), (a, b + 2.0), (a + l, b - 0.8)], 1.6, 1.7)
    for lato, a in ((-1, 63), (1, 113.4)):
        for i in (-1, 0, 1):
            solco(q, [(a, 80 + i * 2), (a + lato * 3.4, 80.6 + i * 3.4), (a + lato * 6, 82 + i * 5)], 1.2, 1.4)
    if u in ("serio", "parla", "chiusi"):
        solco(q, [(76.4, 99), (72, 103), (71.6, 107)], 2.0, 2.0), solco(q, [(106, 98.4), (110.4, 102), (110.4, 106)], 2.0, 1.8)
        for a in (67.6, 111):
            q.tocca(1.3 * campana(np.hypot((x - a) / 4.4, (y - 96) / 3.6)), "pelle", q.viso)


def barba_frisco(q, p, u):
    """Corta e grigia, tagliata a occhio, con il labbro di sotto che resta libero."""
    r = np.random.default_rng(1072)
    g = p["lungo"]
    f = p["paffuto"]
    d = {"ride": -2.0, "parla": -1.6, "storto": 0.6}.get(u, 0)
    m = q.forma((55.6 - f * 0.4, 86), (58.6 - f * 0.5, 97), (64 - f * 0.5, 105), (70, 107), (75, 103.4 + d), (82, 101.4 + d), (91, 102.4 + d), (100, 101 + d), (106.6, 102.6 + d), (110, 105), (113.6 + f * 0.4, 97), (115.6 + f * 0.5, 85), (117.2 + f, 100), (114.6 + f, 113), (107.4 + f * 0.7, 123.6 + g), (98, 132.4 + g), (89.4, 134.4 + g), (78, 132 + g), (66.4 - f * 0.8, 122.6 + g), (58.4 - f, 111))
    vano = {"ride": q.forma((76.6, 105.4), (84, 107), (91.5, 107.6), (99, 106.4), (107, 104.4), (104, 115), (91.5, 121), (80, 116)), "parla": q.forma((81, 108.4), (86, 106.4), (91.5, 107), (97, 106.2), (102.6, 107.6), (101, 116), (91.5, 119.6), (82.6, 116.4))}.get(u, q.forma((79.4, 108.6), (86, 107.4), (91.5, 108), (97, 107.2), (103.6, 107.6), (101, 114), (91.5, 116), (82.4, 114.6)))
    tutta = m & ~vano
    q.ombra_di(tutta, -0.8, 1.8, 0.9, 1.4, "pelle")
    s, _ = q.luce(q.gonfia(tutta, 8, 7, 1.0), giro=0.34)
    q.posa(tutta, "capelli", 0.8 + 3.0 * s)
    yy, xx = np.nonzero(tutta[::2, ::2])
    for i in r.choice(len(yy), 520, replace=False):          # ricciolini corti, ognuno dove gli pare
        a, b = xx[i] * 2 / K, yy[i] * 2 / K
        h = np.arctan2(1.0, (a - 91) * 0.045) + r.uniform(-0.8, 0.8)
        if b < 107 and 74 < a < 109:
            h = np.arctan2(0.8, 1.6 * np.sign(a - 91.6)) + r.uniform(-0.3, 0.3)
        l = r.uniform(1.8, 3.4)
        q.tratto([(a, b), (a + l * 0.6 * cos(h) + 0.3, b + l * 0.6 * sin(h)), (a + l * cos(h), b + l * sin(h))], 1.05, "capelli", 0.6 + 4.2 * float(s[int(b * K), int(a * K)]) + r.uniform(-1.2, 2.6), su="capelli", sfila=(0, 0.5))
    for a in (90.4, 92.2):
        q.tocca(-0.8 * campana(np.hypot((x_ := q.x - a) / 1.0, (q.y - 104 - d) / 2.4)), "capelli")


def mosca_frisco(q, a, b, g, piume, giro):
    """Un amo vestito da insetto: il gancio, il corpo a giri di filo, due piume."""
    x, y = q.x, q.y
    c_, s_ = cos(giro), sin(giro)
    P = lambda u, v: (a + (u * c_ - v * s_) * g, b + (u * s_ + v * c_) * g)
    q.ombra_di(q.tondo(a, b + 0.6, 4.0 * g, 2.4 * g), -0.6, 1.6, 0.7, 1.6, "tela")
    q.tratto([P(-4, -0.6), P(3.4, -0.6), P(5.8, 1.2), P(4.6, 3.8), P(2.0, 3.6), P(1.4, 2.2)], 1.1, "ferro", 5.0)
    for i, (mat, t) in enumerate(piume):
        q.ciocca([P(-3.4, -0.6), P(-0.4, -3.4 - i * 1.0), P(4.4 + i * 0.6, -4.6 - i * 1.6)], 2.8 * g, mat, t, rilievo=2.4, punta=0.5, radice=0.3)
    q.tratto([P(-3.6, -0.5), P(2.0, -0.5)], 2.2 * g, piume[0][0], piume[0][1] - 0.8), q.tratto([P(-2.4, -1.4), P(-2.0, 0.6)], 0.9, "bianco", 6.0), q.tratto([P(0, -1.4), P(0.4, 0.6)], 0.9, "bianco", 6.0)
    q.posa(q.tondo(*P(-4.2, -0.6), 1.1 * g), "nero", 0.6)


def frisco_davanti(q, p):
    x, y = q.x, q.y
    basette(q, 1073, 92, 2.8, 4.0)
    # il cappellino di tela: la tesa molle, sei giri di cucitura
    tesa = q.forma((36, 60), (42, 50), (52, 42), (70, 38), (88, 37), (106, 38), (122, 42), (132, 50), (138, 59), (130, 61.6), (116, 57.4), (102, 55.4), (88, 55), (73, 56), (59, 59), (45, 64))
    ombra_sopra(q, tesa, 6, 2.6)
    q.posa(q.forma((46, 61), (60, 56), (74, 53), (88, 52), (102, 52.4), (116, 54.6), (130, 59), (116, 59.6), (102, 57.6), (88, 57.4), (73, 58.4), (59, 61.4)), "tela", 0.4)
    z = 5.0 * campana((y - 46 - 0.0064 * (x - 87) ** 2) / 6) + 0.9 * np.sin(x * 0.21 + 0.8)
    stoffa(q, tesa, "tela", z, 1.2, 4.6, giro=0.3), q.tocca(0.4 * nd_grana(np.random.default_rng(1074), q), "tela", tesa)
    for i in range(4):
        d = i * 3.7
        cucitura(q, [(42 + d * 0.9, 58.6 - d), (58 + d * 0.4, 56.4 - d), (73, 53.4 - d), (88, 52.4 - d), (102, 53 - d), (117 - d * 0.4, 55 - d), (133 - d * 0.9, 57.8 - d)], "tela", 1.2, 2.6)
    orlo = [(37, 60.4), (45, 63), (59, 58.2), (73, 55.2), (88, 54.2), (102, 54.6), (116, 56.6), (130, 60.6), (137, 59)]
    q.tratto(orlo, 1.4, "tela", 0.8, su="tela"), q.tratto([(a, b - 1.4) for a, b in orlo], 1.0, "tela", 6.0, su="tela")
    cup = q.forma((53.6, 44), (54.6, 30), (58, 18), (67, 11.6), (80, 10.6), (90, 12.4), (101, 10.4), (111, 14), (117.4, 22), (120.4, 34), (121.4, 44), (106, 46.4), (88, 47), (70, 46.8))
    q.ombra_di(cup, -2.0, 1.8, 1.2, 2.0, "tela")
    z = q.gonfia(cup, 15, 13, 1.6) - 3.0 * campana(np.hypot((x - 88) / 12, (y - 12) / 5))
    for a, b, d, e, h in ((64, 26, 1.7, 9, 0.5), (77, 24, 1.6, 8, 0.2), (99, 23, 1.6, 9, -0.25), (112, 28, 1.7, 8, -0.5)):
        z += 1.6 * campana(np.hypot(((x - a) * cos(h) + (y - b) * sin(h)) / d, ((y - b) * cos(h) - (x - a) * sin(h)) / e))
    stoffa(q, cup, "tela", z, 1.0, 5.0, giro=0.3), q.tocca(0.4 * nd_grana(np.random.default_rng(1075), q), "tela", cup)
    cucitura(q, [(57, 22), (67, 16), (80, 14.6), (90, 16), (101, 14.6), (111, 17.6), (117, 25)], "tela", 1.4, 2.4)
    q.tratto([(87.4, 13), (87, 24), (87.4, 34)], 1.0, "tela", 1.4, su="tela")
    for a, b in ((66, 25), (71, 25.4), (104, 24.6), (109, 25.4)):          # gli occhielli
        q.posa(q.tondo(a, b, 1.5), "ferro", 4.4), q.posa(q.tondo(a, b, 0.8), "nero", 0.6)
    na = q.forma((53.6, 32), (70, 35.4), (88, 36), (106, 35.2), (120, 31.6), (121.6, 42.4), (106, 45.8), (88, 46.6), (70, 46), (53.4, 42.6))
    q.ombra_di(na, -0.4, -1.0, 0.6, 1.0, "tela")
    s_, _ = q.luce(q.gonfia(na, 5, 4, 1.0), giro=0.3)
    q.posa(na, "nastro", 0.0 + 1.4 * np.clip((x - 50) / 70, 0, 1) + 2.6 * s_)
    # gli ami: non pesca, ma nessuno gliel'ha mai chiesto
    for a, b, g, piu, h in ((61, 40.2, 1.45, (("rosso", 3.6), ("bianco", 5.0)), 0.18), (77.4, 42.2, 1.5, (("oro", 4.4), ("verdino", 3.6)), -0.10), (94, 42.4, 1.5, (("bianco", 5.4), ("rosso", 3.6)), 0.06), (110, 40.6, 1.45, (("verdino", 4.0), ("oro", 4.8)), -0.16)):
        mosca_frisco(q, a, b, g, piu, h)


def righe_frisco(q, p):
    """A righe larghe, arancio e bianche: la stessa stoffa degli ombrelloni, avanzata nel cinquantanove."""
    x, y = q.x, q.y
    m = camicia_aperta(q, dict(p, apre=160))
    lum = q.t.copy()
    k = q.m == q.nomi.index("stoffa")
    colli = q.forma((62, 119), (54, 125), (45, 138), (51, 153.6), (67, 147), (77, 149), (71, 131), dritta=True) | q.forma((108.6, 119), (116, 125), (125.6, 138), (119.6, 153.6), (103.6, 147), (94, 149), (100, 131), dritta=True)
    xx = x + np.sign(x - 87) * (y - 130) * -0.24
    q.posa(k & ~colli & (np.mod(xx - 87 + 5.6, 22.4) < 11.2), "arancio", 0.2 + lum * 0.98)
    s = np.sign(x - 87)
    v = (x - 87) * s * 0.80 + (y - 134) * 0.60          # sul colletto le righe girano con lui
    q.posa(k & colli & (np.mod(v + 3, 18) < 9), "arancio", 0.2 + lum * 0.98)
    r = np.random.default_rng(1076)          # il pelo grigio
    for _ in range(80):
        a, b = r.normal(87, 6.4), r.uniform(139, 158)
        if q.m[min(H * K - 1, int(b * K)), int(a * K)] == q.nomi.index("pelle"):
            q.tratto([(a, b), (a + r.normal(0, 1.4), b + 1.2), (a + r.normal(0, 1.8), b + 2.4)], 0.8, "capelli", r.uniform(1.6, 5.0), su="pelle", sfila=(0, 0.6))
    # il cordino, e il fischietto
    for pt in ([(63, 124), (69, 138), (81, 150)], [(109, 122), (103, 138), (89, 150)]):
        q.tratto([(a - 0.8, b + 1.5) for a, b in pt], 2.0, "pelle", p["buio"] - 0.4, su="pelle"), q.tratto(pt, 2.2, "rosso", 2.0), q.tratto([(a + 0.4, b - 0.5) for a, b in pt], 0.9, "rosso", 5.0)
    return m


def biglietti_frisco(q, p):
    """Il blocchetto: un numero, un'ora, un ombrellone. I conti li fa strappando."""
    x, y = q.x, q.y
    # il fischietto, d'acciaio
    q.posa(q.tondo(86, 150.4, 2.4) & ~q.tondo(86, 150.4, 1.2), "ferro", 5.0)
    co = q.tondo(84, 158, 6.4) | q.forma((84, 151.8), (99.6, 151.2), (99.6, 156.8), (88, 158.4), dritta=True)
    q.ombra_di(co, -1.4, 2.0, 1.0, 2.6), stoffa(q, co, "ferro", q.gonfia(co, 4.4, 4.4, 0.6), 1.4, 5.0, lucido=2.4, quanto=8, giro=0.35)
    q.posa(rettangolo(q, 87.6, 151.6, 91, 154.0), "nero", 0.6), q.posa(q.tondo(83.6, 158.6, 2.4), "ferro", 1.6), q.posa(q.tondo(84.2, 158.0, 1.4), "arancio", 4.6), q.posa(rettangolo(q, 97.6, 151.2, 98.6, 157), "ferro", 1.6)
    # la mano, da sotto: larga, con la fede d'oro
    palmo(q, p, (7, 178), (5, 160), (4, 148), (14, 139), (32, 138), (44, 144), (46, 156), (42, 178), raggio=13, alto=12, tono=-1.0)
    palmo(q, p, (34, 180), (33, 164), (38, 151), (47, 143), (56, 148), (57, 160), (51, 180), raggio=9, alto=10, tono=-0.1, ombra=2.6)          # il monte del pollice
    solco(q, [(8, 154), (18, 150), (30, 151)], 1.8, 1.8), solco(q, [(12, 163), (22, 157.6), (31, 158)], 1.6, 1.4), q.tocca(0.8 * campana(np.hypot((x - 14) / 7, (y - 146) / 4)), "pelle", (x < 32) & (y > 143))
    for i, (b0, a1) in enumerate(((118, 9.6), (126.4, 10.4), (134.8, 10.2), (142.6, 9.0))):          # le punte delle dita, da dietro
        dito(q, p, [(-8, b0 + 3), (1, b0 - 0.4), (a1, b0 + 0.6)], 8.4 - 0.5 * i, -0.4)
    a0, b0, a1, b1 = 6.0, 108.0, 50.0, 143.0
    for d in (3.0, 2.0, 1.0):          # i fogli sotto
        k = rettangolo(q, a0 + d, b0 + d + 2, a1 + d, b1 + d)
        if d == 3.0:
            q.ombra_di(k, -1.6, 2.4, 1.2, 2.6)
        q.posa(k, "carta", 2.2 if d == 2.0 else 4.0)
    k = rettangolo(q, a0, b0, a1, b1)
    q.posa(k, "carta", 5.0 + 0.012 * (x - a0)), q.posa(k & (y > b1 - 1), "carta", 3.4), q.posa(k & (x > a1 - 1), "carta", 6.4)
    q.posa(rettangolo(q, a0, b0 - 3, a1 + 2, b0 + 5), "rosso", 2.0 + 0.012 * (x - a0)), q.posa(rettangolo(q, a0, b0 - 3, a1 + 2, b0 - 2), "rosso", 4.8), q.posa(rettangolo(q, a0, b0 + 4, a1 + 2, b0 + 5), "rosso", 0.8)
    for a in (16, 40):
        q.posa(rettangolo(q, a, b0, a + 5, b0 + 1), "ferro", 6.0), q.posa(rettangolo(q, a, b0 + 1, a + 5, b0 + 2), "ferro", 1.6)          # i punti metallici
    q.posa(k & (np.abs(y - b0 - 7.5) < 0.5) & (np.mod(x, 2) < 1), "carta", 1.6)
    q.posa(rettangolo(q, a0 + 2, b0 + 10, a1 - 2, b0 + 11) | rettangolo(q, a0 + 2, b1 - 4, a1 - 2, b1 - 3), "arancio", 3.6)
    scrivi(q, "N. 147", 28, 126, "rosso", 2.2)
    scrivi(q, "1 HR", 24, 135.5, "nero", 2.0)
    # il pollice, davanti
    dito(q, p, [(50, 166), (53, 153), (49, 143), (43.4, 136.4)], 11.0, 0.0, unghia=1)
    solco(q, [(47.6, 146.4), (51.4, 146.6), (54.6, 144.8)], 1.3, 1.6)
    q.tratto([(3, 146.8), (6.6, 145.8)], 2.4, "oro", 4.4)


@luogo("frisco")
def _(q):          # la spiaggia alle dieci: la fila degli ombrelloni, ognuno col suo numero, e il molo con la giostra ferma
    x, y = q.x, q.y
    r = np.random.default_rng(1077)
    q.posa(np.ones_like(q.m, bool), "giorno", 1.6 + 0.062 * y)
    for a, b, l, h in ((26, 20, 22, 3.6), (14, 24, 15, 3.0), (112, 10, 26, 2.6), (128, 13, 15, 2.2), (54, 40, 12, 1.6)):
        q.posa(q.tondo(a, b, l, h), "giorno", 7.6 - 0.14 * (y - b))
    q.posa(y > 78, "petrolio", 3.0 + 0.10 * (y - 78)), q.posa((y > 78) & (y < 79), "petrolio", 7.0)
    for _ in range(60):
        a, b = r.uniform(0, 168), r.uniform(80, 97)
        q.posa(rett(q, int(a), int(b), int(a) + int(r.uniform(2, 6)), int(b) + 1), "petrolio", 6.6)
    riva = 98 + 2.0 * np.sin(x * 0.10) + 1.0 * np.sin(x * 0.27)
    q.posa(y > riva - 2.4, "carta", 6.0), q.posa(y > riva, "legno", 5.4), q.posa(y > riva + 2.6, "crema", 4.4 + 0.004 * (y - 100)), q.tocca(0.5 * np.sin(x * 0.8 + 1.6 * np.sin(y * 0.5)) * (r.random() + 0.5), "crema", y > riva + 4)
    # il molo
    q.posa(rett(q, -2, 66, 62, 69.6), "legno", 3.4), q.posa(rett(q, -2, 66, 62, 67), "legno", 6.0), q.posa(rett(q, -2, 69.6, 62, 71), "buio", 1.0)
    for a in range(0, 62, 8):
        q.tratto([(a, 70), (a - 0.6, 92)], 1.8, "legno", 1.4), q.tratto([(a, 72), (a + 8, 84)], 0.8, "legno", 1.4), q.tratto([(a + 8, 72), (a, 84)], 0.8, "legno", 1.4)
    for a in range(0, 62, 4):
        q.posa(rett(q, a, 62, a + 0.9, 66), "carta", 5.4)
    q.posa(rett(q, -2, 61.4, 62, 62.4), "carta", 6.0)
    q.posa(rett(q, 2, 50, 20, 66), "carta", 4.8), q.posa(q.forma((0, 51), (11, 41), (22, 51), dritta=True), "fuoco", 2.8 + 0.06 * (x - 6)), q.posa(rett(q, 5, 55, 9, 60) | rett(q, 13, 55, 17, 60), "monte", 1.6), q.tratto([(11, 41), (11, 34)], 0.9, "buio", 1.6), q.posa(q.forma((11.4, 34), (18, 35.6), (11.4, 38), dritta=True), "ambra", 4.0)
    cx, cy, g = 37, 45, 17.0          # la ruota
    for h_ in range(12):
        a, b = cx + g * cos(h_ * pi / 6 + 0.2), cy + g * sin(h_ * pi / 6 + 0.2)
        q.tratto([(cx, cy), (a, b)], 0.7, "acciaio", 4.6)
    q.posa((np.abs(np.hypot(x - cx, y - cy) - g) < 0.7) | (np.abs(np.hypot(x - cx, y - cy) - g * 0.72) < 0.4), "acciaio", 5.6)
    q.tratto([(cx, cy), (cx - 8, 66)], 1.4, "buio", 2.0), q.tratto([(cx, cy), (cx + 8, 66)], 1.4, "buio", 2.0), q.posa(q.tondo(cx, cy, 2.0), "fuoco", 3.4)
    for h_ in range(12):
        a, b = cx + g * cos(h_ * pi / 6 + 0.2), cy + g * sin(h_ * pi / 6 + 0.2)
        q.posa(q.tondo(a, b + 1.4, 2.1, 1.9), ("fuoco", "ambra", "petrolio")[h_ % 3], (3.6, 4.4, 5.0)[h_ % 3])
    # gli ombrelloni, dal più lontano
    def ombrellone(a, b, g, piede, tinte_):
        q.posa(q.tondo(a + g * 0.35, piede, g * 1.1, g * 0.16), "legno", 4.4)
        q.tratto([(a, b), (a + g * 0.05, piede)], max(1.0, g * 0.09), "acciaio", 5.0)
        # la sdraio
        k = q.forma((a + g * 0.1, piede - g * 0.10), (a + g * 0.86, piede - g * 0.55), (a + g * 0.92, piede - g * 0.45), (a + g * 0.18, piede), dritta=True)
        q.posa(k, tinte_[0][0], tinte_[0][1]), q.tratto([(a + g * 0.2, piede), (a + g * 0.9, piede - g * 0.1)], max(0.8, g * 0.05), "legno", 2.4), q.tratto([(a + g * 0.86, piede - g * 0.5), (a + g * 0.5, piede)], max(0.8, g * 0.05), "legno", 2.4)
        al = g * 0.62
        v = np.clip(1 - ((y - b) / al) ** 2, 0.0004, 1)
        az = (x - a) / (g * np.sqrt(v))
        cu = (y < b) & (y > b - al) & (np.abs(az) < 1)
        sp = np.arcsin(np.clip(az, -1, 1)) / (pi / 2)          # gli spicchi
        i = np.floor((sp + 1) * 4).astype(int)
        orlo = b + g * 0.09 * np.abs(np.sin((sp + 1) * 4 * pi))
        tutto = cu | ((y >= b - 0.2) & (y < orlo) & (np.abs(x - a) < g))
        sp2 = np.where(y >= b - 0.2, np.floor((np.arcsin(np.clip((x - a) / g, -1, 1)) / (pi / 2) + 1) * 4), i).astype(int)
        q.ombra_di(tutto, -1.2, 2.0, 1.2, 1.0)
        l = 0.5 * (x - a) / g - 0.6 * (y - b + al * 0.5) / al
        for j, (mat, t) in enumerate(tinte_):
            q.posa(tutto & (sp2 % 2 == j), mat, t + 1.0 * l - 1.2 * (y > b - 0.2))
        q.tratto([(a, b - al - g * 0.08), (a, b - al + 1)], max(1.0, g * 0.07), "acciaio", 6.0)
    ar, bi, ve, gi = ("arancio", 3.6), ("carta", 5.4), ("petrolio", 4.4), ("ambra", 4.4)
    ombrellone(124, 86, 8, 100, (ar, bi)), ombrellone(140, 85, 11, 104, (ve, bi)), ombrellone(124, 84, 13, 106, (gi, bi)), ombrellone(153, 76, 19, 116, (ar, bi))
    # quello di prua, tagliato dal bordo: il numero 1
    ombrellone(171, 34, 35, 150, (("fuoco", 3.2), bi))
    for a, b in ((74, 9), (88, 5), (148, 48)):          # i gabbiani
        q.tratto([(a - 4, b - 1), (a - 1.6, b - 2.4), (a, b), (a + 1.6, b - 2.4), (a + 4, b - 1)], 1.0, "acciaio", 7.0)


# ---- Mae

def mae_dietro(q, p):
    q.posa(q.forma((54, 50), (48, 62), (47, 78), (51, 91), (60, 94), (65, 58)), "capelli", 1.6)
    q.chioma([[(55, 94), (48.6, 80), (49, 62), (54, 46)], [(61, 95), (56.6, 80), (57, 62), (62, 48)]], 9, 4.6, "capelli", 2.6, seme=1091, rilievo=1.9, disordine=0.3)


def cortese_mae(q, p, u):
    """Cortese, come alla cassa: il sorriso c'è, il conto pure."""
    x, y = q.x, q.y
    if u in ("serio", "parla", "chiusi"):
        for pt in ([(77.4, 100), (74, 104.4), (74.4, 109.6)], [(105.6, 99), (108.8, 103.4), (108, 108.8)]):
            solco(q, pt, 1.7, 1.5)
        for a in (69.6, 110.6):
            q.tocca(1.0 * campana(np.hypot((x - a) / 4, (y - 96.6) / 3.6)), "pelle", q.viso)
    for a, b, l in ((74, 86.0, 7.6), (103.4, 85.4, 6.6)):
        solco(q, [(a - l, b - 1.0), (a, b + 1.6), (a + l, b - 0.8)], 1.3, 0.9)
    q.posa(q.tondo(103.6, 114.0, 0.7), "nero", 1.0)          # il neo, a matita


def gomma_mae(q, p, u):
    """La gomma: alla fragola, dalla macchinetta accanto alla porta."""
    x, y = q.x, q.y
    b = 109.6 + 0.3 * p["lungo"]
    if u in ("serio", "chiusi"):          # il palloncino, piccolo: quello che si fa con la fila
        a, b, g = 97.4, b + 3.4, 6.6
        k = q.tondo(a, b, g, g * 0.96)
        q.ombra_di(k, -1.4, 2.2, 1.0, 2.4, ("pelle", "rossetto")), q.posa(k, "gomma", 1.0)
        k = q.tondo(a + 0.2, b - 0.2, g - 0.9, g * 0.96 - 0.9)
        q.posa(k, "gomma", 2.5 + 0.16 * (x - a) - 0.17 * (y - b)), q.posa(q.tondo(a + 2.4, b - 2.8, 1.9, 1.3, -0.6), "bianco", 7.0), q.tratto([(a - 4.6, b + 1), (a - 2.6, b + 4.2), (a + 1, b + 5)], 1.0, "gomma", 3.8, sfila=(0.4, 0.4))
    elif u in ("ride", "parla"):
        k = q.tondo(98.6, b + (1.2 if u == "ride" else 1.6), 2.6, 1.7, -0.2) & np.isin(q.m, [q.nomi.index("bianco"), q.nomi.index("bocca")])
        q.posa(k, "gomma", 3.4 + 0.3 * (x - 98.6))


def gatto_mae(q, p, u):
    """Gli occhiali a gatto: neri, con gli strass sulle punte, e la catenella che passa dietro al collo."""
    x, y = q.x, q.y
    for s, a, w in ((-1, 73.4, 13.4), (1, 103.8, 12.2)):
        b = 79.4
        def lente(d):
            e = w - d
            return q.forma((a - s * (e * 0.98), b - 5.4 + d * 0.7), (a - s * e * 0.40, b - 7.8 + d), (a + s * e * 0.40, b - 9.0 + d), (a + s * (e * 1.02), b - 11.4 + d * 1.3), (a + s * (e * 1.04), b - 3.0), (a + s * e * 0.72, b + 6.0 - d * 0.6), (a, b + 9.8 - d), (a - s * e * 0.70, b + 6.8 - d * 0.7), (a - s * e * 1.0, b - 0.4))
        f, d_ = lente(0), lente(1.7)
        punta = q.forma((a + s * w * 0.62, b - 9.8), (a + s * w * 1.0, b - 12.0), (a + s * (w * 1.0 + 5.6), b - 15.0), (a + s * (w * 1.0 + 3.6), b - 8.8), (a + s * w * 1.02, b - 3.6), (a + s * w * 0.86, b - 7.4))
        an = (f & ~d_) | (punta & ~d_)
        q.ombra_di(an, -1.0, 2.0, 0.7, 1.9, ("pelle", "bianco", "capelli")), q.tocca(0.5, "pelle", d_)
        stoffa(q, an, "montatura", q.gonfia(an, 1.4, 1.2, 0.35), 0.8 + 0.6 * (s > 0), 3.6, giro=0.35), q.posa(an & (np.roll(an, K, 0) == 0) & (y < b - 5), "montatura", 4.6 + 0.6 * (s > 0))
        for i, (u_, v_) in enumerate(((w * 1.0 + 2.8, -11.8), (w * 0.94, -9.4), (w * 0.70, -8.8))):          # gli strass
            q.posa(q.tondo(a + s * u_, b + v_, 1.15), "gemma", 4.4), q.posa(q.tondo(a + s * u_ + 0.3, b + v_ - 0.3, 0.6), "bianco", 7.0)
        r_ = (x - a) + (y - b) * 0.9
        q.tocca(1.8, ("pelle", "bianco", "iride", "ombretto"), d_ & (np.abs(r_ - w * 0.46) < 1.1)), q.tocca(1.1, ("pelle", "ombretto"), d_ & (np.abs(r_ - w * 0.76) < 0.5))
    q.tratto([(85.4, 76.2), (89, 73.8), (92.6, 75.8)], 2.2, "montatura", 1.4), q.tratto([(86, 75.2), (89, 73.0), (92, 74.8)], 0.9, "montatura", 4.4)
    q.tratto([(58.4, 69.6), (53, 72), (48.6, 75.6)], 2.2, "montatura", 1.4), q.tratto([(58.4, 68.8), (53, 71.2), (48.6, 74.8)], 0.8, "montatura", 4.2)


def mae_davanti(q, p):
    x, y = q.x, q.y
    r = np.random.default_rng(1092)
    # la cotonatura: alta, soda, tirata su dal mattino; tiene fino alla chiusura
    Y = lambda b: b if b > 44 else 44 - (44 - b) * 0.87
    G = lambda *g: [[(a, Y(b)) for a, b in v] for v in g]
    m = q.forma(*G([(58, 80), (52, 74), (47.6, 62), (45, 48), (43.6, 32), (47, 15), (57, 3.4), (72, -3), (90, -5), (107, -2), (121, 6), (129.6, 19), (131, 35), (128, 50), (123, 64), (118, 76), (114.8, 74), (115, 62), (111.6, 52), (104, 45.6), (94, 43), (84, 44.4), (74, 48), (66, 54), (61.6, 63), (60, 72)])[0])
    ombra_capelli(q, m, 1.8), q.posa(m, "capelli", 2.6 + 0.012 * (x - 87))
    L = np.clip(fascia(q, [(46, 36), (58, 23), (80, 16.6), (102, 17), (120, 25), (130, 38)], 4.6) + 0.7 * fascia(q, [(54, 58), (66, 46), (84, 37), (102, 37.6), (116, 50)], 2.6), 0, 1)
    con = dict(lustro=L, forza=3.4, disordine=0.5, riga=0.9, punta=0.28, radice=0.2)
    # la massa, a grandi volute che si chiudono in cima
    q.chioma(G([(58, 80), (48, 58), (46, 34), (54, 12), (72, 1)], [(60, 72), (54, 52), (54, 34), (62, 16), (80, 5)], [(63, 62), (62, 46), (64, 32), (74, 18), (90, 11)]), 21, 5.6, "capelli", 2.4, seme=1093, **con)
    q.chioma(G([(118, 76), (126, 54), (130, 32), (120, 10), (98, -1)], [(116, 66), (120, 48), (121, 32), (112, 16), (94, 7)], [(113, 56), (113, 44), (111, 32), (102, 20), (86, 13)]), 19, 5.4, "capelli", 3.2, seme=1094, **con)
    q.chioma(G([(66, 54), (68, 40), (78, 26), (94, 20), (108, 25)], [(80, 45), (80, 34), (88, 26), (99, 25), (106, 31)], [(96, 43), (94, 36), (96, 31), (101, 30), (104, 34)]), 17, 5.0, "capelli", 2.9, seme=1095, **con)
    q.chioma(G([(56, 20), (72, 7), (94, 1), (118, 9)], [(60, 26), (76, 14), (94, 8), (113, 15)]), 9, 5.0, "capelli", 3.0, seme=1098, **con), q.chioma(G([(92, 30), (99, 35), (103, 46)], [(98, 26), (107, 34), (111, 47)]), 9, 4.2, "capelli", 2.8, seme=1099, **con)
    voluta = [(110, 49), (113, 36), (106, 24), (92, 20.6), (80, 26), (77, 36), (84, 42), (93, 39.6), (95, 33), (90, 30.4)]
    voluta = G(voluta)[0]          # la voluta davanti: il suo capolavoro
    q.ombra_di(q.forma(*voluta[:7]), -0.8, 1.8, 0.9, 0.9, "capelli")
    for d, w, t in ((0.0, 6.4, 3.4), (2.6, 3.4, 4.6), (-2.4, 3.0, 2.4)):
        q.ciocca([(a + d * (a - 93) / 18, b + d * (b - 34) / 14) for a, b in voluta], w, "capelli", t, rilievo=2.8, lustro=L, forza=2.6, punta=0.35, radice=0.2, riga=0.9, seme=d)
    # il cotonato: la peluria in controluce, e due riccioli alle tempie
    for i in range(70):
        h = r.uniform(-pi * 0.98, -0.02)
        a, b = 87.6 + 43.0 * cos(h), 34 + 31.4 * sin(h)
        q.tratto([(a, b), (a + r.uniform(-1.6, 1.6) + 1.6 * cos(h), b + 1.8 * sin(h) + r.uniform(-1, 1))], 0.9, "capelli", r.uniform(3.0, 6.4), sfila=(0, 0.6))
    for pt, w in (([(58, 66), (55.4, 78), (57.6, 88), (62.4, 90.6), (63.6, 86.6)], 3.4), ([(116, 62), (118.6, 74), (116.4, 82), (112.6, 82.4)], 3.0)):
        q.ombra_di(q.forma(*pt), -0.8, 1.6, 0.7, 1.2, "pelle"), q.ciocca(pt, w, "capelli", 3.6, rilievo=2.4, lustro=L, punta=0.5, radice=0.2, riga=0.6)
    # la matita? no: una forcina, e il fiocchetto verde della divisa
    for s in (-1, 1):
        k = q.forma((61, 35), (61 + s * 6, 30.6), (61 + s * 9.4, 32.4), (61 + s * 9.0, 38.4), (61 + s * 5.6, 39.4))
        q.ombra_di(k, -1.0, 1.8, 0.8, 1.6, "capelli"), stoffa(q, k, "grembiule", q.gonfia(k, 3, 3, 0.5), 1.4 + 0.6 * (s > 0), 4.4)
    k = q.tondo(61, 35, 2.8, 3.2)
    q.ombra_di(k, -0.6, 1.0, 0.5, 1.2), stoffa(q, k, "grembiule", q.gonfia(k, 2.4, 2.4, 0.4), 2.0, 4.6)
    # gli orecchini a bottone
    bottone(q, 53.6, 94.6, 3.2, "gomma", 2.6, 5.6)


def grembiule_mae(q, p):
    """La camicetta a quadretti gialla e il grembiule verde del supermercato, stirato ogni sera."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.4, 4.8, pieghe=pieghe_camicia(), larga=p.get("larga", 0))
    maglia_ = q.forma((62, 122), (109, 121), (104, 140), (88, 150), (72, 141), dritta=True)
    q.posa(maglia_, "stoffa", 1.6), pelle_da(q, (60, 106), (64, 126), (74, 139), (88, 147), (101, 138), (107, 125), (112, 106))
    colletti = []
    for s, cx in ((-1, 63), (1, 108)):          # il colletto tondo
        colletti.append(q.forma((cx - s * 1, 119.6), (cx + s * 8, 124), (cx + s * 15.4, 134), (cx + s * 13, 145.6), (cx + s * 2, 149.4), (cx - s * 10, 148), (cx - s * 20, 149.6), (cx - s * 10, 139)))
    lum = q.t.copy()
    k = q.m == q.nomi.index("stoffa")
    xx, yy = x + np.sign(x - 86) * (y - 130) * -0.18, y - 0.26 * np.abs(x - 86)
    a_, b_ = np.mod(xx, 6) < 3, np.mod(yy, 6) < 3
    q.posa(k & (a_ ^ b_), "giallo", 1.2 + lum * 0.72), q.posa(k & a_ & b_, "giallo", 0.0 + lum * 0.66)
    # il grembiule: le bretelle larghe, la pettorina
    for s, cx in ((-1, 60), (1, 112)):
        b = q.forma((cx + s * 9, 128), (cx + s * 22, 132.6), (cx + s * 15, 150), (cx + s * 11, 178), (cx - s * 6, 178), (cx + s * 1, 150), dritta=True)
        q.ombra_di(b, -1.4, 2.0, 0.9, 2.0, ("stoffa", "giallo")), stoffa(q, b, "grembiule", q.gonfia(b, 3, 2.4, 0.7), 1.2 + 0.8 * (s > 0), 4.2)
        cucitura(q, [(cx + s * 10.6, 130), (cx + s * 2.8, 150), (cx - s * 3.6, 172)], "grembiule", 5.6), cucitura(q, [(cx + s * 20, 133.4), (cx + s * 13.4, 150), (cx + s * 9.4, 172)], "grembiule", 5.6)
    pet = q.forma((52, 157), (88, 159.4), (121, 156), (124, 180), (48, 180), dritta=True)
    q.ombra_di(pet, -1.0, -1.6, 0.9, 1.6, ("stoffa", "giallo")), stoffa(q, pet, "grembiule", q.gonfia(pet, 4, 3, 0.8), 1.6, 4.0), q.tratto([(52, 158), (88, 160.4), (121, 157)], 1.4, "bianco", 5.6)
    for s, k in zip((-1, 1), colletti):
        q.ombra_di(k, -1.0, 2.2, 0.9, 2.2), stoffa(q, k, "bianco", q.gonfia(k, 3, 2.6, 0.7), 2.4 + 0.6 * (s > 0), 4.2)
        q.tratto([(63 + (45 if s > 0 else 0) + s * a, b) for a, b in ((14.0, 134), (11.8, 144.4), (1.6, 148), (-10, 146.6))], 0.9, "grembiule", 4.0)
    q.tocca(-1.9 * sfuma(q.forma((58, 108), (112, 108), (107, 123), (91, 134), (70, 129), dritta=True), 1.4), "bianco")
    bottone(q, 87.4, 153.4, 1.9, "bianco", 3.0, 6.6)
    # la catenella degli occhiali: scende dalle stanghette, gira dietro, torna
    for pt in ([(48.6, 77), (46.6, 92), (49, 108), (55, 121), (61.6, 128)], [(119.6, 74), (122.6, 90), (121, 106), (115.4, 119), (109.6, 126)]):
        for i, (a, b) in enumerate(lungo_la(pt, 2.5)):
            q.ombra_di(q.tondo(a, b, 1.0), -0.8, 1.2, 0.4, 0.8), q.posa(q.tondo(a, b, 1.7 if i % 4 == 0 else 1.05), "bianco" if i % 4 == 0 else "oro", (6.0 if i % 4 == 0 else 3.8 + 1.4 * (i % 2)) + 0.6 * (a > 86))
    return m


def scontrino_mae(q, p):
    """Lo scontrino: lungo, senza un errore, e in fondo c'è il suo tempo."""
    x, y = q.x, q.y
    # il cartellino
    k = rettangolo(q, 98, 151, 126, 163)
    q.ombra_di(k, -1.0, 1.6, 0.7, 1.9), q.posa(k, "bianco", 6.0 + 0.02 * (x - 112)), q.posa(rettangolo(q, 98, 151, 126, 154), "rosso", 2.8), q.posa(rettangolo(q, 98, 151, 126, 152), "rosso", 4.8), q.posa(rettangolo(q, 98, 162, 126, 163), "bianco", 3.0), scrivi(q, "MAE", 112.5, 158.5, "rosso", 2.0)
    # la mano di là dalla carta: il palmo e le dita dietro
    palmo(q, p, (-10, 86), (0, 84), (9, 85), (14, 90), (13, 99), (8, 108), (0, 114), (-10, 118), raggio=8, alto=7, tono=-0.3)
    for i, (b0, a1) in enumerate(((82.4, 33.4), (88.8, 35))):
        dito(q, p, [(2, b0 + 5), (13, b0 - 0.6), (24, b0 - 1.0), (a1, b0 + 1.6)], 6.8, 0.1)
    # la carta: cade dritta, poi si arriccia
    sin_ = lambda b: 5.0 + 1.0 * np.sin((b - 92) * 0.075) - 1.6 * np.clip((b - 140) / 24, 0, 1)
    larga = 36.0
    u = (x - sin_(y)) / larga
    ca = (y > 89.4) & (y < 170) & (u > 0) & (u < 1)
    q.ombra_di(ca, -2.0, 2.4, 1.4, 2.6)
    onda = np.cos((y - 90) * 0.085 + u * 0.9)
    q.posa(ca, "carta", 4.6 + 0.8 * onda + 0.8 * (u - 0.5)), q.posa(ca & (u > 0.972), "carta", 6.6), q.posa(ca & (u < 0.03), "carta", 2.6)
    q.posa(ca & (y < 90.6) & (np.mod(x, 3) < 1.4), "carta", 2.0)          # lo strappo
    def riga_(b, l0, l1, mat="nero", t=2.4):
        q.posa(ca & rettangolo(q, l0, b, l1, b + 1), mat, t)
    r = np.random.default_rng(1096)
    x0 = 8
    scrivi(q, "MART", x0 + 15, 101, "grembiule", 2.0)
    for i in range(11):
        b = 108 + i * 3
        l = int(r.integers(8, 15))
        riga_(b, x0, x0 + l), riga_(b, x0 + 21, x0 + 23), riga_(b, x0 + 24, x0 + 28)
        if i % 3 == 1:
            q.posa(ca & rettangolo(q, x0 + int(l * 0.4), b, x0 + int(l * 0.4) + 1, b + 1), "carta", 4.6)
    q.posa(ca & rettangolo(q, x0 - 1, 142, x0 + 30, 143) & (np.mod(x, 3) < 2), "nero", 2.0)
    scrivi(q, "14.38", x0 + 14.5, 149, "rosso", 2.0)
    for i in range(3):
        riga_(156 + i * 3, x0 + 2 + i, x0 + 27 - 2 * i)
    # il pollice davanti, con lo smalto
    dito(q, p, [(-8, 108), (2, 101.6), (11, 96.4), (19.6, 93.4)], 8.6, 0.3)
    for a, b, h in ((20.0, 93.2, -0.30),):
        q.posa(q.tondo(a, b, 3.7, 2.3, h), "rossetto", 2.8), q.posa(q.tondo(a + 0.6, b - 0.8, 1.9, 0.7, h), "rossetto", 6.0)


@luogo("mae")
def _(q):          # la corsia quattro: il registratore di cassa, i barattoli in fila, le luci che non si spengono mai
    x, y = q.x, q.y
    r = np.random.default_rng(1097)
    q.posa(np.ones_like(q.m, bool), "petrolio", 1.2 + 0.006 * y)
    q.posa(y < 14, "carta", 2.6), q.posa(np.abs(y - 14.6) < 0.9, "acciaio", 5.0)
    for a in (4, 128):
        q.posa(rett(q, a, 4, a + 36, 8.4), "acciaio", 7.0), q.tocca(1.6 * campana(np.hypot((x - a - 18) / 26, (y - 6) / 10)), ("carta", "petrolio"))
    # gli scaffali
    def piano(b, x0=-2, x1=170):
        q.posa(rett(q, x0, b, x1, b + 4), "carta", 5.0), q.posa(rett(q, x0, b, x1, b + 1), "carta", 6.6), q.tocca(-1.4 * np.clip(1 - (y - b - 4) / 6, 0, 1), dove=(y > b + 4) & (y < b + 10) & (x > x0) & (x < x1))
        for a in range(int(x0) + 6, int(x1), 17):          # i cartellini dei prezzi
            q.posa(rett(q, a, b + 0.8, a + 7, b + 3.6), "ambra", 4.6), q.posa(rett(q, a + 1.4, b + 1.8, a + 5.4, b + 2.6), "fuoco", 1.6)
    def barattolo(a, b, w, h, mat, t, fa):
        u = (x - a - w / 2) / (w / 2)
        k = rett(q, a, b - h, a + w, b)
        v = 1.6 * np.clip(1 - np.abs((u - 0.3) / 1.2) ** 1.6, 0, 1) - 0.6
        q.posa(k, mat, t + v), q.posa(k & ((y < b - h + 1.2) | (y > b - 1.2)), "acciaio", 4.6 + v)
        if fa == 0:
            q.posa(k & (np.hypot(x - a - w / 2, y - b + h * 0.48) < w * 0.30), "ambra", 4.6 + 0.4 * v)
        elif fa == 1:
            q.posa(k & (np.abs(y - b + h * 0.5) < h * 0.15), "carta", 5.0 + 0.6 * v)
        else:
            q.posa(k & (np.abs(y - b + h * 0.62) < h * 0.12), "carta", 5.0 + 0.6 * v), q.posa(k & (np.hypot(x - a - w / 2, (y - b + h * 0.3)) < w * 0.2), "fuoco", 2.8)
    def scatola(a, b, w, h, mat, t, segno, ts):
        k = rett(q, a, b - h, a + w, b)
        q.posa(k, mat, t + 0.04 * (x - a)), q.posa(k & (x > a + w - 1.6), mat, t - 1.4), q.posa(k & (y < b - h + 1), mat, t + 1.2)
        q.posa(q.tondo(a + w * 0.46, b - h * 0.36, w * 0.28, h * 0.17), segno, ts), q.posa(rett(q, a + 2, b - h + 3, a + w - 3, b - h + 5.4), "carta", 5.6), q.posa(rett(q, a + 3, b - h + 6.6, a + w - 5, b - h + 7.6), "carta", 5.0)
    a = -3
    for i, (mat, t, segno, ts) in enumerate((("fuoco", 2.8, "ambra", 4.6), ("ambra", 4.0, "fuoco", 3.0), ("petrolio", 5.4, "carta", 6.0), ("arancio", 4.0, "carta", 6.0), ("carta", 5.0, "fuoco", 3.0), ("fuoco", 2.8, "ambra", 4.6), ("ambra", 4.0, "petrolio", 4.0), ("petrolio", 5.4, "ambra", 4.6), ("arancio", 4.0, "carta", 6.0), ("fuoco", 2.8, "carta", 6.0), ("ambra", 4.0, "fuoco", 3.0))):          # i cereali
        scatola(a, 44, 15, 23 + (i % 3) * 1.6, mat, t, segno, ts)
        a += 15.8
    piano(44)
    for i in range(18):          # la zuppa, impilata a due a due
        for j in (0, 1):
            if j and i % 5 == 3:
                continue
            barattolo(-2 + i * 9.6, 76 - j * 12.6, 8.8, 12, *((("fuoco", 2.6), ("petrolio", 4.6), ("arancio", 3.6), ("fuoco", 2.6))[(i // 3) % 4]), (i // 3) % 3)
    piano(76)
    for i in range(12):          # le bottiglie
        a = 1 + i * 14.6
        mat, t = (("siepe", 3.4), ("legno", 2.4), ("fuoco", 2.4))[i % 3]
        k = q.forma((a, 108), (a, 95), (a + 2.4, 91), (a + 2.6, 85), (a + 5.4, 85), (a + 5.6, 91), (a + 8, 95), (a + 8, 108), dritta=True)
        q.posa(k, mat, t + 0.16 * (x - a)), q.posa(k & (y > 97) & (y < 104), "carta", 5.0), q.posa(rett(q, a + 2.2, 83.4, a + 5.8, 85.6), "ambra", 4.6)
    piano(108)
    q.posa(y > 112, "petrolio", 1.0)
    # il numero della corsia, acceso
    k = rett(q, 146, 6, 166, 30)
    q.tocca(1.6 * campana(np.hypot((x - 156) / 18, (y - 18) / 20))), q.posa(rett(q, 145, 5, 167, 31), "buio", 1.4), q.posa(k, "carta", 6.0), q.posa(rett(q, 146, 6, 166, 9), "fuoco", 3.0), q.posa(scritta(q, "4", 156, 11, 1), "fuoco", 2.4)
    q.tratto([(151, -2), (151, 5)], 1.0, "acciaio", 4.0), q.tratto([(161, -2), (161, 5)], 1.0, "acciaio", 4.0)
    # il registratore: ghisa verniciata, i tasti tondi, il vetrino con le cifre
    a0 = 128
    cor = q.forma((a0 - 2, 170), (a0 - 1, 124), (a0 + 3, 104), (a0 + 7, 97), (a0 + 7, 84), (a0 + 11, 80), (174, 80), (174, 170), dritta=True)
    q.ombra_di(cor, -3, 3, 2.2, 1.8), q.posa(cor, "acciaio", 3.6 + 0.02 * (x - a0) - 0.012 * (y - 100)), q.posa(cor & (y < 81.4), "acciaio", 6.4)
    vet = rett(q, a0 + 11, 83, 170, 95)
    q.posa(rett(q, a0 + 10, 82, 170, 96), "acciaio", 6.0), q.posa(vet, "buio", 0.6), q.posa(scritta(q, "4.95", a0 + 27, 85.6), "ambra", 5.0)
    pia = q.forma((a0 + 3.6, 105), (a0 + 7.4, 98.6), (174, 98.6), (174, 126), (a0, 126), dritta=True)
    q.posa(pia, "buio", 1.6 + 0.02 * (y - 98))
    for j in range(4):
        for i in range(6):
            a, b = a0 + 9.4 - j * 1.6 + i * 6.4, 103.4 + j * 6.2
            mat, t = (("fuoco", 3.2) if i == 5 else ("ambra", 4.2) if i == 4 else ("carta", 5.0))
            q.posa(q.tondo(a - 0.6, b + 1.2, 2.5, 2.3), "buio", 0.2), q.posa(q.tondo(a, b, 2.3, 2.1), mat, t), q.posa(q.tondo(a + 0.5, b - 0.6, 1.1, 0.9), mat, t + 1.6)
    q.posa(rett(q, a0 - 2, 128, 174, 130), "acciaio", 6.0), q.posa(rett(q, a0 - 2, 130, 174, 131), "buio", 0.8)


# --------------------------------------------------------------------------------------------------------------------------- l'undicesima ondata

def pieghe_su(q, z, *elenco):
    """Aggiunge pieghe a un rilievo: (x, y, mezza larghezza, mezza lunghezza, giro, altezza); con giro 0 la piega sta in verticale."""
    for a, b, d, e, h, al in elenco:
        z = z + al * campana(np.hypot(((q.x - a) * cos(h) + (q.y - b) * sin(h)) / d, ((q.y - b) * cos(h) - (q.x - a) * sin(h)) / e))
    return z


def velo(q, quanto, mat, tono, grana, su=None):
    """Polvere, fumo, ruggine: la materia prende i pixel uno per uno, tanti di più dove `quanto` si avvicina a 1."""
    k = grana < quanto
    if su is not None:
        k = k & np.isin(q.m, [q.nomi.index(n) for n in ([su] if isinstance(su, str) else su)])
    q.posa(k, mat, tono)
    return k


def raggiera(q, cx, cy, n, r0, r1, mat, tono, largo=1.0):
    for i in range(n):
        a = 2 * pi * i / n
        q.tratto([(cx + r0 * cos(a), cy + r0 * sin(a)), (cx + r1 * cos(a), cy + r1 * sin(a))], largo, mat, tono)


def dito_guanto(q, mat, punti, largo, base_, forte, punta=0.12, ombra=2.4, grinze=(0.44, 0.70)):
    """Un dito dentro un guanto: come `dito`, ma di stoffa o di cuoio, con le grinze alle nocche."""
    fin, k, u, t, (tx, ty) = q.nastro(punti, lambda s: largo / 2 * (1 - punta * s))
    m = np.zeros(q.m.shape, bool)
    m[fin] = k
    q.ombra_di(m, -1.1, 1.9, 0.8, ombra)
    d = -ty * u * 0.62 + tx * u * -0.50 + np.sqrt(np.clip(1 - u * u, 0, 1)) * 0.6
    q.m[fin][k] = q.nomi.index(mat)
    q.t[fin][k] = (base_ + forte * np.clip(d + 0.10, 0, 1) - sum(1.1 * campana((t - g) / 0.045) for g in grinze) - 1.4 * (np.abs(u) > 0.84))[k]
    return m


# le materie nuove dei luoghi: la polvere di una pista di terra, il minio di uno scafo, l'asfalto di giorno
LUOGHI = {**LUOGHI, "polvere": rampa((TERRA, 6), (TERRA, 8), (LUCI, 7), (LUCI, 8), (TERRA, 13), (TERRA, 14), (TERRA, 15), (PAGLIA, 14)), "minio": rampa((TERRA, 0), (TERRA, 1), (TERRA, 2), (TERRA, 3), (TERRA, 4), (TERRA, 6), (TERRA, 7), (TERRA, 8)), "piazzale": rampa((CROMO, 5), (CROMO, 6), (CROMO, 7), (CROMO, 8), (NEUTRO, 8), (NEUTRO, 9), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12))}
GRANA_LUOGHI = {**GRANA_LUOGHI, "polvere": 0.6, "minio": 0.5, "piazzale": 0.5}
LUOGHI = {**LUOGHI, "globo": rampa((LUCI, 8), (LUCI, 9), (TERRA, 14), (PAGLIA, 12), (PAGLIA, 13), (PAGLIA, 14), (PAGLIA, 15), (NEUTRO, 15))}
LUOGHI = {**LUOGHI, "scintilla": rampa((LUCI, 2), (LUCI, 3), (LUCI, 4), (TERRA, 10), (TERRA, 11), (LUCI, 9), (PAGLIA, 12), (PAGLIA, 14))}


# ---- Boone

def boone_dietro(q, p):
    q.posa(q.forma((52, 52), (49.4, 64), (50, 80), (54, 90), (62, 88), (63, 54)), "capelli", 2.0)


def vento_boone(q, p, u):
    """Trent'anni di vento in faccia, e un naso che ha cambiato strada due volte."""
    x, y = q.x, q.y
    # il dorso: va di qua, poi di là, e in mezzo c'è lo scalino
    for a, b, sx, sy, f in ((87.6, 78.6, 1.7, 4.4, 1.7), (92.4, 78.4, 1.7, 4.0, -1.5), (95.6, 88.6, 2.0, 4.6, 1.8), (90.0, 89.0, 1.7, 4.0, -1.2)):
        q.tocca(f * campana(np.hypot((x - a) / sx, (y - b) / sy)), "pelle", q.viso)
    solco(q, [(86.0, 82.6), (89.6, 84.6), (94.8, 83.2)], 1.5, 2.2, luce=0.9)
    q.tratto([(87.4, 74.6), (91.8, 77.2)], 1.1, "pelle", p["chiaro"] + 1.4, su="pelle", sfila=(0.2, 0.3))          # il segno del secondo muretto
    for a, b, l in ((74, 85.6, 8.4), (103.4, 85.0, 7.2)):
        solco(q, [(a - l, b - 1.0), (a, b + 1.8), (a + l, b - 0.6)], 1.6, 1.8)
    for pt, w, f in (([(62, 85), (59.6, 91), (60, 98)], 1.4, 1.6), ([(65.4, 88), (63.4, 95), (64.6, 103)], 1.4, 1.6), ([(70, 91), (67.6, 98), (69, 106)], 1.6, 1.8), ([(110.6, 87), (112.6, 93), (111.4, 100)], 1.4, 1.5), ([(82, 121.6), (91, 119.8), (100, 121)], 1.4, 1.5)):
        solco(q, pt, w, f)
    r = np.random.default_rng(1101)          # i capillari: il freddo sulle guance e sulla punta del naso
    for cx, cy, sx, sy, n in ((67, 95, 6, 4, 22), (109.4, 93.4, 4, 4, 12), (95, 95, 3.4, 2.6, 9)):
        for _ in range(n):
            a, b = r.normal(cx, sx * 0.6), r.normal(cy, sy * 0.6)
            q.tratto([(a, b), (a + r.uniform(-1.6, 1.6), b + r.uniform(-1, 1.2))], 0.8, "cotta", r.uniform(1.6, 3.4), su="pelle")


def boone_davanti(q, p):
    x, y = q.x, q.y
    r = np.random.default_rng(1102)
    # le tempie: rasate, con il grigio che torna fuori a puntini
    for k, n in ((q.forma((58.4, 80), (53.4, 72), (51.0, 58), (54, 44), (63, 38), (66.6, 43), (62.0, 54), (60.4, 66), (59.8, 75)), 170), (q.forma((114.2, 68), (113.6, 57), (110.8, 46), (113, 38), (118.6, 46), (119.4, 57), (117.2, 67)), 80)):
        ombra_capelli(q, k, 0.7), q.posa(k, "capelli", 3.6 + 0.04 * (x - 60) - 0.02 * (y - 60))
        yy, xx = np.nonzero(k)
        for i in r.choice(len(yy), n, replace=False):
            a, b = xx[i] / K, yy[i] / K
            q.tratto([(a, b), (a - 0.3, b + 1.6)], 0.85, "capelli" if r.random() < 0.88 else "pelle", r.uniform(3.0, 7.6) if r.random() < 0.7 else 5.0, su="capelli")
    # la spazzola: corta, dritta, tagliata col righello, e rientrata alle tempie
    X_, S_ = (55, 58, 62, 66, 71, 78, 86, 94, 101, 107, 112, 116, 119), (48, 45, 42, 38, 40, 44, 45.4, 44.6, 41, 37.4, 41.6, 45, 47)
    m = q.forma(*[(a, b) for a, b in zip(X_, S_)], (118.4, 34), (113, 28.6), (100, 26.6), (86, 26), (72, 26.8), (61, 29.6), (56, 36))
    ombra_capelli(q, m, 1.8), q.posa(m, "capelli", 2.6)
    for fila, (dy, alto, base_) in enumerate(((0.6, 9, 3.4), (-5, 9, 4.6), (-10, 9, 5.8), (-14.5, 7.5, 6.6))):
        xs = np.arange(56, 119.4, 2.2)
        r.shuffle(xs)
        for a in xs:
            v = (a - 87.5) / 31.5
            sotto = np.interp(a, X_, S_) + dy * (1 - 0.45 * v * v) + r.normal(0, 0.6)
            cima = max(20.0 + 4.4 * abs(v) ** 3.4, sotto - alto) + r.normal(0, 1.0)
            q.ciocca([(a, sotto), (a + 0.6 * v, (sotto + cima) / 2), (a + 3.0 * v + r.normal(0, 0.9), cima)], 2.6, "capelli", base_ + 0.8 * v + r.normal(0, 0.8), rilievo=2.0, radice=0.1, punta=0.7, bordo=1.8)
    for lato, x0, x1, b0 in ((-1, 83.6, 61.4, 68.4), (1, 96, 113.2, 67.8)):          # sopracciglia che il casco non ha mai tenuto giù
        for i in range(9):
            t = i / 8
            a, b = x0 + (x1 - x0) * t, b0 + 1.2 - 2.0 * sin(pi * min(1, t * 1.05)) + 2.2 * t * t
            q.tratto([(a, b + 1.2), (a + lato * (0.8 + 1.4 * t), b - 1.4 - r.uniform(0, 1.2))], 1.0, "peli", r.uniform(3.0, 6.4), sfila=(0, 0.7))


def sette_boone(q, m):
    """Dove stava il 7: la tela sotto è rimasta nuova, intorno i buchi dell'ago, e un angolo che non ha voluto venir via."""
    x, y = q.x, q.y
    lum = q.t.copy()
    pt = [(116, 143.4), (138, 142.4), (138, 148.2), (130.4, 166), (122.6, 166), (130.0, 148.8), (116, 149.6)]
    k = q.forma(*pt, dritta=True)
    q.tocca(-1.5 * sfuma(k, 1.3), "stoffa", m & ~k), q.posa(k & m, "nuovo", 2.6 + 0.62 * lum)
    giro = pt + pt[:1]
    for (a, b), (c_, d) in zip(giro, giro[1:]):
        n = max(1, int(np.hypot(c_ - a, d - b) / 2.1))
        for i in range(n):
            t = (i + 0.5) / n
            u, v = int(a + (c_ - a) * t) + 0.5, int(b + (d - b) * t) + 0.5
            q.posa(rettangolo(q, u - 0.5, v - 0.5, u + 0.5, v + 0.5) & m, "olio", 0.6)
    lembo = q.forma((114.8, 142.4), (123, 141.8), (121.4, 146.2), (119.0, 150.2), (115, 150.6), (112.6, 153), (113, 147), dritta=True)          # l'angolo rimasto
    q.ombra_di(lembo, -0.8, 1.8, 0.7, 2.2), stoffa(q, lembo, "rosso", q.gonfia(lembo, 2.4, 2, 0.5), 1.0, 3.6)
    for a, b, c_, d, e, f in ((123, 145, 127, 148, 125.4, 152), (138, 147.4, 141.6, 150, 140, 155), (130.6, 160, 134, 163, 137.4, 162), (121.6, 149, 123, 154, 120, 157)):          # i fili
        q.tratto([(a - 0.4, b + 1), (c_ - 0.4, d + 1), (e - 0.4, f + 1)], 0.9, "stoffa", 2.0, su=("stoffa", "nuovo")), q.tratto([(a, b), (c_, d), (e, f)], 1.0, "rosso", 3.0, sfila=(0, 0.4))


def olio_su(q, a, b, r_, seme, forza=1.0, allunga=1.0):
    """Olio vecchio sul cotone bianco: il bordo più scuro, in mezzo si vede ancora la tela."""
    g = np.random.default_rng(seme)
    h = np.arctan2((q.y - b) / allunga, q.x - a)
    bordo = r_ * (1 + sum(g.uniform(-0.15, 0.15) * np.sin(h * n + g.uniform(0, 6)) for n in (2, 3, 5, 7)))
    d = np.hypot(q.x - a, (q.y - b) / allunga) / bordo
    k = (d < 1) & (q.m == q.nomi.index("stoffa"))
    q.posa(k, "olio", 0.4 + 0.72 * q.t - 0.9 * forza * campana((d - 0.86) / 0.14) + 0.5 * (1 - forza))


def tuta_boone(q, p):
    """Cotone bianco, o quasi: la squadra non c'è più, la tuta sì."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.0, 5.2, pieghe=((20, 152, 2.6, 13, -0.5, 2.2), (33, 158, 2.4, 11, -0.3, 2.0), (46, 146, 2.0, 9, -0.9, 1.6), (150, 152, 2.6, 13, 0.55, 2.2), (140, 159, 2.2, 10, 0.2, 1.4), (124, 141, 2, 9, 0.9, 1.4)), larga=6)
    q.tocca(0.4 * nd_grana(np.random.default_rng(1103), q), "stoffa")
    for s, cx in ((-1, 62), (1, 108)):          # la spalla riportata, con la doppia cucitura
        for d in (0, 2.4):
            cucitura(q, [(cx + s * 13, 134 + d), (cx + s * 32, 141.4 + d), (cx + s * 56, 148 + d)], "olio", 2.4 + 0.8 * (s > 0))
    q.tratto([(87.4, 150), (87, 174)], 5.0, "stoffa", 1.4), q.tratto([(87.4, 150), (87, 174)], 2.2, "metallo", 1.6)
    for i in range(10):
        q.posa(rettangolo(q, 86 + (i % 2), 151 + i * 1.6, 88 + (i % 2), 151.8 + i * 1.6), "metallo", 5.2)
    olio_su(q, 99, 160, 5.6, 1104, 1.0, 1.3), olio_su(q, 152, 146, 4.2, 1105, 0.7), olio_su(q, 147, 161, 6.0, 1106, 1.0, 0.8), olio_su(q, 70, 153, 4.0, 1107, 0.8), olio_su(q, 106, 151, 2.2, 1108, 1.0), olio_su(q, 158, 156, 2.4, 1109, 0.9)
    for pt in ([(66, 158), (74, 160), (80, 164)], [(67, 161.6), (74, 163.6), (79, 167)]):          # due dita passate di fretta
        fin, k, u, t, _ = q.nastro(pt, lambda s: 1.5 * (1 - 0.5 * s))
        k = k & (q.m[fin] == q.nomi.index("stoffa"))
        q.m[fin][k] = q.nomi.index("olio")
    sette_boone(q, m)
    for s, cx in ((-1, 62), (1, 108.4)):          # il collo della tuta, aperto
        pezza(q, "stoffa", 1.6 + 1.0 * (s > 0), 4.6, (cx - s * 1, 121), (cx + s * 8, 125), (cx + s * 15, 136), (cx + s * 7, 150), (cx - s * 6, 154), (cx - s * 16, 150), (cx - s * 8, 134), raggio=2.4, alto=2.2, orlo=0.9)
        cucitura(q, [(cx + s * 13, 136.6), (cx + s * 6, 147.8), (cx - s * 6, 151.6)], "olio", 2.6 + 0.8 * (s > 0))
    pelle_da(q, (58, 106), (63, 126), (72, 140), (88, 146), (101, 140), (107.5, 126), (112, 106))
    # il foulard: arrotolato due volte e annodato davanti
    f = q.forma((57, 112), (62, 122), (72, 130), (86, 133.4), (99, 130.6), (108.6, 122), (113.4, 111), (117, 122), (113, 135), (102, 145), (87, 149), (71, 145.4), (59.4, 135.6), (54, 123))
    q.ombra_di(f, -1.2, 2.4, 1.0, 2.6)
    z = pieghe_su(q, q.gonfia(f, 8, 8, 1.0), (66, 133, 1.6, 12, -0.95, 1.8), (75, 141, 1.5, 12, -1.15, 1.6), (103, 137, 1.6, 12, 0.95, 1.8), (110, 127, 1.5, 9, 0.45, 1.6), (95, 142, 1.5, 9, 1.2, 1.4))
    stoffa(q, f, "rosso", z, 0.4, 4.8, giro=0.3)
    lum = q.t.copy()
    for i in range(3):
        for h in np.linspace(0.12, pi - 0.12, 11):
            a, b = 86 - (27 - i * 4.6) * cos(h + (i % 2) * 0.14), 114 + (31 - i * 5.6) * sin(h + (i % 2) * 0.14)
            q.posa(f & q.tondo(a, b, 1.55, 1.45), "bianco", 1.6 + lum * 1.05)
    q.tocca(-2.4 * sfuma(q.forma((55, 104), (115, 104), (109, 119), (91, 134), (68, 127), dritta=True), 1.6), ("rosso", "bianco"), f)
    for pt, t0 in (((91, 147), (98, 149), (107, 156), (111, 165), (103, 163), (95, 157)), 0.8), (((86, 148), (92, 152), (93.4, 160), (90, 169), (84, 163), (82.6, 155)), 0.4):          # le due cocche
        e = q.forma(*pt)
        q.ombra_di(e, -1.2, 2.2, 0.9, 2.4), stoffa(q, e, "rosso", pieghe_su(q, q.gonfia(e, 4, 4, 0.7), (pt[0][0] + 5, pt[0][1] + 8, 1.1, 8, -0.5, 1.2)), t0, 4.6, giro=0.3)
        lum = q.t.copy()
        for i in range(5):
            for j in range(5):
                q.posa(e & q.tondo(82 + i * 6.6 + (j % 2) * 3.3, 150 + j * 4.6, 1.35), "bianco", 1.6 + lum * 1.05)
    n = q.forma((83, 141), (91, 139.6), (96, 143), (95.4, 150), (89, 153), (82.6, 149.6))
    q.ombra_di(n, -1, 1.8, 0.8, 2.2, ("rosso", "bianco")), stoffa(q, n, "rosso", pieghe_su(q, q.gonfia(n, 5, 5, 0.7), (89, 146, 1.0, 5, 0.3, -1.2)), 0.8, 4.8, giro=0.3), q.posa(q.tondo(86, 145, 1.3), "bianco", 5.0), q.posa(q.tondo(92.6, 148.4, 1.2), "bianco", 5.4)
    return m


def casco_boone(q, p):
    """Il casco di cuoio: ha preso più muretti di lui, e gli occhialoni vedono ancora bene."""
    x, y = q.x, q.y
    def cuoio(k, base_, forte, raggio, alto, ombra=2.2, pieghe=()):
        if ombra:
            q.ombra_di(k, -1.6, 2.2, 1.1, ombra)
        z = pieghe_su(q, q.gonfia(k, raggio, alto, 1.0), *pieghe)
        s, n = q.luce(z, giro=0.3)
        q.posa(k, "cuoio", base_ + forte * s + 2.4 * q.lucido(n, 9))
    palmo(q, p, (-8, 174), (-8, 120), (-2, 115), (4, 119), (6, 134), (6, 160), (2, 174), raggio=8, alto=7, tono=-0.9)
    # il dentro: buio, e di là la seconda paraorecchi
    lontano = q.forma((47, 135), (57, 132.6), (59, 142), (57, 153), (52, 159), (47, 152))
    cuoio(lontano, 0.8, 4.0, 5, 4)
    k = q.forma((20, 136), (54, 133), (53.6, 146), (47, 156), (36, 159), (26, 154))
    q.ombra_di(k, -1.2, 1.8, 1.0, 1.8), q.posa(k, "cuoio", 0.0 + 0.04 * (x - 34) * (x > 34))
    q.tratto([(37, 141), (46, 139.6), (55, 137.6)], 4.4, "lana", 1.6), tondi(q, lungo_la([(36, 141.6), (46, 140), (56, 138)], 2.6), 1.5, "lana", 3.0, 1.8)          # la fodera di lana
    # la calotta, a spicchi
    cal = q.forma((8.6, 139), (7.6, 125), (12, 112.6), (22, 104.4), (35, 101.8), (47, 105), (55, 113.4), (58.4, 125), (58.4, 134.4), (48, 137), (34, 139.6), (20, 141))
    cuoio(cal, 1.8, 5.4, 19, 17, 2.4, ((20, 116, 1.6, 6, 0.7, -1.4), (28, 128, 1.4, 8, 1.3, -0.9), (44, 110, 1.3, 5, -0.6, -1.0)))
    for pt in ([(38, 102), (45, 113), (47.6, 124), (47, 137)], [(38, 102), (26, 108), (18, 121), (16.4, 140)], [(38, 102), (36, 114), (33, 127), (32, 139)]):
        q.tratto(pt, 1.2, "cuoio", 0.4, su="cuoio"), q.tratto([(a + 1.2, b) for a, b in pt], 0.9, "cuoio", 7.0, su="cuoio", sfila=(0.2, 0.3))
        cucitura(q, [(a - 1.8, b) for a, b in pt], "bianco", 3.0, 2.2)
    q.tocca(0.5 * nd_grana(np.random.default_rng(1110), q), "cuoio", cal), macchia(q, 27, 112, 3.4, 1.7, "cuoio", 1111)
    q.tratto([(18, 118), (23, 113.6), (30, 112)], 1.2, "polvere", 5.0, su="cuoio", sfila=(0.4, 0.5)), q.tratto([(21, 119.6), (26, 116.4)], 1.0, "polvere", 3.6, su="cuoio", sfila=(0.4, 0.5))          # dove ha strisciato
    # il paraorecchi di qua, con la cinghia
    par = q.forma((13, 136), (24, 134.6), (35, 136), (38.6, 144), (35.6, 154), (28, 161), (19, 158), (13.6, 148))
    cuoio(par, 1.8, 5.0, 7, 6, 2.4)
    cucitura(q, [(16, 139), (17, 149), (22, 156), (28, 158), (33.6, 152), (36, 144.6), (33.6, 138.6)], "bianco", 3.4, 2.2)
    for i in range(3):
        q.posa(q.tondo(27.4 + i * 3.2, 146 + (i % 2) * 2.4, 0.9), "cuoio", 0.0)
    q.tratto([(28, 156), (33, 162), (41, 167)], 4.6, "cuoio", 1.0), q.tratto([(28.4, 155.2), (33.6, 161), (41.6, 166)], 1.6, "cuoio", 5.0), q.posa((q.tondo(35.4, 162.6, 4.0, 3.4, 0.6) & ~q.tondo(35.4, 162.6, 2.5, 2.0, 0.6)), "metallo", 4.6)
    # gli occhialoni, tirati su: l'elastico, la gomma, le due lenti piene di tramonto
    q.tratto([(8, 131), (18, 128.6), (30, 125.6)], 5.6, "nero", 1.0), q.tratto([(8, 129.4), (18, 127), (30, 124)], 1.2, "nero", 3.6), cucitura(q, [(8, 131.6), (18, 129.2), (30, 126.2)], "rosso", 3.0, 2.2)
    for a, b, w, h, g in ((39.0, 124.6, 9.4, 7.8, -0.10), (54.0, 122.0, 6.0, 7.4, -0.10)):
        gom, ghi, len_ = q.tondo(a, b + 0.5, w + 1.6, h + 1.7, g), q.tondo(a, b, w, h, g), q.tondo(a, b, w - 1.7, h - 1.7, g)
        q.ombra_di(gom, -0.8, 2.2, 0.9, 2.4), q.posa(gom, "nero", 0.8 + 0.14 * np.clip(x - a, -4, 9)), q.posa(ghi, "metallo", 3.0 + 0.24 * (x - a) - 0.26 * (y - b))
        q.posa(len_, "lente", 1.0 + 0.62 * (y - b + h)), q.posa(len_ & (y > b + h * 0.42), "nero", 1.6 + 0.12 * (x - a))
        q.posa(len_ & q.tondo(a + w * 0.30, b + h * 0.42, w * 0.26) & (y < b + h * 0.42), "oro", 6.0)
        q.posa(len_ & (np.abs((x - a) + (y - b) * 0.8 + w * 0.34) < 1.0), "bianco", 6.4), q.posa(len_ & (np.abs((x - a) + (y - b) * 0.8 + w * 0.02) < 0.5), "bianco", 5.0)
    q.tratto([(47.4, 123.6), (49.6, 122.4)], 2.6, "metallo", 5.0)
    # la mano: il pollice sulla calotta, quattro dita sul fianco. Larga, spaccata dal freddo
    dito(q, p, [(-8, 129), (-3, 117.6), (4, 112.6), (13.0, 113.6)], 9.6, -0.2, unghia=-1)
    solco(q, [(1.4, 109), (3.4, 112.4), (3.8, 116)], 1.4, 1.8)
    for i, (b, a1) in enumerate(((136.6, 15.6), (144.4, 19.0), (152.2, 18.4), (159.8, 14.6))):
        dito(q, p, [(-10, b + 1.6), (-2, b - 1.0), (8, b - 0.6), (a1, b + 0.8)], 8.4 - 0.6 * (i == 3), -0.3, unghia=1)
        solco(q, [(6.8, b - 4), (6.2, b - 0.6), (7, b + 3)], 1.3, 1.7)
    macchia(q, 3, 148, 3.0, 1.0, "pelle", 1112)


@luogo("boone")
def _(q):          # l'ovale di terra, la domenica sera: le tribune vuote e la polvere che non ha fretta di posarsi
    x, y = q.x, q.y
    r = np.random.default_rng(1113)
    g = grana_pixel(1114, H + 2)
    q.posa(np.ones_like(q.m, bool), "aria", 2.6 + 9.0 * np.clip(y / 104, 0, 1) ** 1.35)
    for a, b, l, t in ((132, 22, 30, 7.4), (150, 27, 22, 8.4), (120, 40, 16, 9.0), (160, 46, 18, 10.0), (34, 9, 26, 5.6)):
        q.posa(q.tondo(a, b, l, 1.7), "aria", t)
    s = q.tondo(146, 74, 13)
    q.tocca(2.4 * campana(np.hypot(x - 146, y - 74) / 24), "aria"), q.posa(s, "ambra", 5.4)
    # i pali delle luci, spente
    for a, b in ((127, 14), (161, 32)):
        q.tratto([(a, b), (a, 112)], 1.5, "buio", 1.4), q.posa(rett(q, a - 8, b, a + 8, b + 1.4) | rett(q, a - 8, b + 6, a + 8, b + 7.2), "buio", 1.4)
        for i in range(4):
            for j in (0, 6):
                q.posa(q.tondo(a - 6.4 + i * 4.2, b + j + 2.4, 1.9), "buio", 0.6), q.posa(q.tondo(a - 5.8 + i * 4.2, b + j + 2.2, 0.9), "aria", 11.0)
    # la tribuna: il tetto di lamiera, le file di tavole, i sostegni
    q.posa(q.forma((-4, 56), (100, 64), (100, 118), (-4, 118), dritta=True), "buio", 1.2)
    for i in range(8):
        b = 58 + i * 7.4
        k = q.forma((-4, b - 1.4), (100 + i * 1.4, b + 5.4 - i * 0.7), (100 + i * 1.4, b + 8.6 - i * 0.7), (-4, b + 1.8), dritta=True)
        q.ombra_di(k, 0, 3.0, 0.8, 1.0), q.posa(k, "legno", 2.0 + 0.030 * x + 0.35 * np.sin(np.floor((x + i * 13) / 21) * 2.3)), q.posa(k & (y < b - 0.2 + (x + 4) * (6.8 - i * 0.7) / 104), "polvere", 3.0 + 0.018 * x), q.posa(k & (np.mod(x + i * 13, 21) < 0.8), "buio", 0.8)
    for a in (6, 34):
        q.posa(rett(q, a, 34, a + 2.2, 120), "buio", 0.6), q.posa(rett(q, a + 1.4, 40, a + 2.2, 120), "polvere", 2.4)
    q.posa(q.forma((-4, 27), (62, 38), (62, 42.4), (-4, 33.6), dritta=True), "buio", 0.8), q.posa(q.forma((-4, 24), (62, 36), (62, 38.4), (-4, 28), dritta=True), "minio", 5.0 + 0.9 * np.sin(x * 1.6)), q.posa(q.forma((-4, 23.4), (62, 35.4), (62, 36.4), (-4, 24.6), dritta=True), "polvere", 5.4)
    for i in range(3):          # le bandierine, quelle rimaste
        a = 15 + i * 13
        q.tratto([(a, 27 + i * 2.4), (a, 15 + i * 2.4)], 0.9, "buio", 1.0), q.posa(q.forma((a + 0.4, 15 + i * 2.4), (a + 8, 17 + i * 2.4), (a + 0.4, 20.4 + i * 2.4), dritta=True), ("fuoco", "crema", "fuoco")[i], (3.6, 5.4, 3.0)[i])
    q.posa(rett(q, 21, 77.6, 27, 79), "carta", 5.0), q.posa(q.forma((14, 101), (16, 95.4), (20, 95.4), (22, 101), dritta=True), "carta", 5.6), q.posa(rett(q, 16, 97.4, 20.6, 98.6), "fuoco", 3.0)          # un programma, un bicchiere
    # il muretto e la curva
    q.posa(y > 108 + 0.016 * (168 - x), "polvere", 1.0)
    mu = q.forma((-4, 113), (90, 109), (172, 100), (172, 111), (90, 120), (-4, 124), dritta=True)
    q.posa(mu, "crema", 3.0 + 0.016 * x), q.posa(mu & (np.mod(x - 0.2 * y, 26) < 13), "fuoco", 1.4 + 0.010 * x), q.posa(mu & (y < np.interp(x, (-4, 90, 172), (114.4, 110.4, 101.6))), "polvere", 6.4)
    pi_ = y > np.interp(x, (-4, 90, 172), (124, 120, 111))
    q.posa(pi_, "polvere", 1.6 + 0.012 * x + 0.5 * np.sin(y * 0.9 + 0.02 * x * x * 0.1))
    for i in range(9):          # i solchi delle ruote, che girano tutti dalla stessa parte
        q.tratto([(-4, 132 + i * 4.6), (70, 129 + i * 4.8), (130, 122 + i * 4.4), (172, 113 + i * 3.6)], 1.3, "minio", 4.4, sfila=(0.2, 0.2))
    # la polvere: ancora in aria, col sole dentro
    n = 0.0
    for _ in range(26):
        a, b, w = r.uniform(104, 176), r.uniform(84, 102), r.uniform(7, 14)
        n = n + 0.22 * campana(np.hypot((x - a) / w, (y - b) / (w * 0.6)))
    for _ in range(9):
        a, b, w = r.uniform(0, 60), r.uniform(104, 124), r.uniform(8, 15)
        n = n + 0.26 * campana(np.hypot((x - a) / w, (y - b) / (w * 0.5)))
    velo(q, 0.5 + (n - 0.62) * 1.5 - 1.0 * (n < 0.40), "polvere", 2.6 + 0.016 * x - 0.030 * (y - 100) + 1.2 * campana(np.hypot((x - 146) / 26, (y - 84) / 22)), g)


# ---- Rico

def rico_dietro(q, p):
    q.posa(q.forma((54, 44), (47, 58), (45, 76), (46, 92), (43, 101), (47, 106), (56, 104), (62, 96), (64, 52)), "capelli", 0.4)
    L = fascia(q, [(42, 78), (52, 74), (60, 74)], 3.6)
    q.chioma([[(55, 46), (47.4, 68), (46.6, 90), (42.6, 103)], [(62, 52), (56, 72), (54, 92), (50, 106)]], 9, 4.4, "capelli", 1.0, seme=1201, lustro=L, forza=4.4, disordine=0.3, riga=0.5, punta=0.4)


def calma_rico(q, p, u):
    """Quarantacinque anni senza correre: le palpebre a mezz'asta e una piega per guancia."""
    x, y = q.x, q.y
    for a, b, l in ((74, 85.4, 8.2), (103.4, 84.8, 7.2)):
        solco(q, [(a - l, b - 1.4), (a, b + 1.8), (a + l, b - 0.6)], 1.6, 1.6)
    if u in ("serio", "parla", "chiusi"):
        solco(q, [(105.6, 100), (109.4, 104.6), (108.8, 110)], 1.8, 1.7), q.tocca(1.0 * campana(np.hypot((x - 111) / 3.6, (y - 98) / 4)), "pelle", q.viso)
        solco(q, [(76.6, 101), (73.2, 105), (73.6, 110)], 1.6, 1.3)
    solco(q, [(83, 121.4), (91, 120.0), (99, 121)], 1.4, 1.2)
    r = np.random.default_rng(1202)          # rasato stamattina, e già non più
    for _ in range(150):
        a, b = r.uniform(60, 114), r.uniform(104, 129)
        if q.viso[int(b * K), int(a * K)]:
            q.tocca(-0.7, "pelle", q.tondo(a, b, 0.6))


def baffetti_rico(q, p, u):
    """Due pennellate sottili: se le fa da solo, a mano libera, e sono uguali."""
    d = {"ride": -1.8, "parla": -1.8, "storto": 0.6}.get(u, 0)
    for s, cx in ((-1, 89.6), (1, 93.4)):
        l = 14.6 - 1.4 * (s > 0)
        pt = [(cx, 102.6 + d), (cx + s * l * 0.4, 102.9 + d), (cx + s * l * 0.8, 105.6 + d * 1.4), (cx + s * l, 109.0 + d * 1.9)]
        q.tratto([(a, b + 1.4) for a, b in pt], 2.4, "pelle", p["buio"] + 0.9, su="pelle", sfila=(0.1, 0.6))
        q.tratto(pt, 2.5, "capelli", 0.7 + 0.5 * (s > 0), sfila=(0.2, 0.75)), q.tratto([(a, b - 0.5) for a, b in pt[:3]], 0.8, "capelli", 4.4 + (s > 0), su="capelli", sfila=(0.3, 0.6))


def rico_davanti(q, p):
    x, y = q.x, q.y
    # la basetta, tagliata a sbieco
    for k, g_, n in ((q.forma((57.6, 91), (52.6, 80), (51, 60), (57, 48), (65, 48), (62, 62), (60.6, 78), (62.6, 92.6)), [[(54, 50), (53, 70), (57.4, 90)], [(63, 50), (60, 68), (61.6, 91.6)]], 9), (q.forma((114.2, 80), (113.6, 60), (116, 47), (120, 52), (119.4, 68), (117, 79)), [[(114.4, 50), (114.8, 64), (115, 79)], [(119, 50), (118.8, 64), (117, 77)]], 5)):
        ombra_capelli(q, k, 1.0), q.posa(k, "capelli", 0.6), q.chioma(g_, n, 3.0, "capelli", 1.6, seme=1203, disordine=0.15, riga=0.6, punta=0.2)
    # tutto indietro, con il pettine bagnato: la punta in mezzo alla fronte, e i solchi dei denti
    m = q.forma((60, 68), (54.6, 60), (48.6, 66), (46.4, 50), (50, 33), (60, 20.6), (74, 14), (90, 12.4), (105, 15.6), (116, 24), (122, 38), (122.4, 54), (117.4, 61), (115.6, 51), (110.4, 41.6), (102, 38.6), (94, 43), (90.4, 48), (85, 43.4), (76, 40), (68, 43), (63, 53))
    ombra_capelli(q, m, 2.0), q.posa(m, "capelli", 0.5)
    L = np.clip(fascia(q, [(48, 46), (58, 31), (74, 23.6), (92, 21.6), (108, 25), (119, 36)], 3.6) + 0.55 * fascia(q, [(56, 52), (66, 38), (78, 34), (90, 38), (102, 34), (113, 40)], 1.8), 0, 1)
    con = dict(lustro=L, forza=6.2, disordine=0.12, riga=0.9, punta=0.18, radice=0.12)
    q.chioma([[(61, 60), (54, 54), (49, 62)], [(62, 54), (54, 42), (47.6, 54)], [(66, 44), (57, 32), (49, 42)], [(74, 40), (66, 25), (54, 28)], [(82, 41.4), (78, 22), (66, 18)], [(90, 47), (90, 24), (84, 13)]], 24, 4.0, "capelli", 1.2, seme=1204, **con)
    q.chioma([[(117, 58), (120, 50), (122, 56)], [(114.4, 48), (118.6, 38), (121.4, 46)], [(109, 41), (113.6, 28), (118, 30)], [(102, 39), (106, 24), (108, 18)], [(96, 42), (98, 24), (98, 14)], [(90.6, 47), (91, 24), (88, 13)]], 21, 4.0, "capelli", 1.9, seme=1205, **con)
    for i, (a, b) in enumerate(((52, 55), (54, 60), (56.6, 63), (56, 70), (118, 53), (118.6, 60))):          # il grigio, solo alle tempie
        q.ciocca([(a + 2, b - 5), (a, b), (a - 0.6, b + 5)], 1.3, "grigi", 3.4 + 0.5 * (i % 3), punta=0.6, radice=0.3)
    # il pennello da filetti, dietro l'orecchio: manico corto, pelo lunghissimo
    a, b = (63.6, 64.4), (27.0, 85.6)
    d = lambda t, s=0.0: (a[0] + (b[0] - a[0]) * t + s * 0.50, a[1] + (b[1] - a[1]) * t + s * 0.866)
    q.tratto([d(0.05, 2.4), d(0.75, 2.4)], 3.0, "capelli", 0.0, su=("capelli", "pelle"))
    q.tratto([d(0.0), d(0.18), d(0.46)], 4.4, "legnetto", 3.0, sfila=(0.4, 0.0)), q.tratto([d(0.04, -1.0), d(0.46, -1.0)], 1.4, "legnetto", 6.0, sfila=(0.4, 0))
    q.tratto([d(0.45), d(0.60)], 5.0, "metallo", 2.0), q.tratto([d(0.45, -0.8), d(0.60, -1.0)], 1.6, "metallo", 6.0), q.tratto([d(0.525, -2), d(0.525, 2)], 0.8, "metallo", 0.6)
    pelo = [d(0.59), d(0.78, 0.2), d(0.98, 1.6), d(1.14, 4.6)]
    q.tratto(pelo, 5.4, "pelo", 1.8, sfila=(0, 0.7)), q.tratto([(u, v - 0.9) for u, v in pelo], 1.6, "pelo", 4.4, sfila=(0, 0.7)), q.tratto(pelo[2:], 3.4, "avorio", 4.4, sfila=(0.2, 0.7))
    q.ciocca([(52.6, 63), (49.6, 72), (50, 80)], 3.6, "capelli", 1.6, rilievo=1.8, lustro=L, forza=3, punta=0.4, radice=0.2)          # la ciocca che lo tiene
    k = q.forma((52, 74), (49.4, 76.4), (50, 82), (53, 83), (55.4, 78))
    stoffa(q, k, "pelle", q.gonfia(k, 2, 2, 0.5), p["buio"], 3.6)


def bowling_rico(q, p):
    """La camicia della squadra: ha perso il torneo del cinquantotto, ma con le righe più dritte di tutti."""
    x, y = q.x, q.y
    m = camicia_aperta(q, dict(p, apre=158))
    lum = q.t.copy()
    k = m & (q.m == q.nomi.index("stoffa"))
    colli = q.forma((62, 119), (54, 125), (45, 138), (51, 153.6), (67, 147), (77, 149), (71, 131), dritta=True) | q.forma((108.6, 119), (116, 125), (125.6, 138), (119.6, 153.6), (103.6, 147), (94, 149), (100, 131), dritta=True)
    for s, x0, x1 in ((-1, 52, 34), (1, 118, 136)):          # le due bande crema, dalla spalla in giù
        a = x0 + (x1 - x0) * np.clip((y - 128) / 40, 0, 1) * 0.55
        b = a + s * -17.0
        band = k & ~colli & (np.where(s < 0, x > a, x < a)) & (np.where(s < 0, x < b + 4, x > b - 4))
        q.posa(band, "avorio", 0.4 + lum * 1.12)
        for d in (0.0,):
            q.posa(k & ~colli & (np.abs(x - a - d) < 0.7), "avorio", 0.6), q.posa(k & ~colli & (np.abs(x - a + s * -2.6) < 0.6), "stoffa", 1.4 + 0.7 * lum)
    cucitura(q, [(49, 139), (55, 150.6), (66, 145)], "avorio", 4.4), cucitura(q, [(122, 139), (116.6, 150.6), (105, 145)], "avorio", 5.4)
    r = np.random.default_rng(1206)
    for _ in range(9):          # qualche pelo sul petto, tre schizzi di smalto
        a, b = r.normal(88, 4.6), r.uniform(141, 154)
        if q.m[int(b * K), int(a * K)] == q.nomi.index("pelle"):
            q.tratto([(a, b), (a + r.normal(0, 1), b + 1.4), (a + r.normal(0, 1.6), b + 2.6)], 0.8, "pelle", r.uniform(1.0, 2.4), su="pelle", sfila=(0, 0.6))
    for a, b, w, mat, t in ((44, 160, 1.4, "turchese", 3.6), (47, 156.6, 0.8, "turchese", 3.6), (66, 158, 1.1, "rosso", 3.6)):
        q.posa(q.tondo(a, b, w), mat, t)
    return m


def barattolo_rico(q, p):
    """Mezzo etto di smalto avorio: basta per un'automobile intera, se la mano non trema."""
    x, y = q.x, q.y
    # il nome, ricamato in corsivo sulla banda bordeaux
    for i, riga_ in enumerate((".#####...........", "#..#..#..........", "...#..#.#........", "..#..#...........", "..###...#..##..##", "..#.#..#..#...#..#", ".#...#.#..#...#..#", ".#...##.##.##..##")):
        for j, segno in enumerate(riga_):
            if segno == "#":
                u, v = 11 + j + (j > 8) * 1, 148 + i
                q.tocca(-1.8, "stoffa", rettangolo(q, u - 1, v + 1, u, v + 2)), q.posa(rettangolo(q, u, v, u + 1, v + 1), "ricamo", 4.4)
    q.tratto([(10, 160), (20, 158.8), (29, 159.2), (33, 157.4)], 1.1, "ricamo", 3.6, sfila=(0.3, 0.5))
    cx, w = 138.0, 13.6
    # le dita dietro, che lo tengono da sotto e di fianco
    for i, pt in enumerate(([(168, 162), (160, 144), (155.4, 128), (150.6, 118.4)], [(172, 164), (165, 146), (160.6, 133), (154.4, 124.6)], [(176, 166), (168.6, 151), (163.6, 140), (156.4, 133.6)], [(178, 170), (170, 158), (164.4, 148.6), (156.8, 143.4)])):
        dito(q, p, pt, 9.4 - 0.5 * (i == 3), -0.8, unghia=1)
    corpo = q.forma((cx - w, 146), (cx - w, 119), (cx + w, 119), (cx + w, 146), (cx + w - 3, 149), (cx, 150.4), (cx - w + 3, 149), dritta=True)
    q.ombra_di(corpo, -2.0, 2.2, 1.2, 2.6)
    u = (x - cx) / w
    giro = np.clip(1 - np.abs((u - 0.36) / 1.22) ** 1.5, 0, 1)
    q.posa(corpo, "metallo", 0.8 + 4.8 * giro)
    et = corpo & (y > 125 + 1.6 * np.sqrt(np.clip(1 - u * u, 0, 1))) & (y < 142.6 + 1.6 * np.sqrt(np.clip(1 - u * u, 0, 1)))
    q.posa(et, "rosso", 0.4 + 3.2 * giro), q.posa(et & (np.abs(y - 133.6 - 1.6 * np.sqrt(np.clip(1 - u * u, 0, 1))) < 4.0), "avorio", 1.8 + 3.8 * giro)
    q.tratto([(cx - 9, 136.4), (cx - 4, 133.0), (cx, 136.6), (cx + 5, 134.0), (cx + 10, 136)], 1.1, "nero", 1.0, su="avorio", sfila=(0.3, 0.5))          # un filetto, sull'etichetta
    for b in (121.6, 123.4):
        q.tocca(-1.3, "metallo", corpo & (np.abs(y - b - 1.6 * np.sqrt(np.clip(1 - u * u, 0, 1))) < 0.4))
    q.posa(q.tondo(cx, 118.6, w + 0.6, 4.4), "metallo", 2.4 + 2.2 * u), q.posa(q.tondo(cx, 118.4, w + 0.6, 4.2) & ~q.tondo(cx, 119.0, w - 0.4, 3.6), "metallo", 5.4 + 0.8 * u), q.posa(q.tondo(cx, 118.8, w - 1.4, 3.2), "metallo", 0.8)
    q.posa(q.tondo(cx, 119.4, w - 1.8, 2.5), "avorio", 3.4 + 1.2 * u), q.posa(q.tondo(cx + 4, 119.0, 4.4, 0.8), "bianco", 7.0)
    for a_, l, g in ((cx - 7.4, 12, 1.9), (cx - 3.6, 6, 1.5), (cx + 8.6, 8, 1.6)):          # le colature
        k = rettangolo(q, a_ - g, 121.4, a_ + g, 122 + l) | q.tondo(a_, 122 + l, g + 0.35, g + 0.7)
        q.ombra_di(k, -0.7, 0.9, 0.4, 1.4), q.posa(k, "avorio", 3.0 + 0.6 * (x - a_)), q.posa(q.tondo(a_ + 0.5, 121.4 + l, 0.6), "bianco", 7.0)
    # il palmo, sotto, e il pollice davanti
    palmo(q, p, (112, 178), (113, 163), (119, 152), (129, 148.6), (142, 150), (155, 148), (165, 152), (172, 160), (172, 178), raggio=10, alto=9, tono=-0.3)
    solco(q, [(131, 166), (141, 160), (154, 159)], 1.8, 1.8), solco(q, [(137, 172), (147, 167), (160, 166)], 1.5, 1.4)
    dito(q, p, [(119, 172), (117.6, 158), (121.6, 146), (127.0, 134.6)], 11.0, 0.0, unghia=1)
    solco(q, [(116.4, 150.4), (120.6, 150.8), (125, 153)], 1.4, 1.8), solco(q, [(118.6, 146.6), (122.4, 147.0), (126.4, 149)], 1.1, 1.2)
    # lo smalto sulle dita: quello di oggi e quello di ieri
    r = np.random.default_rng(1207)
    pelle_ = q.nomi.index("pelle")
    for a_, b_, w_, mat, t in ((125.4, 139.6, 2.8, "avorio", 4.2), (121.6, 144, 1.4, "avorio", 3.6), (152.6, 121.6, 2.4, "turchese", 3.4), (157.4, 127.6, 2.2, "rosso", 3.0), (159.4, 136.4, 1.8, "avorio", 4.0), (163, 143, 1.2, "turchese", 3.0), (146, 156, 1.8, "rosso", 2.6), (124, 160, 1.5, "turchese", 3.0), (134, 156.6, 1.2, "avorio", 3.6), (152, 163, 1.0, "avorio", 3.6), (119, 163.4, 0.9, "rosso", 2.8)):
        h = np.arctan2(y - b_, x - a_)
        k = (np.hypot(x - a_, (y - b_) * 0.8) < w_ * (1 + 0.22 * np.sin(h * 3 + a_) + 0.16 * np.sin(h * 5 + b_))) & (q.m == pelle_)
        q.posa(k, mat, t + 0.35 * (x - a_)), q.posa(k & q.tondo(a_ + w_ * 0.3, b_ - w_ * 0.3, w_ * 0.3), "bianco" if mat == "avorio" else mat, 6.4)


@luogo("rico")
def _(q):          # il cofano nero di qualcun altro: a sinistra il filetto è finito, a destra c'è ancora solo il gesso
    x, y = q.x, q.y
    r = np.random.default_rng(1208)
    q.posa(np.ones_like(q.m, bool), "muro", 1.2 + 1.4 * campana(np.hypot((x - 138) / 40, (y - 6) / 30)))
    q.tocca(-0.8, "muro", (np.mod(y, 9) < 0.9) | (np.mod(x + 11 * np.floor(y / 9), 22) < 0.9))
    for i, (a, mat) in enumerate(((6, "fuoco"), (17, "turchese"), (28, "crema"), (39, "ambra"), (50, "fuoco"))):          # le latte sulla mensola
        k = rett(q, a, 9, a + 9, 21)
        q.posa(k, "acciaio", 1.6 + 0.36 * (x - a)), q.posa(k & (y > 12) & (y < 18.6), mat, 1.4 + 0.24 * (x - a)), q.posa(k & (y < 10), "acciaio", 5.4), q.posa(q.tondo(a + 3 + i % 2, 12.6 + i % 3, 0.9, 2.4 + (i % 3)), mat, 4.6)
    q.posa(rett(q, 0, 21, 66, 23.4), "legno", 3.6), q.posa(rett(q, 0, 21, 66, 22), "legno", 6.0), q.posa(rett(q, 0, 23.4, 66, 25), "buio", 0.6)
    # il cofano
    bordo = 33 + 0.0011 * (x - 84) ** 2
    co = y > bordo
    q.posa(co, "sera", 0.6 + 0.9 * campana((y - bordo - 5) / 5) + 0.010 * (y - 40))
    q.posa((np.abs(y - bordo) < 0.9), "acciaio", 5.0 + 1.2 * campana((x - 138) / 24)), q.posa((y > bordo + 0.9) & (y < bordo + 2.2), "buio", 0.2)
    for a, l, w, f in ((84, 1.0, 4.0, 2.6), (20, 0.16, 6, 1.0), (150, 0.12, 7, 1.4)):          # i riflessi, lunghi, nella vernice
        q.tocca(f * campana((x - a - (y - 40) * (0.0 if a == 84 else (a - 84) * 0.0022)) / w) * np.clip((y - 34) / 20, 0, 1), "sera", co)
    q.tocca(-1.6 * campana((x - 90.6) / 1.4), "sera", co)
    lu = np.hypot((x - 141) / 24, (y - 62) / 17)
    q.tocca(4.2 * campana(lu), "sera", co)
    q.posa(co & q.tondo(141, 54, 11.6, 4.4), "ambra", 3.0), q.posa(co & q.tondo(141, 53.6, 8.0, 2.8), "ambra", 5.2)          # la lampada, specchiata
    # il disegno: (distanza dall'asse, quota)
    linee = (([(28, 128), (48, 118), (66, 98), (76, 74), (74, 54), (63, 46), (54, 53), (56, 63), (64, 64), (66, 58)], 1.7, "crema", 6.4),
             ([(30, 136), (54, 126), (74, 104), (84, 78), (90, 56)], 1.3, "turchese", 3.6),
             ([(34, 100), (44, 90), (49, 74), (45, 58), (38, 48)], 1.3, "fuoco", 4.6),
             ([(36, 146), (58, 140), (78, 124), (90, 104)], 1.3, "fuoco", 4.6),
             ([(66, 118), (74, 118), (82, 110), (84, 100), (78, 98), (75, 104)], 1.2, "crema", 6.0))
    for pt, w, mat, t in linee:
        sx = [(84 - d, b) for d, b in pt]
        q.tratto([(a + 0.6, b + 2.4) for a, b in sx], w, mat, 0.4 if mat != "crema" else 0.0, su="sera", sfila=(0.2, 0.5)), q.tratto(sx, w, mat, t, sfila=(0.15, 0.5))
        for a, b in lungo_la([(84 + d, b) for d, b in pt], 3.4):          # di qua, il gesso
            u, v = int(a) + 0.5, int(b) + 0.5
            q.posa(rett(q, u - 0.6, v - 0.6, u + 0.6 + (r.random() < 0.4), v + 0.6), "acciaio", r.uniform(3.4, 5.6))
    for d, b, h in ((60, 106, 0.8),):          # le gocce, a chiudere
        k = q.tondo(84 - d, b, 1.3, 2.8, h)
        q.posa(k, "turchese" if d == 60 else "crema", 4.4 if d == 60 else 6.6)
    q.tratto([(84 + 28, 128), (84 + 48, 118), (84 + 60, 106.0)], 1.7, "crema", 6.6, sfila=(0.1, 0.2))          # e qui si è fermato, per pensarci
    # la lampada bassa, col suo filo
    q.tratto([(139, -2), (140, 6)], 1.2, "buio", 0.4), q.posa(q.forma((136.6, 5), (144.6, 5), (155, 19.6), (126, 19.6), dritta=True), "turchese", 0.6 + 0.10 * (x - 128)), q.posa(q.forma((142.6, 5), (144.6, 5), (155, 19.6), (149, 19.6), dritta=True), "turchese", 4.0)
    q.posa(q.tondo(140.6, 19.8, 14.4, 2.6), "ambra", 3.6), q.posa(q.tondo(140.6, 20.6, 6.4, 3.0), "ambra", 6.0)
    q.tocca(2.6 * campana(np.hypot((x - 140) / 26, (y - 24) / 12)) * (y > 20), ("muro",))
    # le ditate: una sola, e la toglierà dopo
    q.tratto([(150, 116), (158, 113)], 3.0, "sera", 2.6, su="sera", sfila=(0.3, 0.5))


# ---- Pippa

def pippa_dietro(q, p):
    m = q.forma((60, 30), (46, 42), (38, 60), (36, 80), (36, 98), (31, 107), (41, 114), (53, 116), (66, 114), (66, 96), (106, 94), (108, 108), (118, 113), (131, 113), (139, 105), (134, 96), (135, 78), (132, 58), (122, 40), (104, 28))
    q.posa(m, "capelli", 0.6)
    L = np.clip(fascia(q, [(34, 82), (46, 74), (60, 72)], 5) + fascia(q, [(112, 70), (124, 71), (138, 80)], 5) + 0.7 * fascia(q, [(34, 106), (44, 104), (58, 106)], 2.4) + 0.8 * fascia(q, [(110, 106), (124, 103), (136, 104)], 2.4), 0, 1)
    con = dict(lustro=L, forza=4.0, disordine=1.3, riga=0.8, punta=0.6, radice=0.15)
    q.chioma([[(60, 38), (45, 58), (39, 82), (40, 100), (33, 109)], [(62, 46), (51, 66), (47, 88), (48, 104), (43, 114)], [(66, 58), (60, 78), (58, 96), (59, 106), (56, 114)]], 24, 5.4, "capelli", 2.2, seme=1301, **con)
    q.chioma([[(106, 50), (112, 74), (111, 94), (111, 104), (114, 113)], [(112, 44), (123, 62), (125, 86), (123, 102), (129, 114)], [(116, 38), (130, 58), (134, 80), (131, 98), (139, 106)]], 22, 5.4, "capelli", 3.0, seme=1302, **con)


def allegria_pippa(q, p, u):
    """Le fossette, le guance tonde, e lo sguardo di chi ha già visto la freccia mancante."""
    x, y = q.x, q.y
    if u in ("serio", "parla", "chiusi"):
        for pt in ([(76.0, 101), (72.8, 105.6), (73.8, 110.4)], [(106.4, 100), (109.6, 104.4), (108.4, 109.4)]):
            solco(q, pt, 1.7, 1.6)
    for a, b in ((69.6, 109.6), (111.0, 107.6)):
        q.tocca(-1.3 * campana(np.hypot((x - a) / 1.3, (y - b) / 1.8)), "pelle", q.viso)
    for a in (67.4, 110.6):
        q.tocca(1.0 * campana(np.hypot((x - a) / 4.6, (y - 93) / 3.4)), "pelle", q.viso)
    for a, b, l in ((74, 85.4, 7), (103.4, 84.8, 6)):
        solco(q, [(a - l, b), (a, b + 1.6), (a + l, b)], 1.3, 0.9)


def pippa_davanti(q, p):
    x, y = q.x, q.y
    L = np.clip(fascia(q, [(41, 62), (52, 44), (70, 34), (88, 31.6), (106, 34), (122, 46), (131, 62)], 4.2), 0, 1)
    con = dict(lustro=L, forza=5.0, disordine=0.5, riga=0.6, radice=0.15)
    # i lati: di qua dietro l'orecchio, di là davanti alla guancia
    m = q.forma((86, 17), (70, 18.4), (55, 26), (45, 39), (40, 56), (40, 72), (46, 80), (52, 73), (56, 64), (62, 54), (112, 53), (113.4, 66), (115, 84), (113, 98), (118, 105), (127, 100), (131, 84), (130.4, 62), (126, 44), (116, 28), (102, 19.4))
    ombra_capelli(q, m, 2.2), q.posa(m, "capelli", 1.0)
    q.chioma([[(84, 18), (62, 24), (48, 42), (43, 60), (44, 78)], [(85, 19), (68, 29), (56, 44), (51, 60), (50, 76)], [(86, 21), (74, 34), (64, 48), (58, 58), (54, 70)]], 17, 5.4, "capelli", 2.2, seme=1303, punta=0.3, **con)
    q.chioma([[(92, 18), (113, 27), (125, 44), (129.4, 66), (128, 90), (121, 104)], [(91, 19), (109, 31), (119, 47), (123, 68), (123, 88), (118, 104)], [(90, 21), (104, 34), (112, 48), (115.6, 66), (117.4, 84), (114.6, 99)]], 16, 5.2, "capelli", 3.2, seme=1304, punta=0.35, **con)
    # la frangia: folta, un dito sopra le sopracciglia, ritagliata da sé
    f = q.forma((84, 18), (68, 26), (58, 40), (54.6, 56), (56, 63.6), (63, 60.4), (70, 63), (78, 60.6), (86, 62.4), (94, 59.8), (102, 62), (109, 59.6), (115.4, 62.6), (116.6, 54), (112, 38), (103, 25), (93, 18))
    q.ombra_di(f, -1.0, 3.4, 1.0, 2.2, ("pelle", "peli", "bianco", "capelli")), q.posa(f, "capelli", 1.4)
    q.chioma([[(83, 19), (66, 30), (58, 48), (57, 64)], [(85, 19), (74, 32), (69, 47), (69, 63.4)], [(87, 19), (84, 34), (82, 48), (81, 62)], [(89, 19), (94, 34), (95, 48), (94, 61.6)], [(91, 19), (106, 32), (112, 47), (113, 62)]], 34, 5.4, "capelli", 2.6, seme=1305, punta=0.35, ordine="centro", **con)
    r = np.random.default_rng(1306)
    for i in range(9):          # i fili che la forbice ha saltato
        a = 60 + i * 6.2 + r.uniform(-1, 1)
        q.tratto([(a + (88 - a) * 0.10, 50), (a, 57), (a - 0.8 + r.uniform(-1, 1), 64.6 + r.uniform(-1, 1.6))], 1.1, "capelli", 3.0 + (i % 3), sfila=(0.3, 0.7))
    # il fermaglio verde, sopra l'orecchio
    k = q.forma((41.6, 67.4), (44, 63.4), (53.4, 59.8), (57, 61.6), (55.4, 65), (45.4, 69.6))
    q.ombra_di(k, -0.8, 1.8, 0.7, 2.0), stoffa(q, k, "seta", q.gonfia(k, 2, 2, 0.5), 2.0, 5.0, lucido=2.0, quanto=8), q.posa(q.tondo(49.6, 64.2, 1.3), "oro", 5.0)
    orecchio(q, p)          # l'orecchio torna davanti ai capelli che ci sono infilati dietro
    q.ciocca([(57, 64), (54.6, 71), (50.4, 71.6), (46.6, 76)], 3.0, "capelli", 2.6, rilievo=2.0, lustro=L, forza=3, punta=0.4, radice=0.2)
    bottone(q, 53.0, 97.0, 3.3, "canarino", 3.4, 7.0)


def cappotto_pippa(q, p):
    """Giallo canarino: così la vedono da lontano, e fanno in tempo a mettere la freccia."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.4, 5.0, pieghe=((22, 153, 2.8, 12, -0.5, 2.0), (36, 160, 2.6, 10, -0.25, 1.6), (150, 153, 2.8, 12, 0.5, 2.0), (138, 160, 2.6, 10, 0.2, 1.4)), larga=-6)
    lana = nd_grana(np.random.default_rng(1307), q)
    q.tocca(0.55 * lana, "stoffa")
    for s, a, b, c_ in ((-1, 33, 38, 42), (1, 139, 134, 131)):          # l'attaccatura delle maniche
        q.tratto([(a, 140), (b, 152), (c_, 174)], 1.3, "stoffa", 0.8), q.tratto([(a + 1.4, 140), (b + 1.4, 152), (c_ + 1.4, 174)], 0.9, "stoffa", 6.6)
    q.tratto([(99, 146), (102, 158), (102.6, 174)], 1.5, "stoffa", 0.8), q.tratto([(97.4, 146), (100.4, 158), (101, 174)], 0.9, "stoffa", 6.4)          # l'abbottonatura doppia
    pelle_da(q, (58, 106), (63, 126), (72, 140), (88, 146), (101, 140), (107.5, 126), (112, 106))
    for s, cx in ((-1, 62), (1, 108.6)):          # il colletto tondo, largo come un piattino
        ch = 0.8 if s > 0 else 0.0
        k = q.forma((cx - s * 2, 119), (cx + s * 8, 122.4), (cx + s * 20, 131), (cx + s * 27, 141), (cx + s * 25, 151), (cx + s * 14, 156.4), (cx + s * 1, 154.6), (cx - s * 11, 148.6), (cx - s * 20, 146), (cx - s * 12, 136))
        q.ombra_di(k, -1.8, 2.8, 1.2, 2.4), stoffa(q, k, "stoffa", q.gonfia(k, 5, 4.4, 1.0), 1.8 + ch, 4.8), q.tocca(0.5 * lana, "stoffa", k)
        cucitura(q, [(cx + s * 9, 125.6), (cx + s * 18.4, 133), (cx + s * 24, 142), (cx + s * 22, 149.4), (cx + s * 13, 153.6), (cx + s * 1, 151.8), (cx - s * 10, 146)], "stoffa", 2.6 + ch, 2.8)
    for a, b in ((80, 158.6), (104, 158)):          # bottoni grandi, di corno
        k = q.tondo(a, b, 5.6)
        q.ombra_di(k, -1.4, 2.0, 0.8, 2.4), q.posa(k, "corno", 3.6 + 0.30 * (x - a) - 0.22 * (y - b)), q.posa(q.tondo(a, b, 5.6) & ~q.tondo(a, b, 4.2), "corno", 4.6 + 0.34 * (x - a) - 0.26 * (y - b))
        for i in (-1.2, 1.2):
            for j in (-1.2, 1.2):
                q.posa(q.tondo(a + i, b + j, 0.75), "corno", 0.0)
        q.posa(q.tondo(a + 2.0, b - 3.4, 1.3, 0.7, 0.5), "corno", 7.0)
    # il foulard verde, col nodo di lato: lo ha fatto guidando, al semaforo
    f = q.forma((56, 113), (62, 121), (72, 128), (86, 131.4), (99, 128.4), (108.6, 120), (113.4, 110), (117.6, 121), (114, 134), (103, 144), (87, 148), (71, 144.4), (57, 134), (50, 120), (51, 109))
    q.ombra_di(f, -1.2, 2.6, 1.0, 2.6)
    z = pieghe_su(q, q.gonfia(f, 8, 8, 1.0), (64, 130, 1.5, 11, -0.8, 1.8), (73, 139, 1.5, 13, -1.1, 1.8), (82, 136, 1.3, 10, -1.35, 1.2), (98, 139, 1.5, 12, 1.05, 1.8), (108, 129, 1.5, 11, 0.6, 1.8), (90, 143, 1.3, 11, 1.5, 1.2))
    stoffa(q, f, "seta", z, 0.6, 5.2, lucido=1.8, quanto=9, giro=0.3)
    q.tocca(-2.2 * sfuma(q.forma((55, 104), (115, 104), (109, 118), (91, 133), (68, 126), dritta=True), 1.6), "seta", f)
    for pt, t0, pie in ((((60, 141), (67, 144), (70, 153), (69.4, 167), (61, 164), (53, 167), (53, 153)), 0.8, ((62, 155, 1.2, 12, -0.04, 1.8), (66.6, 156, 1.0, 10, -0.12, 1.3), (57, 156, 1.0, 11, 0.12, 1.3))), (((57, 139), (55, 148), (49, 157), (43.6, 164), (38, 158), (41, 149), (49, 140)), 0.4, ((50, 150, 1.2, 11, 0.62, 1.8), (45, 152, 1.0, 8, 0.56, 1.2)))):
        e = q.forma(*pt)
        q.ombra_di(e, -1.4, 2.4, 1.0, 2.6), stoffa(q, e, "seta", pieghe_su(q, q.gonfia(e, 4, 4, 0.7), *pie), t0, 5.2, lucido=1.6, quanto=9, giro=0.3)
    n = q.forma((56, 134), (64, 131.6), (70, 136), (69, 144), (61, 147), (55, 142))
    q.ombra_di(n, -1, 1.8, 0.8, 2.2, "seta"), stoffa(q, n, "seta", pieghe_su(q, q.gonfia(n, 5, 5, 0.7), (62, 139, 1.0, 5, 0.3, -1.4)), 1.2, 5.2, lucido=1.6, quanto=9, giro=0.3)
    return m


def cartellina_pippa(q, p):
    """Il foglio dell'esame: tre punti in meno, e glieli spiega volentieri uno per uno."""
    x, y = q.x, q.y
    # il fischietto, appuntato al petto con la sua catenella
    bottone(q, 25.4, 146.6, 2.0, "metallo", 2.6, 6.4)
    for i, (a, b) in enumerate(lungo_la([(25.4, 147.6), (23.4, 151), (25.6, 155)], 1.7)):
        q.posa(q.tondo(a, b, 0.95), "metallo", 3.0 + 2.4 * (i % 2))
    co = q.tondo(23.6, 160.4, 6.0) | q.forma((22, 154.4), (37.6, 152.4), (38.4, 158.0), (27, 161), dritta=True)
    q.ombra_di(co, -1.6, 2.2, 1.0, 2.8), stoffa(q, co, "metallo", q.gonfia(co, 4.4, 4.4, 0.6), 1.2, 5.2, lucido=2.8, quanto=8, giro=0.35)
    q.posa(q.forma((26.6, 154.2), (30.4, 153.7), (30.8, 156.2), (27.4, 156.8), dritta=True), "nero", 0.6), q.posa(q.tondo(23.0, 161.0, 2.3), "metallo", 1.2), q.posa(q.tondo(23.6, 160.4, 1.4), "corno", 5.0), q.tratto([(36, 152.8), (36.8, 158.2)], 1.0, "metallo", 1.6)
    # la tavoletta
    x0, y0, x1, y1 = 118.0, 105.0, 163.0, 172.0
    k = q.forma((x0 + 2, y0), (x1 - 2, y0), (x1, y0 + 2), (x1, y1), (x0, y1), (x0, y0 + 2), dritta=True)
    q.ombra_di(k, -2.4, 2.8, 1.6, 2.8), q.posa(k, "faesite", 3.0 + 0.020 * (x - x0) + 0.35 * np.sin(y * 1.7 + 2 * np.sin(x * 0.4))), q.posa(k & (x > x1 - 1), "faesite", 6.0), q.posa(k & (y < y0 + 1), "faesite", 6.0), q.posa(k & (x < x0 + 1), "faesite", 1.4)
    f = rettangolo(q, x0 + 3, y0 + 6, x1 - 3, y1)
    q.ombra_di(f, -0.8, 1.2, 0.5, 1.6, "faesite"), q.posa(f, "carta", 5.4 + 0.012 * (x - x0)), q.posa(f & (x > x1 - 4), "carta", 3.4)
    scrivi(q, "EXAM", 139, 119.5, "carta_scritta", 1.0)
    q.posa(rettangolo(q, 124, 125, 157, 126), "carta_scritta", 1.0)
    for i, (bene, l) in enumerate(((True, 17), (False, 13), (True, 18), (False, 15))):          # le voci, con il segno accanto
        b = 130 + i * 6
        q.posa(rettangolo(q, 138, b, 138 + l, b + 1) | rettangolo(q, 138, b + 2, 138 + l - 6, b + 3), "carta_scritta", 2.4)
        if bene:
            q.tratto([(129.0, b + 1.0), (131.0, b + 3.2), (134.5, b - 1.6)], 1.2, "seta", 3.6)
        else:
            q.tratto([(129.4, b - 0.8), (134.0, b + 3.4)], 1.2, "rosso", 3.0), q.tratto([(134.0, b - 0.8), (129.4, b + 3.4)], 1.2, "rosso", 3.0)
    scrivi(q, "-3", 149, 159.5, "rosso", 2.4)
    q.posa((np.abs(np.hypot((x - 149) / 1.35, y - 159.6) - 6.6) < 0.62) & ~((x > 150) & (y < 154.6) & (x < 153)), "rosso", 3.0)          # cerchiato due volte
    # la molla
    c_ = q.forma((130, y0 - 3), (151, y0 - 3), (153, y0 + 8), (128, y0 + 8), dritta=True)
    q.ombra_di(c_, -1.0, 1.8, 0.7, 2.0), q.posa(c_, "metallo", 1.8 + 3.6 * campana((y - y0 - 1) / 3.4) + 0.06 * (x - 140)), q.posa(c_ & (y > y0 + 6.6), "metallo", 1.2), q.posa(q.tondo(140.5, y0 - 3.4, 5.6, 3.0) & ~q.tondo(140.5, y0 - 3.0, 3.6, 1.4), "metallo", 4.6), q.posa(q.tondo(140.5, y0 + 2.4, 1.8), "nero", 0.8)
    # le dita: girano intorno al bordo, da dietro, e la tengono contro il braccio
    for i, (b, a1) in enumerate(((132.0, 123.0), (140.0, 124.8), (148.0, 124.2), (155.6, 121.8))):
        k = dito(q, p, [(110.4, b + 2.0), (114.4, b - 0.6), (119, b - 0.6), (a1, b + 0.6)], 8.6 - 0.8 * (i == 3), -0.4)
        q.tocca(-1.6 * np.clip((114.6 - x) / 5, 0, 1), "pelle", k)          # dove il dito gira dietro al bordo
        q.posa(q.tondo(a1 + 0.4, b + 0.4, 2.5, 1.7), "rossetto", 4.4), q.posa(q.tondo(a1 + 0.9, b - 0.3, 1.2, 0.6), "rossetto", 6.0)
        solco(q, [(116.4, b - 4.2), (115.8, b - 0.8), (116.6, b + 3)], 1.2, 1.3)


@luogo("pippa")
def _(q):          # il piazzale della scuola guida: i birilli in fila, meno uno, e il cartello che lei rispetta per prima
    x, y = q.x, q.y
    r = np.random.default_rng(1308)
    q.posa(np.ones_like(q.m, bool), "giorno", 1.0 + 0.070 * y)
    for a, b, l, h in ((92, 10, 34, 5.0), (74, 14, 20, 4.0), (150, 30, 22, 4.0), (166, 26, 16, 5.0), (58, 38, 18, 2.4)):
        q.posa(q.tondo(a, b, l, h), "giorno", 7.8 - 0.20 * (y - b))
    q.posa(y > 74 - 7 * np.sin(x * 0.030 + 0.6) - 1.4 * np.sin(x * 0.13), "monte", 6.0), q.posa(y > 82 - 2.4 * np.sin(x * 0.06 + 2.0), "monte", 4.4)
    # la siepe e l'ufficio, che è una roulotte coi gerani
    q.posa(y > 86 + 0.8 * np.sin(x * 0.9), "siepe", 3.0 + 0.9 * np.sin(x * 0.8) * np.sin(y * 1.1))
    q.posa(rett(q, 122, 62, 172, 94), "crema", 4.6 - 0.02 * (y - 62)), q.posa(rett(q, 122, 62, 172, 64.4), "arancio", 4.0), q.posa(rett(q, 122, 76, 172, 78), "arancio", 3.0), q.posa(rett(q, 122, 92, 172, 95), "buio", 0.8)
    q.posa(rett(q, 128, 67, 143, 75), "monte", 2.4 + 0.30 * (x - 128)), q.posa(rett(q, 150, 67, 162, 94), "petrolio", 3.6), q.posa(rett(q, 152, 69, 160, 77), "monte", 6.4), q.posa(q.tondo(159.4, 83, 0.9), "ambra", 5.0)
    for a in (129, 133, 137, 141):
        q.posa(q.tondo(a, 78.6, 1.7), "prato", 1.6), q.posa(q.tondo(a + 0.4, 77.2, 1.4), "fuoco", 3.6)
    # l'asfalto
    g = y > 95
    q.posa(g, "piazzale", 4.4 - 0.028 * (y - 95) + 0.012 * x), q.tocca(0.8 * (grana_pixel(1309, H + 2) > 0.90) - 0.8 * (grana_pixel(1310, H + 2) > 0.92), "piazzale")
    q.posa(g & (y < 96.2), "carta", 5.0)
    for d in (-1.5, -0.62, 0.72, 1.6):          # le righe dei posti
        q.posa(g & (np.abs(x - 84 - d * (y - 60) * 1.05) < 0.9 + 0.022 * (y - 95)), "carta", 5.6)
    q.tratto([(150, 170), (140, 134), (126, 112), (106, 100)], 2.4, "buio", 3.0, su="piazzale", sfila=(0.1, 0.5)), q.tratto([(163, 170), (150, 132), (132, 110), (108, 99)], 2.0, "buio", 3.0, su="piazzale", sfila=(0.1, 0.5))          # qualcuno ha frenato tardi
    # l'utilitaria della scuola
    a, b = 24, 100
    q.posa(q.tondo(a - 2, b + 5.4, 21, 2.4), "buio", 2.0)
    q.posa(q.forma((a - 18, b + 4), (a - 19, b - 3), (a - 12, b - 6), (a - 7, b - 13), (a + 7, b - 13), (a + 12, b - 6), (a + 19, b - 4), (a + 19.6, b + 4), dritta=True), "ambra", 3.0 + 0.03 * (x - a) - 0.05 * (y - b)), q.posa(q.forma((a - 9.4, b - 6), (a - 5.8, b - 11.6), (a - 0.6, b - 11.6), (a - 0.6, b - 6), dritta=True) | q.forma((a + 0.8, b - 6), (a + 0.8, b - 11.6), (a + 6.0, b - 11.6), (a + 9.8, b - 6), dritta=True), "monte", 3.4), q.posa(rett(q, a - 19, b - 1.6, a + 19.4, b - 0.6), "crema", 6.0)
    q.posa(q.forma((a - 5, b - 14), (a, b - 19), (a + 5, b - 14), dritta=True), "carta", 6.0), q.posa(rett(q, a - 0.5, b - 17, a + 0.5, b - 14.6), "fuoco", 3.0)
    for d in (-11, 11.4):
        q.posa(q.tondo(a + d, b + 3.6, 4.2), "buio", 0.6), q.posa(q.tondo(a + d, b + 3.6, 2.0), "acciaio", 5.4)
    # il cartello: vale anche per lei
    q.posa(rett(q, 21, 44, 23.6, 90), "acciaio", 3.0), q.posa(rett(q, 22.8, 44, 23.6, 90), "acciaio", 6.0)
    k = q.forma((4, 10), (6, 8), (39, 8), (41, 10), (41, 47), (39, 49), (6, 49), (4, 47), dritta=True)
    q.ombra_di(k, -1.4, 2.4, 1.2, 1.4), q.posa(k, "carta", 5.0 + 0.02 * (x - 4)), q.posa(k & ~q.forma((5.4, 11), (7, 9.4), (38, 9.4), (39.6, 11), (39.6, 46), (38, 47.6), (7, 47.6), (5.4, 46), dritta=True), "fuoco", 2.4)
    q.posa(scritta(q, "P", 22.5, 21, 1), "buio", 0.6)
    an = np.hypot(x - 22.6, y - 28)
    q.posa((np.abs(an - 13.6) < 1.7) | ((an < 13) & (np.abs((x - 22.6) - (y - 28)) < 2.0)), "fuoco", 3.0 + 0.03 * (x - 22))
    for b in (11.6, 45.6):
        q.posa(q.tondo(22.6, b, 0.9), "acciaio", 2.4)
    # i birilli, dal più lontano
    def birillo(a, b, g_, giu=False):
        if giu:          # quello che non ce l'ha fatta
            q.posa(q.tondo(a + g_ * 0.1, b + g_ * 0.08, g_ * 0.95, g_ * 0.16), "buio", 2.4), q.posa(q.forma((a - g_ * 0.55, b - g_ * 0.34), (a - g_ * 0.40, b - g_ * 0.40), (a + g_ * 0.8, b - g_ * 0.06), (a + g_ * 0.8, b + g_ * 0.04), (a - g_ * 0.40, b + g_ * 0.10), (a - g_ * 0.55, b + g_ * 0.10), dritta=True), "arancio", 5.0 - 5.0 * (y - b + g_ * 0.3) / g_)
            q.posa(q.forma((a + g_ * 0.06, b - g_ * 0.27), (a + g_ * 0.34, b - g_ * 0.20), (a + g_ * 0.34, b + g_ * 0.07), (a + g_ * 0.06, b + g_ * 0.09), dritta=True), "carta", 5.0), q.posa(q.tondo(a - g_ * 0.48, b - g_ * 0.12, g_ * 0.10, g_ * 0.32), "arancio", 1.4)
            return
        q.posa(q.forma((a - g_ * 0.3, b - g_ * 0.05), (a + g_ * 0.3, b + g_ * 0.10), (a - g_ * 1.3, b + g_ * 0.20), dritta=True), "buio", 3.4)
        q.posa(q.forma((a - g_ * 0.46, b), (a + g_ * 0.46, b), (a + g_ * 0.54, b + g_ * 0.13), (a - g_ * 0.54, b + g_ * 0.13), dritta=True), "arancio", 1.6 + 3.0 * (x - a + g_ * 0.5) / g_)
        w = np.interp(y, (b - g_ * 1.3, b), (g_ * 0.055, g_ * 0.33))
        k_ = (np.abs(x - a) < w) & (y > b - g_ * 1.3) & (y < b)
        v = (x - a) / w
        q.posa(k_, "arancio", 1.4 + 4.6 * np.clip(1 - np.abs((v - 0.4) / 1.3) ** 1.5, 0, 1)), q.posa(k_ & (y > b - g_ * 0.86) & (y < b - g_ * 0.52), "carta", 2.6 + 3.6 * np.clip(1 - np.abs((v - 0.4) / 1.3) ** 1.5, 0, 1)), q.posa(k_ & (y < b - g_ * 1.22), "arancio", 1.0)
    for a, b, g_, giu in ((52, 104, 7, False), (116, 104, 7, False), (46, 110, 9.4, False), (126, 110, 9, True), (37, 119, 13, False), (138, 119, 13, False), (18, 138, 22, False), (157, 134, 20, False)):
        birillo(a, b, g_, giu)


# ---- Sterling

def sterling_dietro(q, p):
    k = q.forma((54, 50), (50.6, 62), (50.6, 78), (54, 91), (61, 93), (63, 54))
    crespi(q, k, 1.6, 4.2, 1401, 90, 6, 5, 1.0)


def anni_sterling(q, p, u):
    """Sessantasei anni portati dritti: due pieghe, gli occhi attenti, e il collo di chi non si è mai girata a guardare dietro."""
    x, y = q.x, q.y
    for a, b, l in ((74, 85.2, 7.8), (103.4, 84.6, 6.8)):
        solco(q, [(a - l, b - 1.0), (a, b + 1.7), (a + l, b - 0.6)], 1.5, 1.5), solco(q, [(a - l * 0.7, b + 2.0), (a, b + 4.0), (a + l * 0.7, b + 2.0)], 1.2, 0.8)
    for a, b, sx, sy, f in ((66.6, 90, 7, 3.4, 0.9), (109, 88.6, 4.6, 3.4, 0.6), (68, 103, 5, 6, -0.9), (110, 101, 3.6, 6, -0.7)):          # gli zigomi alti
        q.tocca(f * campana(np.hypot((x - a) / sx, (y - b) / sy)), "pelle", q.viso)
    for pt, w, f in (([(79.6, 99), (75.4, 104), (74.8, 111)], 1.7, 1.8), ([(103.6, 98), (107.4, 103), (107.2, 109.6)], 1.7, 1.6), ([(80, 113), (78.8, 117), (80, 121)], 1.3, 1.2), ([(102.6, 112), (104, 115.6), (103, 119.6)], 1.3, 1.1)):
        solco(q, pt, w, f)
    for i in (-1, 0, 1):
        solco(q, [(64, 79.4 + i * 1.8), (60.8, 79.6 + i * 3.0), (58.6, 81 + i * 4.6)], 1.2, 1.3), solco(q, [(111.6, 78.6 + i * 1.6), (113.8, 78.8 + i * 2.8), (115, 80 + i * 4)], 1.2, 1.2)


def sterling_davanti(q, p):
    x, y = q.x, q.y
    # i capelli: bianchi, a due dita di pettine dal cranio
    crespi(q, q.forma((58.6, 84), (54.4, 76), (52, 62), (54, 50), (64, 47), (64.6, 56), (62, 64), (61, 74)), 2.0, 4.4, 1402, 110, 5, 5, 1.0), crespi(q, q.forma((114.4, 74), (113.4, 62), (112, 52), (118, 48), (119.6, 58), (118, 70)), 3.2, 4.0, 1403, 50, 4, 4, 1.0)
    # il berretto: grigio, spazzolato, dritto con la livella
    cup = q.forma((43, 31), (46.6, 20), (60, 11.4), (74, 6.6), (89, 5.2), (105, 7.4), (119, 13.4), (128.4, 22.6), (130, 32), (121.6, 42), (104, 38), (87, 37), (69, 38.4), (51, 43.4))
    z = pieghe_su(q, q.gonfia(cup, 14, 11, 1.6), (88, 9, 20, 2.6, 0.0, 1.6), (58, 27, 1.8, 8, 0.75, 1.4), (117, 25, 1.8, 8, -0.75, 1.4), (72, 24, 1.8, 7, 0.25, 0.9), (104, 23, 1.8, 7, -0.25, 0.9))
    stoffa(q, cup, "berretto", z, 0.8, 5.4, giro=0.3), q.tocca(0.28 * nd_grana(np.random.default_rng(1404), q), "berretto", cup)
    pt = [(44.4, 27), (58, 16.6), (74, 11.6), (89, 10.2), (105, 12), (118, 17.4), (128.6, 27)]          # il filetto dell'orlo
    q.tratto(pt, 1.5, "berretto", 0.8, su="berretto"), q.tratto([(a, b - 1.3) for a, b in pt], 0.9, "berretto", 7.6, su="berretto", sfila=(0.3, 0.1))
    fa = q.forma((50.4, 39), (68, 35.4), (87, 34.4), (106, 35), (121.4, 38.6), (120.4, 51.4), (106, 47.6), (87, 46.2), (68, 47.8), (51.4, 52.4))
    ombra_capelli(q, fa, 1.8), q.ombra_di(fa, -0.6, -1.6, 0.8, 1.6, "berretto")
    s_, n_ = q.luce(q.gonfia(fa, 5, 4, 0.8), giro=0.3)
    q.posa(fa, "stoffa", 0.2 + 2.4 * s_ + 0.020 * (x - 86) + 0.5 * np.sign(np.sin(x * 2 * pi / 2.0)))          # la fascia, di seta a coste
    vis = q.forma((52, 53), (61, 48), (74, 45.2), (88, 44.4), (102, 45), (114, 48.4), (122, 53), (126, 60), (114, 60.4), (101, 57.6), (87.6, 57), (74, 58), (62, 61.4), (53, 60.6))
    ombra_sopra(q, vis, 5, 2.6), stoffa(q, vis, "nero", q.gonfia(vis, 6, 6, 0.9), 0.0, 2.8, lucido=4.0, quanto=10, giro=0.3)
    q.tratto([(62, 52), (75, 48.6), (89, 47.6), (103, 48.4), (114, 51.6)], 2.0, "vernice", 5.0, su="nero", sfila=(0.5, 0.5)), q.tratto([(92, 50.6), (103, 51.4), (113, 54.4)], 1.2, "vernice", 3.4, su="nero", sfila=(0.4, 0.5)), q.tratto([(54, 59.4), (74, 56.8), (88, 55.8), (101, 56.4), (114, 59.2), (124.6, 59.2)], 0.9, "vernice", 3.6, su="nero", sfila=(0.2, 0.2))
    so = [(51.6, 49.6), (68, 44.8), (87, 43.0), (106, 44.4), (120.6, 48.6)]          # il soggolo, con i due bottoni
    q.tratto([(a, b + 0.8) for a, b in so], 3.0, "nero", 0.0), q.tratto(so, 2.4, "nero", 2.0), q.tratto([(a, b - 0.6) for a, b in so], 0.8, "vernice", 4.0, su="nero", sfila=(0.3, 0.2))
    bottone(q, 53.6, 48.8, 2.5, "metallo", 2.4, 6.2), bottone(q, 118.8, 47.8, 2.3, "metallo", 3.0, 6.4)
    bottone(q, 53.4, 97.4, 2.3, "bianco", 3.4, 7.0)          # una perla: due sarebbero un discorso
    bottone(q, 117.4, 92.0, 1.8, "bianco", 4.6, 7.0)


def livrea_sterling(q, p):
    """Il doppiopetto antracite, abbottonato fino in cima. L'ha stirato lei, e si vede dalla riga."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.0, 5.0, pieghe=((22, 153, 2.8, 13, -0.5, 1.5), (150, 153, 2.8, 13, 0.5, 1.5)), larga=-4)
    q.tocca(0.35 * nd_grana(np.random.default_rng(1405), q), "stoffa")
    for s, pt in ((-1, [(33, 140.6), (37.6, 153), (40, 174)]), (1, [(139.4, 139.6), (135.4, 153), (133, 174)])):
        q.tratto(pt, 1.3, "stoffa", 0.2), q.tratto([(a + 1.3, b) for a, b in pt], 0.9, "stoffa", 5.6)
    # il petto doppio: il bordo che passa di là, orlato
    pet = q.forma((60, 131), (74, 139), (90, 144), (108, 138), (118, 131), (125, 141), (124, 156), (119, 178), (54, 178), (51, 156), (50, 141))
    stoffa(q, pet, "stoffa", q.gonfia(pet, 7, 4, 1.2), 1.4, 4.4), q.tocca(0.35 * nd_grana(np.random.default_rng(1406), q), "stoffa", pet)
    for pt in ([(118.4, 131.6), (125, 142), (124, 156), (119.4, 174)], ):
        q.tratto([(a + 1.6, b + 1) for a, b in pt], 2.6, "stoffa", 0.0), q.tratto(pt, 1.5, "vernice", 2.6), q.tratto([(a - 0.8, b) for a, b in pt], 0.8, "vernice", 5.0)
    q.tratto([(52, 133), (49.6, 143), (51, 157), (55, 174)], 1.2, "stoffa", 0.4)
    for b in (152.0, 165.6):          # le due file di bottoni d'argento
        for a in (69, 108):
            q.ombra_di(q.tondo(a, b, 3.7), -1.2, 1.8, 0.8, 2.4), q.posa(q.tondo(a, b, 3.7), "metallo", 2.2 + 0.4 * (x - a) - 0.3 * (y - b)), q.posa(q.tondo(a, b, 2.4), "metallo", 4.4 + 0.5 * (x - a) - 0.4 * (y - b)), q.posa(q.tondo(a + 1.0, b - 1.2, 0.8), "metallo", 6.6)
    pelle_da(q, (58, 100), (62, 118), (68, 128), (88, 134), (104, 128), (108.6, 118), (112, 100))
    # il collo dritto, e dentro un dito di bianco
    bi = q.forma((60.6, 116), (66, 123), (76, 128), (88, 130), (99, 127.4), (107, 121.4), (110.6, 114), (112.4, 121), (105, 130), (89, 135), (73, 133), (61, 126))
    q.ombra_di(bi, 0, -1.6, 0.8, 1.6, "pelle"), q.posa(bi, "bianco", 4.4 + 0.05 * (x - 84))
    col = q.forma((58.4, 118.6), (65, 125.4), (75, 130.4), (88, 132.6), (100, 130), (108.6, 123.8), (113.6, 116.6), (117.6, 131), (108.6, 140), (89.6, 146.4), (70, 142.4), (55, 133))
    q.ombra_di(col, -1.2, 2.4, 1.0, 2.4), stoffa(q, col, "stoffa", q.gonfia(col, 5, 5, 1.0), 1.0, 5.4)
    q.tratto([(58.8, 119.6), (65, 126.4), (75, 131.4), (88, 133.6), (100, 131), (108.6, 124.8), (113.4, 117.6)], 1.0, "vernice", 5.0, sfila=(0.1, 0.1))
    q.tratto([(89.6, 133.4), (90, 146)], 1.3, "stoffa", 0.0)
    for a, b in ((79.6, 138.6), (100.6, 137.4)):          # i gancetti
        q.posa(q.tondo(a, b, 1.5), "metallo", 2.6), q.posa(q.tondo(a + 0.4, b - 0.4, 0.8), "metallo", 6.2)
    q.tocca(-2.0 * sfuma(q.forma((57, 104), (113, 104), (108, 119), (91, 130), (70, 125), dritta=True), 1.6), ("bianco", "stoffa"), bi)
    return m


def orologio_sterling(q, p):
    """L'orologio della prima ditta. Va avanti di due minuti: è lei che lo vuole così."""
    x, y = q.x, q.y
    def cuscino(k, base_, raggio, ombra=2.4, pieghe=()):
        q.ombra_di(k, -1.4, 2.2, 1.1, ombra)
        stoffa(q, k, "guanto", pieghe_su(q, q.gonfia(k, raggio, raggio * 0.9, 1.0), *pieghe), base_, 5.4, giro=0.34)
    # il polso e il palmo
    cuscino(q.forma((-10, 182), (-10, 146), (-2, 139), (8, 142), (16, 150), (22, 160), (22, 182)), 0.6, 10, 2.4, ((2, 160, 1.4, 9, 1.1, -1.2), (6, 168, 1.4, 9, 1.2, -1.2)))
    cx, cy, r_ = 30.0, 131.0, 14.6
    # il coperchio, aperto: dentro c'è una dedica che non si legge da qui
    co = q.tondo(11.6, 124.0, 6.4, 14.0, -0.22)
    q.ombra_di(co, -1.6, 2.4, 1.2, 2.4), q.posa(co, "argento", 1.6 + 0.30 * (x - 11.6) - 0.05 * (y - 124)), q.posa(q.tondo(12.0, 124.0, 4.9, 12.2, -0.22), "argento", 4.8 - 0.36 * (x - 12) + 0.05 * (y - 124))
    for i, w in enumerate((3.4, 4.6, 3.0)):
        q.tratto([(12.4 - w * 0.6, 120 + i * 3.4), (12.4 + w * 0.6, 119.4 + i * 3.4)], 0.8, "argento", 1.6, su="argento")
    # le dita di sotto, a mensola
    for i, (b, a1) in enumerate(((150.4, 45.0), (157.6, 47.4), (164.8, 45.4), (171.0, 41.0))[::-1]):
        dito_guanto(q, "guanto", [(-4, b + 1.4), (10, b - 1.0), (26, b - 0.4), (a1, b - 1.0)], 9.4 - 0.5 * (i == 0), 0.8, 5.4)
    # la cassa
    k = q.tondo(cx, cy, r_)
    q.posa(q.tondo(cx + 1.6, cy - r_ - 3.6, 3.7, 3.7) & ~q.tondo(cx + 1.6, cy - r_ - 3.8, 2.3, 2.2), "argento", 4.0 + 0.4 * (x - cx)), q.posa(rettangolo(q, cx - 1.2, cy - r_ - 3.0, cx + 3.8, cy - r_ + 1), "argento", 2.4 + 0.9 * (x - cx))
    q.ombra_di(k, -1.8, 2.6, 1.2, 2.8), q.posa(k, "argento", 3.4 + 0.17 * (x - cx) - 0.15 * (y - cy)), q.posa(k & ~q.tondo(cx, cy, r_ - 0.9), "argento", 1.6 + 0.14 * (x - cx) - 0.10 * (y - cy))
    q.posa(q.tondo(cx, cy, r_ - 2.6), "argento", 1.0), q.posa(q.tondo(cx, cy, r_ - 3.3), "bianco", 6.4 - 0.05 * (cx + 4 - x) ** 2 * 0.10)
    for i in range(12):
        a = i * pi / 6
        l = 2.6 if i % 3 == 0 else 1.5
        q.tratto([(cx + (r_ - 4.3) * sin(a), cy - (r_ - 4.3) * cos(a)), (cx + (r_ - 4.3 - l) * sin(a), cy - (r_ - 4.3 - l) * cos(a))], 1.25 if i % 3 == 0 else 0.9, "nero", 0.8)
    q.tratto([(cx, cy), (cx - 4.8, cy - 3.4)], 1.5, "nero", 0.6), q.tratto([(cx - 0.6, cy + 1.2), (cx + 3.2, cy - 8.0)], 1.1, "nero", 0.6), q.posa(q.tondo(cx, cy, 1.4), "nero", 1.0), q.posa(q.tondo(cx, cy + 5.4, 2.4) & ~q.tondo(cx, cy + 5.4, 1.7), "bianco", 2.0)
    q.tocca(0.9, "bianco", q.tondo(cx, cy, r_ - 3.3) & (np.abs((x - cx) + (y - cy) * 0.8 - 5.6) < 1.2))
    # la catena: dall'anello, sopra le dita, fino al secondo bottone
    ca = lungo_la([(cx + 4.6, cy - r_ - 4.6), (cx + 13, cy - r_ - 1.0), (cx + 19.0, cy - 2), (cx + 24, cy + 14), (cx + 32, cy + 20.6), (cx + 40, cy + 20.0)], 2.5)
    for i, (a, b) in enumerate(ca):
        q.ombra_di(q.tondo(a, b, 1.5), -0.7, 1.4, 0.6, 1.4), q.posa(q.tondo(a, b, 1.55, 1.2, 0.6) if i % 2 else q.tondo(a, b, 1.2, 1.5, 0.6), "argento", 2.4 + 1.6 * (i % 2)), q.posa(q.tondo(a + 0.4, b - 0.5, 0.6), "argento", 7.0)
    # il pollice, davanti, sul bordo della cassa: senza toccare il vetro
    dito_guanto(q, "guanto", [(4, 168), (7.0, 155), (12.6, 145.4), (20.4, 139.6)], 11.6, 1.0, 5.6, 0.16, 2.8, (0.40, 0.66))
    for d in (0.0, 3.2, 6.4):          # le tre costure sul dorso
        cucitura(q, [(-3 + d, 151.6 + d * 0.5), (0.4 + d, 164)], "guanto", 2.0, 2.0)
    q.ombra_di(rettangolo(q, -2, 172, 24, 176), 0, -2, 0.8, 1.0, "guanto")


@luogo("sterling")
def _(q):          # il portico dell'albergo, all'ora in cui arrivano: le lampade a globo, l'ottone, il tappeto
    x, y = q.x, q.y
    r = np.random.default_rng(1407)
    q.posa(np.ones_like(q.m, bool), "notte", 3.0 + 0.012 * y)
    # la facciata: pietra a bugne, scaldata dalle lampade
    q.posa(y > 26, "pietra", 1.2 + 0.4 * (np.floor(y / 11) % 2))
    q.posa((y > 26) & ((np.mod(y, 11) < 1.0) | (np.mod(x + 14 * (np.floor(y / 11) % 2), 28) < 1.0)), "muro", 2.4)
    # le porte: vetro, ottone e la luce dell'atrio
    for a0, a1 in ((37, 60), (112, 134)):
        q.posa(rett(q, a0 - 2.4, 46, a1 + 2.4, 150), "ambra", 1.0), q.posa(rett(q, a0 - 2.4, 46, a0 - 1.2, 150) | rett(q, a0 - 2.4, 46, a1 + 2.4, 47.2), "ambra", 4.0)
        v = rett(q, a0, 48.6, a1, 142)
        q.posa(v, "ambra", 3.4 - 0.016 * (y - 48) + 0.9 * campana(np.hypot((x - (a0 + a1) / 2) / 9, (y - 74) / 20))), q.posa(v & (np.abs(x - (a0 + a1) / 2) < 0.8), "muro", 2.6), q.posa(v & ((np.abs(y - 62) < 0.7) | (np.abs(y - 122) < 0.9)), "muro", 2.6)
        q.posa(v & (np.abs((x - a0) + (y - 70) * 0.6 - 12) < 2.0), "ambra", 5.0)
        k = q.forma((a0 + 2, 142), (a0 + 3, 116), (a0 + 7, 108), (a0 + 11, 117), (a0 + 12, 142))          # la pianta nell'atrio
        q.posa(k & v & (np.abs(np.sin((x - a0) * 0.9 + (y - 110) * 0.30)) > 0.35), "siepe", 2.6)
        for d in (-1.8, 1.8):
            q.posa(rett(q, (a0 + a1) / 2 + d - 0.7, 88, (a0 + a1) / 2 + d + 0.7, 104), "ambra", 5.2)
    # il soffitto a cassettoni e l'architrave con il nome
    q.posa(y < 28, "notte", 1.4), q.posa((y < 16) & (np.mod(x + (y - 8) * (x - 84) * 0.004, 24) < 1.4), "notte", 3.6)
    ar = rett(q, -2, 15, 170, 29)
    q.ombra_di(ar, 0, 4, 1.8, 2.2, "pietra"), q.posa(ar, "crema", 2.4 + 0.10 * (y - 15) + 0.008 * x), q.posa(rett(q, -2, 15, 170, 16.2), "crema", 6.4), q.posa(rett(q, -2, 27.6, 170, 29), "crema", 0.8)
    q.posa(scritta(q, "GRAND", 22, 19, 0), "muro", 1.0), q.posa(scritta(q, "HOTEL", 146, 19, 0), "muro", 1.0)
    # le colonne, scanalate
    for cx, w in ((9, 10.5), (160, 10.5)):
        k = rett(q, cx - w, 34, cx + w, 152)
        q.ombra_di(k, -4, 2, 2.0, 1.8, ("pietra", "ambra", "muro"))
        v = (x - cx) / w
        q.posa(k, "crema", 1.0 + 5.4 * np.clip(1 - np.abs((v - 0.42) / 1.36) ** 1.5, 0, 1)), q.tocca(-1.3 * (np.sin(np.arcsin(np.clip(v, -1, 1)) * 9) < -0.4), "crema", k)
        for b0, b1, e in ((29, 33, 4.0), (33, 36, 1.6), (150, 154, 1.6), (154, 160, 4.0)):
            q.posa(rett(q, cx - w - e, b0, cx + w + e, b1), "crema", 3.4 + 0.10 * (x - cx)), q.posa(rett(q, cx - w - e, b0, cx + w + e, b0 + 1), "crema", 6.6), q.posa(rett(q, cx - w - e, b1 - 1, cx + w + e, b1), "muro", 2.0)
    # i globi, appesi: si accendono alle sei, anche d'estate
    for a, b, g in ((33, 50, 9.4), (140, 50, 9.4)):
        q.tocca(2.6 * campana(np.hypot(x - a, y - b) / 17), ("pietra", "muro", "notte", "crema", "ambra"))
        q.tratto([(a, 28), (a, b - g - 2)], 1.6, "ambra", 1.2), q.posa(q.forma((a - 3.6, b - g + 1.4), (a - 2.4, b - g - 3), (a + 2.4, b - g - 3), (a + 3.6, b - g + 1.4), dritta=True), "ambra", 2.4 + 0.4 * (x - a))
        k = q.tondo(a, b, g)
        q.posa(k, "globo", 5.6 - 0.030 * ((x - a - 2) ** 2 + (y - b + 1) ** 2)), q.posa(q.tondo(a + 2.6, b - 3.0, 2.6, 2.0, -0.5), "globo", 7.0), q.posa(q.tondo(a, b + g + 0.4, 1.6, 1.0), "ambra", 2.4)
    # il pavimento lucido e il tappeto
    q.posa(y > 158, "notte", 3.0 + 0.9 * np.sin(x * 0.4)), q.posa((y > 158) & (np.abs(x - 84) < 58 + (y - 158)), "fuoco", 1.6)


# ---- Tex

def tex_dietro(q, p):
    q.posa(q.forma((52, 50), (47, 62), (47, 80), (52, 95), (60, 97), (63, 54)), "capelli", 1.6)
    q.chioma([[(54, 52), (48, 72), (52, 95)], [(61, 54), (56, 74), (59, 95)]], 9, 4.2, "capelli", 2.6, seme=1501, rilievo=1.9, disordine=0.7)


def rumore_tex(q, p, u):
    """Il petrolio non lo ha trovato sempre, il sole sì: le guance accese, il naso di più."""
    x, y = q.x, q.y
    g = grana_pixel(1502)
    pelle_ = q.nomi.index("pelle")
    f = 1.5 * campana(np.hypot((x - 95) / 7.4, (y - 95) / 5.4)) + 1.4 * campana(np.hypot((x - 70) / 8.0, (y - 95) / 5.0)) + 1.2 * campana(np.hypot((x - 109.0) / 5, (y - 94) / 4.6)) + 0.4 * campana(np.hypot((x - 90) / 8, (y - 124) / 4))
    k = q.viso & (q.m == pelle_) & (f > 0.50 + 0.36 * g)
    q.posa(k, "accesa", q.t - 0.7), q.posa(q.tondo(97.4, 92.4, 2.0, 1.3, -0.5), "accesa", 8.4)
    for a, b, l in ((74, 85.8, 8.4), (103.4, 85.2, 7.4)):
        solco(q, [(a - l, b - 1.2), (a, b + 2.0), (a + l, b - 0.8)], 1.9, 2.6), solco(q, [(a - l * 0.7, b + 2.4), (a, b + 4.8), (a + l * 0.7, b + 2.4)], 1.5, 1.8)
    if u in ("serio", "parla", "chiusi"):          # le pieghe di chi ride forte, anche quando ascolta
        for mat in ("pelle", "accesa"):
            solco(q, [(77, 99), (72, 103.4), (70.6, 110)], 2.4, 3.0, mat), solco(q, [(105.6, 98.4), (110, 102.4), (110.8, 108.6)], 2.4, 2.6, mat)
    solco(q, [(76, 126.6), (88, 131.0), (102, 126)], 2.0, 1.8), solco(q, [(84, 119.4), (90.6, 121.4), (97.4, 119.2)], 1.6, 1.3)
    for a, b in ((66.0, 71.0), (111.0, 70.0)):          # le palpebre pesanti
        q.tocca(-0.7 * campana(np.hypot((x - a) / 7, (y - b) / 2.0)), "pelle", q.viso)
    for i in (-1, 0, 1):
        solco(q, [(62.6, 79.6 + i * 1.8), (59.6, 80 + i * 3.2), (57, 81.6 + i * 5)], 1.5, 2.4), solco(q, [(112.6, 79 + i * 1.8), (115, 79.4 + i * 3), (116.4, 80.6 + i * 4.4)], 1.5, 2.2)


def tex_davanti(q, p):
    x, y = q.x, q.y
    r = np.random.default_rng(1503)
    # i basettoni: due, larghi come due spazzole, fino all'angolo della mascella
    for s, k, g_, n, w, t in ((-1, q.forma((62.6, 52), (57, 54), (56.4, 70), (56.0, 86), (54.4, 97), (55.4, 108), (60, 117), (68, 121.4), (76.4, 118.6), (79.4, 112), (75.6, 106), (69.4, 101), (65.0, 93), (62.8, 80), (63.4, 66)), [[(58, 54), (57.4, 80), (56.4, 100), (64, 118)], [(60.4, 54), (59.6, 80), (61.6, 99), (72, 118)], [(62.4, 54), (61.8, 80), (66, 98), (77.4, 112)]], 26, 3.6, 3.0), (1, q.forma((114.6, 52), (118.6, 52), (118.8, 70), (118.4, 86), (119.6, 98), (116.4, 109), (110.6, 116), (104.6, 116), (102.0, 110.6), (106.4, 104), (111, 96), (113.8, 84), (114.6, 70)), [[(115.6, 54), (115, 80), (111.6, 98), (104, 111)], [(118, 54), (117.6, 80), (117.4, 99), (109, 114)]], 17, 3.2, 4.4)):
        q.ombra_di(k, -0.6 * s - 0.8, 1.8, 0.9, 1.8, ("pelle", "accesa")), q.posa(k, "capelli", t - 1.4)
        q.chioma(g_, n, w, "capelli", t, seme=1504 + s, disordine=0.7, rilievo=2.4, riga=0.9, punta=0.6, radice=0.15)
        crespi(q, k & (y > 84), t - 2.0, 3.8, 1510 + s, 150 if s < 0 else 90, 5, 4, 1.0)
        q.tocca(-1.5 * campana((y - 84) / 1.6), "capelli", k)
        yy, xx = np.nonzero((k & (sfuma(k, 1.4) < 0.62))[::2, ::2])
        for i in r.choice(len(yy), 60, replace=False):          # il bordo a ciuffi, non a forbice
            a, b = xx[i] * 2 / K, yy[i] * 2 / K
            if b > 88:
                ce = 65 if s < 0 else 111
                n_ = max(1, float(np.hypot(a - ce, b - 104)))
                q.tratto([(a, b), (a + 2.6 * (a - ce) / n_, b + 2.6 * (b - 104) / n_ + 0.8)], 1.5, "capelli", t + r.uniform(-1.8, 2.0), sfila=(0, 0.6))
        yy, xx = np.nonzero(k[::2, ::2])
        for i in r.choice(len(yy), 70 if s < 0 else 40, replace=False):          # il pelo che scappa in fuori
            a, b = xx[i] * 2 / K, yy[i] * 2 / K
            if b > 88:
                q.tratto([(a, b), (a + (1.0 if s < 0 else -0.8) + r.normal(0, 0.6), b + 2.6)], 0.9, "capelli", t + r.uniform(-1.4, 3.0), su="capelli", sfila=(0, 0.6))
    k = q.m == q.nomi.index("peli")          # sopracciglia folte: i ciuffi nascono da dove le mette l'umore
    for lato in (-1, 1):
        yy, xx = np.nonzero((k & ((x < 88) if lato < 0 else (x >= 88)))[::2, ::2])
        for i in r.choice(len(yy), min(len(yy), 26), replace=False) if len(yy) else ():
            a, b = xx[i] * 2 / K, yy[i] * 2 / K
            q.tratto([(a, b + 0.8), (a + lato * 1.8, b - 1.6 - r.uniform(0, 1.0))], 1.15, "peli", r.uniform(2.4, 6.0), sfila=(0, 0.7))
    # il cappello: panna, cupola alta con tre ammaccature giuste, la tesa che si arriccia
    def orlo_(a):          # il bordo davanti della tesa
        return np.interp(a, (2, 12, 26, 44, 66, 88, 108, 128, 146, 160, 170), (25, 35.4, 46, 54, 58.4, 59.8, 58.4, 54, 45.4, 34, 23))
    tesa = q.forma((4, 27), (12, 36.4), (26, 47), (44, 54.6), (66, 58.8), (88, 60), (108, 58.8), (128, 54.6), (146, 46.2), (160, 35), (168, 25), (160, 24.6), (148, 30), (136, 35), (122, 38), (88, 40), (52, 38), (38, 35.4), (26, 31), (14, 25))
    ombra_sopra(q, tesa, 8, 3.0)
    q.posa(tesa, "feltro", 1.0)
    d = orlo_(x) - y
    lato_ = np.clip(np.abs(x - 87) / 78, 0, 1)
    t_ = 4.6 + 1.0 * np.clip((x - 60) / 80, -0.6, 1) - 2.6 * np.clip((d - 9) / 10, 0, 1) - 1.6 * np.clip(-(x - 40) / 34, 0, 1) + 1.0 * campana((d - 5) / 3)
    q.posa(tesa, "feltro", t_ - 1.6 * lato_ * np.clip((d - 5) / 6, 0, 1)), q.tocca(0.25 * nd_grana(np.random.default_rng(1505), q), "feltro", tesa)
    pt = [(a, float(orlo_(a))) for a in (5, 14, 26, 44, 66, 88, 108, 128, 146, 158, 166)]
    q.tratto([(a, b - 1.0) for a, b in pt], 2.8, "feltro", 2.4, su="feltro"), q.tratto([(a, b - 1.8) for a, b in pt], 1.2, "feltro", 7.4, su="feltro"), cucitura(q, [(a, b - 4.6) for a, b in pt], "feltro", 2.4, 2.6)
    for pt2, f in (([(8, 27), (18, 33), (30, 39), (46, 43.6)], 1.6), ([(164, 26), (154, 33), (142, 38.6), (128, 42.4)], 1.2)):          # la piega dove la tesa gira in su
        solco(q, pt2, 3.0, f, "feltro", 0.8)
    cup = q.forma((50, 45), (48.6, 30), (50.6, 17), (56, 8), (65, 3.4), (76, 4.2), (87, 7.4), (98, 4.2), (109, 3.0), (118, 7.4), (123.4, 17), (125.4, 30), (124.6, 45), (107, 49), (88, 50), (68, 49.4))
    q.ombra_di(cup, -2.6, 2.0, 1.4, 2.4, "feltro")
    z = pieghe_su(q, q.gonfia(cup, 18, 17, 1.8), (87, 9, 5.4, 12, 0.0, -4.6), (62.6, 17, 4.6, 11, -0.30, -4.0), (112.4, 17, 4.6, 11, 0.30, -4.0), (74, 26, 2, 12, 0.10, 0.8), (102, 26, 2, 12, -0.10, 0.8))
    stoffa(q, cup, "feltro", z, 1.4, 6.0, giro=0.3), q.tocca(0.25 * nd_grana(np.random.default_rng(1506), q), "feltro", cup)
    na = q.forma((49, 35), (68, 39.4), (88, 40.6), (108, 39.2), (125.2, 34.8), (125, 44), (108, 48.4), (88, 49.8), (68, 48.8), (49.8, 44.4))          # il nastro di cuoio, coi tondini d'argento
    q.ombra_di(na, -0.4, -1.0, 0.7, 1.2, "feltro"), stoffa(q, na, "cuoio", q.gonfia(na, 4, 3, 0.7), 0.8, 4.4)
    cucitura(q, [(50, 37), (68, 41.2), (88, 42.4), (108, 41), (125, 36.8)], "feltro", 4.6), cucitura(q, [(50, 42.8), (68, 47.2), (88, 48.2), (108, 46.8), (125, 42.4)], "feltro", 4.0)
    for a, b in ((57, 41.4), (71.6, 44.4), (87.6, 45.4), (103.6, 44.4), (118, 41.2)):
        q.posa(q.tondo(a, b, 2.7), "metallo", 1.6), q.posa(q.tondo(a, b, 2.1), "metallo", 4.4 + 0.5 * (x - a)), q.posa(q.tondo(a, b, 0.9), "turchese", 3.6)


def giacca_tex(q, p):
    """Beige, con le cuciture che si vedono dal cancello; e al collo la pietra che gli ha dato il primo pozzo."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 1.0, 5.2, pieghe=((20, 152, 2.8, 13, -0.5, 2.0), (34, 160, 2.6, 10, -0.25, 1.6), (150, 152, 2.8, 13, 0.5, 2.0), (138, 160, 2.6, 10, 0.2, 1.4)), larga=8)
    q.tocca(0.4 * nd_grana(np.random.default_rng(1507), q), "stoffa")
    cam = q.forma((60, 118), (110, 117), (106, 146), (98, 176), (76, 176), (66, 146), dritta=True)
    q.posa(cam, "maglia", 4.6 + 0.03 * (x - 84)), q.tocca(-1.0, "maglia", cam & (np.abs(np.mod(x + 1.4, 5.6) - 2.8) < 0.5)), q.tocca(-2.0 * sfuma(q.forma((56, 114), (114, 114), (107, 132), (90, 140), (68, 135), dritta=True), 1.6), "maglia")
    q.tratto([(87.6, 150), (87.4, 176)], 1.0, "maglia", 2.4)
    for s, cx in ((-1, 62), (1, 108.4)):          # i revers, impunturati due volte
        ch = 0.8 if s > 0 else 0.0
        k = pezza(q, "stoffa", 1.6 + ch, 4.6, (cx + s * 3, 122), (cx + s * 12, 127), (cx + s * 21, 141), (cx + s * 31, 143), (cx + s * 22, 157), (cx + s * 4, 178), (cx - s * 13, 178), (cx - s * 6, 158), (cx + s * 0, 142), raggio=2.6, alto=2.4, orlo=1.0, dritta=True)
        q.tratto([(cx + s * 21, 141), (cx + s * 14, 145.4)], 1.3, "stoffa", 0.4 + ch)
        for d in (2.4, 4.6):
            cucitura(q, [(cx + s * (29 - d * 0.9), 144.4 + d * 0.3), (cx + s * (21 - d * 0.6), 156.6 - d * 0.4), (cx + s * (3.4 - d), 176)], "filo", 3.0 + ch)
        cucitura(q, [(cx + s * 11, 129.4), (cx + s * 18.4, 140.6), (cx + s * 12.6, 143.6)], "filo", 3.0 + ch)
        # lo sprone, a punta di freccia
        pt = [(cx + s * 34, 141.4), (cx + s * 40, 150), (cx + s * 46, 158.6), (cx + s * 53, 151), (cx + s * 66, 151)]
        q.tratto([(a, b + 1.0) for a, b in pt], 1.4, "stoffa", 0.6, su="stoffa")
        for d in (0, 2.4):
            cucitura(q, [(a, b - 1.4 - d) for a, b in pt], "filo", 3.0 + ch)
    # il colletto a punte lunghe
    for s, x0 in ((-1, 64.6), (1, 106)):
        k = pezza(q, "maglia", 3.0 + 0.8 * (s > 0), 3.8, (x0 - s * 1, 119), (x0 + s * 8, 124.6), (x0 + s * 11, 136), (x0 + s * 0, 153), (x0 - s * 12, 142.6), (x0 - s * 7, 131), raggio=2.2, alto=2.0, orlo=0.8)
        cucitura(q, [(x0 + s * 9, 136), (x0 - s * 0.4, 150), (x0 - s * 10, 141.6)], "maglia", 1.8 + (s > 0))
    # la cravatta a laccio
    for pt in ([(77.6, 139.6), (81, 146), (84.6, 152)], [(94.4, 139), (91.4, 146), (88.6, 152)], [(85.2, 158), (82.6, 166), (81, 175)], [(88.8, 158), (91.6, 166), (93, 175)]):
        q.tratto([(a - 0.8, b + 1.2) for a, b in pt], 2.6, "maglia", 1.6, su="maglia"), q.tratto(pt, 2.6, "nero", 1.0)
        for i, (a, b) in enumerate(lungo_la(pt, 1.9)):
            q.tocca(1.8, "nero", q.tondo(a + 0.3, b, 0.62))
    k = q.tondo(87, 152.6, 8.8, 9.8)
    q.ombra_di(k, -1.4, 2.2, 1.0, 2.6), q.posa(k, "metallo", 1.8 + 0.22 * (x - 87) - 0.16 * (y - 152))
    for i in range(16):          # il castone, a granuli
        a = 2 * pi * i / 16
        u, v = 87 + 7.7 * cos(a), 152.6 + 8.7 * sin(a)
        q.posa(q.tondo(u, v, 1.25), "metallo", 3.2 + 1.4 * cos(a) - 1.0 * sin(a)), q.posa(q.tondo(u + 0.3, v - 0.4, 0.55), "metallo", 6.4)
    pi_ = q.tondo(87, 152.6, 5.9, 6.9)
    q.posa(pi_, "turchese", 2.6 + 0.26 * (x - 87) - 0.20 * (y - 152.6))
    for pt in ([(82.4, 150), (85.4, 151.6), (87, 155), (90.4, 157.4)], [(85.4, 151.6), (88.4, 149), (89.4, 146.4)], [(87, 155), (84.8, 157.6)]):          # le vene
        q.tratto(pt, 0.95, "cuoio", 1.2, su="turchese")
    q.posa(q.tondo(89.4, 148.6, 1.7, 1.0, 0.6), "bianco", 7.0)
    return m


def chiave_tex(q, a, b, g, l, mat, t, testa, denti):
    """Una chiave appesa all'anello: (a, b) il foro, g l'angolo dalla verticale, l la lunghezza."""
    x, y = q.x, q.y
    ux, uy = sin(g), cos(g)
    U, V = (x - a) * ux + (y - b) * uy, (x - a) * uy - (y - b) * ux
    r_ = 3.5
    if testa == "tonda":
        te = (np.hypot(U - 2.2, V) < r_) & ~(np.hypot(U - 0.8, V) < 1.0)
    elif testa == "quadra":
        te = (np.abs(U - 2.2) < 3.3) & (np.abs(V) < 3.1) & (np.abs(U - 2.2) + np.abs(V) < 5.4) & ~(np.hypot(U - 0.8, V) < 1.0)
    elif testa == "antica":
        te = (np.hypot(U - 2.2, V) < 3.8) & ~(np.hypot(U - 2.0, V) < 2.2)
    else:          # a trifoglio
        te = ((np.hypot(U - 0.6, V) < 2.2) | (np.hypot(U - 3.0, V - 2.0) < 2.2) | (np.hypot(U - 3.0, V + 2.0) < 2.2)) & ~(np.hypot(U - 0.4, V) < 0.9)
    f = 1.1 + 0.5 * (testa != "antica")
    stelo = (U > 4.6) & (U < l) & (np.abs(V) < f)
    if testa == "antica":
        dente = (U > l - 5) & (U < l - 0.6) & (V > 0) & (V < 3.8) & ~((np.abs(U - l + 2.8) < 0.6) & (V > 1.8))
    else:
        dente = (U > 8) & (U < l - 0.8) & (V > 0) & (V < f + 0.9 + 0.7 * np.sign(np.sin(U * 2.1 + denti)))
    k = te | stelo | dente
    q.ombra_di(k, -1.3, 1.9, 0.8, 2.4), q.posa(k, mat, t + 0.42 * V * uy - 0.42 * V * ux * 0 + 0.7 * (np.abs(V + 0.3) < 0.5) * (U > 5)), q.tocca(1.7, mat, te & (np.hypot(U - 2.2, V) > r_ - 1.3) & (x > a + 1.8 * ux)), q.tocca(-1.2, mat, (np.abs(V - f * 0.1) < 0.35) & (U > 8) & (U < l - 2) & (testa != "antica"))


def chiavi_tex(q, p):
    """Troppe: il ranch, il camion, il cancello, il pozzo tre, il pozzo che non c'era. Quella dell'auto la cerca sempre per ultima."""
    x, y = q.x, q.y
    # la manica e il polsino
    k = q.forma((149, 180), (147, 160), (149, 146), (158, 141), (174, 142), (182, 180))
    q.ombra_di(k, -2.0, 1.6, 1.4, 2.4), stoffa(q, k, "stoffa", pieghe_su(q, q.gonfia(k, 9, 8, 1.0), (156, 158, 1.2, 9, 1.25, -1.4), (158, 166, 1.2, 9, 1.35, -1.2)), 1.2, 5.2)
    for d in (3.4, 6.0):
        cucitura(q, [(148.4, 146 + d), (158, 141.6 + d), (174, 142.6 + d)], "filo", 3.4)
    k = q.forma((149.4, 147.6), (149.6, 141), (158, 136.4), (174, 137), (174, 143), (158, 142.4), dritta=True)
    q.ombra_di(k, -0.6, 1.4, 0.7, 1.8), q.posa(k, "maglia", 4.6 + 0.05 * (x - 158)), bottone(q, 155, 141.2, 1.4, "turchese", 3.0, 5.4)
    # il pugno: tre dita chiuse, l'indice fuori con l'anello, il pollice sopra
    palmo(q, p, (150, 140), (147.6, 124), (151, 110), (160, 104), (174, 105), (180, 118), (178, 140), (164, 142), raggio=10, alto=9, tono=-0.6)
    for i, (b, a1) in enumerate(((133.6, 150.4), (126.6, 148.0), (119.4, 147.0))):
        dito(q, p, [(176, b - 3.4), (164, b - 3.8), (153, b - 2.4), (a1, b + 0.6), (a1 + 3.4, b + 2.6)], 8.6, -0.3)
        solco(q, [(160.4, b - 8), (159.6, b - 4), (160.6, b)], 1.4, 1.5)
    # l'anello, dietro l'indice, e tutto quello che ci sta appeso
    cx, cy = 133.0, 117.0
    an = q.tondo(cx, cy, 8.4) & ~q.tondo(cx, cy, 6.8)
    q.ombra_di(an, -1.4, 2.0, 0.8, 2.0), q.posa(an, "metallo", 3.4 + 0.22 * (x - cx) - 0.18 * (y - cy))
    for h, l, mat, t, testa, de in ((-1.24, 23, "ferro", 3.2, "tonda", 0), (1.10, 22, "ferro", 3.6, "quadra", 2), (-0.92, 27, "ottone", 3.0, "quadra", 1), (0.80, 27, "ottone", 3.6, "trifoglio", 0), (-0.60, 31, "ferro", 3.4, "trifoglio", 3), (0.50, 30, "ferro", 4.0, "tonda", 1), (-0.30, 37, "brunito", 3.0, "antica", 0), (0.22, 31, "ottone", 4.0, "tonda", 2), (-0.04, 28, "ottone", 3.6, "quadra", 4)):
        chiave_tex(q, cx + 7.6 * sin(h * 0.86), cy + 7.6 * cos(h * 0.86) - 0.6, h * 0.80, l, mat, t, testa, de)
    q.posa(an & (y < cy + 5.0), "metallo", 3.8 + 0.22 * (x - cx) - 0.18 * (y - cy))
    dito(q, p, [(176, 111), (160, 109.4), (146, 108.8), (134.6, 111.0)], 9.6, 0.1, unghia=-1)
    solco(q, [(158, 104.6), (157.2, 109), (158.2, 113.6)], 1.4, 1.7), solco(q, [(146, 104.4), (145.4, 108.6), (146.2, 113)], 1.3, 1.5)
    dito(q, p, [(180, 106), (170, 101), (159, 101.4), (150.6, 105.4)], 10.4, 0.2, unghia=-1)
    solco(q, [(166.6, 96.8), (166, 100.8), (167, 105)], 1.4, 1.6)
    q.tratto([(166.4, 116.6), (166.4, 124.6)], 3.0, "ottone", 2.0), q.tratto([(167, 116.6), (167, 124.6)], 1.2, "ottone", 5.6)          # l'anello, dell'anno buono


@luogo("tex")
def _(q):          # il pozzo due: dondola da stamattina, e ogni tanto viene su qualcosa
    x, y = q.x, q.y
    r = np.random.default_rng(1508)
    q.posa(np.ones_like(q.m, bool), "alba", 0.2 + 5.6 * np.clip(y / 112, 0, 1) ** 1.2)
    q.posa(y > 82 + 3 * np.sin(x * 0.05), "arancio", 6.4 - 0.10 * (y - 82))
    for a, b, l, h, t in ((22, 14, 26, 2.2, 5.6), (36, 19, 18, 1.6, 6.4), (150, 9, 24, 2.0, 5.4), (138, 14, 20, 1.6, 6.2), (6, 36, 20, 1.4, 6.6), (158, 40, 24, 1.8, 6.8), (30, 50, 16, 1.2, 7.0)):
        q.posa(q.tondo(a, b, l, h), "alba", t), q.posa(q.tondo(a + 2, b + h * 0.6, l * 0.8, h * 0.45), "arancio", 5.6)
    q.tocca(1.6 * campana(np.hypot(x - 146, y - 80) / 24), ("alba", "arancio")), q.posa(q.tondo(146, 80, 14), "ambra", 5.2), q.posa(q.tondo(146, 80, 14) & (np.abs(y - 87) < 0.7), "arancio", 6.0)
    # la pianura
    q.posa(y > 104 - 2.0 * np.sin(x * 0.045 + 2), "minio", 4.4), q.posa(y > 110, "minio", 3.4 - 0.020 * (y - 110) + 0.4 * np.sin(y * 1.3 + 0.5 * np.sin(x * 0.2)))
    for _ in range(46):
        a, b = r.uniform(0, 168), 111 + 50 * r.random() ** 1.6
        l = 1.4 + (b - 110) * 0.09
        q.posa(q.tondo(a, b, l, l * 0.5), "minio", 1.4), q.posa(q.tondo(a + l * 0.4, b - l * 0.24, l * 0.5, l * 0.24), "arancio", 3.0)
    # le torri e un altro bilanciere, lontano
    def torre(a, b, h, w):
        for s in (-1, 1):
            q.tratto([(a + s * w, b), (a + s * w * 0.22, b - h)], 1.0, "buio", 1.6)
        n = 6
        for i in range(n):
            u0, u1 = i / n, (i + 1) / n
            w0, w1 = w * (1 - 0.78 * u0), w * (1 - 0.78 * u1)
            q.tratto([(a - w0, b - h * u0), (a + w1, b - h * u1)], 0.7, "buio", 1.6), q.tratto([(a + w0, b - h * u0), (a - w1, b - h * u1)], 0.7, "buio", 1.6), q.tratto([(a - w1, b - h * u1), (a + w1, b - h * u1)], 0.7, "buio", 1.6)
        q.posa(rett(q, a - 2.6, b - h - 2, a + 2.6, b - h), "buio", 1.2)
    torre(124, 105, 44, 8), torre(163, 104, 26, 4.6)
    # il bilanciere, grande, a sinistra
    def ferro_(pt, w, luce_=True):
        q.tratto(pt, w, "buio", 0.8)
        if luce_:
            q.tratto([(a + w * 0.26, b - w * 0.30) for a, b in pt], max(0.8, w * 0.20), "arancio", 4.6, su="buio")
    q.posa(rett(q, -2, 124, 66, 129), "buio", 0.8), q.posa(rett(q, -2, 124, 66, 125), "arancio", 3.4)
    ferro_([(8, 74), (8, 124)], 1.3, False), q.posa(rett(q, 4.6, 112, 11.4, 125), "buio", 0.8), q.posa(rett(q, 2, 116, 14, 118.6), "buio", 0.8), q.posa(rett(q, 9.8, 112, 11.4, 124), "arancio", 3.4)
    for pt in ([(33, 125), (43, 72)], [(55, 125), (45, 72)], [(36, 108), (52, 108)], [(38.6, 94), (49, 94)], [(36, 108), (49, 94)]):
        ferro_(pt, 2.6 if pt[1][1] == 72 else 1.5)
    ferro_([(12, 77), (44, 69.6), (90, 59)], 6.0)
    q.posa(q.forma((3, 66), (12, 62.4), (18.6, 72), (18.4, 84), (13, 92.6), (9, 93), (11.6, 84), (9.6, 74)), "buio", 0.8), q.tratto([(12.6, 63.4), (18.6, 72.4), (18.4, 83.6), (13.6, 91.6)], 1.2, "arancio", 5.4)
    q.posa(q.tondo(44, 71, 3.4), "buio", 0.4), q.posa(q.tondo(44.6, 70.4, 1.5), "arancio", 5.0)
    for i in range(4):          # le serbatoie, di là
        q.posa(rett(q, 96 + i * 0, 0, 96, 1), "buio", 1.0)
    for a in (140, 152):
        k = rett(q, a - 5, 94, a + 5, 106)
        q.posa(k, "minio", 2.0 + 0.5 * (x - a)), q.posa(q.tondo(a, 94, 5, 1.6), "arancio", 4.6)


# ---- Earl

def earl_dietro(q, p):
    q.posa(q.forma((52, 48), (49.6, 62), (50.4, 80), (54, 91), (61, 92), (63, 52)), "capelli", 0.8)


def cantiere_earl(q, p, u):
    """Gli occhi stretti da chi guarda la luce per mestiere: la faccia è coperta tutto il giorno, il collo no."""
    x, y = q.x, q.y
    for a, b, l in ((74, 84.6, 8.4), (103.4, 84.0, 7.4)):
        solco(q, [(a - l, b - 1.0), (a, b + 1.6), (a + l, b - 0.6)], 1.5, 1.5)
    for i in (-1, 0, 1):
        solco(q, [(63, 79 + i * 1.8), (60, 79.2 + i * 3.0), (58, 80.4 + i * 4.4)], 1.2, 1.3), solco(q, [(112.6, 78.4 + i * 1.7), (114.8, 78.6 + i * 2.8), (116, 79.6 + i * 4)], 1.2, 1.2)
    for a, b, sx, sy, f in ((67.4, 91, 7, 3.6, 0.8), (108.6, 89.6, 4.8, 3.6, 0.7), (66, 102, 5, 5, -0.7)):
        q.tocca(f * campana(np.hypot((x - a) / sx, (y - b) / sy)), "pelle", q.viso)
    q.tocca(-1.1 * campana((y - 60.4 - 0.003 * (x - 87) ** 2) / 1.1), "pelle", q.viso & (x > 60) & (x < 114))          # il segno della fascia
    for a, b, w, f in ((69, 97.6, 4.6, 1.1), (106.6, 63.8, 3.6, 0.9), (79, 65.4, 2.6, 0.8)):          # la fuliggine dell'elettrodo
        macchia(q, a, b, w, f, "pelle", int(1600 + a))
    q.tratto([(61.6, 88.4), (64.4, 90.2)], 1.3, "pelle", p["chiaro"] + 0.6, su="pelle", sfila=(0.2, 0.3))          # una scintilla, tempo fa


def barba_earl(q, p, u):
    """Corta e fitta, con i bordi netti: se la rifà il giovedì, che il venerdì si riscuote."""
    r = np.random.default_rng(1601)
    g = p["lungo"]
    d = {"ride": -2.0, "parla": -1.6, "storto": 0.6}.get(u, 0)
    m = q.forma((55.8, 82), (56.6, 95), (59.6, 105), (66, 109), (72, 106.4), (77, 102.4 + d), (84, 101.4 + d), (91, 103.2 + d), (99, 101 + d), (105.6, 102 + d), (109, 105), (113.4, 99), (115.4, 84), (117.6, 96), (114.8, 110), (108.6, 121.4 + g), (99.4, 130.8 + g), (90, 132.8 + g), (78, 130.6 + g), (66, 121.4 + g), (57.4, 109))
    vano = {"ride": q.forma((75.6, 105), (84, 107), (91.5, 107.6), (99, 106.4), (108, 104), (104, 115), (91.5, 121), (80, 116)), "parla": q.forma((80.6, 108.4), (86, 106.0), (91.5, 106.6), (97, 105.8), (103, 107.6), (101.4, 116.4), (91.5, 119.6), (82.2, 116.8))}.get(u, q.forma((78.6, 109), (86, 107.2), (91.5, 107.8), (97, 107.0), (104.4, 108), (101.6, 114.6), (91.5, 116.4), (81.8, 115)))
    k = m & ~vano
    s, _ = q.luce(q.gonfia(k, 7, 6, 1.0), giro=0.34)
    q.ombra_di(k, -0.6, 1.4, 0.8, 1.0, "pelle"), q.posa(k, "capelli", 0.4 + 2.2 * s)
    yy, xx = np.nonzero(k[::2, ::2])
    for i in r.choice(len(yy), 620, replace=False):
        a, b = xx[i] * 2 / K, yy[i] * 2 / K
        h = r.uniform(0, 2 * pi)
        q.tratto([(a, b), (a + 0.9 * cos(h), b + 0.9 * sin(h)), (a + 1.2 * cos(h + 1.2), b + 1.6)], 0.95, "capelli", 0.4 + 3.4 * float(s[int(b * K), int(a * K)]) + r.uniform(-0.8, 2.2), su="capelli", sfila=(0, 0.4))
    for _ in range(90):          # dove dirada, sulle guance e sotto il labbro
        a, b = r.choice(((66, 104), (109, 101), (91.5, 118.6)))
        a, b = a + r.normal(0, 3.0), b + r.normal(0, 1.8)
        if not vano[int(b * K), int(a * K)] or b > 116.6:
            q.tratto([(a, b), (a + 0.2, b + 1.0)], 0.8, "capelli", r.uniform(0.6, 2.6), su="pelle")


def earl_davanti(q, p):
    x, y = q.x, q.y
    for k, a, b, n in ((q.forma((57.4, 84), (53.4, 74), (51.6, 58), (55, 48), (64, 48), (62.4, 60), (60.4, 72)), 1.0, 2.6, 1602), (q.forma((114.6, 82), (113.6, 66), (113.6, 50), (118.6, 50), (119, 66), (117.4, 80)), 1.8, 3.0, 1603)):
        crespi(q, k, a, b, n, 90, 5, 4, 0.9)
    # la fascia di testa, con la fibbia delle misure
    f = q.forma((51, 54), (62, 50), (76, 47.6), (90, 47), (104, 48), (120, 52), (119.4, 60), (104, 56.6), (90, 55.6), (76, 56.4), (62, 59), (51.4, 63))
    q.ombra_di(f, -0.8, 2.4, 1.0, 2.0, ("pelle", "capelli", "peli")), stoffa(q, f, "nero", q.gonfia(f, 3, 3, 0.6), 0.6, 3.4, giro=0.3)
    q.tratto([(53, 60.6), (62, 57.2), (76, 54.6), (90, 53.8), (104, 54.8), (118, 58)], 0.9, "nero", 4.6, su="nero", sfila=(0.1, 0.1))
    # la maschera, tirata su: il mento verso chi guarda, il vetro verso il cielo
    gu = q.forma((38, 41), (46, 45.6), (60, 48.6), (76, 50.2), (90, 50.6), (104, 49.8), (118, 47.4), (130, 43.6), (136.4, 38.4), (137.4, 27), (133.4, 15), (124, 6.6), (108, 2.6), (88, 1.6), (68, 2.6), (51, 6.6), (41.4, 15), (37, 27))
    q.ombra_di(gu, -1.2, 4.0, 1.6, 3.0, ("pelle", "nero", "peli", "capelli", "bianco")), q.tocca(-1.5 * sfuma(np.roll(gu, 9 * K, 0), 2.2), ("pelle", "peli"), ~gu)
    z = pieghe_su(q, q.gonfia(gu, 12, 9, 1.4), (87, 20, 26, 22, 0.0, 6.0))
    s_, n_ = q.luce(z, giro=0.3)
    q.posa(gu, "fibra", 0.6 + 4.6 * s_ + 3.0 * q.lucido(n_, 9))
    for s, pt in ((-1, [(59, 4), (55, 15), (54, 30), (57, 48)]), (1, [(115, 4), (119.4, 15), (120, 30), (117, 47.4)])):          # gli spigoli fra il piano davanti e i fianchi
        q.tratto(pt, 1.3, "fibra", 0.4 if s < 0 else 1.0, su="fibra", sfila=(0.1, 0.1)), q.tratto([(a + 1.3, b) for a, b in pt], 1.0, "fibra", 4.4 if s < 0 else 7.0, su="fibra", sfila=(0.1, 0.1))
    q.tocca(-1.0, "fibra", gu & (x < 56)), q.tocca(0.5 * nd_grana(np.random.default_rng(1604), q), "fibra", gu)
    orlo = [(38.6, 39.4), (46, 43.8), (60, 46.8), (76, 48.4), (90, 48.8), (104, 48), (118, 45.6), (130, 41.8), (136.4, 36.8)]
    q.tratto(orlo, 4.4, "fibra", 1.0, su="fibra"), q.tratto([(a, b - 1.6) for a, b in orlo], 1.2, "fibra", 7.0, su="fibra", sfila=(0.2, 0.05)), q.tratto([(a, b + 1.4) for a, b in orlo], 1.0, "fibra", 0.0, su="fibra")
    # la finestra: la cornice avvitata, il vetro verde che tiene dentro le scintille
    co = q.forma((63, 10), (65, 8), (110, 8), (112, 10), (112.6, 31), (110.6, 33), (64.4, 33), (62.4, 31), dritta=True)
    q.ombra_di(co, -1.8, 2.4, 1.0, 2.6), q.posa(co, "metallo", 2.2 + 0.030 * (x - 63) - 0.05 * (y - 20)), q.posa(co & ((y < 9.4) | (x > 110.8)), "metallo", 5.6), q.posa(co & ((y > 31.6) | (x < 64)), "metallo", 0.8)
    ve = q.forma((67.4, 13), (107.6, 13), (108, 28.4), (67, 28.4), dritta=True)
    q.posa(q.forma((66, 11.6), (109, 11.6), (109.4, 29.8), (65.6, 29.8), dritta=True), "nero", 0.4), q.posa(ve, "vetro", 0.6 + 0.10 * (y - 13) + 0.016 * (x - 67))
    q.posa(ve & (np.abs((x - 96) + (y - 20) * 0.7) < 2.4), "vetro", 4.4), q.posa(ve & (np.abs((x - 102) + (y - 20) * 0.7) < 0.8), "vetro", 3.4)
    for a, b, l in ((74, 24, 3.0), (77, 21, 2.4), (71.6, 20, 1.8), (80, 25, 2.0), (84, 23.6, 1.4), (75.6, 17, 1.4)):          # la pioggia di fuoco, specchiata
        q.tratto([(a, b), (a - l * 0.7, b - l)], 1.0, "brace", 4.8, su="vetro", sfila=(0, 0.6))
    q.posa(q.tondo(71.4, 25.6, 1.6), "brace", 6.0)
    for a, b in ((64.8, 10.4), (110.4, 10.4), (110.6, 30.8), (64.6, 30.8)):
        q.posa(q.tondo(a, b, 1.1), "metallo", 5.0), q.posa(rettangolo(q, a - 0.9, b - 0.25, a + 0.9, b + 0.25), "metallo", 0.6)
    # i venerdì, segnati col gesso
    for i in range(4):
        q.tratto([(42.6 + i * 2.7, 19.4 - i * 0.7), (42.0 + i * 2.7, 27.0 - i * 0.4)], 1.0, "gesso", 2.4, su="fibra")
    q.tratto([(40.4, 25.2), (52.6, 20.0)], 1.0, "gesso", 3.0, su="fibra")
    r = np.random.default_rng(1605)
    for _ in range(34):          # le bruciature
        a, b = r.uniform(42, 134), r.uniform(3, 46)
        if q.m[max(0, int(b * K)), int(a * K)] == q.nomi.index("fibra"):
            w = r.uniform(0.5, 1.1)
            q.posa(q.tondo(a, b, w), "fibra", 0.0), q.posa(q.tondo(a + 0.5, b + 0.6, w * 0.6), "fibra", 5.6)
    # i pomoli, ai lati
    for a, b, w in ((50.4, 53.0, 5.0), (121.4, 51.0, 4.4)):
        k = q.tondo(a, b, w)
        q.ombra_di(k, -1.2, 2.0, 0.9, 2.2), q.posa(k, "nero", 2.0 + 0.26 * (x - a) - 0.22 * (y - b)), q.posa((np.abs(np.hypot(x - a, y - b) - w + 0.8) < 0.8) & (np.sin(np.arctan2(y - b, x - a) * 11) > 0), "nero", 0.0), q.posa(q.tondo(a, b, w * 0.42), "metallo", 2.6 + 0.8 * (x - a) - 0.6 * (y - b))


def cuoio_earl(q, p):
    """Crosta di cuoio, spessa tre millimetri: ogni buco è una scintilla, e se le ricorda tutte."""
    x, y = q.x, q.y
    m = spalle(q, "stoffa", 0.6, 5.0, lucido=1.6, quanto=9, pieghe=((18, 151, 2.8, 13, -0.55, 2.8), (31, 157, 2.6, 12, -0.3, 2.4), (45, 146, 2.0, 9, -0.9, 1.8), (152, 151, 2.8, 13, 0.6, 2.8), (141, 159, 2.2, 9, 0.3, 1.8), (124, 142, 2, 9, 0.9, 1.6)), larga=5)
    grana = nd_grana(np.random.default_rng(1606), q)
    q.tocca(0.55 * grana, "stoffa")
    q.posa(q.forma((60, 120), (110, 119), (103, 146), (94, 176), (78, 176), (68, 147), dritta=True), "maglia", p["maglia_tono"] - 0.6 + 0.03 * (x - 84))          # la maglietta
    pelle_da(q, (58, 104), (62, 128), (72, 139), (88, 144.6), (102, 139), (108.4, 127), (112, 104))
    pt = [(61, 127), (71.4, 139.6), (88, 145.4), (102.6, 139.4), (109, 126)]
    q.tratto(pt, 3.4, "maglia", 1.6), q.tratto([(a, b - 0.6) for a, b in pt], 2.0, "maglia", 4.4)
    for i in np.linspace(0.05, 0.95, 24):
        a, b = 61 + 48 * i, 127 + 18.6 * (1 - abs(2 * i - 1) ** 2.2)
        q.tratto([(a, b - 1.6), (a + 0.2, b + 1.4)], 0.8, "maglia", 2.4, su="maglia")
    for s, a in ((-1, 82), (1, 94)):          # il sudore, che al venerdì non pesa
        q.tocca(-0.9 * campana(np.hypot((x - 88) / 7, (y - 154) / 8)), "maglia")
    for s, cx in ((-1, 60), (1, 110)):          # i due davanti, aperti, coi bottoni a pressione
        ch = 0.9 if s > 0 else 0.0
        k = pezza(q, "stoffa", 1.0 + ch, 4.8, (cx + s * 3, 129), (cx + s * 16, 137), (cx + s * 18, 150), (cx + s * 8, 178), (cx - s * 17, 178), (cx - s * 11, 156), (cx - s * 3, 141), raggio=3, alto=2.6, lucido=1.0, orlo=1.2, dritta=True)
        q.tocca(0.55 * grana, "stoffa", k), cucitura(q, [(cx - s * 1, 142), (cx - s * 8.4, 156), (cx - s * 14, 176)], "filo", 2.6 + ch, 2.6)
        for b in (150.0, 163.0):
            a = cx - s * (5.6 if b < 155 else 11.0) + s * 4.0
            bottone(q, a, b, 2.1, "metallo", 1.8, 5.6)
        k = q.forma((cx - s * 2, 117), (cx + s * 7, 120), (cx + s * 16, 128), (cx + s * 20, 138), (cx + s * 11, 146), (cx + s * 1, 141.4), (cx - s * 6, 134))          # il collo, alzato
        q.ombra_di(k, -1.6, 2.6, 1.1, 2.6), stoffa(q, k, "stoffa", q.gonfia(k, 4, 4, 0.9), 1.2 + ch, 5.0, lucido=1.6, quanto=9), q.tocca(0.55 * grana, "stoffa", k)
        cucitura(q, [(cx + s * 7, 122.8), (cx + s * 14, 129.6), (cx + s * 17.2, 137.6), (cx + s * 10.4, 143.4), (cx + s * 2, 139.4)], "filo", 3.0 + ch, 2.6)
        for d in (0, 2.4):          # la spalla riportata
            cucitura(q, [(cx + s * 20, 135 + d), (cx + s * 36, 141.6 + d), (cx + s * 62, 149 + d)], "filo", 2.6 + ch, 2.6)
    r = np.random.default_rng(1607)
    for _ in range(70):          # i segni delle scintille: il buco nero, e intorno il cuoio cotto
        a, b = r.uniform(2, 166), r.uniform(128, 164)
        if q.m[int(b * K), int(a * K)] == q.nomi.index("stoffa"):
            w = r.uniform(0.6, 1.7) * (1.0 if r.random() < 0.8 else 1.4)
            q.tocca(-1.6 * campana(np.hypot(x - a, y - b) / (w * 1.5)), "stoffa"), q.posa(q.tondo(a, b, w * 0.8, w * 0.65, r.uniform(0, 3)), "nero", 0.6)
            if w > 1.2:
                q.tratto([(a - w * 0.5, b + w * 0.85), (a + w * 0.7, b + w * 0.6)], 0.9, "stoffa", 6.4, su="stoffa")
    for pt in ([(20, 144), (25, 150), (24, 158)], [(149, 141), (155, 147), (161, 149)]):
        q.tratto(pt, 1.0, "stoffa", 6.4, su="stoffa", sfila=(0.4, 0.5))          # i graffi
    return m


def busta_earl(q, p):
    """La busta paga: sporge apposta. È venerdì, e deve saperlo anche il traghetto."""
    x, y = q.x, q.y
    g = -0.10
    cx, cy = 134.0, 150.0
    U, V = (x - cx) * cos(g) + (y - cy) * sin(g), (y - cy) * cos(g) - (x - cx) * sin(g)
    # i biglietti, che si affacciano
    for d, t in ((-3.0, 2.6), (1.6, 3.4)):
        k = (np.abs(U - d) < 10.6) & (V > -15.6 - d * 0.3) & (V < 6)
        q.ombra_di(k, -1.2, 1.4, 0.8, 1.8), q.posa(k, "dollari", t + 0.05 * U), q.posa(k & (V < -14.6 - d * 0.3), "dollari", 6.0), q.posa(k & (np.abs(np.hypot(U - d, V + 13) - 3.0) < 0.5), "dollari", 1.0)
    k = (np.abs(U) < 15.0) & (V > -12.0) & (V < 14)
    q.ombra_di(k, -2.0, 2.2, 1.2, 2.8), q.posa(k, "carta", 3.8 + 0.05 * U - 0.03 * V), q.posa(k & (V < -11.0), "carta", 5.6), q.posa(k & (U > 14.0), "carta", 5.6), q.posa(k & (U < -14.0), "carta", 1.8)
    q.tratto([(cx - 14.4, cy - 9.6), (cx - 1, cy - 2.6), (cx + 13, cy - 12.6)], 0.9, "carta", 1.8, su="carta")          # lo strappo: l'ha già aperta
    scrivi(q, "PAY", 134.5, 149.5, "nero", 1.0)
    # il taschino, con la sua patta aperta e i punti grossi
    ta = q.forma((114, 157.6), (132, 156.0), (153, 153.8), (155, 180), (115, 180), dritta=True)
    q.ombra_di(ta, -1.0, -1.8, 0.9, 2.2, ("carta", "stoffa")), stoffa(q, ta, "stoffa", q.gonfia(ta, 4, 3, 0.8), 1.6, 4.6), q.tocca(0.5 * nd_grana(np.random.default_rng(1608), q), "stoffa", ta)
    q.tratto([(114.4, 158.4), (132, 156.8), (152.8, 154.6)], 1.1, "stoffa", 6.8, su="stoffa")
    cucitura(q, [(116, 161), (132, 159.4), (152, 157.2)], "filo", 3.8, 2.6), cucitura(q, [(116.6, 162), (117.4, 178)], "filo", 3.0, 2.6), cucitura(q, [(151.4, 159), (152.6, 178)], "filo", 3.8, 2.6)
    q.posa(q.tondo(140, 163.0, 1.3), "nero", 0.4)
    # l'ultima scintilla della settimana, ancora accesa sulla spalla
    for a, b, w in ((31.0, 141.6, 1.3), (22.6, 147.0, 0.9)):
        q.tocca(2.2 * campana(np.hypot(x - a, y - b) / 3.0), "stoffa"), q.posa(q.tondo(a, b, w), "brace", 4.6), q.posa(q.tondo(a, b, w * 0.5), "brace", 6.0)


@luogo("earl")
def _(q):          # il bacino numero tre: lo scafo alto come una strada, un collega sul ponteggio, e la pioggia arancio
    x, y = q.x, q.y
    r = np.random.default_rng(1609)
    # lo scafo: grigio sopra, minio sotto, le lamiere che girano verso la prua
    lin = lambda b0: b0 + 0.0010 * (168 - x) ** 2 * (b0 - 40) / 60          # le file, che si aprono verso sinistra
    q.posa(np.ones_like(q.m, bool), "monte", 1.6 + 0.016 * x + 0.6 * campana((x - 150) / 30))
    gal = lin(74.0)
    q.posa(y > gal, "minio", 2.4 + 0.018 * x - 0.010 * (y - 80)), q.posa((y > gal - 4.0) & (y < gal), "crema", 2.8 + 0.012 * x)
    for b0 in (-14, 8, 30, 52, 74, 96, 118, 140):          # i corsi di lamiera, con i chiodi
        l = lin(b0)
        q.tocca(-1.3, ("monte", "minio", "crema"), np.abs(y - l) < 0.7), q.tocca(1.0, ("monte", "minio", "crema"), np.abs(y - l - 1.4) < 0.6)
        for a in np.arange(2, 168, 5.2):
            b = float(b0 + 0.0010 * (168 - a) ** 2 * (b0 - 40) / 60) + 4.0
            if 0 < b < 150:
                q.tocca(1.7, ("monte", "minio", "crema"), q.tondo(a + 0.4, b - 0.3, 0.75)), q.tocca(-1.4, ("monte", "minio", "crema"), q.tondo(a - 0.4, b + 0.9, 0.7))
    for i, b0 in enumerate((-14, 8, 30, 52, 74, 96, 118)):          # i giunti in piedi, sfalsati
        for a in np.arange(12 + 23 * (i % 2), 168, 46):
            k = (y > lin(b0)) & (y < lin(b0 + 22)) & (np.abs(x - a) < 0.6)
            q.tocca(-1.3, ("monte", "minio", "crema"), k), q.tocca(0.9, ("monte", "minio", "crema"), np.roll(k, round(1.2 * K), 1))
    for a, b, h in ((147, 31, 17), (150.6, 31, 9), (128.6, 53, 12), (13, 20, 20), (16, 20, 9), (162, 10, 16)):          # la ruggine che cola dai giunti
        q.tratto([(a, b), (a + 0.5, b + h * 0.5), (a + 0.2, b + h)], 1.9, "minio", 4.6, su="monte", sfila=(0, 0.8)), q.tratto([(a + 0.7, b), (a + 0.9, b + h * 0.6)], 0.9, "minio", 6.4, su="monte", sfila=(0, 0.8))
    # le quote del pescaggio
    for i, t in enumerate(("26", "24", "22", "20")):
        q.posa(scritta(q, t, 156, 40 + i * 17, 0), "carta", 4.4 + 0.2 * i)
    # il ponteggio: tubi, tavole, e chi sta finendo il turno
    for a in (4, 45):
        q.posa(rett(q, a, -2, a + 2.6, 168), "buio", 0.8), q.posa(rett(q, a + 1.6, -2, a + 2.6, 168), "arancio", 2.6)
    for b in (92, 148):
        q.ombra_di(rett(q, -2, b, 52, b + 4), -2, 4, 1.4, 1.6), q.posa(rett(q, -2, b, 52, b + 4), "legno", 2.6 + 0.5 * np.sin(x * 0.7)), q.posa(rett(q, -2, b, 52, b + 1), "arancio", 5.0), q.posa(rett(q, -2, b + 3.2, 52, b + 4), "buio", 0.6)
    # l'arco: un punto bianco, l'alone azzurro sulla lamiera
    ax, ay = 33.0, 71.0
    q.tocca(4.4 * campana(np.hypot(x - ax, y - ay) / 9) + 1.8 * campana(np.hypot(x - ax, y - ay) / 24), ("monte", "minio", "crema", "legno"))
    # il collega, accucciato, con la maschera giù
    q.posa(q.forma((2, 92), (3, 82), (7, 74), (12, 69), (19, 70), (22, 76), (20, 82), (24, 86), (25, 92)), "buio", 0.8), q.posa(q.forma((11, 71), (10.6, 63), (14, 58), (20, 58.6), (23.6, 64), (23, 71.6), (17, 74)), "buio", 0.4)
    q.tratto([(15, 75), (22, 79), (29, 74.6)], 3.6, "buio", 0.8), q.tratto([(29, 74.6), (32, 72)], 1.2, "acciaio", 4.0)
    for pt in ([(20, 59), (23.6, 64.4), (23.2, 71)], [(17, 76.4), (22, 77.8), (28.6, 73.4)], [(20.6, 84), (24.4, 87)]):
        q.tratto(pt, 1.0, "acciaio", 6.0, sfila=(0.3, 0.3))
    # le scintille: escono, salgono un poco, poi piovono
    for i in range(150):
        h = r.uniform(-pi * 0.96, pi * 0.12)
        v = r.uniform(6, 24) * (1 if r.random() < 0.8 else 1.5)
        vx, vy = v * cos(h) * 0.75, v * sin(h) * 0.7
        t = r.uniform(0.15, 3.4)
        P = lambda s: (ax + vx * s, ay + vy * s + 9.0 * s * s)
        l = r.uniform(0.05, 0.16)
        a, b = P(t)
        if b > 146 or not -4 < a < 172:
            continue
        cal = 1 - t / 3.8
        q.tocca(1.0 * campana(np.hypot(x - a, y - b) / 2.4), ("monte", "minio", "legno"))
        q.tratto([P(max(0.02, t - l)), (a, b)], 1.0 + 0.5 * cal, "scintilla", 1.6 + 4.6 * cal + r.uniform(-0.6, 0.6), sfila=(0.6, 0))
    for _ in range(26):          # quelle che rimbalzano sulla tavola
        a, s = r.uniform(2, 50), r.choice((-1, 1))
        l = r.uniform(2, 6)
        q.tratto([(a, 92), (a + s * l * 0.6, 91 - l), (a + s * l * 1.2, 91 - l * 0.7)], 1.0, "scintilla", r.uniform(2.4, 5.4), sfila=(0.5, 0.3))
    q.posa(q.tondo(ax, ay, 4.0), "scintilla", 6.0), raggiera(q, ax, ay, 8, 2, 7.4, "scintilla", 6.4, 1.0), q.posa(q.tondo(ax, ay, 2.6), "acciaio", 7.0)


def base(**k):
    u = dict(stizza=1.0, donna=False, mandibola=0, mento=0, lungo=0, guance=0.4, collo=0, buio=2.3, chiaro=8.4, ciglio=0.6, naso=dict(largo=1.0, alto=1.0, punta=1.0, giu=0, gobba=0), occhi=dict(aperti=1.0, obliqui=0.0), ciglia=dict(grosse=3.0, arco=0.6, tono=1.4), labbra=dict(larga=10.5, piene=0.86), maglia_tono=4.4)
    u.update(k)
    return u


def tinte(*q):
    return rampa(*q)


BIANCA = tinte((ASFALTO, 11), (NEUTRO, 7), (NEUTRO, 9), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12), (NEUTRO, 14), (NEUTRO, 15))
NERA = tinte((SISTEMA, 6), (ASFALTO, 1), (ASFALTO, 3), (ASFALTO, 5), (ASFALTO, 8), (ASFALTO, 10), (ASFALTO, 12))
PILOTI = {
    # un ragazzo magro di vent'anni, orecchie in fuori e lentiggini
    "milo": base(stizza=0.0, dietro=milo_dietro, davanti=milo_davanti, mandibola=-1.6, mento=-1.5, lungo=-1.5, collo=-3.5, guance=0.1, rossore=0.9, lentiggini=True, sorriso=1.6, alza=1.4,
                 naso=dict(largo=0.92, alto=0.9, punta=1.25, giu=-1.5, gobba=0), occhi=dict(aperti=1.12, obliqui=0.2), ciglia=dict(grosse=2.8, arco=0.9, tono=2.0, y=-0.8, severe=-0.9), labbra=dict(larga=9.8, piene=0.8),
                 veste=giacca_jeans, scollo="tonda", maglia_tono=4.6,
                 materie=dict(pelle=CHIARA, capelli=ROSSI, iride=rampa((VERDE, 1), (VERDE, 4), (VERDE, 7), (VERDE, 9), (VERDE, 11), (VERDE, 13)), stoffa=rampa((MARE, 0), (MARE, 2), (MARE, 3), (MARE, 5), (MARE, 6), (MARE, 8), (MARE, 10), (MARE, 11)), maglia=BIANCA, filo=ORO, rosso=ROSSO)),
    # trent'anni, meccanica: viso tondo, occhi grandi, sorriso pronto
    "dora": base(stizza=0.35, dietro=dora_dietro, davanti=dora_davanti, donna=True, mandibola=-1.0, mento=-1.5, lungo=-1.2, collo=-5.5, guance=-0.2, rossore=0.7, ciglio=1.0, sorriso=1.8,
                 naso=dict(largo=0.86, alto=0.84, punta=1.0, giu=-1, gobba=0), occhi=dict(aperti=1.16, obliqui=0.9), ciglia=dict(grosse=2.3, arco=1.9, tono=1.4, y=-1.2, severe=-0.8), labbra=dict(larga=9.8, piene=1.22),
                 veste=giacca_jeans, scollo="aperta", maglia_tono=3.0,
                 materie=dict(pelle=DORATA, capelli=BRUNI, iride=rampa((TERRA, 0), (TERRA, 2), (TERRA, 6), (TERRA, 8), (TERRA, 10), (TERRA, 12)), rossetto=ROSSO, stoffa=rampa((CIPRESSO, 0), (CIPRESSO, 2), (CIPRESSO, 4), (CIPRESSO, 6), (CIPRESSO, 8), (CIPRESSO, 9), (CIPRESSO, 10), (CIPRESSO, 12)), maglia=ORO, filo=ORO, rosso=ROSSO)),
    # magra, zigomi alti, sguardo chiaro e lontano
    "luna": base(stizza=0.1, dietro=luna_dietro, davanti=luna_davanti, donna=True, mandibola=-1.8, mento=-2.6, lungo=-0.8, collo=-6, guance=0.3, ciglio=1.4, buio=2.4, rossore=0.8, sorriso=1.4,
                 naso=dict(largo=0.76, alto=0.86, punta=0.9, giu=-0.6, gobba=0), occhi=dict(aperti=1.1, obliqui=1.4), ciglia=dict(grosse=2.0, arco=1.5, tono=1.6, y=-1.2, severe=-1.1), labbra=dict(larga=9.6, piene=1.2), ombretto=True,
                 veste=giacca_pelle, scollo="ampia", maglia_tono=2.0,
                 materie=dict(pelle=CHIARA, capelli=BIONDI, iride=rampa((MARE, 1), (MARE, 4), (MARE, 7), (MARE, 9), (MARE, 11), (MARE, 13)), rossetto=rampa((TERRA, 3), (TERRA, 4), (TERRA, 5), (CIELO, 6), (CIELO, 7), (CIELO, 8), (CIELO, 10)), ombretto=rampa((MARE, 5), (MARE, 7), (MARE, 9), (MARE, 10), (MARE, 12)), fascia=TURCHESE, stoffa=rampa((CIELO, 0), (CIELO, 1), (CIELO, 2), (CIELO, 3), (CIELO, 4), (CIELO, 6), (NUVOLE, 9), (NUVOLE, 12)), maglia=NERA)),
    # quarantenne squadrato, ex militare
    "axel": base(dietro=axel_dietro, davanti=axel_davanti, mandibola=2.6, mento=3.2, lungo=1.5, collo=3.0, guance=0.9, ispida=1.1, eta=0.5, fossetta=True, sorriso=-0.4,
                 naso=dict(largo=1.16, alto=1.08, punta=0.9, giu=0.6, gobba=1.3), occhi=dict(aperti=0.80, obliqui=0.0), ciglia=dict(grosse=3.6, arco=0.0, tono=2.6, y=1.0, severe=0.6), labbra=dict(larga=11.4, piene=0.66),
                 veste=giacca_corsa, scollo="tonda", maglia_tono=4.4, toppa=True,
                 materie=dict(pelle=CHIARA, capelli=BIONDI, iride=rampa((MARE, 1), (MARE, 4), (MARE, 6), (MARE, 8), (MARE, 10), (MARE, 12)), stoffa=rampa((MARE, 0), (MARE, 1), (MARE, 2), (MARE, 3), (MARE, 4), (MARE, 6), (MARE, 8), (MARE, 10)), maglia=BIANCA, riga=BIANCA, toppa=ROSSO, rosso=ROSSO)),
    # campionessa: caschetto, zigomi netti, sopracciglio alzato
    "nina": base(stizza=0.8, dietro=nina_dietro, davanti=nina_davanti, donna=True, mandibola=-1.2, mento=-1.6, lungo=0.4, collo=-5, guance=0.7, buio=2.0, chiaro=8.0, unto=2.2, ciglio=1.6, sorriso=1.0, alza=1.8,
                 naso=dict(largo=1.18, alto=0.86, punta=1.05, giu=-0.4, gobba=0), occhi=dict(aperti=1.04, obliqui=1.7), ciglia=dict(grosse=2.2, arco=1.6, tono=0.8, y=-0.6, severe=0.4), labbra=dict(larga=10.4, piene=1.42), ombretto=True,
                 veste=giacca_corsa, scollo="tonda", maglia_tono=1.8, toppa=True,
                 materie=dict(pelle=SCURA, capelli=NERI, iride=rampa((TERRA, 0), (TERRA, 3), (PAGLIA, 6), (PAGLIA, 8), (PAGLIA, 10), (PAGLIA, 12)), rossetto=rampa((LUCI, 0), (LUCI, 1), (LUCI, 1), (LUCI, 2), (LUCI, 3), (LUCI, 4), (LUCI, 5)), ombretto=rampa((TERRA, 5), (PAGLIA, 5), (PAGLIA, 7), (PAGLIA, 9), (PAGLIA, 11)), stoffa=rampa((PAGLIA, 1), (PAGLIA, 3), (PAGLIA, 5), (PAGLIA, 7), (PAGLIA, 9), (PAGLIA, 10), (PAGLIA, 12), (PAGLIA, 14)), maglia=NERA, riga=BIANCA, toppa=ROSSO, rosso=ROSSO)),
    # brillantina, basette e baffi: si sente già in fotografia
    "rex": base(dietro=rex_dietro, davanti=rex_davanti, mandibola=1.8, mento=2.0, lungo=0.8, collo=2.0, guance=0.7, ispida=0.9, eta=0.3, fossetta=True, sorriso=1.6, alza=2.6, baffi=True,
                naso=dict(largo=1.06, alto=1.12, punta=1.0, giu=0.8, gobba=1.0), occhi=dict(aperti=0.86, obliqui=0.4), ciglia=dict(grosse=3.9, arco=0.9, tono=0.9, y=0.4, severe=0.7), labbra=dict(larga=10.6, piene=0.84),
                veste=giacca_pelle, scollo="tonda", maglia_tono=4.6,
                materie=dict(pelle=DORATA, capelli=NERI, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 4), (TERRA, 6), (TERRA, 8), (TERRA, 10)), stoffa=rampa((SISTEMA, 6), (ASFALTO, 1), (ASFALTO, 3), (ASFALTO, 5), (ASFALTO, 8), (ASFALTO, 11), (CROMO, 9), (CROMO, 12)), maglia=BIANCA, rosso=ROSSO, fumo=rampa((ASFALTO, 11), (ASFALTO, 13), (NEUTRO, 8), (NEUTRO, 9), (NEUTRO, 11)))),
    # cinquant'anni, una ciocca bianca, occhiali da aviatore
    "vega": base(dietro=vega_dietro, davanti=vega_davanti, mandibola=0.8, mento=1.0, lungo=1.6, collo=0.5, guance=1.0, eta=0.8, barba=True, sorriso=0.6,
                 naso=dict(largo=1.0, alto=1.14, punta=0.9, giu=1.0, gobba=1.5), occhi=dict(aperti=0.84, obliqui=0.0), ciglia=dict(grosse=3.4, arco=0.8, tono=1.0, y=0.6, severe=1.0), labbra=dict(larga=10.0, piene=0.84), occhiali=True,
                 veste=giacca_pelle, scollo="lupetto", maglia_tono=1.6,
                 materie=dict(pelle=DORATA, capelli=NERI, iride=rampa((CROMO, 1), (CROMO, 4), (CROMO, 6), (CROMO, 8), (CROMO, 10), (CROMO, 12)), stoffa=rampa((LUCI, 0), (LUCI, 0), (LUCI, 1), (LUCI, 1), (LUCI, 2), (LUCI, 3), (LUCI, 4), (LUCI, 5)), maglia=NERA, lente=rampa((CIELO, 0), (CIELO, 2), (CIELO, 4), (CIELO, 6), (CIELO, 8), (CIELO, 11)))),
    # diciannove anni, schiarito dal sale: in ritardo a scuola, puntuale al semaforo
    "mike": base(stizza=0.3, dietro=mike_dietro, davanti=mike_davanti, mandibola=0.2, mento=0.4, lungo=-0.6, collo=-1.5, guance=0.4, rossore=1.2, fossetta=True, sorriso=2.2, alza=1.6, buio=2.2, chiaro=8.0,
                 naso=dict(largo=0.94, alto=0.92, punta=1.0, giu=-0.8, gobba=0), occhi=dict(aperti=1.0, obliqui=0.5), ciglia=dict(grosse=3.0, arco=0.6, tono=1.4, y=-0.2, severe=-0.3), labbra=dict(larga=10.8, piene=0.92),
                 veste=camicia, scollo="tonda", maglia_tono=4.8, quadro=True,
                 materie=dict(pelle=DORATA, capelli=SCHIARITI, iride=rampa((MARE, 0), (MARE, 4), (SISTEMA, 12), (MARE, 11), (SISTEMA, 10), (MARE, 14)), stoffa=rampa((CIPRESSO, 0), (CIPRESSO, 1), (CIPRESSO, 3), (CIPRESSO, 5), (CIPRESSO, 7), (CIPRESSO, 9), (CIPRESSO, 11)), quadro=rampa((MARE, 0), (MARE, 1), (MARE, 2), (MARE, 3), (MARE, 5), (MARE, 7), (MARE, 9)), maglia=BIANCA, filo=ORO, rosso=ROSSO)),
    # il turno di notte alla pompa: massiccio, baffi corti, calma da vendere
    "butch": base(stizza=0.5, dietro=butch_dietro, davanti=butch_davanti, mandibola=1.4, mento=1.0, lungo=0.4, collo=2.6, guance=-0.2, baffi_corti=True, eta=0.2, buio=2.0, chiaro=7.6, unto=2.0, sorriso=1.2,
                  naso=dict(largo=1.36, alto=0.94, punta=1.12, giu=0, gobba=0), occhi=dict(aperti=0.92, obliqui=0.2), ciglia=dict(grosse=3.4, arco=0.5, tono=0.7, y=0.4, severe=-0.2), labbra=dict(larga=11.4, piene=1.2),
                  labbro=1.5, veste=camicia, scollo="tonda", maglia_tono=4.6, righe=True, nome_cucito="BUTCH", larga=4,
                  materie=dict(pelle=SCURA, capelli=NERI, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 9)), stoffa=rampa((ASFALTO, 3), (ASFALTO, 6), (ASFALTO, 9), (ASFALTO, 11), (NEUTRO, 8), (NEUTRO, 10), (NEUTRO, 12), (NEUTRO, 14)), berretto=rampa((CIPRESSO, 0), (CIPRESSO, 2), (CIPRESSO, 4), (CIPRESSO, 6), (CIPRESSO, 8), (CIPRESSO, 9), (CIPRESSO, 11)), maglia=BIANCA, rosso=ROSSO)),
    # la porta del drive-in: collo da toro, naso rotto due volte, giubbotto della squadra di dieci anni fa
    "biff": base(dietro=biff_dietro, davanti=biff_davanti, calvo=True, mandibola=4.2, mento=3.6, lungo=0.6, collo=7.0, guance=-0.4, ispida=0.9, eta=0.4, fossetta=True, rossore=0.8, sorriso=-0.6,
                 naso=dict(largo=1.42, alto=0.94, punta=0.94, giu=0.4, gobba=2.2), occhi=dict(aperti=0.74, obliqui=-0.4), ciglia=dict(grosse=4.0, arco=0.0, tono=1.6, y=1.4, severe=2.2), labbra=dict(larga=12.4, piene=0.78),
                 veste=giubbotto_squadra, scollo="tonda", maglia_tono=3.0, lettera="P", larga=8,
                 materie=dict(pelle=CHIARA, capelli=ROSSI, iride=rampa((CROMO, 1), (CROMO, 4), (CROMO, 6), (CROMO, 8), (CROMO, 10), (CROMO, 12)), stoffa=rampa((LUCI, 0), (TERRA, 1), (LUCI, 0), (LUCI, 1), (LUCI, 1), (LUCI, 2), (LUCI, 3)), manica=rampa((TERRA, 3), (TERRA, 6), (PAGLIA, 8), (CIELO, 11), (CIELO, 12), (CIELO, 13), (CIELO, 14), (PAGLIA, 15)), lettera=ORO, maglia=NERA, rosso=ROSSO)),
    # trent'anni di aeroplani: camicia bianca, cravatta, regolo e poche parole
    "frank": base(stizza=0.7, dietro=frank_dietro, davanti=frank_davanti, calvo=True, mandibola=0.6, mento=0.6, lungo=1.8, collo=0.6, guance=1.2, eta=1.0, ispida=0.35, sorriso=-0.2,
                  naso=dict(largo=1.02, alto=1.12, punta=1.0, giu=1.4, gobba=0.8), occhi=dict(aperti=0.82, obliqui=-0.5), ciglia=dict(grosse=3.4, arco=0.5, tono=2.0, y=-0.8, severe=0.5), labbra=dict(larga=10.2, piene=0.62), corno=True,
                  veste=camicia, cravatta=True, penne=True,
                  materie=dict(pelle=CHIARA, capelli=GRIGI, iride=rampa((MARE, 1), (MARE, 4), (CROMO, 6), (CROMO, 8), (CROMO, 10), (CROMO, 12)), stoffa=BIANCA, maglia=BIANCA, cravatta=rampa((MARE, 0), (MARE, 1), (MARE, 2), (MARE, 4), (MARE, 6), (MARE, 8), (MARE, 11)), rosso=ROSSO)),
    # secondo anno d'ingegneria: dorme in garage, studia sul parafango
    "andy": base(stizza=0.0, dietro=andy_dietro, davanti=andy_davanti, mandibola=-1.2, mento=-0.8, lungo=-0.4, collo=-3.0, guance=0.0, sorriso=0.9, buio=2.6, chiaro=8.6, rossore=0.5,
                 naso=dict(largo=1.02, alto=0.76, punta=1.0, giu=-0.8, gobba=0), occhi=dict(aperti=0.90, obliqui=1.0), ciglia=dict(grosse=2.9, arco=0.4, tono=0.7, y=0.2, severe=-0.8), labbra=dict(larga=9.8, piene=0.94),
                 veste=felpa, scritta="PACIFIC", maglia_tono=4.0,
                 materie=dict(pelle=DORATA, capelli=NERI, iride=rampa((SISTEMA, 6), (TERRA, 0), (TERRA, 2), (TERRA, 4), (TERRA, 6), (TERRA, 8)), stoffa=rampa((ASFALTO, 4), (ASFALTO, 7), (ASFALTO, 10), (ASFALTO, 12), (NEUTRO, 7), (NEUTRO, 9), (NEUTRO, 11), (NEUTRO, 13)), maglia=rampa((MARE, 0), (MARE, 1), (MARE, 2), (MARE, 3), (MARE, 4), (MARE, 5), (MARE, 6)), rosso=ROSSO)),
    # quarantadue lavanderie a gettone e nessuna fretta, tranne sul dritto
    "william": base(stizza=0.9, dietro=william_dietro, davanti=william_davanti, mandibola=1.0, mento=1.6, lungo=1.8, collo=0.6, guance=1.3, eta=0.35, fossetta=True, baffi_corti="sottili", sorriso=1.4, alza=3.0, unto=1.0,
                    naso=dict(largo=0.90, alto=1.16, punta=0.86, giu=0.6, gobba=1.0), occhi=dict(aperti=0.72, obliqui=0.2), ciglia=dict(grosse=3.2, arco=1.0, tono=1.0, y=0.2, severe=0.5), labbra=dict(larga=10.2, piene=0.74),
                    veste=blazer, maglia_tono=4.0,
                    materie=dict(pelle=CHIARA, capelli=CASTANI, iride=rampa((VERDE, 0), (VERDE, 3), (VERDE, 6), (CIPRESSO, 9), (CIPRESSO, 11), (VERDE, 13)), stoffa=rampa((TERRA, 4), (NEUTRO, 6), (NEUTRO, 8), (NEUTRO, 10), (NUVOLE, 14), (NUVOLE, 15), (PAGLIA, 15), (NEUTRO, 15)), maglia=rampa((MARE, 4), (MARE, 6), (MARE, 8), (MARE, 10), (MARE, 12), (MARE, 14), (NEUTRO, 14)), seta=rampa((LUCI, 0), (LUCI, 0), (LUCI, 1), (LUCI, 1), (LUCI, 2), (LUCI, 3), (LUCI, 4)), rosso=ROSSO)),
    # ---- chi vende l'usato ----
    # settant'anni, un filo di perle e l'automobile di Harold: dolce, ma i conti li ha sempre tenuti lei
    "vedova": base(stizza=0.1, dietro=vedova_dietro, davanti=vedova_davanti, donna=True, trucco=False, orecchio=True, scala=(0.94, 0.93), mandibola=-0.6, mento=-1.4, lungo=-1.6, collo=-4.5, guance=0.5, eta=0.5, rughe=0.85, rossore=1.3, buio=2.6, chiaro=8.8, unto=0.8, sorriso=1.9,
                   naso=dict(largo=0.94, alto=0.92, punta=1.1, giu=0.2, gobba=0.5), occhi=dict(aperti=0.92, obliqui=-1.2), ciglia=dict(grosse=2.0, arco=1.6, tono=1.0, y=-0.6, severe=-1.4), labbra=dict(larga=9.0, piene=0.80),
                   veste=cardigan, maglia_tono=4.6,
                   materie=dict(pelle=PALLIDA, capelli=CANDIDI, iride=rampa((MARE, 1), (MARE, 4), (MARE, 7), (MARE, 9), (MARE, 11), (MARE, 13)), rossetto=rampa((TERRA, 4), (TERRA, 5), (NUVOLE, 7), (NUVOLE, 8), (CIELO, 8), (CIELO, 9), (NUVOLE, 12)), stoffa=rampa((CIELO, 0), (CIELO, 2), (CIELO, 3), (CIELO, 4), (NUVOLE, 6), (NUVOLE, 7), (NUVOLE, 8), (NUVOLE, 10)), maglia=BIANCA, perla=rampa((NEUTRO, 6), (NEUTRO, 8), (NEUTRO, 10), (NEUTRO, 12), (NEUTRO, 13), (NEUTRO, 15)), rosso=ROSSO)),
    # il lotto è suo, l'insegna anche: sorride perfino quando dorme
    "piazzista": base(stizza=0.2, dietro=piazzista_dietro, davanti=piazzista_davanti, orecchio=True, scala=(1.05, 0.99), mandibola=1.0, mento=0.8, lungo=-0.4, paffuto=1.6, collo=3.0, guance=-0.4, rossore=1.1, unto=2.2, eta=0.2, ghigno="oro", alza=1.8, buio=2.2, chiaro=8.7,
                      naso=dict(largo=1.16, alto=1.02, punta=1.25, giu=0.2, gobba=0), occhi=dict(aperti=0.86, obliqui=0.4), ciglia=dict(grosse=3.4, arco=1.2, tono=2.0, y=-0.6, severe=-0.6), labbra=dict(larga=11.6, piene=0.80),
                      veste=completo, tessuto=quadri, disegno=cachemire, cravatta="larga", revers=1.12, fazzoletto=True, larga=6, maglia_tono=4.6, dopo=spilla_al,
                      materie=dict(pelle=RUBIZZA, capelli=RAME, iride=rampa((VERDE, 1), (VERDE, 4), (VERDE, 7), (VERDE, 9), (VERDE, 11), (VERDE, 13)), stoffa=rampa((TERRA, 3), (PAGLIA, 5), (PAGLIA, 7), (PAGLIA, 8), (PAGLIA, 9), (PAGLIA, 10), (PAGLIA, 12), (PAGLIA, 13)), quadro=rampa((LUCI, 0), (LUCI, 1), (TERRA, 5), (TERRA, 6), (TERRA, 7), (TERRA, 8), (TERRA, 9)), filo=rampa((MARE, 4), (MARE, 8), (MARE, 11), (MARE, 13), (MARE, 14), (MARE, 15)), maglia=rampa((TERRA, 5), (CIELO, 8), (CIELO, 10), (NUVOLE, 12), (NUVOLE, 13), (NUVOLE, 14), (NUVOLE, 15), (PAGLIA, 15)), cravatta=rampa((MARE, 0), (CIPRESSO, 5), (CIPRESSO, 7), (CIPRESSO, 8), (CIPRESSO, 9), (CIPRESSO, 11), (CIPRESSO, 12)), fazzoletto=rampa((MARE, 6), (CIPRESSO, 10), (MARE, 11), (MARE, 13), (MARE, 14), (MARE, 15)), rosso=ROSSO)),
    # ventidue anni, la bustina storta, lunedì si parte
    "aviere": base(stizza=0.0, dietro=aviere_dietro, davanti=aviere_davanti, orecchio=True, scala=(0.98, 1.0), mandibola=-0.6, mento=0.2, lungo=-0.6, collo=-2.0, guance=0.2, rossore=0.5, sorriso=0.9, buio=2.4, chiaro=8.4, unto=1.8,
                   naso=dict(largo=1.10, alto=0.94, punta=1.06, giu=-0.4, gobba=0.3), occhi=dict(aperti=1.14, obliqui=0.1), ciglia=dict(grosse=3.3, arco=0.8, tono=0.8, y=-0.2, severe=-1.2), labbra=dict(larga=10.2, piene=1.10),
                   veste=camicia_kaki, scollo="tonda", maglia_tono=4.8, dopo=targa_aviere,
                   materie=dict(pelle=BRONZO, capelli=NERI, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 4), (TERRA, 6), (TERRA, 8), (TERRA, 10)), bustina=rampa((MARE, 0), (MARE, 1), (MARE, 2), (MARE, 3), (MARE, 4), (MARE, 5), (MARE, 6), (MARE, 8)), stoffa=rampa((TERRA, 3), (PAGLIA, 4), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14)), maglia=BIANCA, rosso=ROSSO)),
    # sessant'anni di sole: la tesa di paglia arriva prima di lui
    "contadino": base(stizza=0.4, dietro=contadino_dietro, davanti=contadino_davanti, orecchio=True, scala=(0.98, 0.97), mandibola=-0.6, mento=0.6, lungo=1.6, collo=-1.0, guance=1.7, eta=0.8, rughe=1.6, fronte=False, buio=2.1, chiaro=7.9, unto=1.2, sorriso=1.2, pelo=barba_bianca, rossore=0.8,
                      naso=dict(largo=1.22, alto=1.12, punta=1.2, giu=1.2, gobba=0.9), occhi=dict(aperti=0.72, obliqui=-0.6), ciglia=dict(grosse=3.6, arco=0.7, tono=3.2, y=0.4, severe=-0.4), labbra=dict(larga=10.8, piene=0.58),
                      veste=salopette, scollo="tonda", maglia_tono=4.0, quadro=True,
                      materie=dict(pelle=COTTA, capelli=CANDIDI, iride=rampa((MARE, 1), (MARE, 4), (MARE, 7), (MARE, 10), (MARE, 12), (MARE, 13)), paglia=rampa((TERRA, 2), (PAGLIA, 4), (PAGLIA, 6), (PAGLIA, 8), (PAGLIA, 10), (PAGLIA, 11), (PAGLIA, 12), (PAGLIA, 14)), stoffa=rampa((LUCI, 0), (LUCI, 1), (LUCI, 2), (TERRA, 7), (LUCI, 4), (SISTEMA, 8), (NUVOLE, 12)), quadro=rampa((SISTEMA, 6), (TERRA, 0), (LUCI, 0), (LUCI, 1), (LUCI, 1), (LUCI, 2), (LUCI, 2)), jeans=rampa((MARE, 0), (MARE, 2), (MARE, 4), (MARE, 5), (MARE, 7), (MARE, 8), (MARE, 10), (MARE, 11)), maglia=BIANCA, filo=ORO, rosso=ROSSO)),
    # va a nord, vende tutto, tiene la chitarra
    "studente": base(stizza=0.0, dietro=studente_dietro, davanti=studente_davanti, scala=(0.96, 1.0), mandibola=-1.8, mento=-0.6, lungo=1.4, collo=-3.0, guance=1.0, sorriso=1.3, buio=2.4, chiaro=8.5, rossore=0.5, pelo=barba_rada,
                     naso=dict(largo=0.98, alto=1.12, punta=1.0, giu=1.0, gobba=1.2), occhi=dict(aperti=0.88, obliqui=-1.0), ciglia=dict(grosse=3.4, arco=0.8, tono=1.2, y=0.0, severe=-1.4), labbra=dict(larga=9.8, piene=1.02),
                     veste=tela_ricamata, apre=170, maglia_tono=4.0,
                     materie=dict(pelle=CHIARA, capelli=BRUNI, iride=rampa((TERRA, 0), (TERRA, 2), (TERRA, 5), (TERRA, 7), (TERRA, 8), (TERRA, 10)), stoffa=rampa((MARE, 1), (MARE, 3), (MARE, 5), (MARE, 7), (MARE, 9), (MARE, 10), (MARE, 11), (MARE, 12)), maglia=BIANCA, turchese=TURCHESE, filo=ORO, rosso=ROSSO)),
    # quarant'anni di mani, il nome cucito, la matita dietro l'orecchio
    "meccanico": base(stizza=0.8, dietro=meccanico_dietro, davanti=meccanico_davanti, calvo=True, orecchio=True, scala=(1.03, 1.0), mandibola=1.6, mento=1.0, lungo=0.6, collo=2.4, guance=0.5, eta=0.8, rughe=1.25, ispida=0.8, rossore=1.0, buio=2.1, chiaro=8.0, unto=1.8, sorriso=0.2, baffoni=tricheco,
                      naso=dict(largo=1.26, alto=1.04, punta=1.24, giu=0.2, gobba=0.4), occhi=dict(aperti=0.78, obliqui=-0.6), ciglia=dict(grosse=4.0, arco=0.3, tono=1.8, y=0.6, severe=1.0), labbra=dict(larga=10.6, piene=0.70),
                      veste=tuta, maglia_tono=4.0, larga=4, dopo=nome_walt,
                      materie=dict(pelle=CHIARA, capelli=GRIGI, iride=rampa((CROMO, 1), (CROMO, 4), (CROMO, 6), (CROMO, 8), (CROMO, 10), (CROMO, 12)), stoffa=rampa((VETRO, 1), (VETRO, 3), (VETRO, 5), (VETRO, 6), (VETRO, 7), (VETRO, 8), (VETRO, 10), (VETRO, 11)), maglia=BIANCA, filo=ORO, rosso=ROSSO)),
    # la gru, il cane, le cataste: tutto suo, barba compresa
    "demolitore": base(stizza=0.9, dietro=demolitore_dietro, davanti=bandana_testa, scala=(1.10, 1.03), mandibola=2.4, mento=1.0, lungo=0.0, paffuto=1.4, collo=6.0, guance=-0.6, eta=0.8, rughe=1.5, fronte=False, rossore=1.6, buio=2.2, chiaro=8.0, unto=2.0, sorriso=0.6, pelo=barbone, baffoni=baffoni_grigi,
                       naso=dict(largo=1.40, alto=1.0, punta=1.30, giu=-0.4, gobba=0.6), occhi=dict(aperti=0.76, obliqui=-0.2), ciglia=dict(grosse=4.2, arco=0.4, tono=3.4, y=0.6, severe=1.0), labbra=dict(larga=9.8, piene=0.70),
                       veste=canottiera, maglia_tono=3.0, dopo=tatuaggio,
                       materie=dict(pelle=CHIARA, capelli=GRIGI, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 4), (TERRA, 6), (TERRA, 8), (TERRA, 9)), maglia=BIANCA, inchiostro=rampa((MARE, 1), (MARE, 3), (MARE, 4), (MARE, 6), (MARE, 8)), rosso=ROSSO)),
    # tre multe in un mese: l'auto è del figlio, la decisione no
    "padre": base(stizza=1.0, dietro=padre_dietro, davanti=padre_davanti, calvo=True, orecchio=True, scala=(1.0, 0.98), mandibola=0.4, mento=0.4, lungo=0.4, paffuto=1.0, collo=1.4, guance=0.2, eta=0.45, rughe=0.55, ispida=0.25, buio=2.4, chiaro=8.7, unto=1.6, sorriso=-1.0, rossore=0.7,
                  naso=dict(largo=1.04, alto=0.98, punta=1.12, giu=0.4, gobba=0.2), occhi=dict(aperti=0.86, obliqui=0.0), ciglia=dict(grosse=3.0, arco=0.2, tono=2.6, y=-1.4, severe=1.6), labbra=dict(larga=10.0, piene=0.62), lenti=occhiali_sopracciglio,
                  veste=polo, maglia_tono=4.4,
                  materie=dict(pelle=CHIARA, capelli=CENERE, iride=rampa((MARE, 1), (MARE, 4), (MARE, 6), (MARE, 9), (MARE, 11), (MARE, 13)), stoffa=rampa((CIPRESSO, 2), (VERDE, 4), (VERDE, 6), (VERDE, 7), (VERDE, 8), (VERDE, 9), (VERDE, 10), (VERDE, 11)), maglia=BIANCA, corno=CORNO, rosso=ROSSO)),
    # trentacinque anni, il vetro senza una ditata: vende con un sopracciglio
    "concessionaria": base(stizza=0.7, dietro=concessionaria_dietro, davanti=concessionaria_davanti, donna=True, scala=(0.97, 0.97), mandibola=-1.4, mento=-2.0, lungo=0.0, collo=-5.8, guance=0.6, buio=2.2, chiaro=8.6, unto=2.0, rossore=0.6, ciglio=1.7, sorriso=1.5, alza=2.2,
                           naso=dict(largo=0.92, alto=0.88, punta=0.96, giu=-0.6, gobba=0), occhi=dict(aperti=0.98, obliqui=1.2), ciglia=dict(grosse=2.4, arco=2.2, tono=0.8, y=-1.0, severe=0.0), labbra=dict(larga=10.0, piene=1.30), ombretto=True,
                           veste=tailleur, maglia_tono=4.6,
                           materie=dict(pelle=AMBRATA, capelli=CASTANI, iride=rampa((TERRA, 0), (TERRA, 2), (PAGLIA, 5), (PAGLIA, 7), (PAGLIA, 9), (PAGLIA, 11)), rossetto=rampa((LUCI, 0), (LUCI, 1), (LUCI, 2), (NUVOLE, 9), (CIELO, 9), (CIELO, 10), (NUVOLE, 13)), ombretto=rampa((CIPRESSO, 6), (CIPRESSO, 8), (CIPRESSO, 9), (CIPRESSO, 11), (CIPRESSO, 12)), stoffa=rampa((CIPRESSO, 5), (CIPRESSO, 8), (CIPRESSO, 10), (CIPRESSO, 11), (CIPRESSO, 12), (CIPRESSO, 13), (MARE, 13), (MARE, 14)), bordo=rampa((MARE, 0), (MARE, 1), (MARE, 2), (MARE, 4), (MARE, 6), (MARE, 8)), maglia=BIANCA, rosso=ROSSO)),
    # venticinque anni, tre auto smontate, una madre paziente
    "smanettone": base(stizza=0.0, dietro=smanettone_dietro, davanti=smanettone_davanti, orecchio=True, mandibola=-1.4, mento=-0.4, lungo=-0.2, collo=-3.2, guance=0.2, rossore=1.0, lentiggini=True, ghigno=True, alza=1.2, ispida=0.3, buio=2.5, chiaro=8.7,
                       naso=dict(largo=1.0, alto=0.96, punta=1.3, giu=-1.4, gobba=0), occhi=dict(aperti=1.24, obliqui=0.3), ciglia=dict(grosse=3.4, arco=1.3, tono=1.6, y=-1.6, severe=-1.0), labbra=dict(larga=11.4, piene=0.78),
                       veste=maglietta_unta, maglia_tono=4.6, dopo=scritta_vroom,
                       materie=dict(pelle=CHIARA, capelli=CASTANI, iride=rampa((MARE, 0), (MARE, 4), (MARE, 7), (SISTEMA, 12), (MARE, 12), (MARE, 14)), stoffa=BIANCA, maglia=BIANCA, lente=rampa((VERDE, 1), (VERDE, 3), (VERDE, 5), (VERDE, 7), (VERDE, 9), (VERDE, 11)), rosso=ROSSO)),
    # cinquantacinque anni, papillon sempre annodato a mano: visita anche le automobili
    "dottore": base(stizza=0.5, dietro=dottore_dietro, davanti=dottore_davanti, calvo=True, orecchio=True, scala=(0.98, 1.0), mandibola=0.6, mento=0.8, lungo=0.8, collo=0.4, guance=0.5, eta=0.5, rughe=0.8, buio=2.0, chiaro=7.5, unto=2.0, sorriso=1.0, baffi_corti=True, labbro=1.2,
                    naso=dict(largo=1.30, alto=1.0, punta=1.05, giu=0.6, gobba=0.3), occhi=dict(aperti=0.88, obliqui=-0.4), ciglia=dict(grosse=3.2, arco=0.9, tono=2.4, y=-1.6, severe=-0.4), labbra=dict(larga=10.8, piene=1.12), lenti=occhiali_tondi,
                    veste=completo, tessuto=spina, cravatta="papillon", disegno=pallini, gilet=True, fazzoletto=True, maglia_tono=4.4,
                    materie=dict(pelle=SCURA, capelli=ARGENTO, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 9)), stoffa=rampa((TERRA, 1), (TERRA, 3), (PAGLIA, 4), (TERRA, 6), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12)), gilet=rampa((CIPRESSO, 2), (VERDE, 4), (VERDE, 6), (VERDE, 8), (VERDE, 9), (VERDE, 10)), maglia=rampa((MARE, 4), (MARE, 6), (MARE, 8), (MARE, 10), (MARE, 12), (CROMO, 11), (NEUTRO, 13)), cravatta=rampa((LUCI, 0), (LUCI, 1), (LUCI, 1), (LUCI, 2), (LUCI, 3), (SISTEMA, 7)), corno=CORNO, filo=ORO, fazzoletto=rampa((LUCI, 1), (LUCI, 2), (LUCI, 3), (SISTEMA, 7), (LUCI, 4), (LUCI, 5)), rosso=ROSSO)),
    # trent'anni, la spilla con la mela e il conto scritto su un foglio, con i passaggi
    "maestra": base(stizza=0.3, dietro=maestra_dietro, davanti=maestra_davanti, donna=True, orecchio=True, scala=(0.95, 0.96), mandibola=-1.2, mento=-1.8, lungo=-1.0, collo=-5.4, guance=0.0, buio=2.1, chiaro=8.0, unto=2.0, ciglio=0.8, sorriso=1.9,
                    naso=dict(largo=1.14, alto=0.84, punta=1.1, giu=-0.8, gobba=0), occhi=dict(aperti=1.12, obliqui=0.6), ciglia=dict(grosse=2.4, arco=1.6, tono=0.8, y=-2.4, severe=-0.6), labbra=dict(larga=10.2, piene=1.34), lenti=occhiali_farfalla,
                    veste=scamiciato, maglia_tono=4.8, dopo=spilla_mela,
                    materie=dict(pelle=SCURA, capelli=NERI, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 4), (TERRA, 6), (TERRA, 8), (TERRA, 10)), rossetto=rampa((LUCI, 0), (LUCI, 1), (TERRA, 6), (NUVOLE, 8), (NUVOLE, 9), (NUVOLE, 10), (NUVOLE, 12)), stoffa=rampa((CIPRESSO, 1), (CIPRESSO, 3), (CIPRESSO, 5), (CIPRESSO, 6), (CIPRESSO, 8), (CIPRESSO, 9), (CIPRESSO, 11)), maglia=rampa((LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14), (NEUTRO, 13), (NEUTRO, 14), (NEUTRO, 15)), rosso=ROSSO)),
    # ---- i sei rivali nuovi ----
    # il commesso del ferramenta: la prima corsa per tutti e due, lui e l'auto
    "dick": base(stizza=0.0, dietro=dick_dietro, davanti=dick_davanti, orecchio=True, scala=(0.97, 0.96), mandibola=-0.6, mento=-1.0, lungo=-1.8, paffuto=1.3, collo=-2.4, guance=-0.6, rossore=1.0, buio=2.9, chiaro=8.9, sorriso=0.7,
                 naso=dict(largo=0.98, alto=0.84, punta=1.25, giu=-1.4, gobba=0), occhi=dict(aperti=1.10, obliqui=-0.7), ciglia=dict(grosse=2.7, arco=0.9, tono=2.0, y=-1.2, severe=-1.9), labbra=dict(larga=9.0, piene=0.98),
                 veste=grembiule, dopo=scritte_dick, maglia_tono=4.0, larga=-3,
                 materie=dict(pelle=CHIARA, capelli=NOCCIOLA, iride=rampa((TERRA, 0), (TERRA, 3), (PAGLIA, 5), (PAGLIA, 6), (PAGLIA, 8), (PAGLIA, 10)), stoffa=BIANCA, maglia=BIANCA, quadro=rampa((MARE, 1), (MARE, 3), (MARE, 4), (MARE, 5), (MARE, 7), (MARE, 8), (MARE, 10)), tela=rampa((TERRA, 3), (PAGLIA, 4), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13)), rosso=ROSSO)),
    # sergente in licenza: il basco a posto, la paga in tasca
    "john": base(dietro=john_dietro, davanti=john_davanti, orecchio=True, scala=(1.05, 1.0), mandibola=3.0, mento=2.6, lungo=1.0, collo=3.6, guance=0.8, ispida=0.5, eta=0.2, fossetta=True, sorriso=1.8, alza=2.0, buio=2.0, chiaro=8.0, unto=1.8,
                 naso=dict(largo=1.22, alto=1.02, punta=0.96, giu=0.4, gobba=0.9), occhi=dict(aperti=0.80, obliqui=0.6), ciglia=dict(grosse=4.0, arco=0.4, tono=0.7, y=0.8, severe=1.0), labbra=dict(larga=11.4, piene=1.0),
                 veste=completo, cravatta="sottile", maglia_tono=4.0, larga=5, dopo=decorazioni,
                 materie=dict(pelle=BRONZO, capelli=NERI, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 9)), basco=rampa((CIPRESSO, 1), (VERDE, 3), (VERDE, 4), (VERDE, 5), (VERDE, 6), (VERDE, 7), (VERDE, 8), (VERDE, 10)), stoffa=rampa((CIPRESSO, 0), (CIPRESSO, 2), (VERDE, 3), (VERDE, 4), (VERDE, 5), (VERDE, 6), (VERDE, 7), (VERDE, 9)), maglia=rampa((PAGLIA, 4), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14)), cravatta=NERO, turchino=rampa((MARE, 1), (MARE, 3), (MARE, 5), (MARE, 7), (MARE, 9)), rosso=ROSSO)),
    # l'aeroporto, da quando le eliche erano di legno
    "clyde": base(stizza=0.6, dietro=clyde_dietro, davanti=clyde_davanti, orecchio=True, scala=(0.99, 1.0), mandibola=0.8, mento=2.0, lungo=1.6, collo=1.4, guance=1.7, eta=0.6, rughe=1.1, fronte=False, ispida=0.7, fossetta=True, rossore=0.9, sorriso=1.7, alza=1.4, buio=2.1, chiaro=8.0, unto=1.6,
                  naso=dict(largo=1.10, alto=1.20, punta=1.05, giu=1.0, gobba=2.4), occhi=dict(aperti=0.70, obliqui=0.2), ciglia=dict(grosse=3.6, arco=0.9, tono=2.0, y=0.2, severe=0.2), labbra=dict(larga=11.0, piene=0.66),
                  veste=montone, scollo="tonda", maglia_tono=4.0, larga=3,
                  materie=dict(pelle=COTTA, capelli=GRIGI, iride=rampa((VERDE, 1), (VERDE, 4), (VERDE, 7), (VERDE, 9), (VERDE, 11), (VERDE, 13)), berretto=rampa((TERRA, 2), (PAGLIA, 3), (PAGLIA, 5), (PAGLIA, 7), (PAGLIA, 8), (PAGLIA, 9), (PAGLIA, 11)), stoffa=rampa((TERRA, 0), (TERRA, 1), (TERRA, 2), (TERRA, 3), (TERRA, 5), (TERRA, 6), (TERRA, 8), (TERRA, 10)), lana=rampa((PAGLIA, 4), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14), (NEUTRO, 13), (NEUTRO, 15)), maglia=BIANCA, rosso=ROSSO)),
    # il contabile: non ha fretta, ha ragione
    "robert": base(stizza=0.4, dietro=robert_dietro, davanti=robert_davanti, calvo=True, orecchio=True, scala=(0.92, 1.0), mandibola=-1.6, mento=-1.0, lungo=2.0, collo=-3.2, guance=1.5, eta=0.45, rughe=0.45, ispida=0.3, buio=2.4, chiaro=8.7, unto=1.0, sorriso=-0.4,
                   naso=dict(largo=0.86, alto=1.10, punta=0.84, giu=1.4, gobba=0.6), occhi=dict(aperti=0.84, obliqui=0.0), ciglia=dict(grosse=2.6, arco=0.2, tono=1.2, y=-2.2, severe=0.2), labbra=dict(larga=8.6, piene=0.54), lenti=occhiali_quadrati,
                   veste=completo, tessuto=gessato, cravatta="sottile", revers=0.86, maglia_tono=4.8, dopo=penna_robert,
                   materie=dict(pelle=PALLIDA, capelli=NERI, iride=rampa((CROMO, 1), (CROMO, 4), (CROMO, 6), (CROMO, 8), (CROMO, 10), (CROMO, 12)), stoffa=rampa((CROMO, 1), (CROMO, 3), (CROMO, 4), (CROMO, 5), (CROMO, 6), (CROMO, 7), (CROMO, 8), (CROMO, 9)), maglia=BIANCA, cravatta=NERO, rosso=ROSSO)),
    # la stazione chiude alle dieci, i due scarichi aprono alle dieci e un minuto
    "chris": base(stizza=0.3, dietro=chris_dietro, davanti=chris_davanti, scala=(1.0, 0.99), mandibola=0.6, mento=0.6, lungo=0.0, collo=-0.6, guance=0.1, rossore=0.7, ispida=0.6, fossetta=True, ghigno=True, alza=1.0, buio=2.2, chiaro=8.2, unto=1.8,
                  naso=dict(largo=1.08, alto=0.98, punta=1.06, giu=-0.4, gobba=0.3), occhi=dict(aperti=0.94, obliqui=0.4), ciglia=dict(grosse=3.8, arco=0.9, tono=1.0, y=-0.2, severe=-0.4), labbra=dict(larga=12.2, piene=0.94),
                  veste=divisa_chris, maglia_tono=4.4, dopo=nome_chris,
                  materie=dict(pelle=DORATA, capelli=BRUNI, iride=rampa((TERRA, 0), (TERRA, 3), (PAGLIA, 5), (PAGLIA, 7), (PAGLIA, 9), (PAGLIA, 11)), stoffa=rampa((TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 8), (TERRA, 9), (TERRA, 10), (TERRA, 11), (TERRA, 13)), panno=rampa((MARE, 2), (MARE, 5), (MARE, 7), (MARE, 9), (MARE, 10), (MARE, 12), (MARE, 13)), maglia=BIANCA, rosso=ROSSO)),
    # l'ereditiera: ha tutto, è veloce, è sua, e per ora basta
    "jill": base(stizza=0.8, dietro=jill_dietro, davanti=jill_davanti, donna=True, scala=(0.96, 0.96), mandibola=-1.8, mento=-2.2, lungo=0.4, collo=-6, guance=0.6, buio=3.2, chiaro=9.0, rossore=0.4, ciglio=0.4, sorriso=-0.8, alza=2.4, sguardo=(2.3, 0.7),
                 naso=dict(largo=0.76, alto=0.90, punta=0.86, giu=-1.0, gobba=0), occhi=dict(aperti=0.98, obliqui=0.6), ciglia=dict(grosse=2.0, arco=2.4, tono=2.0, y=-3.4, severe=-0.2), labbra=dict(larga=9.0, piene=1.24), ombretto=True, lenti=occhiali_diva,
                 veste=soprabito, maglia_tono=4.6,
                 materie=dict(pelle=PALLIDA, capelli=PLATINO, iride=rampa((MARE, 1), (MARE, 4), (MARE, 7), (MARE, 9), (MARE, 11), (MARE, 13)), rossetto=ROSSO, ombretto=rampa((TERRA, 7), (LUCI, 10), (LUCI, 11), (LUCI, 12), (NUVOLE, 14)), lente=rampa((CIELO, 0), (CIELO, 1), (CIELO, 3), (CIELO, 5), (NUVOLE, 7), (NUVOLE, 9), (NUVOLE, 12), (NUVOLE, 14)), seta=rampa((LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14), (NEUTRO, 13), (NEUTRO, 14), (NEUTRO, 15)), stampa=rampa((TERRA, 6), (TERRA, 7), (LUCI, 4), (SISTEMA, 8), (CIELO, 11), (CIELO, 12)), orlo=rampa((MARE, 1), (MARE, 3), (CIPRESSO, 7), (CIPRESSO, 9), (CIPRESSO, 10), (CIPRESSO, 12)), stoffa=rampa((SISTEMA, 6), (ASFALTO, 0), (ASFALTO, 2), (ASFALTO, 4), (ASFALTO, 6), (ASFALTO, 8), (ASFALTO, 11)), maglia=BIANCA, rosso=ROSSO)),
    # ---- i sei della terza ondata ----
    # il carrozziere: sotto la vernice c'è piombo, sotto il piombo c'è lui
    "ralph": base(stizza=0.6, dietro=ralph_dietro, davanti=ralph_davanti, orecchio=True, scala=(1.09, 1.0), mandibola=2.6, mento=1.0, lungo=-0.4, paffuto=1.7, collo=5.0, guance=-0.4, eta=0.9, rughe=1.5, fronte=False, ispida=0.5, rossore=0.5, buio=2.0, chiaro=8.0, unto=1.9, sorriso=0.6, baffoni=ferro_di_cavallo,
                  naso=dict(largo=1.36, alto=1.0, punta=1.22, giu=0.2, gobba=0.7), occhi=dict(aperti=0.80, obliqui=-0.3), ciglia=dict(grosse=4.2, arco=0.5, tono=2.2, y=0.6, severe=0.4), labbra=dict(larga=10.4, piene=0.92),
                  veste=tuta_ralph, maglia_tono=3.4, larga=6,
                  materie=dict(pelle=MIELE, capelli=GRIGI, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 9)), tela=rampa((TERRA, 5), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14), (NEUTRO, 13), (NEUTRO, 15)), stoffa=rampa((CIPRESSO, 1), (MARE, 2), (MARE, 4), (MARE, 5), (MARE, 6), (MARE, 7), (MARE, 8), (MARE, 9)), maglia=BIANCA, gomma=NERA, feltro=rampa((TERRA, 5), (TERRA, 7), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14)), filtro=rampa((ASFALTO, 8), (ASFALTO, 11), (NEUTRO, 8), (NEUTRO, 9), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12)), legno=rampa((TERRA, 1), (TERRA, 3), (PAGLIA, 5), (PAGLIA, 7), (LUCI, 8), (PAGLIA, 11), (PAGLIA, 13)), turchese=TURCHESE, rosso=ROSSO)),
    # il barbiere del centro: capelli a posto e gas a fondo
    "eddie": base(stizza=0.7, dietro=eddie_dietro, davanti=eddie_davanti, orecchio=True, scala=(0.93, 0.99), mandibola=-0.6, mento=0.4, lungo=1.0, collo=-2.2, guance=1.3, eta=0.35, ispida=0.7, buio=2.2, chiaro=8.6, unto=1.6, sorriso=2.2, alza=1.8, baffoni=baffetti,
                  naso=dict(largo=0.92, alto=1.14, punta=0.92, giu=0.6, gobba=1.0), occhi=dict(aperti=0.84, obliqui=0.4), ciglia=dict(grosse=3.7, arco=0.7, tono=0.8, y=-0.2, severe=0.0), labbra=dict(larga=9.8, piene=0.74),
                  veste=giacca_barbiere, maglia_tono=4.4,
                  materie=dict(pelle=AMBRATA, capelli=NERI, iride=rampa((TERRA, 0), (TERRA, 2), (PAGLIA, 4), (PAGLIA, 6), (PAGLIA, 8), (PAGLIA, 9)), stoffa=rampa((ASFALTO, 11), (NEUTRO, 7), (NEUTRO, 8), (NEUTRO, 9), (NEUTRO, 10), (CROMO, 11), (CROMO, 12), (NEUTRO, 15)), maglia=BIANCA, bordo=rampa((MARE, 3), (MARE, 6), (CIPRESSO, 10), (CIPRESSO, 11), (MARE, 11), (MARE, 13)), corno=CORNO, rosso=ROSSO)),
    # il venditore di piscine: due quadricorpi, uno per gamba
    "bill": base(stizza=0.1, dietro=bill_dietro, davanti=bill_davanti, calvo=True, orecchio=True, scala=(1.06, 0.98), mandibola=1.6, mento=1.0, lungo=-0.4, paffuto=1.6, collo=3.2, guance=-0.4, eta=0.8, rughe=1.5, fronte=False, rossore=0.8, ghigno=True, alza=1.2, buio=2.3, chiaro=7.6, unto=1.9, pelo=segno_occhiali,
                 naso=dict(largo=1.14, alto=1.02, punta=1.2, giu=-0.4, gobba=0.2), occhi=dict(aperti=0.86, obliqui=0.1), ciglia=dict(grosse=2.8, arco=1.0, tono=2.6, y=-0.6, severe=-0.6), labbra=dict(larga=12.0, piene=0.76),
                 veste=hawaiana, maglia_tono=4.4, larga=2,
                 materie=dict(pelle=SCOTTATA, capelli=SABBIA, iride=rampa((MARE, 1), (MARE, 4), (MARE, 7), (MARE, 10), (MARE, 12), (MARE, 13)), stoffa=rampa((MARE, 0), (MARE, 1), (MARE, 3), (MARE, 4), (MARE, 5), (MARE, 6), (MARE, 7), (MARE, 9)), foglia=rampa((CIPRESSO, 4), (CIPRESSO, 6), (CIPRESSO, 8), (VERDE, 8), (VERDE, 9), (VERDE, 10), (VERDE, 11)), fiore=rampa((TERRA, 5), (NUVOLE, 9), (CIELO, 11), (CIELO, 13), (CIELO, 14), (PAGLIA, 13), (PAGLIA, 14), (PAGLIA, 15)), lente=rampa((MARE, 0), (MARE, 2), (MARE, 4), (MARE, 7), (MARE, 10), (MARE, 12), (MARE, 13)), corno=CORNO, maglia=BIANCA, rosso=ROSSO)),
    # Charlotte del deposito: ridi pure, ridevano tutti, fino al verde
    "charlie": base(stizza=0.6, dietro=charlie_dietro, davanti=charlie_davanti, donna=True, trucco=False, orecchio=True, scala=(1.02, 0.97), mandibola=3.6, mento=2.6, lungo=-0.4, paffuto=1.2, collo=0.4, guance=0.2, eta=1.0, rughe=1.6, fronte=False, rossore=0.7, buio=2.3, chiaro=8.5, unto=1.4, sorriso=2.6, alza=1.6, ciglio=0.2,
                    naso=dict(largo=1.12, alto=0.98, punta=1.08, giu=-0.2, gobba=0.6), occhi=dict(aperti=1.02, obliqui=-0.4), ciglia=dict(grosse=3.0, arco=0.6, tono=3.4, y=-2.6, severe=0.0), labbra=dict(larga=10.6, piene=0.96), labbro=-0.6, lenti=occhiali_spessi,
                    veste=tuta_charlie, maglia_tono=3.4, larga=2, dopo=nome_charlie,
                    materie=dict(pelle=CHIARA, capelli=GRIGI, iride=rampa((VERDE, 1), (VERDE, 4), (VERDE, 7), (VERDE, 9), (VERDE, 11), (VERDE, 13)), berretto=rampa((MARE, 0), (MARE, 1), (MARE, 2), (MARE, 3), (MARE, 4), (MARE, 5), (MARE, 7), (MARE, 8)), stoffa=rampa((ASFALTO, 7), (ASFALTO, 10), (ASFALTO, 12), (NEUTRO, 7), (ASFALTO, 13), (NEUTRO, 8), (NEUTRO, 9), (NEUTRO, 10)), maglia=ORO, gomma=NERA, montatura=rampa((MARE, 1), (MARE, 4), (MARE, 6), (MARE, 8), (MARE, 10), (MARE, 12), (MARE, 13)), rosso=ROSSO)),
    # il figlio del concessionario: non toccare, ha la cera fresca
    "lawrence": base(stizza=0.8, dietro=lawrence_dietro, davanti=lawrence_davanti, orecchio=True, scala=(0.96, 0.98), mandibola=0.6, mento=0.6, lungo=0.0, collo=-1.6, guance=0.5, rossore=0.7, fossetta=True, buio=2.8, chiaro=8.9, unto=1.0, sorriso=3.0, labbro=-0.6, alza=2.2, sguardo=(1.2, 0.5),
                     naso=dict(largo=0.84, alto=0.98, punta=0.84, giu=-0.8, gobba=0), occhi=dict(aperti=0.90, obliqui=0.2), ciglia=dict(grosse=3.4, arco=0.8, tono=0.8, y=-1.0, severe=0.4), labbra=dict(larga=9.4, piene=0.98),
                     veste=maglione_tennis, maglia_tono=4.4, larga=-2,
                     materie=dict(pelle=ROSEA, capelli=FRASSINO, iride=rampa((MARE, 1), (MARE, 4), (MARE, 6), (MARE, 9), (MARE, 11), (MARE, 13)), stoffa=rampa((ASFALTO, 12), (NEUTRO, 8), (NEUTRO, 9), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12), (NEUTRO, 13), (NEUTRO, 15)), maglia=rampa((MARE, 6), (MARE, 8), (MARE, 10), (MARE, 11), (MARE, 12), (CROMO, 11), (NEUTRO, 13)), blu=rampa((ASFALTO, 0), (MARE, 1), (MARE, 2), (MARE, 3), (MARE, 4), (MARE, 6)), daino=rampa((TERRA, 6), (PAGLIA, 6), (LUCI, 7), (LUCI, 8), (CIELO, 12), (CIELO, 13), (PAGLIA, 13), (PAGLIA, 14)), rosso=ROSSO)),
    # la voce di mezzanotte: parla piano, il resto lo fa il volume
    "johnny": base(stizza=0.4, dietro=johnny_dietro, davanti=johnny_davanti, orecchio=True, scala=(0.98, 0.95), mandibola=0.4, mento=0.4, lungo=0.2, collo=-0.4, guance=0.8, buio=1.9, chiaro=7.6, unto=2.2, sorriso=2.8, alza=2.4, pelo=pizzetto,
                   naso=dict(largo=1.30, alto=0.92, punta=1.0, giu=-0.2, gobba=0.1), occhi=dict(aperti=0.94, obliqui=0.3), ciglia=dict(grosse=3.2, arco=1.3, tono=0.8, y=-0.8, severe=-0.2), labbra=dict(larga=11.2, piene=1.24), labbro=1.2,
                   veste=completo_johnny, cravatta="sottile", revers=0.80, maglia_tono=4.8, dopo=microfono,
                   materie=dict(pelle=SCURA, capelli=NERI, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 9)), stoffa=rampa((CIPRESSO, 1), (MARE, 1), (MARE, 3), (MARE, 5), (MARE, 7), (MARE, 9), (MARE, 11), (MARE, 13)), riflesso=rampa((CIELO, 0), (CIELO, 1), (CIELO, 2), (CIELO, 4), (NUVOLE, 5), (NUVOLE, 7), (NUVOLE, 8), (NUVOLE, 11)), maglia=BIANCA, cravatta=rampa((LUCI, 0), (LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 3), (LUCI, 5)), rosso=ROSSO)),
    # ---- i sei della quarta ondata ----
    # distillatore in pensione, dice lui: la strada di notte la sa a fari spenti
    "jeb": base(stizza=0.4, dietro=jeb_dietro, davanti=jeb_davanti, scala=(1.0, 0.98), mandibola=0.4, mento=0.6, lungo=1.0, collo=0.6, guance=1.7, eta=0.9, rughe=1.4, fronte=False, rossore=1.4, buio=2.1, chiaro=7.9, unto=1.6, sorriso=1.4, pelo=barbone,
                naso=dict(largo=1.16, alto=1.10, punta=1.34, giu=0.6, gobba=1.2), occhi=dict(aperti=0.74, obliqui=-0.2), ciglia=dict(grosse=4.2, arco=0.7, tono=3.0, y=0.4, severe=0.0), labbra=dict(larga=10.6, piene=0.78),
                veste=tuta_jeb, larga=1,
                materie=dict(pelle=RUBIZZA, capelli=rampa((TERRA, 2), (TERRA, 4), (TERRA, 6), (TERRA, 8), (TERRA, 9), (LUCI, 7), (LUCI, 10), (LUCI, 12), (LUCI, 14)), iride=rampa((MARE, 1), (MARE, 4), (MARE, 7), (MARE, 10), (MARE, 12), (MARE, 13)), feltro=rampa((TERRA, 0), (TERRA, 1), (TERRA, 2), (TERRA, 3), (PAGLIA, 4), (TERRA, 6), (PAGLIA, 6), (LUCI, 7)), stoffa=rampa((TERRA, 1), (LUCI, 0), (LUCI, 1), (TERRA, 6), (LUCI, 2), (TERRA, 8), (LUCI, 4), (SISTEMA, 8)), maglia=BIANCA, jeans=rampa((MARE, 0), (MARE, 1), (MARE, 3), (MARE, 4), (MARE, 6), (MARE, 7), (MARE, 9), (MARE, 10)), filo=ORO, rosso=ROSSO)),
    # l'assicuratore: sorride prima lui, così non si sbaglia
    "tom": base(stizza=0.1, dietro=tom_dietro, davanti=tom_davanti, orecchio=True, scala=(1.05, 0.96), mandibola=1.0, mento=0.4, lungo=-0.8, paffuto=1.5, collo=1.8, guance=-0.3, rossore=1.2, eta=0.4, rughe=0.5, fronte=False, buio=2.6, chiaro=8.8, unto=1.4, sorriso=2.6, alza=2.0, fossetta=True,
                naso=dict(largo=1.04, alto=0.90, punta=1.22, giu=-0.6, gobba=0), occhi=dict(aperti=1.02, obliqui=-0.3), ciglia=dict(grosse=3.0, arco=1.3, tono=1.6, y=-1.0, severe=-1.4), labbra=dict(larga=11.6, piene=0.80),
                veste=completo, tessuto=principe, cravatta="larga", disegno=ombrelli, revers=0.92, maglia_tono=5.0, dopo=penne_tom,
                materie=dict(pelle=ROSEA, capelli=BRUNI, iride=rampa((TERRA, 0), (TERRA, 3), (PAGLIA, 4), (PAGLIA, 6), (PAGLIA, 8), (PAGLIA, 10)), feltro=rampa((CROMO, 1), (CROMO, 3), (CROMO, 5), (CROMO, 6), (CROMO, 7), (CROMO, 8), (CROMO, 10), (CROMO, 11)), nastro=NERA, stoffa=rampa((TERRA, 2), (TERRA, 4), (PAGLIA, 4), (PAGLIA, 6), (LUCI, 7), (LUCI, 8), (LUCI, 11), (LUCI, 13)), maglia=BIANCA, cravatta=rampa((LUCI, 0), (LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 3), (LUCI, 5)), rosso=ROSSO)),
    # il tappezziere: misura due volte, cuce una, corre quando ha finito
    "juan": base(stizza=0.5, dietro=juan_dietro, davanti=juan_davanti, orecchio=True, scala=(1.0, 0.98), mandibola=1.6, mento=1.2, lungo=0.4, collo=1.0, guance=0.6, eta=0.5, rughe=0.6, fronte=False, ispida=0.6, buio=2.1, chiaro=8.0, unto=1.6, sorriso=1.8, alza=1.4, baffoni=baffi_juan,
                 naso=dict(largo=1.10, alto=1.06, punta=1.04, giu=0.4, gobba=1.0), occhi=dict(aperti=0.88, obliqui=-0.1), ciglia=dict(grosse=4.0, arco=0.9, tono=0.8, y=-0.2, severe=-0.4), labbra=dict(larga=10.8, piene=0.90),
                 veste=gilet_juan, larga=2, maglia_tono=4.6,
                 materie=dict(pelle=MIELE, capelli=NERI, grigi=GRIGI, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 9)), stoffa=BIANCA, maglia=BIANCA, panno=rampa((CIPRESSO, 0), (CIPRESSO, 2), (CIPRESSO, 3), (CIPRESSO, 5), (CIPRESSO, 6), (CIPRESSO, 7), (CIPRESSO, 9), (CIPRESSO, 10)), celeste=rampa((MARE, 4), (MARE, 7), (MARE, 9), (MARE, 11), (MARE, 12), (MARE, 13), (MARE, 14)), rosso=ROSSO)),
    # la bibliotecaria: silenzio in sala, rumore fuori
    "phyllis": base(stizza=0.7, dietro=phyllis_dietro, davanti=phyllis_davanti, donna=True, orecchio=True, scala=(0.98, 0.97), mandibola=-0.4, mento=-0.8, lungo=0.0, collo=-4.0, guance=0.7, eta=0.7, rughe=0.7, fronte=False, buio=1.9, chiaro=7.7, unto=1.6, sorriso=1.4, alza=2.0, ciglio=0.4,
                    naso=dict(largo=1.10, alto=0.94, punta=0.98, giu=-0.4, gobba=0), occhi=dict(aperti=1.02, obliqui=0.3), ciglia=dict(grosse=2.4, arco=2.0, tono=1.6, y=-2.4, severe=-0.3), labbra=dict(larga=10.2, piene=1.20), lenti=mezze_lenti,
                    veste=golfino, larga=-6, maglia_tono=4.6, dopo=timbro_phyllis,
                    materie=dict(pelle=SCURA, capelli=GRIGI, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 9)), rossetto=rampa((TERRA, 1), (LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 3), (LUCI, 4), (LUCI, 5)), stoffa=rampa((TERRA, 2), (TERRA, 4), (PAGLIA, 5), (PAGLIA, 6), (PAGLIA, 7), (PAGLIA, 9), (PAGLIA, 11), (PAGLIA, 13)), maglia=BIANCA, rosso=ROSSO)),
    # la hostess: a terra ci mette tredici secondi e mezzo, in aria le tocca aspettare
    "patty": base(stizza=0.5, dietro=patty_dietro, davanti=patty_davanti, donna=True, scala=(0.96, 0.98), mandibola=-1.0, mento=-1.4, lungo=0.0, collo=-5.4, guance=0.4, rossore=0.7, lentiggini=True, buio=3.0, chiaro=9.0, sorriso=2.4, alza=1.6, ciglio=0.4,
                  naso=dict(largo=0.82, alto=0.86, punta=1.04, giu=-1.4, gobba=0), occhi=dict(aperti=1.10, obliqui=0.5), ciglia=dict(grosse=2.2, arco=1.8, tono=1.6, y=-2.6, severe=-0.4), labbra=dict(larga=10.2, piene=1.14), ombretto=True,
                  veste=divisa_patty, larga=-8, maglia_tono=4.6, dopo=ali_patty,
                  materie=dict(pelle=CHIARA, capelli=RAME, iride=rampa((VERDE, 1), (VERDE, 4), (VERDE, 7), (VERDE, 9), (VERDE, 11), (VERDE, 13)), rossetto=rampa((TERRA, 4), (LUCI, 1), (LUCI, 2), (LUCI, 3), (LUCI, 4), (LUCI, 5), (SISTEMA, 8)), ombretto=rampa((MARE, 5), (MARE, 7), (MARE, 9), (MARE, 11), (MARE, 12)), stoffa=rampa((TERRA, 4), (TERRA, 6), (TERRA, 8), (LUCI, 4), (LUCI, 5), (CIELO, 11), (CIELO, 12), (CIELO, 13)), seta=rampa((MARE, 2), (MARE, 4), (MARE, 6), (SISTEMA, 12), (MARE, 9), (SISTEMA, 10), (MARE, 12), (MARE, 13)), maglia=BIANCA, rosso=ROSSO)),
    # il magazzino della base: tutto quello che esce ha una firma, e un tempo
    "sarge": base(stizza=0.9, dietro=sarge_dietro, davanti=sarge_davanti, orecchio=True, scala=(1.0, 0.97), mandibola=1.0, mento=0.6, lungo=0.0, collo=-0.8, guance=1.2, eta=0.9, rughe=1.2, fronte=False, buio=2.2, chiaro=8.3, unto=1.2, sorriso=-0.4, alza=2.0,
                  naso=dict(largo=0.98, alto=1.02, punta=0.96, giu=0.2, gobba=0.8), occhi=dict(aperti=0.82, obliqui=0.3), ciglia=dict(grosse=2.8, arco=0.7, tono=3.0, y=-0.2, severe=1.0), labbra=dict(larga=9.8, piene=0.84), lenti=occhiali_tondi,
                  veste=fatica_sarge, larga=1, maglia_tono=4.4, dopo=cronometro,
                  materie=dict(pelle=AMBRATA, capelli=ARGENTO, iride=rampa((CROMO, 1), (CROMO, 4), (CROMO, 6), (CROMO, 8), (CROMO, 10), (CROMO, 12)), berretto=rampa((CIPRESSO, 0), (VERDE, 1), (VERDE, 2), (VERDE, 3), (VERDE, 4), (VERDE, 5), (VERDE, 6), (VERDE, 8)), stoffa=rampa((CIPRESSO, 0), (VERDE, 1), (VERDE, 2), (VERDE, 3), (VERDE, 4), (VERDE, 5), (VERDE, 6), (VERDE, 8)), maglia=BIANCA, rosso=ROSSO)),
    # il meccanico dei trapianti: apre tutto quello che è degli altri, il suo cofano no
    "wally": base(stizza=0.5, dietro=wally_dietro, davanti=wally_davanti, orecchio=True, scala=(1.07, 0.95), mandibola=1.8, mento=0.8, lungo=-0.6, paffuto=1.7, collo=3.0, guance=-0.2, rossore=1.6, eta=0.7, rughe=0.8, fronte=False, ispida=1.7, buio=2.3, chiaro=8.2, unto=2.0, sorriso=2.4, alza=2.8,
                  naso=dict(largo=1.22, alto=0.98, punta=1.40, giu=0.2, gobba=0.6), occhi=dict(aperti=0.88, obliqui=-0.3), ciglia=dict(grosse=4.4, arco=1.0, tono=2.2, y=-0.4, severe=-0.8), labbra=dict(larga=11.6, piene=0.82),
                  baffoni=baffi_wally, veste=tuta, larga=5, maglia_tono=4.0, dopo=moneta_wally,
                  materie=dict(pelle=RUBIZZA, capelli=GRIGI, iride=rampa((MARE, 1), (MARE, 3), (MARE, 5), (MARE, 7), (MARE, 9), (MARE, 11)), tela=BIANCA, righino=rampa((MARE, 0), (MARE, 1), (MARE, 2), (MARE, 3), (MARE, 5), (MARE, 6), (MARE, 7), (MARE, 9)), lente=rampa((CIPRESSO, 0), (CIPRESSO, 2), (VERDE, 3), (VERDE, 5), (VERDE, 7), (VERDE, 10), (VERDE, 13)),
                               stoffa=rampa((MARE, 0), (MARE, 1), (MARE, 2), (MARE, 4), (MARE, 5), (MARE, 6), (MARE, 8), (MARE, 9)), maglia=BIANCA, filo=ORO, rosso=ROSSO)),
    # la cassiera del cinema all'aperto: strappa il biglietto, poi strappa e basta
    "erica": base(stizza=0.7, dietro=erica_dietro, davanti=erica_davanti, donna=True, scala=(0.95, 0.98), mandibola=-1.4, mento=-1.8, lungo=-0.4, collo=-5.6, guance=0.3, rossore=1.0, lentiggini=True, buio=2.6, chiaro=8.8, sorriso=1.6, alza=2.6, ciglio=1.0,
                  naso=dict(largo=0.80, alto=0.82, punta=1.0, giu=-1.6, gobba=0), occhi=dict(aperti=1.14, obliqui=1.0), ciglia=dict(grosse=2.8, arco=1.4, tono=1.0, y=-1.0, severe=0.2), labbra=dict(larga=9.8, piene=1.18),
                  veste=giacca_maschera, larga=-6, maglia_tono=4.6,
                  materie=dict(pelle=MIELE, capelli=CASTANI, iride=rampa((VERDE, 0), (VERDE, 3), (VERDE, 6), (VERDE, 8), (VERDE, 10), (VERDE, 12)), rossetto=ROSSO, stoffa=rampa((TERRA, 0), (LUCI, 0), (LUCI, 1), (LUCI, 1), (LUCI, 2), (LUCI, 3), (SISTEMA, 7), (LUCI, 4)), maglia=BIANCA, rosso=ROSSO)),
    # il turno di notte: caffè, torta, e una Mercury parcheggiata dove la può vedere
    "betty": base(stizza=0.4, dietro=betty_dietro, davanti=betty_davanti, donna=True, scala=(1.0, 0.96), mandibola=-0.4, mento=-1.0, lungo=-0.4, paffuto=0.6, collo=-4.0, guance=0.3, rossore=1.1, eta=0.5, rughe=0.45, fronte=False, buio=2.6, chiaro=8.8, sorriso=2.6, alza=1.4, ciglio=1.6,
                  naso=dict(largo=0.92, alto=0.88, punta=1.06, giu=-0.8, gobba=0), occhi=dict(aperti=1.02, obliqui=0.5), ciglia=dict(grosse=1.8, arco=2.6, tono=1.8, y=-3.0, severe=-0.8), labbra=dict(larga=10.8, piene=1.20), ombretto=True,
                  veste=divisa_betty, larga=-4, maglia_tono=4.6, dopo=lambda q, p: targhetta(q, "BETTY", 46, 157, "nero", 0.8, "bianco", 6.4, 3, 11),
                  materie=dict(pelle=ROSEA, capelli=rampa((TERRA, 1), (LUCI, 1), (LUCI, 2), (TERRA, 6), (TERRA, 8), (LUCI, 4), (LUCI, 5), (CIELO, 11), (CIELO, 13)), iride=rampa((CROMO, 1), (CROMO, 4), (CROMO, 6), (CROMO, 8), (CROMO, 10), (CROMO, 12)), rossetto=rampa((LUCI, 0), (LUCI, 1), (LUCI, 2), (CIELO, 7), (CIELO, 8), (CIELO, 9), (CIELO, 11)), ombretto=rampa((MARE, 6), (MARE, 8), (MARE, 10), (MARE, 11), (MARE, 13)),
                               stoffa=rampa((MARE, 2), (MARE, 4), (MARE, 6), (SISTEMA, 12), (MARE, 9), (SISTEMA, 10), (MARE, 12), (MARE, 13)), maglia=BIANCA, rosso=ROSSO)),
    # il figlio del concessionario: l'iniezione l'ha pagata papà, il sorriso pure
    "chip": base(stizza=1.4, dietro=chip_dietro, davanti=chip_davanti, orecchio=True, scala=(0.97, 0.98), mandibola=0.2, mento=0.8, lungo=0.4, collo=-1.6, guance=0.5, rossore=1.3, fossetta=True, buio=2.9, chiaro=9.0, sorriso=3.0, alza=2.6,
                 naso=dict(largo=0.88, alto=1.02, punta=0.92, giu=-0.8, gobba=0.2), occhi=dict(aperti=0.98, obliqui=0.6), ciglia=dict(grosse=2.8, arco=1.1, tono=1.6, y=-0.8, severe=-0.2), labbra=dict(larga=11.8, piene=0.90),
                 veste=completo, tessuto=righine, cravatta="papillon", revers=0.90, maglia_tono=5.2, larga=-3, dopo=spilla_chip,
                 materie=dict(pelle=ROSEA, capelli=SABBIA, iride=rampa((MARE, 2), (MARE, 5), (MARE, 8), (MARE, 10), (MARE, 12), (MARE, 14)), paglia=rampa((PAGLIA, 4), (PAGLIA, 6), (PAGLIA, 8), (LUCI, 11), (PAGLIA, 12), (PAGLIA, 13), (PAGLIA, 14), (PAGLIA, 15)), nastro=rampa((MARE, 0), (MARE, 1), (MARE, 2), (MARE, 3), (MARE, 4), (MARE, 6)),
                              stoffa=rampa((MARE, 3), (MARE, 5), (MARE, 6), (MARE, 8), (MARE, 9), (MARE, 10), (MARE, 11), (MARE, 12)), maglia=BIANCA, cravatta=rampa((LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 3), (SISTEMA, 7), (LUCI, 5)), rosso=ROSSO)),
    # il commesso dei ricambi: sa a memoria i codici e i giri veloci
    "sam": base(stizza=0.3, dietro=sam_dietro, davanti=sam_davanti, orecchio=True, scala=(1.03, 0.97), mandibola=1.4, mento=0.8, lungo=0.0, paffuto=0.7, collo=1.6, guance=0.4, eta=0.2, fossetta=True, buio=1.8, chiaro=7.6, unto=2.2, sorriso=2.8, alza=1.0, baffoni=baffi_sam,
                naso=dict(largo=1.24, alto=0.92, punta=1.14, giu=-0.2, gobba=0), occhi=dict(aperti=1.06, obliqui=0.0), ciglia=dict(grosse=3.4, arco=1.0, tono=0.8, y=-0.6, severe=-0.8), labbra=dict(larga=11.6, piene=1.16),
                veste=camicia_sam, larga=2, maglia_tono=4.4, dopo=toppe_sam,
                materie=dict(pelle=SCURA, capelli=NERI, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 9)), berretto=rampa((PAGLIA, 2), (PAGLIA, 4), (PAGLIA, 6), (PAGLIA, 8), (PAGLIA, 10), (PAGLIA, 12), (PAGLIA, 13), (PAGLIA, 14)),
                             stoffa=rampa((CROMO, 1), (CROMO, 3), (CROMO, 5), (CROMO, 6), (CROMO, 7), (CROMO, 9), (CROMO, 11), (CROMO, 12)), maglia=BIANCA, rosso=ROSSO)),
    # il contabile: non ha mai sfiorato un guardrail, e può dimostrarlo
    "wendell": base(stizza=0.6, dietro=wendell_dietro, davanti=wendell_davanti, orecchio=True, scala=(0.92, 1.0), mandibola=-1.0, mento=-0.4, lungo=1.8, collo=-2.6, guance=1.3, eta=0.7, rughe=0.7, fronte=False, buio=3.0, chiaro=9.0, sorriso=-0.2, alza=1.4, baffoni=baffetti,
                    naso=dict(largo=0.80, alto=1.18, punta=0.86, giu=1.0, gobba=0.8), occhi=dict(aperti=0.90, obliqui=0.2), ciglia=dict(grosse=2.2, arco=1.2, tono=1.4, y=-1.2, severe=0.4), labbra=dict(larga=8.8, piene=0.70), lenti=pince_nez,
                    veste=completo, cravatta="papillon", disegno=pallini, gilet=True, fazzoletto=False, revers=0.86, maglia_tono=5.4, dopo=orologio_wendell,
                    materie=dict(pelle=PALLIDA, capelli=GRIGI, iride=rampa((CROMO, 0), (CROMO, 3), (CROMO, 5), (CROMO, 7), (CROMO, 9), (CROMO, 11)), feltro=NERA, nastro=rampa((SISTEMA, 6), (ASFALTO, 0), (ASFALTO, 2), (ASFALTO, 4), (ASFALTO, 7), (ASFALTO, 9)),
                                 stoffa=rampa((SISTEMA, 6), (ASFALTO, 1), (ASFALTO, 3), (ASFALTO, 5), (ASFALTO, 7), (ASFALTO, 9), (ASFALTO, 11), (ASFALTO, 13)), gilet=rampa((LUCI, 0), (LUCI, 0), (LUCI, 1), (LUCI, 1), (LUCI, 2), (LUCI, 3)), maglia=BIANCA, cravatta=rampa((LUCI, 0), (LUCI, 0), (LUCI, 1), (LUCI, 1), (LUCI, 2), (LUCI, 4)), rosso=ROSSO)),
    # il garzone del gommista: bombolette, cromo e un sei in linea
    "ernie": base(stizza=0.2, dietro=ernie_dietro, davanti=ernie_davanti, orecchio=True, scala=(0.96, 0.98), mandibola=-1.0, mento=-0.8, lungo=-0.8, paffuto=0.3, collo=-3.0, guance=0.2, rossore=0.8, buio=2.2, chiaro=8.4, unto=1.4, sorriso=3.0, alza=2.4,
                  naso=dict(largo=1.10, alto=0.86, punta=1.16, giu=-1.0, gobba=0), occhi=dict(aperti=1.16, obliqui=0.3), ciglia=dict(grosse=3.6, arco=1.4, tono=1.2, y=-1.4, severe=-0.9), labbra=dict(larga=11.8, piene=1.12),
                  veste=tuta_ernie, larga=-2, maglia_tono=4.6, dopo=etichetta("ERNIE", 129, 157, 19),
                  materie=dict(pelle=BRONZO, capelli=NERI, iride=rampa((TERRA, 0), (TERRA, 2), (TERRA, 5), (TERRA, 7), (TERRA, 9), (TERRA, 11)), lana=rampa((TERRA, 0), (LUCI, 0), (TERRA, 4), (LUCI, 1), (TERRA, 7), (TERRA, 8), (TERRA, 10), (TERRA, 11)),
                               stoffa=rampa((PAGLIA, 1), (PAGLIA, 3), (PAGLIA, 5), (PAGLIA, 7), (PAGLIA, 9), (PAGLIA, 11), (PAGLIA, 12), (PAGLIA, 14)), maglia=BIANCA, filo=rampa((TERRA, 1), (TERRA, 2), (TERRA, 3), (TERRA, 4), (TERRA, 5), (TERRA, 6)), rosso=ROSSO)),
    # la proiezionista: conta in rulli, non in minuti
    "barbara": base(stizza=0.8, dietro=barbara_dietro, davanti=barbara_davanti, donna=True, scala=(1.0, 0.98), mandibola=0.0, mento=-0.6, lungo=0.2, collo=-3.8, guance=0.7, rossore=0.7, eta=0.6, rughe=0.55, fronte=False, buio=2.6, chiaro=8.8, sorriso=1.8, alza=2.2, ciglio=1.0, lenti=occhiali_farfalla,
                    naso=dict(largo=0.92, alto=1.02, punta=0.96, giu=0.2, gobba=0.6), occhi=dict(aperti=0.98, obliqui=0.6), ciglia=dict(grosse=2.8, arco=1.4, tono=1.6, y=-1.0, severe=0.2), labbra=dict(larga=10.4, piene=1.04),
                    veste=gilet_barbara, larga=-4, maglia_tono=4.0,
                    materie=dict(pelle=CHIARA, capelli=BRUNI, iride=rampa((CROMO, 1), (CROMO, 4), (CROMO, 6), (CROMO, 8), (CROMO, 10), (CROMO, 12)), rossetto=rampa((LUCI, 0), (LUCI, 1), (TERRA, 6), (TERRA, 7), (LUCI, 6), (LUCI, 7), (CIELO, 11)), celluloide=rampa((CIPRESSO, 2), (CIPRESSO, 5), (VERDE, 4), (VERDE, 6), (VERDE, 8), (VERDE, 9), (VERDE, 11), (VERDE, 13), (VERDE, 14)),
                                 stoffa=rampa((TERRA, 0), (LUCI, 0), (TERRA, 3), (TERRA, 4), (CIELO, 5), (CIELO, 6), (CIELO, 7), (CIELO, 8)), maglia=BIANCA, rosso=CORNO)),
    # il fattorino: sa quanto costa ogni semaforo rosso
    "steve": base(stizza=0.9, dietro=steve_dietro, davanti=steve_davanti, orecchio=True, scala=(0.93, 1.0), mandibola=-0.8, mento=0.8, lungo=2.0, collo=-2.2, guance=1.2, rossore=0.8, fossetta=True, buio=2.6, chiaro=8.6, sorriso=0.6, alza=2.2,
                  naso=dict(largo=0.96, alto=1.18, punta=1.08, giu=0.8, gobba=1.4), occhi=dict(aperti=0.90, obliqui=-0.4), ciglia=dict(grosse=4.4, arco=0.7, tono=1.0, y=-0.2, severe=0.3), labbra=dict(larga=9.6, piene=0.72),
                  veste=divisa_steve, larga=-2, maglia_tono=4.4, dopo=conti_steve,
                  materie=dict(pelle=NOCCIOLA, capelli=CASTANI, iride=rampa((VERDE, 0), (VERDE, 3), (VERDE, 5), (VERDE, 7), (VERDE, 9), (VERDE, 11)), tweed=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (PAGLIA, 4), (TERRA, 7), (PAGLIA, 6), (LUCI, 10), (LUCI, 11)), cuoio=rampa((TERRA, 0), (TERRA, 2), (TERRA, 4), (TERRA, 6), (TERRA, 8), (TERRA, 10), (TERRA, 12)), legno=rampa((TERRA, 3), (TERRA, 6), (TERRA, 9), (PAGLIA, 10), (PAGLIA, 12), (PAGLIA, 14)),
                               stoffa=rampa((TERRA, 0), (TERRA, 1), (TERRA, 2), (TERRA, 3), (PAGLIA, 4), (PAGLIA, 5), (LUCI, 6), (LUCI, 10)), cravatta=NERA, maglia=BIANCA, rosso=ROSSO)),
    # il benzinaio dell'incrocio: un pieno contro un treno di candele
    "mitch": base(stizza=0.6, dietro=mitch_dietro, davanti=mitch_davanti, orecchio=True, scala=(1.05, 0.98), mandibola=2.0, mento=1.2, lungo=0.4, collo=3.0, guance=0.6, rossore=1.4, eta=0.4, rughe=0.45, fronte=False, ispida=0.8, buio=2.4, chiaro=8.6, unto=1.6, sorriso=2.6, alza=3.0,
                  naso=dict(largo=1.14, alto=1.02, punta=1.10, giu=0.0, gobba=1.0), occhi=dict(aperti=0.92, obliqui=0.4), ciglia=dict(grosse=4.0, arco=1.0, tono=1.8, y=-0.6, severe=0.0), labbra=dict(larga=11.8, piene=0.86),
                  veste=divisa_mitch, larga=3, maglia_tono=4.4, dopo=etichetta("MITCH", 129, 156, 19),
                  materie=dict(pelle=ROSEA, capelli=RAME, iride=rampa((MARE, 1), (MARE, 4), (MARE, 6), (MARE, 8), (MARE, 10), (MARE, 12)), stoffa=rampa((CIPRESSO, 4), (CIPRESSO, 7), (VERDE, 7), (VERDE, 9), (VERDE, 11), (VERDE, 12), (VERDE, 13), (NEUTRO, 14)), maglia=BIANCA, rosso=ROSSO)),
    # il magazziniere: la berlina la paga a rate, i settemila giri no
    "ron": base(stizza=0.5, dietro=ron_dietro, davanti=ron_davanti, orecchio=True, scala=(1.02, 0.97), mandibola=1.2, mento=0.2, lungo=-0.4, paffuto=0.4, collo=1.4, guance=0.6, rossore=0.7, buio=2.4, chiaro=8.6, sorriso=2.0, alza=1.6,
                naso=dict(largo=1.04, alto=0.90, punta=1.02, giu=-0.4, gobba=0), occhi=dict(aperti=0.90, obliqui=1.0), ciglia=dict(grosse=3.4, arco=0.9, tono=0.8, y=-0.8, severe=-0.3), labbra=dict(larga=10.8, piene=0.98),
                veste=grembiule_ron, larga=1, maglia_tono=4.6, dopo=cartellino_ron,
                materie=dict(pelle=AMBRATA, capelli=NERI, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 9)), gomma=NERA, stoffa=rampa((CIPRESSO, 0), (CIPRESSO, 3), (VERDE, 3), (VERDE, 4), (VERDE, 5), (VERDE, 6), (VERDE, 8), (VERDE, 10)), maglia=BIANCA, rosso=ROSSO)),
    # l'imbianchino: dodici latte di bianco nel baule, e il giornale di ieri in testa
    "phil": base(stizza=0.2, dietro=phil_dietro, davanti=phil_davanti, orecchio=True, scala=(1.06, 0.97), mandibola=1.4, mento=0.0, lungo=0.2, paffuto=1.3, collo=2.4, guance=0.0, rossore=1.7, eta=0.8, rughe=0.95, fronte=False, ispida=1.0, buio=2.4, chiaro=8.6, sorriso=2.8, alza=1.4,
                 naso=dict(largo=1.18, alto=1.08, punta=1.36, giu=0.6, gobba=0.6), occhi=dict(aperti=0.90, obliqui=-0.8), ciglia=dict(grosse=4.6, arco=1.8, tono=4.0, y=-1.0, severe=-1.0), labbra=dict(larga=11.0, piene=0.84),
                 veste=salopette_phil, larga=3, maglia_tono=4.4,
                 materie=dict(pelle=RUBIZZA, capelli=CANDIDI, iride=rampa((MARE, 2), (MARE, 5), (MARE, 8), (MARE, 10), (MARE, 12), (MARE, 14)), carta=rampa((ASFALTO, 9), (NEUTRO, 7), (NEUTRO, 9), (NEUTRO, 10), (LUCI, 13), (NEUTRO, 13), (LUCI, 14), (NEUTRO, 15)), turchese=TURCHESE, rosa=rampa((LUCI, 2), (LUCI, 4), (CIELO, 9), (CIELO, 11), (CIELO, 12), (CIELO, 13)), legno=rampa((TERRA, 3), (TERRA, 6), (TERRA, 9), (PAGLIA, 10), (PAGLIA, 12), (PAGLIA, 14)),
                              stoffa=rampa((MARE, 0), (MARE, 2), (MARE, 3), (MARE, 5), (MARE, 6), (MARE, 7), (MARE, 9), (MARE, 10)), jeans=BIANCA, quadro=BIANCA, filo=rampa((ASFALTO, 9), (ASFALTO, 11), (NEUTRO, 7), (NEUTRO, 8), (NEUTRO, 9), (NEUTRO, 10)), maglia=BIANCA, rosso=ROSSO)),
    # il rappresentante di aspirapolvere: arriva tardi da tutti, e se ne scusa benissimo
    "hank": base(stizza=0.3, dietro=hank_dietro, davanti=hank_davanti, orecchio=True, scala=(0.95, 0.98), mandibola=-0.6, mento=0.2, lungo=1.2, collo=-1.8, guance=0.9, rossore=1.5, eta=0.7, rughe=0.75, buio=2.6, chiaro=8.7, unto=2.0, ghigno=True, alza=2.4, baffoni=baffetti,
                 naso=dict(largo=0.98, alto=1.20, punta=1.22, giu=0.6, gobba=0.4), occhi=dict(aperti=1.04, obliqui=-0.5), ciglia=dict(grosse=3.0, arco=1.8, tono=2.2, y=-1.8, severe=-1.0), labbra=dict(larga=12.0, piene=0.78),
                 veste=vestito_hank, tessuto=quadretti_hank, revers=0.94, larga=-2, maglia_tono=5.2, dopo=distintivo_hank,
                 materie=dict(pelle=CHIARA, capelli=BRUNI, iride=rampa((CIPRESSO, 1), (VERDE, 3), (VERDE, 5), (VERDE, 7), (VERDE, 9), (VERDE, 11)),
                              stoffa=rampa((TERRA, 2), (PAGLIA, 4), (PAGLIA, 5), (PAGLIA, 6), (PAGLIA, 7), (PAGLIA, 9), (PAGLIA, 11), (PAGLIA, 13)), maglia=BIANCA, cravatta=TURCHESE, rosso=ROSSO)),
    # il gestore della birreria: i fusti li consegna lui, e quando guida beve gassosa
    "otis": base(stizza=0.4, dietro=otis_dietro, davanti=otis_davanti, calvo=True, orecchio=True, scala=(1.09, 0.97), mandibola=2.2, mento=1.6, lungo=0.4, paffuto=1.5, collo=4.0, guance=-0.2, eta=0.6, rughe=0.6, barba=True, buio=1.9, chiaro=7.8, unto=2.4, sorriso=2.6, alza=1.8,
                 naso=dict(largo=1.30, alto=0.96, punta=1.24, giu=0.2, gobba=0), occhi=dict(aperti=0.92, obliqui=-0.3), ciglia=dict(grosse=4.0, arco=1.2, tono=2.0, y=-0.8, severe=-0.5), labbra=dict(larga=11.8, piene=1.14),
                 veste=grembiule_otis, larga=7, maglia_tono=4.4,
                 materie=dict(pelle=SCURA, capelli=GRIGI, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 9)), cuoio=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 6), (TERRA, 8), (TERRA, 10)), panno=BIANCA,
                              stoffa=rampa((MARE, 3), (CROMO, 5), (CROMO, 7), (CROMO, 9), (CROMO, 11), (CROMO, 12), (CROMO, 13), (CROMO, 15)), maglia=BIANCA, rosso=ROSSO)),
    # il lavapiatti della tavola calda: diciassette anni, un turno doppio e una Valiant
    "spike": base(stizza=1.2, dietro=spike_dietro, davanti=spike_davanti, orecchio=True, scala=(0.90, 0.96), mandibola=-1.8, mento=-0.8, lungo=-0.4, collo=-4.6, guance=0.5, rossore=1.2, lentiggini=True, buio=2.7, chiaro=8.9, unto=1.8, sorriso=1.4, alza=3.0,
                  naso=dict(largo=0.92, alto=0.94, punta=1.12, giu=-0.8, gobba=0), occhi=dict(aperti=1.14, obliqui=0.2), ciglia=dict(grosse=3.8, arco=0.8, tono=1.0, y=-0.8, severe=0.4), labbra=dict(larga=9.8, piene=0.92),
                  veste=grembiule_spike, larga=-6, maglia_tono=5.0,
                  materie=dict(pelle=PALLIDA, capelli=NERI, iride=rampa((MARE, 2), (MARE, 5), (MARE, 7), (MARE, 9), (MARE, 11), (MARE, 13)), stoffa=rampa((MARE, 0), (MARE, 2), (MARE, 3), (MARE, 5), (MARE, 6), (MARE, 8), (MARE, 10), (MARE, 12)), maglia=BIANCA, rosso=ROSSO)),
    # il bagnino: lo zinco sul naso, il fischietto, e un V8 di cui non parla
    "george": base(stizza=0.3, dietro=george_dietro, davanti=george_davanti, orecchio=True, scala=(1.05, 0.98), mandibola=1.8, mento=1.6, lungo=0.4, collo=2.4, guance=0.5, fossetta=True, buio=2.2, chiaro=8.4, unto=2.4, ghigno=True, alza=3.2,
                   naso=dict(largo=1.00, alto=1.06, punta=0.98, giu=0.0, gobba=0.3), occhi=dict(aperti=0.88, obliqui=0.5), ciglia=dict(grosse=3.8, arco=1.1, tono=1.4, y=-0.6, severe=0.1), labbra=dict(larga=12.0, piene=0.94),
                   veste=canotta_george, larga=5, maglia_tono=4.4,
                   materie=dict(pelle=COTTA, capelli=RAME, iride=rampa((VERDE, 0), (VERDE, 3), (MARE, 7), (MARE, 9), (MARE, 11), (MARE, 13)), stoffa=rampa((LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 3), (SISTEMA, 7), (LUCI, 4), (LUCI, 5)), maglia=BIANCA, rosso=ROSSO)),
    # ---- i sei dell'ottava ondata ----
    # la studentessa di fisica: il manuale in tedesco, la matita nei capelli, e un grafico con un punto solo
    "greta": base(stizza=0.4, dietro=greta_dietro, davanti=greta_davanti, donna=True, orecchio=True, scala=(0.92, 0.97), mandibola=-1.2, mento=-1.2, lungo=1.6, collo=-5.6, guance=0.5, rossore=0.8, buio=2.8, chiaro=8.8, unto=1.0, sorriso=1.6, alza=1.8, ciglio=0.2,
                  naso=dict(largo=0.86, alto=0.98, punta=0.96, giu=-0.2, gobba=0.3), occhi=dict(aperti=1.08, obliqui=0.1), ciglia=dict(grosse=2.7, arco=0.6, tono=1.4, y=-1.4, severe=0.5), labbra=dict(larga=9.0, piene=0.98), pelo=angolo_greta, lenti=tondi_greta,
                  veste=velluto_greta, larga=-6, maglia_tono=3.0, dopo=libro_greta,
                  materie=dict(pelle=CHIARA, capelli=rampa((TERRA, 4), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 12), (LUCI, 13), (LUCI, 14), (NEUTRO, 13)), iride=rampa((CROMO, 1), (CROMO, 5), (CROMO, 7), (CROMO, 8), (CROMO, 9), (CROMO, 11)), rossetto=rampa((TERRA, 3), (TERRA, 5), (NUVOLE, 7), (NUVOLE, 9), (NUVOLE, 10), (NUVOLE, 11), (NUVOLE, 12)),
                               stoffa=rampa((TERRA, 1), (TERRA, 2), (TERRA, 4), (TERRA, 5), (PAGLIA, 4), (TERRA, 7), (PAGLIA, 6), (LUCI, 7)), maglia=rampa((VERDE, 0), (VERDE, 1), (VERDE, 3), (VERDE, 4), (VERDE, 5), (VERDE, 6), (VERDE, 7), (VERDE, 8)), cuoio=rampa((TERRA, 4), (PAGLIA, 5), (LUCI, 6), (LUCI, 7), (LUCI, 10), (LUCI, 11), (LUCI, 12)), tela=rampa((ASFALTO, 4), (ASFALTO, 8), (ASFALTO, 11), (NEUTRO, 7), (NEUTRO, 8), (NEUTRO, 9), (NEUTRO, 10)), verdino=rampa((MARE, 6), (MARE, 8), (MARE, 10), (MARE, 11)), rosso=ROSSO)),
    # l'ottico: misura la strada, il cliente e l'aria che c'è in mezzo
    "otto": base(stizza=0.3, dietro=otto_dietro, davanti=otto_davanti, orecchio=True, scala=(0.90, 1.0), mandibola=-0.8, mento=0.2, lungo=2.6, collo=-2.4, guance=0.9, rossore=1.1, eta=0.6, rughe=0.7, fronte=False, buio=3.4, chiaro=9.2, unto=0.9, sorriso=2.0, alza=1.6,
                 naso=dict(largo=1.04, alto=1.12, punta=1.18, giu=0.8, gobba=0.2), occhi=dict(aperti=1.10, obliqui=-0.6), ciglia=dict(grosse=2.8, arco=1.4, tono=3.0, y=0.4, severe=-0.8), labbra=dict(larga=9.6, piene=0.74), lenti=tondi_otto,
                 veste=camice_otto, larga=-6, maglia_tono=5.0, dopo=calibro_otto,
                 materie=dict(pelle=ROSEA, capelli=ARGENTO, iride=rampa((MARE, 1), (MARE, 4), (MARE, 7), (MARE, 9), (MARE, 11), (MARE, 13)), lente=rampa((MARE, 3), (MARE, 5), (MARE, 7), (MARE, 9), (MARE, 10), (MARE, 12), (MARE, 13), (NEUTRO, 14)), blu=rampa((MARE, 0), (MARE, 2), (CROMO, 4), (CROMO, 5), (CROMO, 7), (CROMO, 9)),
                              stoffa=BIANCA, maglia=rampa((CROMO, 5), (CROMO, 7), (CROMO, 8), (CROMO, 9), (CROMO, 10), (CROMO, 11), (CROMO, 11), (CROMO, 12)), cravatta=rampa((TERRA, 0), (LUCI, 0), (TERRA, 2), (LUCI, 1), (TERRA, 4), (TERRA, 5)), rosso=ROSSO)),
    # la postina: abbronzata a metà, dal lato del finestrino
    "dottie": base(stizza=0.6, dietro=dottie_dietro, davanti=dottie_davanti, donna=True, orecchio=True, scala=(1.05, 0.95), mandibola=0.4, mento=-0.6, lungo=-1.6, paffuto=1.3, collo=-2.6, guance=-0.4, rossore=1.4, eta=0.55, rughe=0.6, fronte=False, buio=3.2, chiaro=9.2, sorriso=2.8, alza=2.2, ciglio=0.2,
                   naso=dict(largo=1.08, alto=0.86, punta=1.26, giu=-1.2, gobba=0), occhi=dict(aperti=0.98, obliqui=0.0), ciglia=dict(grosse=2.9, arco=1.3, tono=2.0, y=-0.8, severe=-0.8), labbra=dict(larga=11.4, piene=0.96), pelo=sole_dottie,
                   veste=camicia_dottie, larga=1, maglia_tono=4.6, dopo=borsa_dottie,
                   materie=dict(pelle=ROSEA, cotta=COTTA, capelli=BRUNI, grigi=ARGENTO, iride=rampa((MARE, 2), (MARE, 6), (MARE, 9), (MARE, 10), (MARE, 12), (MARE, 14)), rossetto=rampa((TERRA, 4), (TERRA, 6), (TERRA, 7), (CIELO, 7), (CIELO, 8), (CIELO, 9), (CIELO, 10)), cuoio=rampa((TERRA, 1), (TERRA, 3), (TERRA, 5), (PAGLIA, 5), (PAGLIA, 6), (PAGLIA, 7), (TERRA, 12)), carta=rampa((LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14), (NEUTRO, 13), (NEUTRO, 14)), blu=rampa((MARE, 1), (MARE, 3), (MARE, 4), (MARE, 6), (MARE, 7), (MARE, 9)),
                                stoffa=rampa((MARE, 4), (MARE, 6), (MARE, 8), (MARE, 9), (MARE, 10), (MARE, 11), (MARE, 12), (MARE, 13)), maglia=BIANCA, rosso=ROSSO)),
    # l'arredatrice: ha già deciso dove va il divano, e che il soffitto è basso
    "madge": base(stizza=0.7, dietro=madge_dietro, davanti=madge_davanti, donna=True, scala=(0.93, 0.98), mandibola=-1.0, mento=-1.0, lungo=2.2, collo=-6.4, guance=1.0, eta=0.35, buio=3.0, chiaro=9.2, unto=1.2, sorriso=2.8, alza=1.4, ciglio=1.2, sguardo=(0.7, -1.5),
                  naso=dict(largo=0.84, alto=1.08, punta=0.86, giu=0.4, gobba=0.5), occhi=dict(aperti=0.86, obliqui=0.7), ciglia=dict(grosse=2.1, arco=1.9, tono=0.6, y=-2.2, severe=-1.5), labbra=dict(larga=9.6, piene=1.02), ombretto=True, pelo=guancia_madge,
                  veste=tubino_madge, larga=-9, maglia_tono=4.6, dopo=ventaglio_madge,
                  materie=dict(pelle=PALLIDA, capelli=NERI, grigi=CANDIDI, iride=rampa((TERRA, 0), (TERRA, 2), (PAGLIA, 5), (PAGLIA, 7), (PAGLIA, 9), (PAGLIA, 11)), rossetto=rampa((TERRA, 4), (LUCI, 2), (TERRA, 8), (LUCI, 4), (TERRA, 10), (LUCI, 5), (CIELO, 11)), ombretto=rampa((CROMO, 6), (CROMO, 8), (CROMO, 9), (CROMO, 10), (CROMO, 12)), lente=rampa((SISTEMA, 6), (CIELO, 0), (CIELO, 2), (CIELO, 4), (CIELO, 6), (CIELO, 9), (CIELO, 11)),
                               stoffa=rampa((ASFALTO, 6), (CROMO, 5), (CROMO, 7), (CROMO, 8), (CROMO, 9), (CROMO, 10), (CROMO, 11), (CROMO, 13)), blu=rampa((MARE, 2), (MARE, 4), (MARE, 6), (MARE, 8), (MARE, 10), (MARE, 12)), verdino=rampa((VERDE, 4), (VERDE, 6), (VERDE, 8), (VERDE, 10), (VERDE, 11), (VERDE, 13)), arancio=rampa((TERRA, 6), (TERRA, 8), (TERRA, 9), (TERRA, 10), (TERRA, 11), (TERRA, 12)), viola=rampa((CIELO, 1), (CIELO, 3), (CIELO, 4), (CIELO, 5), (CIELO, 7)), smalto=rampa((TERRA, 6), (TERRA, 8), (LUCI, 4), (LUCI, 5), (CIELO, 11)), maglia=BIANCA, rosso=ROSSO)),
    # il perito agronomo: legge anche le note, e poi le controlla
    "fergus": base(stizza=0.2, dietro=fergus_dietro, davanti=fergus_davanti, orecchio=True, scala=(0.98, 1.0), mandibola=1.4, mento=2.2, lungo=2.0, collo=0.6, guance=1.2, eta=0.8, rughe=1.1, fronte=False, buio=2.2, chiaro=8.2, unto=1.6, sorriso=1.8, alza=2.6, sguardo=(0.6, 0.0),
                   naso=dict(largo=1.02, alto=1.22, punta=0.92, giu=1.0, gobba=1.6), occhi=dict(aperti=0.90, obliqui=-0.2), ciglia=dict(grosse=3.0, arco=0.5, tono=2.0, y=-0.6, severe=0.3), labbra=dict(larga=10.0, piene=0.66), pelo=cappello_fergus, baffoni=baffi_fergus, lenti=lettura_fergus,
                   veste=camicia_fergus, larga=0, maglia_tono=4.4, dopo=cose_fergus,
                   materie=dict(pelle=SCOTTATA, fronte=ROSEA, capelli=GRIGI, corno=CORNO, iride=rampa((CIPRESSO, 1), (VERDE, 4), (VERDE, 6), (VERDE, 8), (VERDE, 9), (VERDE, 11)), stoffa=rampa((TERRA, 3), (PAGLIA, 4), (LUCI, 6), (PAGLIA, 7), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13)), cravatta=rampa((CIPRESSO, 0), (CIPRESSO, 3), (VERDE, 4), (VERDE, 5), (VERDE, 6), (VERDE, 7)),
                                tela=rampa((MARE, 1), (MARE, 3), (MARE, 4), (MARE, 5), (MARE, 6), (MARE, 8)), verdino=rampa((VERDE, 5), (VERDE, 7), (VERDE, 9), (VERDE, 10), (VERDE, 12)), celeste=rampa((MARE, 6), (MARE, 8), (SISTEMA, 12), (SISTEMA, 10), (MARE, 13)), vetro=rampa((MARE, 6), (MARE, 8), (MARE, 9), (MARE, 10), (MARE, 11), (MARE, 12), (NEUTRO, 14)), fluido=rampa((CIPRESSO, 5), (CIPRESSO, 7), (CIPRESSO, 9), (CIPRESSO, 10), (CIPRESSO, 11), (CIPRESSO, 13)), maglia=BIANCA, rosso=ROSSO)),
    # il guardiacaccia in pensione: trentun anni di sentieri, tre orsi e un ministro
    "amos": base(stizza=0.3, dietro=amos_dietro, davanti=amos_davanti, orecchio=True, scala=(0.93, 0.98), mandibola=0.4, mento=0.6, lungo=1.4, collo=-1.4, guance=1.9, eta=1.0, rughe=1.6, fronte=False, buio=2.0, chiaro=8.4, unto=1.4, sorriso=1.2,
                 naso=dict(largo=1.12, alto=1.16, punta=1.02, giu=0.8, gobba=1.2), occhi=dict(aperti=0.70, obliqui=-0.3), ciglia=dict(grosse=4.8, arco=0.7, tono=1.2, y=0.8, severe=0.2), labbra=dict(larga=10.4, piene=0.70), pelo=neve_amos, baffoni=baffi_amos,
                 veste=gile_amos, larga=-2, maglia_tono=4.0, dopo=binocolo_amos,
                 materie=dict(pelle=COTTA, capelli=CANDIDI, iride=rampa((MARE, 2), (MARE, 6), (MARE, 9), (MARE, 11), (MARE, 13), (MARE, 14)), feltro=rampa((TERRA, 1), (TERRA, 4), (TERRA, 6), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13)), cuoio=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 6), (TERRA, 8), (TERRA, 10)), ottone=ORO, lente=rampa((MARE, 2), (MARE, 4), (MARE, 6), (MARE, 8), (MARE, 10), (MARE, 12)),
                              stoffa=rampa((VERDE, 2), (VERDE, 4), (VERDE, 5), (VERDE, 6), (VERDE, 7), (VERDE, 8), (VERDE, 9), (VERDE, 10)), scuro=rampa((VERDE, 0), (VERDE, 1), (VERDE, 2), (VERDE, 3), (VERDE, 4), (VERDE, 5), (VERDE, 6)), filo=rampa((TERRA, 4), (PAGLIA, 6), (PAGLIA, 8), (PAGLIA, 10), (PAGLIA, 12)), folte=rampa((TERRA, 0), (TERRA, 1), (ASFALTO, 7), (ASFALTO, 10), (NEUTRO, 7)), tela=rampa((VERDE, 3), (VERDE, 5), (VERDE, 7), (VERDE, 8), (VERDE, 9), (VERDE, 10), (VERDE, 10), (VERDE, 11)),
                              cane=rampa((ASFALTO, 5), (ASFALTO, 9), (ASFALTO, 12), (NEUTRO, 7), (NEUTRO, 8), (NEUTRO, 9), (NEUTRO, 10)), bruno=rampa((TERRA, 0), (TERRA, 1), (TERRA, 2), (TERRA, 3), (TERRA, 5), (TERRA, 6)), maglia=rampa((VERDE, 0), (VERDE, 1), (VERDE, 2), (VERDE, 3), (VERDE, 4), (VERDE, 5)), rosso=ROSSO)),
    # ---- i sei della nona ondata ----
    # coltiva pesche: il sole le è arrivato fino alla riga del cappello, e lì si è fermato
    "maggie": base(stizza=0.4, dietro=maggie_dietro, davanti=maggie_davanti, donna=True, trucco=False, orecchio=True, scala=(1.10, 0.96), mandibola=1.0, mento=0.2, lungo=-0.8, paffuto=0.9, collo=-1.4, guance=0.1, rossore=1.2, eta=0.8, rughe=1.25, fronte=False, buio=2.4, chiaro=8.6, unto=1.2, sorriso=3.8, sorriso_qua=0.0, alza=1.6,
                   naso=dict(largo=1.14, alto=0.92, punta=1.22, giu=-0.4, gobba=0.3), occhi=dict(aperti=0.80, obliqui=-0.4), ciglia=dict(grosse=2.8, arco=1.0, tono=2.6, y=-0.6, severe=-0.6), labbra=dict(larga=11.6, piene=0.80), pelo=fronte_maggie,
                   veste=jeans_maggie, larga=1, maglia_tono=4.4, dopo=pesca_maggie,
                   materie=dict(pelle=AMBRATA, fronte=ROSEA, capelli=ARGENTO, iride=rampa((MARE, 2), (MARE, 6), (MARE, 9), (MARE, 10), (MARE, 12), (MARE, 14)), cuoio=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (LUCI, 7), (LUCI, 10)), pesca=rampa((LUCI, 1), (LUCI, 2), (LUCI, 3), (LUCI, 4), (CIELO, 9), (CIELO, 11), (CIELO, 12), (CIELO, 13), (CIELO, 14)),
                                stoffa=rampa((MARE, 0), (MARE, 1), (MARE, 3), (MARE, 4), (MARE, 6), (MARE, 7), (MARE, 8), (MARE, 10)), filo=ORO, maglia=BIANCA, rosso=ROSSO)),
    # fa tavole da surf: la schiuma gli esce dalle tasche, e l'onda si vede dal banco
    "sunny": base(stizza=0.1, dietro=sunny_dietro, davanti=sunny_davanti, scala=(1.08, 0.98), mandibola=2.6, mento=2.2, lungo=1.4, paffuto=0.2, collo=3.0, guance=0.7, rossore=1.0, ispida=1.3, fossetta=True, eta=0.3, rughe=0.5, fronte=False, buio=2.2, chiaro=8.2, unto=1.8, sorriso=2.8, sorriso_qua=2.2, alza=0.6, sguardo=(0.4, 0.5),
                  naso=dict(largo=1.16, alto=0.94, punta=1.24, giu=-0.4, gobba=0), occhi=dict(aperti=0.56, obliqui=-0.7), ciglia=dict(grosse=3.0, arco=0.8, tono=6.4, y=-1.0, severe=-1.2), labbra=dict(larga=10.8, piene=1.04), pelo=zinco_sunny,
                  veste=camicia_sunny, larga=4, maglia_tono=4.6, dopo=pialla_sunny,
                  materie=dict(pelle=COTTA, nuova=ROSEA, capelli=SCHIARITI, iride=rampa((MARE, 1), (MARE, 5), (MARE, 8), (SISTEMA, 12), (MARE, 12), (MARE, 14)), palme=rampa((CIPRESSO, 5), (VERDE, 9), (VERDE, 11), (VERDE, 12), (VERDE, 14), (LUCI, 14), (NEUTRO, 13)), legno=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 9), (TERRA, 11), (TERRA, 13)), tela=rampa((ASFALTO, 1), (ASFALTO, 4), (ASFALTO, 7), (ASFALTO, 10), (ASFALTO, 12), (NEUTRO, 8), (NEUTRO, 10)),
                               stoffa=rampa((CIPRESSO, 0), (CIPRESSO, 2), (VERDE, 2), (VERDE, 3), (VERDE, 4), (VERDE, 5), (VERDE, 6), (VERDE, 7)), bavero=rampa((CIPRESSO, 0), (CIPRESSO, 2), (VERDE, 2), (VERDE, 3), (VERDE, 4), (VERDE, 5), (VERDE, 6), (VERDE, 7)), maglia=BIANCA, rosso=ROSSO)),
    # il benzinaio: dorme nel furgone accanto alla pista, così la prima corsa è sempre sua
    "stubby": base(stizza=0.3, dietro=stubby_dietro, davanti=stubby_davanti, orecchio=True, scala=(1.16, 0.90), mandibola=0.4, mento=-0.6, lungo=-1.6, paffuto=3.4, collo=5.4, guance=-0.4, rossore=0.8, eta=0.5, rughe=0.5, fronte=False, ispida=1.4, buio=2.4, chiaro=8.6, unto=2.0, sorriso=3.6, sorriso_qua=2.6, alza=2.0,
                   naso=dict(largo=1.22, alto=0.84, punta=1.36, giu=-1.6, gobba=0), occhi=dict(aperti=0.58, obliqui=-0.5, larghi=0.84), ciglia=dict(grosse=3.8, arco=1.5, tono=1.6, y=-1.6, severe=-1.2), labbra=dict(larga=11.2, piene=0.86), pelo=sonno_stubby,
                   veste=camicia_stubby, larga=8, maglia_tono=4.6, dopo=termos_stubby,
                   materie=dict(pelle=MIELE, fronte=ROSEA, cotta=SCOTTATA, capelli=CASTANI, iride=rampa((TERRA, 0), (TERRA, 2), (TERRA, 5), (TERRA, 7), (TERRA, 9), (PAGLIA, 10)), blu=rampa((SISTEMA, 6), (CROMO, 1), (VETRO, 3), (VETRO, 4), (VETRO, 6), (CROMO, 5), (CROMO, 7), (CROMO, 8)), arancio=rampa((TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 8), (TERRA, 9), (TERRA, 10), (TERRA, 11), (TERRA, 12)), smaltato=rampa((VERDE, 1), (VERDE, 2), (VERDE, 4), (VERDE, 5), (VERDE, 7), (VERDE, 8), (VERDE, 9), (VERDE, 11)),
                                stoffa=rampa((MARE, 4), (MARE, 6), (MARE, 8), (MARE, 9), (MARE, 10), (MARE, 11), (MARE, 12), (MARE, 13)), maglia=BIANCA, rosso=ROSSO)),
    # presta su pegno: guarda prima chi entra, poi quello che porta
    "sol": base(stizza=0.4, dietro=sol_dietro, davanti=sol_davanti, orecchio=True, scala=(1.08, 0.97), mandibola=1.8, mento=0.8, lungo=0.4, paffuto=1.2, collo=2.6, guance=0.2, rossore=0.8, eta=0.7, rughe=0.9, fronte=False, buio=2.4, chiaro=8.4, unto=1.8, ghigno="oro", alza=2.2, baffoni=oro_sol, lenti=azzurre_sol,
                naso=dict(largo=1.34, alto=1.06, punta=1.36, giu=0.2, gobba=0), occhi=dict(aperti=0.86, obliqui=-0.3), ciglia=dict(grosse=5.4, arco=1.4, tono=3.8, y=-1.8, severe=-0.6), labbra=dict(larga=12.0, piene=0.90),
                veste=bowling_sol, larga=3, maglia_tono=4.4, dopo=lente_sol,
                materie=dict(pelle=NOCCIOLA, capelli=ARGENTO, iride=rampa((TERRA, 0), (TERRA, 2), (TERRA, 4), (TERRA, 6), (TERRA, 8), (TERRA, 10)), paglia=rampa((TERRA, 4), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (PAGLIA, 13), (LUCI, 14), (NEUTRO, 14)), bordo=rampa((TERRA, 0), (LUCI, 0), (TERRA, 3), (TERRA, 4), (LUCI, 1), (LUCI, 2), (TERRA, 7)), lente=rampa((MARE, 2), (MARE, 3), (MARE, 4), (MARE, 6), (MARE, 7), (MARE, 8), (MARE, 9), (MARE, 10), (MARE, 11), (MARE, 12), (MARE, 13)), chiaro=rampa((MARE, 5), (MARE, 7), (MARE, 9), (MARE, 11), (MARE, 12), (MARE, 13), (MARE, 14), (NEUTRO, 14)), ottone=ORO, ricevuta=rampa((CIELO, 6), (CIELO, 8), (CIELO, 9), (CIELO, 10), (NUVOLE, 13), (NUVOLE, 14), (NUVOLE, 15)), blu=rampa((MARE, 1), (MARE, 3), (MARE, 5), (MARE, 7), (MARE, 9), (MARE, 11), (MARE, 13)),
                             stoffa=rampa((TERRA, 4), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14), (NEUTRO, 13), (NEUTRO, 14)), maglia=BIANCA, rosso=ROSSO)),
    # l'astronomo: è venuto per il cielo buio, ed è rimasto per lo stesso motivo
    "nigel": base(stizza=0.2, dietro=nigel_dietro, davanti=nigel_davanti, orecchio=True, scala=(0.89, 1.01), mandibola=-1.6, mento=0.0, lungo=3.4, collo=-3.0, guance=1.8, rossore=0.9, eta=0.8, rughe=1.2, buio=3.0, chiaro=8.9, unto=1.0, sorriso=-0.2, sorriso_qua=3.0, alza=2.0, sguardo=(0.5, -0.2),
                  naso=dict(largo=0.90, alto=1.26, punta=0.96, giu=1.2, gobba=1.0), occhi=dict(aperti=0.88, obliqui=-0.7), ciglia=dict(grosse=4.8, arco=1.2, tono=3.4, y=-1.6, severe=-0.4), labbra=dict(larga=9.6, piene=0.62), pelo=mezzo_nigel, lenti=tartaruga_nigel,
                  veste=tweed_nigel, larga=-5, maglia_tono=5.2, dopo=tazza_nigel,
                  materie=dict(pelle=PALLIDA, capelli=GRIGI, corno=CORNO, fumo=rampa((NEUTRO, 9), (NEUTRO, 10), (NEUTRO, 11)), iride=rampa((MARE, 1), (MARE, 4), (MARE, 6), (MARE, 8), (MARE, 10), (MARE, 12)), stoffa=rampa((TERRA, 0), (TERRA, 1), (TERRA, 2), (TERRA, 4), (TERRA, 5), (TERRA, 7), (LUCI, 6), (LUCI, 10)), gilet=rampa((PAGLIA, 3), (PAGLIA, 6), (PAGLIA, 8), (PAGLIA, 9), (PAGLIA, 11)), filo=rampa((TERRA, 4), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13)), celeste=rampa((MARE, 4), (MARE, 6), (MARE, 8), (MARE, 9), (MARE, 10), (MARE, 12)),
                               cravatta=rampa((CIPRESSO, 1), (VERDE, 1), (VERDE, 2), (VERDE, 4), (VERDE, 5), (VERDE, 6), (VERDE, 7)), blu=rampa((MARE, 1), (MARE, 3), (CROMO, 4), (CROMO, 5), (CROMO, 7), (CROMO, 9)), maglia=rampa((LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14), (NEUTRO, 13), (NEUTRO, 14), (NEUTRO, 15)), rosso=ROSSO)),
    # insegna fisica alla sera: il risultato lo sa già, vuole vedere la faccia
    "eugene": base(stizza=0.4, dietro=eugene_dietro, davanti=eugene_davanti, orecchio=True, scala=(1.05, 0.98), mandibola=0.4, mento=-0.4, lungo=0.8, paffuto=1.4, collo=1.2, guance=-0.4, eta=0.2, rughe=0.45, buio=1.9, chiaro=7.8, unto=2.0, sorriso=3.4, sorriso_qua=2.6, alza=2.8, sguardo=(1.8, -0.4), baffoni=baffi_eugene, pelo=trattenuto_eugene, lenti=cerotto_eugene,
                   naso=dict(largo=1.22, alto=0.90, punta=1.08, giu=0.0, gobba=0), occhi=dict(aperti=0.96, obliqui=0.2), ciglia=dict(grosse=3.2, arco=1.6, tono=1.2, y=-2.0, severe=-0.6), labbra=dict(larga=10.4, piene=1.10),
                   veste=camicia_eugene, larga=1, maglia_tono=4.4, dopo=regolo_eugene,
                   materie=dict(pelle=SCURA, capelli=NERI, grigi=ARGENTO, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (TERRA, 9)), gesso=rampa((TERRA, 9), (LUCI, 11), (LUCI, 13), (NEUTRO, 13), (NEUTRO, 14)), rosa_=rampa((CIELO, 6), (CIELO, 8), (CIELO, 9), (CIELO, 10), (NUVOLE, 13), (NUVOLE, 14)),
                                stoffa=BIANCA, cravatta=rampa((TERRA, 1), (TERRA, 3), (TERRA, 4), (TERRA, 5), (TERRA, 6), (TERRA, 7), (TERRA, 8)), maglia=BIANCA, rosso=ROSSO)),
    # ripara trattori in fondo alla valle: quello che si aggiusta non si butta, e si aggiusta tutto
    "clem": base(stizza=0.3, dietro=clem_dietro, davanti=clem_davanti, orecchio=True, scala=(0.92, 0.98), mandibola=-0.8, mento=0.4, lungo=1.8, collo=-2.6, guance=2.0, rossore=1.0, eta=1.0, rughe=1.8, fronte=False, buio=2.2, chiaro=8.4, unto=1.6, sorriso=1.0, alza=1.2, sguardo=(0.3, 0.0),
                 naso=dict(largo=1.18, alto=1.18, punta=1.20, giu=1.4, gobba=0.6), occhi=dict(aperti=0.74, obliqui=-0.8), ciglia=dict(grosse=5.0, arco=0.8, tono=4.2, y=-1.4, severe=-0.8), labbra=dict(larga=10.0, piene=0.70), pelo=sole_clem, baffoni=baffoni_clem, lenti=occhialini_clem,
                 veste=lana_clem, larga=-3, maglia_tono=4.4, dopo=oliatore_clem,
                 materie=dict(pelle=COTTA, capelli=CANDIDI, iride=rampa((MARE, 1), (MARE, 5), (MARE, 7), (MARE, 9), (MARE, 11), (MARE, 13)), ferro=rampa((CROMO, 0), (CROMO, 2), (CROMO, 4), (CROMO, 6), (CROMO, 8), (CROMO, 10), (CROMO, 12)), ottone=ORO, paglia=rampa((TERRA, 3), (PAGLIA, 5), (PAGLIA, 7), (LUCI, 10), (LUCI, 11), (LUCI, 12), (PAGLIA, 13), (PAGLIA, 14), (LUCI, 14)), straccio=rampa((MARE, 3), (MARE, 5), (MARE, 7), (MARE, 8), (MARE, 9), (MARE, 10), (MARE, 11)),
                              jeans=rampa((MARE, 0), (MARE, 1), (MARE, 3), (MARE, 4), (MARE, 6), (MARE, 7), (MARE, 8), (MARE, 10)), stoffa=rampa((TERRA, 0), (LUCI, 0), (TERRA, 3), (LUCI, 1), (TERRA, 4), (LUCI, 2), (TERRA, 6), (LUCI, 4)), maglia=BIANCA, rosso=ROSSO)),
    # suona dalle nove alle due: conta in battute anche i semafori
    "vivian": base(stizza=0.4, dietro=vivian_dietro, davanti=vivian_davanti, donna=True, orecchio=True, scala=(0.97, 0.98), mandibola=-1.0, mento=-1.4, lungo=0.6, collo=-5.4, guance=0.5, eta=0.45, rughe=0.5, fronte=False, buio=1.9, chiaro=8.4, unto=2.2, sorriso=2.6, sorriso_qua=0.2, alza=1.8, ciglio=1.4, sguardo=(0.6, 0.1),
                   naso=dict(largo=1.14, alto=0.90, punta=1.0, giu=-0.2, gobba=0), occhi=dict(aperti=0.84, obliqui=0.8), ciglia=dict(grosse=2.0, arco=2.2, tono=0.8, y=-2.2, severe=-0.8), labbra=dict(larga=10.6, piene=1.30), ombretto=True, pelo=mezza_vivian,
                   veste=abito_vivian, larga=-8, maglia_tono=4.4, dopo=guanto_vivian,
                   materie=dict(pelle=EBANO, capelli=NERI, grigi=CANDIDI, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (LUCI, 6)), rossetto=rampa((TERRA, 0), (LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 3), (LUCI, 4), (LUCI, 5)), ombretto=rampa((CIELO, 1), (CIELO, 3), (CROMO, 6), (CROMO, 7), (CROMO, 9)), smalto=rampa((LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 3), (LUCI, 4), (LUCI, 5)),
                                gemma=rampa((CROMO, 3), (CROMO, 5), (CROMO, 7), (CROMO, 9), (CROMO, 10), (CROMO, 11), (NEUTRO, 14), (NEUTRO, 15)), raso=rampa((TERRA, 5), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14), (NEUTRO, 14), (NEUTRO, 15)), stoffa=rampa((SISTEMA, 6), (VETRO, 1), (VETRO, 3), (VETRO, 4), (VETRO, 5), (VETRO, 6), (VETRO, 8), (VETRO, 11)), maglia=NERA, rosso=ROSSO)),
    # vende fiori ai raduni, e canta: in ritardo ci arriva chi ha fretta
    "marigold": base(stizza=0.0, dietro=marigold_dietro, davanti=marigold_davanti, donna=True, scala=(0.95, 0.98), mandibola=-1.2, mento=-1.8, lungo=-0.8, paffuto=0.7, collo=-6.0, guance=-0.3, rossore=1.3, buio=3.2, chiaro=9.0, unto=1.0, sorriso=3.4, sorriso_qua=3.0, alza=0.6, ciglio=0.3, labbro=-0.3, sguardo=(0.4, 0.2),
                     naso=dict(largo=0.90, alto=0.80, punta=1.24, giu=-1.8, gobba=0), occhi=dict(aperti=1.06, obliqui=0.1), ciglia=dict(grosse=2.6, arco=1.4, tono=2.4, y=-1.0, severe=-1.0), labbra=dict(larga=10.8, piene=1.02), pelo=guance_marigold,
                     veste=ricami_marigold, larga=-7, maglia_tono=4.6, dopo=ciocche_marigold,
                     materie=dict(pelle=ROSEA, capelli=RAMATI, rossetto=rampa((TERRA, 5), (NUVOLE, 7), (NUVOLE, 9), (NUVOLE, 10), (NUVOLE, 10), (NUVOLE, 11), (NUVOLE, 12), (NUVOLE, 13)), iride=rampa((MARE, 1), (VERDE, 5), (VERDE, 7), (VERDE, 8), (VERDE, 9), (VERDE, 11)), fiore=rampa((TERRA, 2), (TERRA, 6), (TERRA, 9), (TERRA, 11), (PAGLIA, 10), (PAGLIA, 11), (PAGLIA, 12), (PAGLIA, 13), (PAGLIA, 14)), foglia=rampa((CIPRESSO, 2), (VERDE, 4), (VERDE, 5), (VERDE, 6), (VERDE, 8), (VERDE, 9), (VERDE, 11)), lilla=rampa((CIELO, 1), (CIELO, 3), (CIELO, 4), (CIELO, 5), (CROMO, 8), (CROMO, 10), (NEUTRO, 14)),
                                  legno=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (LUCI, 7), (LUCI, 11), (LUCI, 12)), filo_r=rampa((LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 3), (LUCI, 4), (LUCI, 5)), filo_b=rampa((MARE, 1), (MARE, 3), (MARE, 5), (MARE, 6), (MARE, 8), (MARE, 10)), stoffa=rampa((LUCI, 10), (NEUTRO, 9), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12), (NEUTRO, 13), (NEUTRO, 14), (NEUTRO, 15)), maglia=BIANCA, rosso=ROSSO)),
    # architetta: cemento, vetro, e una sola cosa colorata per stanza
    "claudette": base(stizza=0.9, dietro=claudette_dietro, davanti=claudette_davanti, donna=True, scala=(0.98, 0.98), mandibola=0.8, mento=0.0, lungo=0.6, collo=-5.0, guance=0.8, eta=0.25, buio=2.7, chiaro=9.0, unto=1.4, sorriso=2.6, sorriso_qua=-0.4, alza=2.2, ciglio=0.8, sguardo=(0.7, 0.0),
                      naso=dict(largo=0.96, alto=1.26, punta=0.92, giu=0.8, gobba=1.7), occhi=dict(aperti=0.94, obliqui=0.5), ciglia=dict(grosse=2.8, arco=1.2, tono=0.6, y=-4.6, severe=-0.4), labbra=dict(larga=10.2, piene=0.98), pelo=zigomi_claudette, lenti=bianchi_claudette,
                      veste=ghiaccio_claudette, larga=-7, maglia_tono=4.6, dopo=rotolo_claudette,
                      materie=dict(pelle=AMBRATA, capelli=NERI, iride=rampa((TERRA, 0), (TERRA, 2), (TERRA, 5), (TERRA, 7), (PAGLIA, 8), (PAGLIA, 10)), rossetto=rampa((TERRA, 2), (TERRA, 3), (LUCI, 1), (TERRA, 5), (LUCI, 3), (LUCI, 4), (LUCI, 5)), montatura=rampa((ASFALTO, 10), (NEUTRO, 8), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12), (NEUTRO, 13), (NEUTRO, 14), (NEUTRO, 15)),
                                   cuoio=rampa((SISTEMA, 6), (ASFALTO, 1), (ASFALTO, 3), (ASFALTO, 5), (ASFALTO, 7), (ASFALTO, 10), (ASFALTO, 12), (CROMO, 10)), foglio=rampa((CROMO, 6), (CROMO, 8), (CROMO, 9), (CROMO, 11), (NEUTRO, 13), (NEUTRO, 14), (NEUTRO, 15)), inchiostro=rampa((MARE, 1), (MARE, 2), (MARE, 4), (MARE, 6), (MARE, 8)),
                                   stoffa=rampa((CROMO, 5), (CROMO, 7), (CROMO, 8), (MARE, 10), (CROMO, 10), (MARE, 12), (CROMO, 11), (CROMO, 13)), maglia=BIANCA, rosso=ROSSO)),
    # noleggia sdraio e ombrelloni: il tempo lo misura a ore di noleggio, e il quarto di miglio costa niente
    "frisco": base(stizza=0.2, dietro=frisco_dietro, davanti=frisco_davanti, orecchio=True, scala=(1.13, 0.92), mandibola=2.0, mento=1.0, lungo=-1.2, paffuto=2.6, collo=5.0, guance=-0.6, eta=0.6, rughe=0.8, fronte=False, buio=2.0, chiaro=7.8, unto=2.0, sorriso=3.0, sorriso_qua=2.2, alza=1.8, sguardo=(-0.4, 0.4),
                   naso=dict(largo=1.40, alto=0.98, punta=1.44, giu=-0.6, gobba=0), occhi=dict(aperti=0.70, obliqui=-0.9), ciglia=dict(grosse=4.8, arco=1.2, tono=2.8, y=-0.8, severe=-1.2), labbra=dict(larga=10.8, piene=0.94), pelo=pigro_frisco, baffoni=barba_frisco,
                   veste=righe_frisco, larga=8, maglia_tono=4.4, dopo=biglietti_frisco,
                   materie=dict(pelle=BRONZO, capelli=ARGENTO, iride=rampa((CIPRESSO, 2), (VERDE, 6), (VERDE, 8), (VERDE, 9), (VERDE, 11), (VERDE, 13)), tela=rampa((TERRA, 3), (PAGLIA, 4), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14)), nastro=rampa((MARE, 0), (MARE, 1), (MARE, 3), (MARE, 4), (MARE, 6), (MARE, 8)), ferro=CROMATO, verdino=rampa((CIPRESSO, 3), (CIPRESSO, 6), (CIPRESSO, 8), (CIPRESSO, 9), (CIPRESSO, 11), (CIPRESSO, 13)),
                                arancio=rampa((TERRA, 4), (TERRA, 5), (TERRA, 6), (TERRA, 8), (TERRA, 9), (TERRA, 10), (TERRA, 11), (TERRA, 12)), carta=rampa((TERRA, 7), (LUCI, 10), (LUCI, 12), (PAGLIA, 12), (PAGLIA, 13), (PAGLIA, 14), (PAGLIA, 15)), stoffa=BIANCA, maglia=BIANCA, rosso=ROSSO)),
    # la cassiera: un'eredità intera, contata due volte, e spesa in un'automobile sola
    "mae": base(stizza=0.8, dietro=mae_dietro, davanti=mae_davanti, donna=True, orecchio=True, scala=(1.04, 0.97), mandibola=0.4, mento=-0.8, lungo=-0.8, paffuto=1.5, collo=-3.2, guance=-0.5, rossore=1.5, eta=0.3, rughe=0.45, fronte=False, buio=3.0, chiaro=9.2, unto=1.0, sorriso=2.6, sorriso_qua=1.8, alza=2.0, ciglio=0.8, sguardo=(0.7, 0.1),
                naso=dict(largo=1.02, alto=0.88, punta=1.18, giu=-0.8, gobba=0), occhi=dict(aperti=0.92, obliqui=0.2), ciglia=dict(grosse=1.9, arco=2.6, tono=1.6, y=-4.4, severe=-0.6), labbra=dict(larga=10.2, piene=1.06), ombretto=True, pelo=cortese_mae, baffoni=gomma_mae, lenti=gatto_mae,
                veste=grembiule_mae, larga=0, maglia_tono=4.6, dopo=scontrino_mae,
                materie=dict(pelle=PALLIDA, capelli=COTONATA, iride=rampa((MARE, 1), (MARE, 4), (MARE, 6), (MARE, 8), (MARE, 10), (MARE, 12)), rossetto=rampa((LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 3), (SISTEMA, 7), (LUCI, 4), (LUCI, 5)), ombretto=rampa((MARE, 5), (MARE, 7), (MARE, 9), (MARE, 11), (MARE, 12)), gomma=rampa((CIELO, 5), (CIELO, 6), (CIELO, 7), (CIELO, 8), (CIELO, 9), (NUVOLE, 12)),
                             montatura=NERA, gemma=rampa((CROMO, 5), (CROMO, 7), (CROMO, 9), (CROMO, 10), (CROMO, 11), (NEUTRO, 15)), grembiule=rampa((CIPRESSO, 1), (VERDE, 3), (VERDE, 4), (VERDE, 5), (VERDE, 6), (VERDE, 7), (VERDE, 8), (VERDE, 9)), giallo=rampa((TERRA, 7), (LUCI, 7), (PAGLIA, 10), (PAGLIA, 11), (PAGLIA, 12), (PAGLIA, 13)), carta=rampa((NEUTRO, 7), (NEUTRO, 9), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12), (NEUTRO, 14), (NEUTRO, 15)), stoffa=BIANCA, maglia=BIANCA, rosso=ROSSO)),
    # ---- i sei dell'undicesima ondata ----
    # il pilota rimasto senza squadra: pensa solo alle curve, il dritto è per chi non sa girare
    "boone": base(stizza=0.7, dietro=boone_dietro, davanti=boone_davanti, orecchio=True, scala=(1.07, 0.98), mandibola=2.8, mento=2.0, lungo=0.4, paffuto=0.5, collo=4.0, guance=0.9, rossore=1.4, eta=0.9, rughe=1.5, ispida=0.8, buio=2.0, chiaro=8.4, unto=1.6, sorriso=0.4, sorriso_qua=1.4, alza=0.8, sguardo=(0.9, 0.0),
                  naso=dict(largo=1.26, alto=1.06, punta=1.22, giu=0.6, gobba=1.8), occhi=dict(aperti=0.72, obliqui=-0.6), ciglia=dict(grosse=4.6, arco=0.5, tono=3.4, y=-0.2, severe=0.4), labbra=dict(larga=11.2, piene=0.64), pelo=vento_boone,
                  veste=tuta_boone, larga=6, maglia_tono=4.4, dopo=casco_boone,
                  materie=dict(pelle=COTTA, cotta=rampa((TERRA, 4), (TERRA, 6), (LUCI, 4), (NUVOLE, 9), (LUCI, 5)), capelli=GRIGI, iride=rampa((MARE, 1), (MARE, 4), (MARE, 6), (MARE, 8), (MARE, 10), (MARE, 12)), lente=rampa((CIELO, 1), (CIELO, 3), (CIELO, 5), (CIELO, 7), (CIELO, 8), (CIELO, 9), (CIELO, 10), (CIELO, 12), (CIELO, 13)),
                               cuoio=rampa((SISTEMA, 6), (TERRA, 0), (TERRA, 1), (TERRA, 2), (TERRA, 3), (TERRA, 4), (TERRA, 5), (LUCI, 6), (LUCI, 10), (LUCI, 12)), lana=rampa((TERRA, 5), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14)), olio=rampa((TERRA, 2), (NEUTRO, 5), (TERRA, 5), (LUCI, 6), (LUCI, 10), (LUCI, 11)), nuovo=rampa((NEUTRO, 9), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12), (NEUTRO, 13), (NEUTRO, 14), (NEUTRO, 15)), polvere=rampa((TERRA, 6), (LUCI, 7), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13)),
                               stoffa=BIANCA, maglia=BIANCA, rosso=ROSSO)),
    # il filettatore: mano libera, tutto piano; un'auto la giudica da quanto è vicina a terra
    "rico": base(stizza=0.8, dietro=rico_dietro, davanti=rico_davanti, orecchio=True, scala=(1.0, 0.99), mandibola=0.8, mento=0.6, lungo=0.6, paffuto=0.7, collo=0.4, guance=0.2, eta=0.4, rughe=0.5, fronte=False, buio=2.1, chiaro=8.2, unto=2.2, sorriso=1.6, sorriso_qua=-0.4, alza=1.6, sguardo=(0.2, 0.5),
                 naso=dict(largo=1.10, alto=1.10, punta=1.06, giu=0.8, gobba=0.7), occhi=dict(aperti=0.60, obliqui=-0.5), ciglia=dict(grosse=3.6, arco=1.8, tono=0.9, y=-2.2, severe=-0.8), labbra=dict(larga=10.4, piene=1.0), pelo=calma_rico, baffoni=baffetti_rico,
                 veste=bowling_rico, larga=1, maglia_tono=4.4, dopo=barattolo_rico,
                 materie=dict(pelle=BRONZO, capelli=NERI, grigi=ARGENTO, iride=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (PAGLIA, 6), (PAGLIA, 8)), legnetto=rampa((TERRA, 1), (TERRA, 3), (TERRA, 6), (TERRA, 8), (TERRA, 10), (TERRA, 11), (PAGLIA, 11)), pelo=rampa((TERRA, 1), (TERRA, 3), (TERRA, 5), (LUCI, 6), (LUCI, 10), (LUCI, 11)),
                              avorio=rampa((TERRA, 5), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14), (NEUTRO, 14)), turchese=TURCHESE, ricamo=rampa((LUCI, 10), (LUCI, 11), (LUCI, 13), (LUCI, 14), (NEUTRO, 14)), stoffa=rampa((TERRA, 0), (LUCI, 0), (TERRA, 2), (TERRA, 3), (TERRA, 4), (TERRA, 5), (TERRA, 6), (NUVOLE, 7)), maglia=BIANCA, rosso=ROSSO)),
    # l'istruttrice di guida: allegra, puntigliosa, toglie punti a tutti, anche a chi vince
    "pippa": base(stizza=0.5, dietro=pippa_dietro, davanti=pippa_davanti, donna=True, scala=(1.02, 0.94), mandibola=-0.6, mento=-1.2, lungo=-1.8, paffuto=1.5, collo=-4.6, guance=-0.8, rossore=1.7, buio=3.2, chiaro=8.9, unto=1.0, sorriso=3.0, sorriso_qua=2.4, alza=1.4, ciglio=0.8, sguardo=(0.7, 0.0),
                  naso=dict(largo=0.92, alto=0.84, punta=1.30, giu=-1.8, gobba=0), occhi=dict(aperti=1.14, obliqui=0.1), ciglia=dict(grosse=2.6, arco=1.8, tono=1.6, y=-1.2, severe=-0.8), labbra=dict(larga=10.6, piene=1.0), pelo=allegria_pippa,
                  veste=cappotto_pippa, larga=-6, maglia_tono=4.6, dopo=cartellina_pippa,
                  materie=dict(pelle=ROSEA, capelli=rampa((TERRA, 1), (TERRA, 2), (TERRA, 3), (TERRA, 4), (TERRA, 5), (LUCI, 6), (TERRA, 8), (LUCI, 7), (LUCI, 8), (TERRA, 13)), iride=rampa((CIPRESSO, 2), (VERDE, 5), (VERDE, 7), (VERDE, 9), (VERDE, 10), (VERDE, 12)), rossetto=rampa((LUCI, 1), (LUCI, 2), (NUVOLE, 8), (NUVOLE, 9), (NUVOLE, 10), (LUCI, 5), (NUVOLE, 12)), canarino=rampa((PAGLIA, 6), (PAGLIA, 9), (PAGLIA, 11), (PAGLIA, 12), (PAGLIA, 13), (PAGLIA, 15)),
                               seta=rampa((CIPRESSO, 1), (VERDE, 3), (VERDE, 4), (VERDE, 5), (VERDE, 6), (VERDE, 7), (VERDE, 8), (VERDE, 9), (VERDE, 10)), corno=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 5), (TERRA, 7), (PAGLIA, 6), (LUCI, 7), (LUCI, 11)), faesite=rampa((TERRA, 1), (TERRA, 3), (TERRA, 5), (LUCI, 6), (PAGLIA, 6), (LUCI, 7), (LUCI, 10)), carta=rampa((NEUTRO, 7), (NEUTRO, 9), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12), (NEUTRO, 14), (NEUTRO, 15)), carta_scritta=NERO,
                               stoffa=rampa((TERRA, 6), (PAGLIA, 7), (PAGLIA, 8), (PAGLIA, 9), (PAGLIA, 10), (PAGLIA, 11), (PAGLIA, 12), (PAGLIA, 13), (PAGLIA, 14)), maglia=BIANCA, rosso=ROSSO)),
    # l'autista di rappresentanza, in pensione: ricorda ogni passeggero, e non ne nomina nessuno
    "sterling": base(stizza=0.6, dietro=sterling_dietro, davanti=sterling_davanti, donna=True, orecchio=True, scala=(0.93, 1.0), mandibola=-0.9, mento=-1.0, lungo=1.6, collo=-4.4, guance=1.0, eta=0.5, rughe=0.7, fronte=False, buio=2.0, chiaro=8.6, unto=2.0, sorriso=1.2, sorriso_qua=0.8, alza=1.4, ciglio=0.3, sguardo=(0.5, 0.0),
                     naso=dict(largo=1.16, alto=0.98, punta=1.0, giu=0.2, gobba=0.2), occhi=dict(aperti=0.86, obliqui=0.3), ciglia=dict(grosse=2.2, arco=1.9, tono=4.6, y=0.2, severe=-0.4), labbra=dict(larga=10.2, piene=1.14), pelo=anni_sterling,
                     veste=livrea_sterling, larga=-4, maglia_tono=4.6, dopo=orologio_sterling,
                     materie=dict(pelle=EBANO, capelli=CANDIDI, iride=rampa((SISTEMA, 6), (TERRA, 0), (TERRA, 2), (TERRA, 4), (TERRA, 6), (TERRA, 8)), rossetto=rampa((TERRA, 0), (LUCI, 0), (LUCI, 1), (TERRA, 4), (TERRA, 5), (NUVOLE, 7), (NUVOLE, 9)), berretto=rampa((CROMO, 3), (CROMO, 4), (CROMO, 5), (CROMO, 6), (CROMO, 7), (CROMO, 8), (CROMO, 9), (CROMO, 10)),
                                  vernice=rampa((ASFALTO, 4), (ASFALTO, 8), (ASFALTO, 12), (CROMO, 8), (CROMO, 10), (CROMO, 12)), guanto=rampa((ASFALTO, 11), (NEUTRO, 7), (NEUTRO, 9), (NEUTRO, 10), (NEUTRO, 11), (NEUTRO, 12), (NEUTRO, 13), (NEUTRO, 15)), argento=rampa((CROMO, 2), (CROMO, 4), (CROMO, 6), (CROMO, 7), (CROMO, 8), (CROMO, 10), (CROMO, 11), (CROMO, 13)),
                                  stoffa=rampa((ASFALTO, 0), (ASFALTO, 2), (ASFALTO, 4), (ASFALTO, 5), (ASFALTO, 7), (ASFALTO, 8), (ASFALTO, 10), (ASFALTO, 12)), maglia=BIANCA, rosso=ROSSO)),
    # cerca petrolio, ogni tanto lo trova: generoso e rumoroso, e dell'auto ha un po' paura
    "tex": base(stizza=0.9, dietro=tex_dietro, davanti=tex_davanti, orecchio=True, scala=(1.13, 0.94), mandibola=2.6, mento=1.8, lungo=0.0, paffuto=2.5, collo=6.0, guance=-0.6, rossore=1.0, eta=1.2, rughe=1.4, fronte=False, buio=2.6, chiaro=9.0, unto=2.0, sorriso=3.4, sorriso_qua=3.0, alza=1.6, sguardo=(0.8, 0.0),
                naso=dict(largo=1.46, alto=1.12, punta=1.62, giu=0.2, gobba=0.2), occhi=dict(aperti=0.80, obliqui=-0.6), ciglia=dict(grosse=4.2, arco=1.8, tono=3.0, y=-1.6, severe=-0.8), labbra=dict(larga=12.4, piene=0.86), pelo=rumore_tex,
                veste=giacca_tex, larga=8, maglia_tono=4.6, dopo=chiavi_tex,
                materie=dict(pelle=COTTA, accesa=rampa((TERRA, 1), (TERRA, 2), (TERRA, 5), (TERRA, 7), (TERRA, 8), (CIELO, 8), (CIELO, 9), (LUCI, 8), (CIELO, 10), (CIELO, 11)), capelli=SABBIA, iride=rampa((MARE, 1), (MARE, 4), (MARE, 6), (MARE, 8), (MARE, 10), (MARE, 12)), turchese=rampa((MARE, 3), (CIPRESSO, 7), (CIPRESSO, 9), (SISTEMA, 12), (SISTEMA, 10), (MARE, 13)),
                             feltro=rampa((TERRA, 5), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14), (NEUTRO, 13), (NEUTRO, 14)), cuoio=rampa((TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 4), (TERRA, 6), (LUCI, 6)), filo=rampa((TERRA, 3), (TERRA, 4), (TERRA, 5), (TERRA, 6), (TERRA, 7), (LUCI, 6)),
                             ferro=CROMATO, ottone=ORO, brunito=rampa((TERRA, 1), (NEUTRO, 3), (NEUTRO, 5), (CROMO, 6), (CROMO, 7), (LUCI, 11)), stoffa=rampa((TERRA, 4), (PAGLIA, 5), (LUCI, 6), (LUCI, 7), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13)), maglia=rampa((ASFALTO, 12), (NEUTRO, 8), (CROMO, 9), (CROMO, 10), (CROMO, 11), (NEUTRO, 12), (NEUTRO, 13), (NEUTRO, 15)), rosso=ROSSO)),
    # il saldatore del cantiere navale: contento il venerdì, puntuale il lunedì
    "earl": base(stizza=0.9, dietro=earl_dietro, davanti=earl_davanti, orecchio=True, scala=(1.05, 0.96), mandibola=2.0, mento=1.4, lungo=0.4, paffuto=0.3, collo=4.6, guance=0.5, eta=0.2, buio=1.9, chiaro=7.5, unto=1.9, sorriso=2.0, sorriso_qua=1.0, alza=0.6, sguardo=(0.8, 0.0),
                 naso=dict(largo=1.28, alto=0.98, punta=1.10, giu=0.0, gobba=0.2), occhi=dict(aperti=0.58, obliqui=0.2), ciglia=dict(grosse=4.0, arco=0.7, tono=1.0, y=-0.2, severe=0.2), labbra=dict(larga=11.4, piene=1.16), pelo=cantiere_earl, baffoni=barba_earl,
                 veste=cuoio_earl, larga=5, maglia_tono=4.0, dopo=busta_earl,
                 materie=dict(pelle=SCURA, capelli=NERI, iride=rampa((SISTEMA, 6), (TERRA, 0), (TERRA, 2), (TERRA, 4), (TERRA, 6), (TERRA, 8)), fibra=rampa((CIPRESSO, 0), (CIPRESSO, 1), (CIPRESSO, 2), (CIPRESSO, 3), (CIPRESSO, 4), (CIPRESSO, 5), (CIPRESSO, 7), (CIPRESSO, 9), (CIPRESSO, 11)), vetro=rampa((SISTEMA, 6), (VERDE, 1), (VERDE, 2), (VERDE, 4), (VERDE, 6), (VERDE, 8)),
                              brace=rampa((LUCI, 2), (LUCI, 3), (LUCI, 4), (TERRA, 10), (TERRA, 11), (LUCI, 9), (PAGLIA, 13)), gesso=rampa((CROMO, 7), (CROMO, 9), (NEUTRO, 11), (NEUTRO, 13)), filo=rampa((TERRA, 1), (TERRA, 3), (LUCI, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12)), carta=rampa((TERRA, 6), (LUCI, 10), (LUCI, 11), (LUCI, 12), (LUCI, 13), (LUCI, 14), (NEUTRO, 14)), dollari=rampa((CIPRESSO, 3), (VERDE, 4), (VERDE, 6), (VERDE, 8), (VERDE, 9), (VERDE, 10), (VERDE, 12)),
                              stoffa=rampa((SISTEMA, 6), (TERRA, 0), (TERRA, 1), (TERRA, 3), (TERRA, 4), (TERRA, 5), (LUCI, 6), (LUCI, 10), (LUCI, 11)), maglia=rampa((ASFALTO, 5), (ASFALTO, 9), (ASFALTO, 12), (NEUTRO, 7), (NEUTRO, 8), (NEUTRO, 9), (NEUTRO, 10), (NEUTRO, 11)), rosso=ROSSO)),
}
UMORI = ("serio", "ride", "storto", "chiusi", "parla")
COMUNI = dict(bianco=BIANCO, nero=NERO, oro=ORO, metallo=CROMATO, bocca=BOCCA)


def linea(nome, r, sole):
    """La sagoma: scura in ombra, della tinta profonda di quel materiale dove batte il sole."""
    return r[min(len(r) - 1, 2 if sole else 0)] if nome not in ("bianco", "fumo", "oro") else (r[0] if nome != "fumo" else r[1])


TRAMA = {"": 0.34, "pelle": 0.44, "stoffa": 0.12, "maglia": 0.12, "rosso": 0.3}


def fondo(nome):
    """Quello che non cambia con l'umore: capelli dietro, collo, vestiti, orecchio."""
    p = PILOTI[nome]
    q = Tela(W, H, {**COMUNI, **p["materie"], "peli": p["materie"]["capelli"]})
    p["dietro"](q, p)
    collo(q, p), p["veste"](q, p)
    if p.get("orecchio") or nome in ("milo", "axel", "rex", "dora", "butch", "biff", "frank", "william"):
        orecchio(q, p)
    return q


def ritratto(nome, umore, q):
    p = dict(PILOTI[nome], umore=umore)
    dipingi_viso(q, p, umore)
    if p.get("ispida"):
        ispida(q, p, p["ispida"])
    if p.get("rughe"):
        rughe(q, p, umore, p["rughe"])
    if p.get("lentiggini"):
        lentiggini(q, p)
    naso(q, p)
    if p.get("pelo"):          # la barba di ognuno, sotto la bocca
        p["pelo"](q, p, umore)
    if p.get("barba"):
        barba(q, p, umore)
    bocca(q, p, umore)
    if p.get("baffi"):
        baffi(q, p, umore)
    if p.get("baffi_corti"):
        baffi_corti(q, p, umore)
    if p.get("baffoni"):
        p["baffoni"](q, p, umore)
    g = p["occhi"].get("larghi", 1)
    occhio(q, p, umore, 73.6, 78, 8.2 * g, -1), occhio(q, p, umore, 103.4, 77.4, 7.3 * g, 1)
    sopracciglia(q, p, umore)
    p["davanti"](q, p)
    if p.get("occhiali") and umore != "storto":          # quando perde se li toglie
        occhiali(q, p, umore)
    if p.get("corno"):
        occhiali_corno(q, p, umore)
    if p.get("lenti"):
        p["lenti"](q, p, umore)
    if p.get("scala"):
        proporziona(q, *p["scala"])
    if p.get("dopo"):          # scritte e minuzie, a pixel pieni
        p["dopo"](q, p)
    return q.pixel(TRAMA, linea)


def proporziona(q, sx, sy):
    """Allarga o stringe tutta la figura, tenendo ferma la base del busto: così i corpi non sono tutti della stessa misura."""
    h, w = q.m.shape
    d = (np.arange(w) + 0.5) / K - 86
    if sx < 1:          # chi si stringe tiene comunque le spalle fino al bordo: oltre i 56 pixel dal centro la stoffa si distende
        s = np.interp(np.abs(d), (0, 56, 86), (0, 56 / sx, 86)) * np.sign(d)
    else:
        s = d / sx
    xs = np.clip(s + 86, 0, W - 0.01) * K
    ys = np.clip(((np.arange(h) + 0.5) / K - H) / sy + H, 0, H - 0.01) * K
    z = np.ix_(ys.astype(int), xs.astype(int))
    q.m, q.t = q.m[z], q.t[z]


def _uno(q):
    nome, umori = q
    f = fondo(nome)
    return [ritratto(nome, u, f.copia()) for u in umori]


def tutti(elenco):
    """I disegni di (nome, umore), nell'ordine chiesto: un processo per pilota."""
    from concurrent.futures import ProcessPoolExecutor
    chi = {}
    for n, u in elenco:
        chi.setdefault(n, []).append(u)
    with ProcessPoolExecutor(int(os.environ.get("PROCESSI", 7))) as ex:
        fatti = {(n, u): a for (n, us), aa in zip(chi.items(), ex.map(_uno, chi.items())) for u, a in zip(us, aa)}
    return [fatti[q] for q in elenco]


def main():
    from fogli import impagina, salva
    uscita = Path(os.environ["DATI"]) / "sprite" if "DATI" in os.environ else USCITA          # come fogli.py: si può provare su un'altra cartella dei dati
    elenco = [(n, u) for n in PILOTI for u in UMORI]
    foglio, posti = impagina(tutti(elenco) + [dietro_di(n) for n in PILOTI])
    salva(foglio, PAL, uscita / "piloti.png")
    righe = ["# nome misura  x y larghezza altezza  ancora_x ancora_y (dal bordo del ritaglio)"]
    righe += [f"{n}_{u} 1 {x} {y} {W} {H} {W // 2} {H}" for (n, u), (x, y) in zip(elenco, posti)]
    righe += [f"{n}_fondo 1 {x} {y} {W} {H + 2} {W // 2} {H + 2}" for n, (x, y) in zip(PILOTI, posti[len(elenco):])]
    (uscita / "piloti.fgl").write_text("\n".join(righe) + "\n")
    print(f"{len(PILOTI)} piloti, {len(posti)} disegni, foglio {foglio.shape[1]}×{foglio.shape[0]}")


def tavola(elenco, colonne, ingrandisci, dove):
    righe = (len(elenco) + colonne - 1) // colonne
    t = np.zeros((H * righe, W * colonne), np.uint8)
    for i, a in enumerate(tutti(elenco)):
        z = t[i // colonne * H : i // colonne * H + H, i % colonne * W : i % colonne * W + W]
        z[:] = dietro_di(elenco[i][0])[2:]
        z[a > 0] = a[a > 0]
    Image.fromarray(PAL[t]).resize((t.shape[1] * ingrandisci, t.shape[0] * ingrandisci), 0).save(dove)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--prova"]:
        umore = sys.argv[3] if len(sys.argv) > 3 else "serio"
        chi = sys.argv[4:] or [*PILOTI]
        tavola([(n, umore) for n in chi], min(4, len(chi)), 3, sys.argv[2])
    elif sys.argv[1:2] == ["--uno"]:
        tavola([(sys.argv[2], u) for u in UMORI], 5, 2, sys.argv[3])
    else:
        main()
