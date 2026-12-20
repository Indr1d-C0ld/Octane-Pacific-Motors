"""Ricostruisce le risorse grafiche dalle cartelle DOS, senza eseguire programmi DOS."""

import argparse
import hashlib
import json
from pathlib import Path
import re
from struct import unpack_from
import tempfile
import zlib
import numpy as np

ROOT = Path(__file__).resolve().parent
SOURCES = (
    (
        "HOT_DATA",
        "c9c644ac361d3ec0617845e5a89c8fc89ae7e3bd08fcbd8adfb1f9b6bbb5ce0a",
        "fe93bbab17723221c997837da4562c8edfd5ec789efc91f9f60bcb682b24b835",
    ),
    (
        "SR2_DATA",
        "8e3393ae7e2b54eb14431b12ef4b86197029abbf00b6046eecce6957e17d3644",
        "56ace833dc4e2067eb3ca8d2a684a660f61c86d2b456366dd22c6004bbc5f7f7",
    ),
)


def read(folder, name, digest):
    path = next((p for p in folder.iterdir() if p.name.upper() == name), folder / name)
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(
            f"{path} non corrisponde all'edizione supportata. SHA-256 atteso {digest}"
        )
    return data


def word(data, pos):
    return unpack_from("<H", data, pos)[0]


def library(data, old):
    stride = 30 if old else 28
    n = word(data, 0)
    pos = 3 + n * stride
    result = []
    counts = (1, 1, 2, 3, 4, 2, 3, 5, 6, 6, 4, 7, 7, 5, 8, 8)
    for i in range(n):
        header = 2 + i * stride
        w, h = unpack_from("<HH", data, header)
        size = word(data, header + stride - 2)
        keys = data[header + 6 + old : header + 22 + old]
        seq = iter(data[pos : pos + size - 1])
        pos += size
        planes = bytearray()
        for c in seq:
            if c in (0, 255):
                planes.extend([c] * (1 + next(seq, 0)))
            elif c in keys:
                k = keys.index(c)
                planes.extend(
                    [255 if k in (1, 5, 6, 8, 10, 11, 13, 14) else 0] * counts[k]
                )
            else:
                planes.append(c)
        bits = np.unpackbits(np.frombuffer(planes, dtype=np.uint8)).reshape(-1, h, w)
        pixels = sum(layer * (1 << j) for j, layer in enumerate(bits)) * (
            255 // ((1 << len(bits)) - 1) // 17
        )
        result.append([w, h, pixels.tobytes().hex()])
    return result


def title(raw, i):
    name = re.sub(rb"[^ -_a-z{|}~]+", b" ", raw).decode().strip().rstrip(".")
    name = (
        name.replace("2-dr", "")
        .replace("2dr", "")
        .replace(". Customized deuce coupe", " Deuce Coupe")
        .replace("Customized", "")
        .strip(" .")
        .upper()
    )
    if "CORVETTE" in name and "CHEVROLET" not in name:
        name = name[:5] + "CHEVROLET " + name[5:]
    name = (
        name.replace("T-BIRD", "THUNDERBIRD")
        .replace("OLDS ", "OLDSMOBILE ")
        .replace("G.T.O", "GTO")
    )
    return name + {
        25: " / KING",
        47: " / KING",
        29: " FASTBACK",
        5: " STING RAY",
        36: " STING RAY",
    }.get(i, "")


def build(first, second):
    cars = []
    panels = []
    layers = {}
    drivers = []
    rims = []
    for old, folder, (name, digest, libhash) in zip(
        (True, False), (first, second), SOURCES
    ):
        game = "sr1" if old else "sr2"
        data = read(folder, name, digest)
        lib = library(read(folder, "LIB2", libhash), old)
        base = 1904 if old else 2052
        for i in range(22):
            off = 18 * i
            idx = word(data, off + 4) - 1000
            text = base + word(data, off + 6)
            pilot = re.match(rb"[A-Za-z ]+", data[text:])[0].decode().upper()
            w, h, pix = lib[idx]
            drivers.append(
                dict(
                    name=pilot,
                    w=w,
                    h=h,
                    sprite=idx,
                    stats=list(data[off : off + 3]),
                    pixels=pix,
                )
            )
        for i in range(26 if old else 22):
            off = 396 + i * (10 if old else 20)
            pos = base + word(data, off + (6 if old else 12))
            idx = word(data, off + (8 if old else 16)) - 1000
            w, h, pix = lib[idx]
            at = (916 if old else 1056) + 12 * i
            a = data[at : at + 12]
            cars.append(
                dict(
                    name=title(data[pos : data.index(0, pos)], len(cars)),
                    w=w,
                    h=h,
                    wheels=[a[0] + 16, a[1] + 16],
                    game=game,
                    sprite=idx,
                    offset=at,
                    price=word(data, off),
                    pixels=pix,
                )
            )
            refs = unpack_from("<5H", data, (656 if old else 836) + 10 * i)
            pieces = []
            for ref, x, y in [
                (refs[1], a[4], 0),
                (refs[4], a[8], a[9]),
                (refs[3], 0, a[7]),
            ]:
                if not ref:
                    pieces.append(None)
                    continue
                key = f"{game}/{ref - 1000:03}"
                layers[key] = lib[ref - 1000]
                pieces.append([key, x, y])
            panels.append(pieces)
        for start in (65, 28, 106) if old else (50, 14, 84):
            frames = []
            for idx in range(start, start + 4):
                w, h, pix = lib[idx]
                values = bytes.fromhex(pix)
                width = max(k % w for k, v in enumerate(values) if v) + 1
                frames.append(
                    [
                        1000 + idx,
                        width,
                        h,
                        w,
                        bytes(
                            {0: 255, 1: 0, 2: 4, 4: 8, 5: 11}[v] for v in values
                        ).hex(),
                    ]
                )
            rims.append(frames)
    parts = {i: lib[i] for i in (62, 64, 65, 68, 70, 77, 78, 79, 80, 196, 208)}
    return dict(
        scocche=cars,
        piloti=drivers,
        cerchi=rims,
        pannelli=[panels, layers, [70, 70, 15, 15]],
        organi=parts,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sr1", type=Path)
    parser.add_argument("sr2", type=Path)
    args = parser.parse_args()
    target = ROOT / "gioco"
    try:
        records = build(args.sr1, args.sr2)
        with tempfile.TemporaryDirectory(dir=target) as work:
            for key, items in records.items():
                output = Path(work) / (key + ".dat")
                output.write_bytes(
                    zlib.compress(
                        json.dumps(items).encode(), -1 if key == "piloti" else 9
                    )
                )
            for path in Path(work).iterdir():
                path.replace(target / path.name)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print("Risorse pronte. Avvia il gioco con python3 gioco/pacific.py")


if __name__ == "__main__":
    main()
