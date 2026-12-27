#!/usr/bin/env python3
"""I disegni delle mod d'esempio di mod/: il ritratto di June e la tavolozza sbiadita. Con --prova file.png si guardano soltanto.
Serve anche da modello a chi vuole un pilota suo: le parti (capelli, vestiti, viso) sono quelle di ritratti.py, mescolate."""
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import ritratti as R
from fogli import impagina, salva
from ritratti import (ASFALTO, CIELO, CIPRESSO, LUCI, MARE, NEUTRO, NUVOLE, PAGLIA, TERRA, VERDE, base, rampa, rett, scrivi)

QUI = Path(__file__).resolve().parents[2] / "mod"

# Ventitré anni, vende i biglietti al drive-in e ha visto ogni film sei volte: caschetto ramato, lentiggini, camicia a quadri
R.PILOTI["june"] = base(
    stizza=0.3, dietro=R.nina_dietro, davanti=R.nina_davanti, donna=True, mandibola=-1.0, mento=-1.2, lungo=-0.6, collo=-5.4, guance=0.1, rossore=1.0, lentiggini=True, buio=2.3, chiaro=8.4, ciglio=1.3, sorriso=1.9, alza=1.2,
    naso=dict(largo=0.84, alto=0.84, punta=1.05, giu=-1.2, gobba=0), occhi=dict(aperti=1.16, obliqui=0.8), ciglia=dict(grosse=2.1, arco=1.7, tono=1.8, y=-1.0, severe=-0.6), labbra=dict(larga=10.2, piene=1.18), ombretto=True,
    veste=R.camicia, scollo="tonda", maglia_tono=4.6, quadro=True,
    materie=dict(pelle=R.CHIARA, capelli=R.ROSSI, iride=rampa((VERDE, 1), (VERDE, 4), (VERDE, 7), (VERDE, 9), (VERDE, 11), (VERDE, 13)), rossetto=R.ROSSO, ombretto=rampa((MARE, 4), (MARE, 6), (MARE, 8), (MARE, 9), (MARE, 11)),
                 stoffa=rampa((PAGLIA, 2), (PAGLIA, 4), (PAGLIA, 6), (PAGLIA, 8), (PAGLIA, 10), (PAGLIA, 12), (PAGLIA, 14)), quadro=rampa((TERRA, 1), (TERRA, 2), (TERRA, 3), (TERRA, 5), (TERRA, 6), (TERRA, 8), (TERRA, 10)), maglia=R.BIANCA, filo=R.ORO, rosso=R.ROSSO))

R.LUOGHI.update(
    notte_june=rampa((CIELO, 0), (CIELO, 1), (CIELO, 2), (CIELO, 3), (CIELO, 4), (CIELO, 5), (NUVOLE, 4), (NUVOLE, 6)),
    schermo_june=rampa((ASFALTO, 5), (ASFALTO, 8), (ASFALTO, 11), (NEUTRO, 8), (NEUTRO, 10), (NEUTRO, 12), (NEUTRO, 14), (NEUTRO, 15)),
    lampada_june=rampa((LUCI, 0), (LUCI, 1), (LUCI, 2), (LUCI, 4), (LUCI, 5), (LUCI, 6), (LUCI, 7), (LUCI, 8)),
    siepe_june=rampa((CIPRESSO, 0), (CIPRESSO, 1), (CIPRESSO, 2), (CIPRESSO, 3), (CIPRESSO, 5)))


@R.luogo("june")
def _(q):          # il drive-in dopo il tramonto: lo schermo acceso, le lampadine della biglietteria, i tetti delle auto in fila
    x, y = q.x, q.y
    q.posa(np.ones_like(q.m, bool), "notte_june", 0.8 + 0.045 * y)
    r = np.random.default_rng(69)
    for a, b, c in zip(r.uniform(2, 166, 46), r.uniform(4, 80, 46), r.uniform(0.35, 0.8, 46)):
        q.posa(q.tondo(a, b, c, c), "schermo_june", 4.5 + 3 * c)
    q.posa(y > 108 - 3 * np.sin(x * 0.05), "siepe_june", 1.2), q.posa(rett(q, 0, 124, 168, 166), "siepe_june", 0.4)
    # lo schermo, un po' di sbieco, con una strada che corre nel film
    k = q.forma((104, 30), (166, 24), (166, 92), (104, 84), dritta=True)
    q.posa(q.forma((101, 27), (168, 20), (168, 96), (101, 87), dritta=True), "siepe_june", 0.2), q.posa(k, "schermo_june", 5.2 - 0.03 * (y - 30))
    q.posa(k & (y > 62 + 0.02 * x), "schermo_june", 2.4), q.posa(k & (y > 64) & (np.abs(x - 136) < (y - 62) * 0.7), "schermo_june", 3.6), q.posa(k & (y > 66) & (np.abs(x - 136) < 1.0) & (np.mod(y, 6) < 3), "schermo_june", 7)
    q.posa(q.tondo(136, 60, 9, 9) & k & (y < 64), "schermo_june", 7.0)
    for a in (112, 158):
        q.posa(rett(q, a, 90, a + 2.4, 122), "siepe_june", 0.3)
    # la biglietteria: l'insegna e la fila di lampadine
    q.posa(rett(q, 2, 34, 50, 118), "lampada_june", 0.6), q.posa(rett(q, 4, 62, 48, 100), "lampada_june", 4.4 - 0.04 * np.abs(x - 26)), q.posa(rett(q, 0, 34, 52, 54), "siepe_june", 0.2)
    scrivi(q, "TICKETS", 26, 44, "lampada_june", 6.4)
    for a in np.arange(3, 52, 6.0):
        for b in (35.5, 53):
            q.posa(q.tondo(a, b, 1.5, 1.5), "lampada_june", 7.0)
    for a in (4, 26, 47):
        q.posa(rett(q, a - 1, 62, a + 1, 100), "lampada_june", 0.8)
    for a, l in ((14, 30), (62, 34), (112, 36), (156, 30)):      # i tetti in fila
        q.posa(q.tondo(a, 134, l * 0.5, 13), "notte_june", 2.0 - 0.10 * (y - 126)), q.posa(q.tondo(a, 137, l * 0.42, 10) & (y < 135), "notte_june", 4.6)


def ritratto():
    umori = R.tutti([("june", u) for u in R.UMORI])
    foglio, posti = impagina(umori + [R.dietro_di("june")])
    righe = ["# nome misura  x y larghezza altezza  ancora_x ancora_y (dal bordo del ritaglio)"]
    for u, (x, y) in zip([*R.UMORI, "fondo"], posti):
        h = R.H + 2 * (u == "fondo")
        righe.append(f"june_{u} 1 {x} {y} {R.W} {h} {R.W // 2} {h}")
    d = QUI / "june/dati/sprite"
    d.mkdir(parents=True, exist_ok=True)
    salva(foglio, R.PAL, d / "piloti+june.png")
    (d / "piloti+june.fgl").write_text("\n".join(righe) + "\n")


def diapositiva():
    """Una diapositiva lasciata al sole: i neri si alzano verso il marrone, i blu perdono colore, le luci diventano crema. La prima riga è dei menu e resta com'è."""
    p = np.frombuffer((QUI.parent / "data/palette/tramonto.pal").read_bytes(), np.uint8).reshape(256, 3).astype(float) / 255
    q = p.copy()
    luce = q @ np.array([0.30, 0.59, 0.11])
    q = luce[:, None] + (q - luce[:, None]) * np.array([0.86, 0.74, 0.58])
    q = np.array([0.085, 0.055, 0.045]) + q * np.array([0.93, 0.88, 0.76])
    q[:16] = p[:16]
    d = QUI / "diapositiva_1969/dati/palette"
    d.mkdir(parents=True, exist_ok=True)
    (d / "tramonto.pal").write_bytes(np.clip(np.rint(q * 255), 0, 255).astype(np.uint8).tobytes())


if __name__ == "__main__":
    if sys.argv[1:2] == ["--prova"]:
        R.tavola([("june", u) for u in R.UMORI], 5, 2, sys.argv[2])
    else:
        ritratto(), diapositiva()
