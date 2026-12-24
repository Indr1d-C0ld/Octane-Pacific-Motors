#!/usr/bin/env python3
"""Controlla data/usato: limiti di lunghezza, zone, nomi del catalogo, testi mai ripetuti.

  python3 tools/stile/usato_controlla.py [id ...]       tutte le auto se non se ne dice una; DATI=<cartella> per un banco di lavoro
"""
import os
import re
import sys
import tomllib
from pathlib import Path

DATI = Path(os.environ.get("DATI", Path(__file__).resolve().parents[2] / "data"))
ZONE = {"fuori", "cofano", "sotto", "dentro", "prova"}
CHI = {"vedova", "piazzista", "aviere", "contadino", "studente", "meccanico", "demolitore", "padre", "concessionaria", "smanettone", "dottore", "maestra"}
ATTREZZI = {"torcia", "calamita", "compressimetro"}
VUOTE = {"della", "delle", "dello", "degli", "dalla", "nella", "sulla", "dietro", "davanti", "sotto", "sopra", "vecchio", "vecchia"}
guai = []


def controlla(id_, tutti):
    p = DATI / "usato" / f"{id_}.toml"
    male = lambda s: guai.append(f"{id_}: {s}")
    try:
        t = tomllib.loads(p.read_text())
        cat = tomllib.loads((DATI / "officina" / f"{id_}.toml").read_text()) if id_ != "comuni" else {}
        colori = tomllib.loads((DATI / "modelli" / f"{id_}.toml").read_text())["colori"] if id_ != "comuni" else {}
    except (OSError, tomllib.TOMLDecodeError) as e:
        return male(str(e))
    comuni = id_ == "comuni"
    if not comuni:
        a, b = t.get("fascia", (0, 0))
        if not 0 < a < b: male("fascia sbagliata")
        if t.get("rarita") not in (1, 2, 3, 4, 5): male("rarita da 1 a 5")
        if not 0 <= t.get("km", (1, 0))[0] < t["km"][1]: male("km sbagliati")

    def testo(dove, chiave, q, massimo):
        s = q.get(chiave, "")
        if not s or len(s) > massimo: male(f"{dove}: `{chiave}` di {len(s)} caratteri, il massimo è {massimo}")
        if s and s[-1] not in ".?!»": male(f"{dove}: `{chiave}` non finisce con un punto")
        if s in tutti: male(f"{dove}: `{chiave}` già usato in {tutti[s]}")
        tutti[s] = id_

    difetti, normali = t.get("difetto", []), t.get("normale", [])
    if not comuni and not 6 <= len(difetti) <= 8: male(f"{len(difetti)} difetti, ne servono da 6 a 8")
    if not comuni and not 6 <= len(normali) <= 8: male(f"{len(normali)} stranezze, ne servono da 6 a 8")
    if len({d.get("id") for d in difetti}) != len(difetti): male("due difetti con lo stesso id")
    for d in difetti:
        n = d.get("nome", "?")
        if set(d) - {"id", "nome", "zona", "segno", "testo", "costo", "cambia", "attrezzo"}: male(f"{n}: voci sconosciute {set(d) - {'id', 'nome', 'zona', 'segno', 'testo', 'costo', 'cambia', 'attrezzo'}}")
        if not re.fullmatch(r"[a-z][a-z0-9_]*", d.get("id", "")): male(f"{n}: id")
        if n != n.upper() or not 0 < len(n) <= 24: male(f"{n}: nome in maiuscolo, al massimo 24 caratteri")
        if d.get("zona") not in ZONE: male(f"{n}: zona")
        if not isinstance(d.get("costo"), int) or not 5 <= d["costo"] <= 600: male(f"{n}: costo")
        if "attrezzo" in d and d["attrezzo"] not in ATTREZZI: male(f"{n}: attrezzo")
        testo(n, "segno", d, 118), testo(n, "testo", d, 130)
        spia = [w for w in re.findall(r"[a-zàèéìòù]{5,}", n.lower()) if w not in VUOTE and w[:-1] in d.get("segno", "").lower()]
        if spia: male(f"{n}: il segno dice già la diagnosi ({', '.join(spia)})")
        for c in d.get("cambia", []):
            if not re.fullmatch(r"[a-z_]+\.[a-z_0-9]+ [*+-] [0-9.]+", c): male(f"{n}: modifica «{c}»")
    for q in normali:
        if set(q) - {"zona", "segno", "testo"}: male(f"stranezza: voci sconosciute {set(q)}")
        if q.get("zona") not in ZONE: male("stranezza: zona")
        testo("stranezza", "segno", q, 118), testo("stranezza", "testo", q, 130)
    if comuni: return
    if len({d.get("zona") for d in difetti}) < 4: male("i difetti coprono meno di quattro zone")
    if {q.get("zona") for q in normali} != ZONE: male(f"zone senza stranezze: {ZONE - {q.get('zona') for q in normali}}")
    if sum(bool(d.get("cambia")) for d in difetti) < 4: male("meno di quattro difetti che si sentono guidando")
    if sum("attrezzo" in d for d in difetti) > 2: male("più di due difetti vogliono un attrezzo")
    annunci = t.get("annuncio", [])
    if not 4 <= len(annunci) <= 6: male(f"{len(annunci)} annunci, ne servono da 4 a 6")
    if len({a.get("chi") for a in annunci}) != len(annunci): male("due annunci dello stesso venditore")
    for a in annunci:
        n = f"annuncio di {a.get('chi')}"
        if set(a) - {"chi", "testo", "stato", "storia", "colore", "pezzi", "stile", "prezzo"}: male(f"{n}: voci sconosciute")
        if a.get("chi") not in CHI: male(f"{n}: venditore sconosciuto")
        testo(n, "testo", a, 150), testo(n, "storia", a, 130)
        s = a.get("stato", (1, 0))
        if not 0 <= s[0] < s[1] <= 1: male(f"{n}: stato")
        if "colore" in a and a["colore"] not in colori: male(f"{n}: colore {a['colore']}")
        for elenco, chiave in (("pezzo", "pezzi"), ("stile", "stile")):
            for k, v in a.get(chiave, {}).items():
                x = [z for z in cat.get(elenco, []) if z["id"] == k]
                if not x or v not in [s["nome"] for s in x[0]["scelte"]]: male(f"{n}: {chiave} {k} = «{v}» non è nel catalogo")


ids = sys.argv[1:] or sorted(p.stem for p in (DATI / "usato").glob("*.toml"))
visti = {}
for i in ids: controlla(i, visti)
print("\n".join(guai) or f"{len(ids)} file, tutto a posto")
sys.exit(bool(guai))
