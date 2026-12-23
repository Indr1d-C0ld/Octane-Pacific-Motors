#!/usr/bin/env python3
"""Fogli di sprite delle auto: dalle fotografie fitte dell'officina ai pixel veri, ripuliti e impaginati.

  python3 tools/stile/fogli.py [id ...]                 rifà data/sprite/auto/<id>/<quota>_<gradino>.png e .fgl (tutte le auto se non se ne dice una)
  python3 tools/stile/fogli.py --cofano id ...          solo il cofano visto dal posto di guida
  python3 tools/stile/fogli.py --prova id file.png      una tavola sola, per guardare la mano

Serve engine/build/app/officina (engine/costruisci.sh). Ogni pixel dello sprite nasce da 4×4 campioni: vince il pezzo che ne copre di più, il tono si
riduce a campiture di due toni con la scacchiera solo sul confine, i pixel orfani spariscono e la sagoma prende il contorno scuro.
"""
import struct
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

import numpy as np

import palette

RADICE = Path(__file__).resolve().parents[2]
OFFICINA = Path(__import__("os").environ.get("OFFICINA", RADICE / "engine/build/app/officina"))
RAMPE = "SISTEMA ASFALTO NEUTRO TERRA PAGLIA VERDE CIPRESSO MARE CIELO NUVOLE CROMO VETRO VERNICE_A VERNICE_B VERNICE_C LUCI".split()
R = {n: i for i, n in enumerate(RAMPE)}
OMBRA = 1          # indice riservato: non è un colore, scurisce quello che ha sotto
VERNICI = (R["VERNICE_A"], R["VERNICE_C"])


def leggi(percorso):
    d = Path(percorso).read_bytes()
    assert d[:4] == b"OGRZ", percorso
    g = struct.unpack_from("<i", d, 4)[0]
    p = 8
    while p < len(d):
        alta, grad, ang, w, h, ax, ay = struct.unpack_from("<iifiiii", d, p)
        p += 28
        n = w * h * g * g
        s = np.frombuffer(d, np.uint8, 9 * n, p).reshape(9, h * g, w * g)
        p += 9 * n
        yield dict(alta=alta, gradino=grad, angolo=ang, w=w, h=h, ax=ax, ay=ay, grana=g, strati=s)


def blocchi(a, g):
    h, w = a.shape
    return a.reshape(h // g, g, w // g, g).swapaxes(1, 2).reshape(h // g, w // g, g * g)


def riduci(ogg, rampa, tono, g):
    """Un pixel per blocco: (acceso, rampa, tono medio dei campioni di quella rampa)."""
    o, r, t = blocchi(ogg, g), blocchi(rampa, g), blocchi(tono, g).astype(np.float32) / 16
    acceso = (o > 0).sum(2) * 2 >= g * g
    n0 = o.shape[0] * o.shape[1]
    cella = np.repeat(np.arange(n0), g * g)[(o > 0).ravel()]
    voti = np.bincount(cella * 16 + r.ravel()[(o > 0).ravel()], minlength=n0 * 16).reshape(o.shape[:2] + (16,))
    scelta = voti.argmax(2)
    m = (r == scelta[..., None]) & (o > 0)
    n = np.maximum(m.sum(2), 1)
    media = (t * m).sum(2) / n
    # le fughe fra i pannelli e i fili di luce sono più stretti del pixel: se prendono un terzo del blocco vincono loro, altrimenti niente vie di mezzo
    scuro, chiaro = ((t < 1.5) & m).sum(2), ((t > 9.5) & m).sum(2)
    vernice = np.isin(scelta, VERNICI)
    media = np.where(vernice & (scuro * 3 >= n) & (media > 2), 1.0, media)
    media = np.where(vernice & (chiaro * 5 >= n * 2) & (media < 10), 10.6, media)
    return acceso, scelta.astype(np.uint8), media


def vicini(a, raggio=1):
    p = np.pad(a, raggio, mode="edge")
    h, w = a.shape
    return [p[raggio + dy : raggio + dy + h, raggio + dx : raggio + dx + w] for dy in range(-raggio, raggio + 1) for dx in range(-raggio, raggio + 1) if dx or dy]


def campiture(tono, rampa, passo=2.0):
    """Toni a gradini. La scacchiera sta solo sul confine fra due campiture che sfumano, larga due pixel: come la metterebbe una mano."""
    h, w = tono.shape
    q = tono / passo
    b = np.round(q)
    yy, xx = np.mgrid[0:h, 0:w]
    sopra, dolce = b.copy(), np.ones((h, w), bool)
    for vb, vq, vr in zip(vicini(b, 1), vicini(q, 1), vicini(rampa, 1)):
        stessa = vr == rampa
        sopra = np.where(stessa, np.maximum(sopra, vb), sopra)
        dolce &= ~stessa | (np.abs(vq - q) < 0.30)
    b = np.where(dolce & (sopra == b + 1) & (((xx + yy) & 1) == 1), b + 1, b)
    return np.clip(b * passo, 0, 15).astype(np.uint8)


def orfani(ind, acceso, giri=2):
    """Un pixel solo, diverso da tutti i vicini, è sporco: prende il colore che lo circonda di più."""
    for _ in range(giri):
        p = np.pad(ind, 1, mode="edge").astype(np.int32)
        vic = np.stack([p[1 + dy : p.shape[0] - 1 + dy, 1 + dx : p.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy])
        solo = (vic != ind).all(0) & acceso
        if not solo.any():
            break
        v = np.sort(vic[:, solo], axis=0)
        conta = np.stack([(v == v[i]).sum(0) for i in range(8)])
        ind = ind.copy()
        scelto = v[conta.argmax(0), np.arange(v.shape[1])]
        ind[solo] = np.where(scelto == 0, ind[solo], scelto)
    return ind


def contorno(ind, acceso, scuri):
    """L'ultimo pixel della sagoma diventa scuro, della sua stessa famiglia: così l'auto si stacca da qualunque fondo."""
    p = np.pad(acceso, 1)
    dentro = p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
    bordo = acceso & ~dentro
    # e subito sotto il contorno, dove la lamiera guarda il cielo, corre un filo di luce
    r, t = ind // 16, ind % 16
    filo = acceso & ~bordo & (~p[:-2, 1:-1] | np.pad(bordo, 1)[:-2, 1:-1] & ~np.pad(acceso, 2)[:-4, 2:-2]) & np.isin(r, VERNICI) & (t > 4)
    ind = np.where(filo, r * 16 + np.minimum(t + 4, 13), ind)
    return np.where(bordo, scuri[ind // 16], ind)


# caratteri 4×6 per le targhe, una riga per bit
LETTERE = {k: [int(x, 16) for x in v] for k, v in {
    "A": "699f99", "B": "e9e99e", "C": "788887", "D": "e9999e", "E": "f8e88f", "F": "f8e888", "G": "78b997", "H": "99f999", "I": "722227", "J": "711196", "K": "9acca9",
    "L": "88888f", "M": "9ff999", "N": "9ddbb9", "O": "699996", "P": "e99e88", "Q": "6999b7", "R": "e99ea9", "S": "78611e", "T": "f44444", "U": "999996", "V": "999aa4",
    "W": "999ff9", "X": "996699", "Y": "997116", "Z": "f1248f", "0": "699996", "1": "262227", "2": "69124f", "3": "e1611e", "4": "99f111", "5": "f8e11e", "6": "68e996",
    "7": "f12444", "8": "696996", "9": "699716", " ": "000000"}.items()}


def targa(ind, testo):
    """Le lettere sulla targa: dritte, un pixel alla volta, seguendo l'inclinazione della lamiera."""
    ys, xs = np.nonzero(ind == 3)
    if len(xs) < 40:
        return ind
    x0, x1 = xs.min(), xs.max()
    centro = np.array([ys[xs == x].mean() if (xs == x).any() else np.nan for x in range(x0, x1 + 1)])
    largo, alto = x1 - x0 + 1, np.bincount(xs - x0).max()
    n = len(testo)
    ind = ind.copy()
    if alto >= 8 and largo >= 5 * n - 1:
        passo, forma = 5, LETTERE
    elif alto >= 4 and largo > 12:      # troppo piccola per leggerla: restano i segni
        for x in range(x0 + 2, x1 - 1):
            if (x - x0) % 4 < 3 and np.isfinite(centro[x - x0]) and (x - x0) * 2 // largo != 1 - (largo % 2):
                y = int(round(centro[x - x0]))
                ind[y : y + max(1, alto // 4), x] = 6
        return ind
    else:
        return ind
    sx = x0 + (largo - (passo * n - 1)) // 2
    for i, c in enumerate(testo):
        for j in range(4):
            x = sx + i * passo + j
            if not (x0 <= x <= x1 and np.isfinite(centro[x - x0])):
                continue
            y = int(round(centro[x - x0] - 2.5))
            for k in range(6):
                if forma[c][k] >> (3 - j) & 1 and ind[y + k, x] == 3:
                    ind[y + k, x] = 6
    return ind


# il tono del contorno per ogni rampa
SCURI = np.array([r * 16 + {R["VERNICE_A"]: 1, R["VERNICE_C"]: 0, R["CROMO"]: 1, R["VETRO"]: 0, R["LUCI"]: 0}.get(r, 0) for r in range(16)], np.uint8)
SCURI[0] = 16


def sprite(f, testo):
    """Gli strati di una vista, in indici della tavolozza: la scocca e, sotto, ruote e ombra, da ferme e di corsa."""
    g = f["grana"]
    s = f["strati"]
    grande = f["gradino"] <= 6
    acc, ra, to = riduci(s[0], s[1], s[2], g)
    ruota = blocchi(s[0], g)
    di_ruota = (ruota == 2).sum(2) > (ruota == 1).sum(2)
    ind = ra * 16 + np.where(ra == R["LUCI"], np.round(to), campiture(to, ra, 2.0 if grande else 1.0)).astype(np.uint8)
    ind[(ra == 0) & acc] = 3
    ind[~acc] = 0
    ind[(ind == 0) & acc] = 16
    if grande:
        ind = orfani(ind, acc)
    if f["gradino"] <= 7:
        ind = contorno(ind, acc, SCURI)
    if abs(f["angolo"]) < 60:
        ind = targa(ind, testo)
    scocca = np.where(acc & ~di_ruota, ind, 0).astype(np.uint8)
    # l'ombra: tono 0..15 = quanto si è dentro; il bordo si sfrangia a scacchiera
    om = blocchi(np.where(s[3] == 3, s[5], 0), g).mean(2) / 16
    yy, xx = np.mgrid[0 : f["h"], 0 : f["w"]]
    ombra = (om > 3.0) | ((om > 0.8) & (((xx + yy) & 1) == 0))
    sotto = []
    for k in (3, 6):     # ferme e in corsa
        a2, r2, t2 = riduci(np.where(s[k] == 2, 2, 0), s[k + 1], s[k + 2], g)
        i2 = r2 * 16 + campiture(t2, r2, 2.0 if grande else 1.0)
        i2[i2 == 0] = 16
        if grande:
            i2 = orfani(i2, a2, 1)
        sotto.append(np.where(a2, i2, np.where(ombra, OMBRA, 0)).astype(np.uint8))
    return scocca, *sotto


def tavolozza(scheda=None):
    p = np.frombuffer((RADICE / "data/palette/tramonto.pal").read_bytes(), np.uint8).reshape(256, 3).copy()
    if scheda:      # l'anteprima con i colori veri dell'auto
        for banco, c in ((12, scheda["colori"][scheda["colore"]]), (14, scheda.get("seconda_tinta", [26, 26, 30]))):
            p[banco * 16 : banco * 16 + 16] = palette.vernice(tuple(c))
    return p


def scheda(id_):
    return tomllib.loads((RADICE / f"data/modelli/{id_}.toml").read_text())


def chiama(*argomenti):
    r = subprocess.run([str(OFFICINA), *map(str, argomenti)], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr)
    return r.stdout.strip()


def prova(id_, uscita, angoli="0,20,-35,90", gradini="1,3,5", quote="alta"):
    from PIL import Image
    sch = scheda(id_)
    pal = tavolozza(sch)
    with tempfile.TemporaryDirectory() as d:
        chiama(id_, f"{d}/x", "--angoli", angoli, "--gradini", gradini, "--quote", quote)
        v = [(f, *sprite(f, sch.get("targa", "OCT 965"))) for f in leggi(f"{d}/x")]
    righe = {}
    for f, a, b, _ in v:
        righe.setdefault(f["gradino"], []).append(np.where(a > 0, a, b))
    alto = sum(max(i.shape[0] for i in r) for r in righe.values())
    largo = max(sum(i.shape[1] for i in r) for r in righe.values())
    t = np.full((alto, largo), 16 + 6, np.uint8)
    y = 0
    for r in righe.values():
        x = 0
        for i in r:
            z = t[y : y + i.shape[0], x : x + i.shape[1]]
            z[:] = np.where(i == OMBRA, 17, np.where(i > 0, i, z))
            x += i.shape[1]
        y += max(i.shape[0] for i in r)
    Image.fromarray(pal[t]).save(uscita)
    print(uscita, t.shape[::-1])


LARGO = 2048       # del foglio


def ritaglia(a):
    ys, xs = np.nonzero(a)
    if not len(xs):
        return a[:1, :1], 0, 0
    x, y = xs.min(), ys.min()
    return a[y : ys.max() + 1, x : xs.max() + 1], int(x), int(y)


def impagina(pezzi):
    """Dispone i pezzi su scaffali, dal più alto al più basso; i pezzi uguali si mettono una volta sola. Restituisce il foglio e la posizione di ognuno."""
    posti, visti, x, y, alto = [None] * len(pezzi), {}, 0, 0, 0
    for i in sorted(range(len(pezzi)), key=lambda i: (-pezzi[i].shape[0], -pezzi[i].shape[1])):
        a = pezzi[i]
        chiave = (a.shape, a.tobytes())
        if chiave in visti:
            posti[i] = visti[chiave]
            continue
        if x + a.shape[1] > LARGO:
            x, y, alto = 0, y + alto, 0
        alto = max(alto, a.shape[0])
        posti[i] = visti[chiave] = (x, y)
        x += a.shape[1]
    foglio = np.zeros((y + alto, LARGO), np.uint8)
    for a, (x, y) in zip(pezzi, posti):
        foglio[y : y + a.shape[0], x : x + a.shape[1]] = a
    return foglio, posti


def salva(foglio, pal, percorso):
    from PIL import Image
    im = Image.fromarray(foglio, "P")
    im.putpalette(pal.tobytes())
    im.save(percorso, optimize=True, transparency=0)


def lotto(lavoro):
    """Un pezzo di foglio, in un processo suo: (alta, gradino, angolo, ancora, strati ritagliati) di ogni vista."""
    id_, testo, quota, gradini, angoli = lavoro
    with tempfile.TemporaryDirectory() as d:
        chiama(id_, f"{d}/x", "--gradini", gradini, "--quote", quota, *(["--angoli", angoli] if angoli else []))
        return [(f["alta"], f["gradino"], f["angolo"], f["ax"], f["ay"], [ritaglia(a) for a in sprite(f, testo)]) for f in leggi(f"{d}/x")]


STRATI = ("scocca", "ruote", "ruote_mosse")


def cofano(id_):
    """Quello che si vede oltre il parabrezza dal posto di guida: un'immagine sola, grande come lo schermo."""
    sch = scheda(id_)
    with tempfile.TemporaryDirectory() as d:
        chiama(id_, f"{d}/x", "--cofano", 1)
        a, b, _ = sprite(next(leggi(f"{d}/x")), sch.get("targa", ""))
    (USCITA / id_).mkdir(parents=True, exist_ok=True)
    salva(np.where(a > 0, a, b), tavolozza(sch), USCITA / id_ / "cofano.png")


def fogli_auto(id_, processi=8):
    from concurrent.futures import ProcessPoolExecutor
    sch = scheda(id_)
    testo = sch.get("targa", "OCT 965")
    angoli = [0] + [s * a / 10 for a in [*range(25, 300, 25), *range(300, 1800, 50)] for s in (1, -1)] + [180]
    lavori = []
    for quota, primo, n in (("alta", 1, 7), ("bassa", 0, 11)):      # come in grafica/scala_sprite.hpp
        for g in range(primo, n):      # le viste grandi si dividono in più lotti, le piccole stanno insieme
            parti = max(1, 6 >> g)
            for k in range(parti):
                lavori.append((id_, testo, quota, g, ",".join(map(str, angoli[k::parti]))))
    with ProcessPoolExecutor(int(__import__("os").environ.get("PROCESSI", processi))) as ex:
        viste = [v for l in ex.map(lotto, lavori) for v in l]
    viste.sort(key=lambda v: (v[0], v[1], v[2]))
    pal = tavolozza(sch)
    (USCITA / id_).mkdir(parents=True, exist_ok=True)
    peso = 0
    for quota, gradino in sorted({(v[0], v[1]) for v in viste}):
        mie = [v for v in viste if v[:2] == (quota, gradino)]
        foglio, posti = impagina([a for v in mie for a, _, _ in v[5]])
        nome = USCITA / id_ / f"{'alta' if quota else 'bassa'}_{gradino}"
        salva(foglio, pal, f"{nome}.png")
        righe = ["# angolo strato  x y larghezza altezza  ancora_x ancora_y (dal bordo del ritaglio)"]
        for k, (v, s) in enumerate((v, s) for v in mie for s in range(3)):
            a, x, y = v[5][s]
            righe.append(f"{v[2]:g} {STRATI[s]} {posti[k][0]} {posti[k][1]} {a.shape[1]} {a.shape[0]} {v[3] - x} {v[4] - y}")
        Path(f"{nome}.fgl").write_text("\n".join(righe) + "\n")
        peso += Path(f"{nome}.png").stat().st_size
    print(f"{id_}: {len(viste)} viste, {peso / 1e6:.2f} MB")


USCITA = RADICE / "data/sprite/auto"

if __name__ == "__main__":
    if sys.argv[1:2] == ["--prova"]:
        prova(*sys.argv[2:])
    elif sys.argv[1:2] == ["--cofano"]:
        for id_ in sys.argv[2:]:
            cofano(id_)
    else:
        for id_ in sys.argv[1:] or sorted(p.stem for p in (RADICE / "data/modelli").glob("*.toml")):
            cofano(id_)
            fogli_auto(id_)
