"""Catalogo di 48 schede DOS e dodici nuove. L'indice 0..25 proviene dal primo archivio."""

import json, zlib
from pathlib import Path

models = json.loads(
    zlib.decompress(Path(__file__).with_name("scocche.dat").read_bytes())
)
for m in models:
    m["pixels"] = bytes.fromhex(m["pixels"])
    m["name"] = (
        " ".join(m["name"].split())
        .replace("1957 THUNDERBIRD", "1957 FORD THUNDERBIRD")
        .replace("1961 VALIANT", "1961 PLYMOUTH VALIANT")
        .replace("1963 VALIANT", "1963 PLYMOUTH VALIANT")
    )
from speciali import extra

models.extend(extra)
factory = json.loads(Path(__file__).with_name("trasmissioni.dat").read_text())
assert len(factory) == 48
defaults = [29, 36, 32]


def mid(v):
    return v.get("model", defaults[v["body"]])


def full(v):
    return models[mid(v)]["name"]


def short(v):
    text = full(v)
    for k in (
        "CHEVROLET ",
        "FORD ",
        "PLYMOUTH ",
        "MERCURY ",
        "PONTIAC ",
        "OLDSMOBILE ",
        "DODGE ",
        "CHRYSLER ",
        " STING RAY",
        " FASTBACK",
        " SPORT COUPE",
        " / KING",
    ):
        text = text.replace(k, "")
    return text[:19]


from functools import lru_cache
import random


@lru_cache(64)
def rotation(seed, cycle):
    r = random.Random(seed * 100003 + cycle)
    pool = [*range(25), *range(26, 47)]
    r.shuffle(pool)
    specials = list(range(48, len(models)))
    r.shuffle(specials)
    for n, item in enumerate(specials):
        pool.insert(n * (len(models) - 2) // len(specials), item)
    return pool


def offer_models(seed, day):
    start = 3 * (day - 1)
    size = len(models) - 2
    ids = [rotation(seed, n // size)[n % size] for n in range(start, start + 3)]
    if len(set(ids)) < 3:
        ids[2] = next(n for n in rotation(seed, (start + 2) // size) if n not in ids)
    return ids


def configure(v, model):
    v["model"] = model
    if model < 48:
        v["box"] = [3, 2, 0, 4][factory[model][1]]
    if model >= 48:
        m = models[model]
        v.update(
            torque=m["torque"] + v["serial"] % 17 - 8,
            mass=m["mass"] + v["serial"] % 33 - 16,
            color=m["paint"],
        )
    return v


def family(v):
    i = mid(v)
    return factory[i][0] if i < 48 else (1, 1, 8, 4, 2, 4, 1, 4, 1, 4, 8, 2)[i - 48]
