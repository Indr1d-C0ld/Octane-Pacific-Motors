#!/usr/bin/env python3
"""Aggiunge al carattere fosforo 5×7 i segni che gli mancano e che il garage usa. Lanciarlo due volte non cambia niente.

  python3 tools/stile/glifi.py
"""
import struct
from pathlib import Path

FILE = Path(__file__).resolve().parents[2] / "data/caratteri/fosforo_5x7.fnt"
SEGNI = {"$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."), "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#")}

b = FILE.read_bytes()
assert b[:4] == b"FNT2"
n, p, glifi = struct.unpack("<H", b[9:11])[0], 11, {}
for _ in range(n):
    cp, w, h = struct.unpack("<IBB", b[p : p + 6])
    fine = p + 7 + (w + 7) // 8 * h
    glifi[cp], p = b[p:fine], fine
for s, righe in SEGNI.items():
    glifi[ord(s)] = struct.pack("<IBBb", ord(s), 5, 7, 0) + bytes(int(r.replace("#", "1").replace(".", "0") + "000", 2) for r in righe)
FILE.write_bytes(b[:9] + struct.pack("<H", len(glifi)) + b"".join(glifi[k] for k in sorted(glifi)))
print(len(glifi), "segni")
