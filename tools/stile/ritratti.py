#!/usr/bin/env python3
"""I ritratti dei piloti: busti di 168 × 164 pixel, girati di poco verso il sole che tramonta a destra.

  python3 tools/stile/ritratti.py                              rifà data/sprite/piloti.png e .fgl
  python3 tools/stile/ritratti.py --prova file.png [umore [nomi]]  una tavola ingrandita, per guardare la mano
  python3 tools/stile/ritratti.py --uno milo file.png          i cinque umori di uno solo

Ogni pilota ha cinque disegni: serio, ride, storto (quando perde), chiude gli occhi, parla. Le facce sono inventate.
Si dipinge come un'illustrazione, dal fondo verso chi guarda: capelli dietro, collo, giacca, viso, occhi, bocca, capelli davanti, accessori.
Il viso è un rilievo illuminato (fronte, zigomi, naso, labbra, mento), i capelli sono ciocche; pennello.py li porta a pixel nelle rampe della tavolozza.
"""
import os
import sys
from math import cos, pi, sin
from pathlib import Path

import numpy as np
from PIL import Image

from paesaggio import ASFALTO, CIELO, CIPRESSO, CROMO, LUCI, MARE, NEUTRO, NUVOLE, PAGLIA, PAL, SISTEMA, TERRA, USCITA, VERDE, c
from pennello import K, Tela, campana, sfuma
from sfondi import sfondo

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


# --------------------------------------------------------------------------------------------------------------------------- il viso

def contorno_viso(p):
    j, m, g = p["mandibola"], p["mento"], p["lungo"]
    if p.get("calvo"):          # la testa intera: non c'è una chioma che copra la calotta
        return [(51.5, 48), (52.5, 62), (55.5, 78), (57 - 0.2 * j, 93), (61.5 - j, 106 + 0.4 * j), (69 - 0.9 * j - 0.5 * m, 117 + 0.4 * g), (79 - m, 125.5 + g), (90, 128 + g), (99.5 + 0.9 * m, 125.5 + g), (107.5 + 0.8 * j, 116.5 + 0.4 * g), (112.6 + 0.6 * j, 104), (115.4, 92), (114.8, 82), (113, 74), (115.6, 62), (116.6, 46), (111, 30), (97, 19.5), (82, 17.5), (66, 23), (55.5, 34)]
    return [(58, 46), (55.5, 62), (56, 78), (57 - 0.2 * j, 93), (61.5 - j, 106 + 0.4 * j), (69 - 0.9 * j - 0.5 * m, 117 + 0.4 * g), (79 - m, 125.5 + g), (90, 128 + g), (99.5 + 0.9 * m, 125.5 + g), (107.5 + 0.8 * j, 116.5 + 0.4 * g), (112.6 + 0.6 * j, 104), (115.4, 92), (114.8, 82), (113, 74), (114.6, 64), (114, 50), (107, 36), (92, 29), (74, 30), (63, 36)]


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
    d = p["donna"]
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
    sg = {"storto": (-1.3, 0.4 + 1.3 * (1 - p["stizza"])), "ride": (0.6, 0.0)}.get(u, (0.8, -0.1))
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
    else:
        giu, su = (2.4, 0) if u == "storto" else (0, p.get("sorriso", 0))
        cl, cr = (x - w, y + giu * 0.9 - su * 0.4 + 0.3), (x + w - 0.8, y + giu - su - 0.5)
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
    if nome in ("milo", "axel", "rex", "dora", "butch", "biff", "frank", "william"):
        orecchio(q, p)
    return q


def ritratto(nome, umore, q):
    p = dict(PILOTI[nome], umore=umore)
    dipingi_viso(q, p, umore)
    if p.get("ispida"):
        ispida(q, p, p["ispida"])
    if p.get("lentiggini"):
        lentiggini(q, p)
    naso(q, p)
    if p.get("barba"):
        barba(q, p, umore)
    bocca(q, p, umore)
    if p.get("baffi"):
        baffi(q, p, umore)
    if p.get("baffi_corti"):
        baffi_corti(q, p, umore)
    occhio(q, p, umore, 73.6, 78, 8.2, -1), occhio(q, p, umore, 103.4, 77.4, 7.3, 1)
    sopracciglia(q, p, umore)
    p["davanti"](q, p)
    if p.get("occhiali") and umore != "storto":          # quando perde se li toglie
        occhiali(q, p, umore)
    if p.get("corno"):
        occhiali_corno(q, p, umore)
    return q.pixel(TRAMA, linea)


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
    with ProcessPoolExecutor(7) as ex:
        fatti = {(n, u): a for (n, us), aa in zip(chi.items(), ex.map(_uno, chi.items())) for u, a in zip(us, aa)}
    return [fatti[q] for q in elenco]


def main():
    from fogli import impagina, salva
    uscita = Path(os.environ["DATI"]) / "sprite" if "DATI" in os.environ else USCITA          # come fogli.py: si può provare su un'altra cartella dei dati
    elenco = [(n, u) for n in PILOTI for u in UMORI]
    foglio, posti = impagina(tutti(elenco) + [sfondo(n) for n in PILOTI])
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
        z[:] = sfondo(elenco[i][0])[2:]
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
