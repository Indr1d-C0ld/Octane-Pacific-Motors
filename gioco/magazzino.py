"""Motori completi e scorte. Le matrici 3x9 e 9x3 provengono dal modulo SR2."""

import json, random, pneumatici, rapporti
from pathlib import Path
from math import ceil
from modelli import mid, family, short
from motore import options, parts, cost, consumables, keys, mount
from preparazione import kit
from usura import groups

data = json.loads(Path(__file__).with_name("alimentazione.dat").read_text())
families = {1: "GM", 2: "FORD", 4: "CHRYSLER", 8: "AMC"}
# Nome, coppia nominale, differenza in kg rispetto al gruppo fornito con la vettura.
blocks = {
    1: [("V6", 227, -46), ("V8 327", 357, 4), ("V8 427", 469, 68)],
    2: [("V6", 222, -48), ("V8 302", 345, -6), ("V8 429", 480, 73)],
    4: [("V6", 230, -45), ("V8 318", 352, 8), ("V8 426", 495, 79)],
    8: [("V6 KIT", 221, -49), ("V8 290", 331, -9), ("V8 390", 438, 43)],
}
manifolds = (
    "2 CORPI",
    "4 CORPI",
    "TRIPLO 2C",
    "DOPPIO 4C",
    "CORSA",
    "TUNNEL RAM",
    "DUAL RAM",
    "INIEZIONE",
    "COMPRESSORE",
)
carbs = ("2 CORPI", "4 CORPI", "4C CORSA", "INTEGRATO")
multiplicity = tuple(data["multiplicity"])
sources = ("NUOVO", "USATO", "IN AUTO")


def valid(f, e, m, c):
    if not data["engine"][e][m]:
        return "COLLETTORE NON ADATTO AL BLOCCO"
    if f == 2 and m == 8:
        return "ASSENTE DAL LISTINO FORD SR2"
    if (m >= 7 and c != 3) or (m < 7 and (c == 3 or not data["feed"][m][c])):
        return "CARBURATORE INCOMPATIBILE"
    return ""


def choices(m):
    return [i for i, k in enumerate(data["feed"][m]) if k] or [3]


def unitname(v):
    u = v.get("unit")
    return blocks[family(v)][u["e"]][0] if u else "ORIGINALE"


def initial(g):
    v = g["car"]
    u = v.get("unit")
    return dict(
        tab=0,
        row=0,
        e=u["e"] if u else 1,
        m=u["m"] if u else 1,
        c=u["c"] if u else 1,
        source=2 if u else 0,
        index=0,
        target=0,
        confirm="",
        message="",
        spread=0,
        open=False,
        angle=0,
        stop=False,
    )


def change(g, b, step):
    v = g["car"]
    field = ("e", "m", "c", "source")[b["row"]]
    if field == "source":
        b[field] = (b[field] + step) % (3 if v.get("unit") else 2)
        if b[field] == 2:
            b["e"] = v["unit"]["e"]
    if field == "e":
        if b["source"] == 2:
            b["source"] = 0
        b[field] = (b[field] + step) % 3
    if field == "m":
        b[field] = (b[field] + step) % 9
    allowed = choices(b["m"])
    if b["c"] not in allowed:
        b["c"] = allowed[0]
    elif field == "c":
        b["c"] = allowed[(allowed.index(b["c"]) + step) % len(allowed)]


def quote(g, b):
    v = g["car"]
    f = family(v)
    e, m, c, src = (b[k] for k in ("e", "m", "c", "source"))
    err = valid(f, e, m, c)
    if err:
        return None, 0, err

    def price(k, j):
        mask = 7 if k == 2 else (1 if f == 8 else f)
        return data["price"][f"{k}/{j}/{mask}"]

    block = price(0, e)
    feed = price(3, m) + (price(2, c) * multiplicity[m] if c != 3 else 0)
    wear = 0
    seed = g["seed"] * 937 + g["day"] * 131 + f * 10 + e
    rng = random.Random(seed)
    quality = 1.0
    if src == 1:
        if (
            str(f * 10 + e) in g.get("lots", {})
            and g["lots"][str(f * 10 + e)] == g["day"]
        ):
            return None, 0, "LOTTO GIA VENDUTO OGGI"
        wear = rng.randrange(9, 43)
        quality = rng.randrange(95, 105) / 100
        block = int(block * (0.77 - wear * 0.009))
    if src == 2:
        u = v.get("unit")
        if not u or u["e"] != e:
            return None, 0, "BLOCCO NON MONTATO"
        if (m, c) == (u["m"], u["c"]):
            return None, 0, "CONFIGURAZIONE GIA MONTATA"
        wear = v["damage"]
        quality = u["quality"]
        block = 0
    gain = (0, 0.06, 0.105, 0.15, 0.13, 0.16, 0.22, 0.21, 0.34)[m] + (
        0.035 if c == 2 else 0
    )
    shift = (0, 120, 190, 360, 450, 560, 680, 90, 160)[m] + (190 if c == 2 else 0)
    torque = round(blocks[f][e][1] * quality)
    mass = blocks[f][e][2] + (0, 2, 9, 10, 3, 8, 16, 3, 31)[m]
    unit = dict(
        e=e,
        m=m,
        c=c,
        gain=gain,
        shift=shift + (170 if not e else -170 if e == 2 else 0),
        quality=quality,
        kg=mass,
        base=price(0, e) + feed,
        heat=gain * 7.7 + max(0, mass) * 0.004,
    )
    crate = dict(
        unit=unit, torque=torque, damage=wear, intake=2 if m == 8 else int(m != 0)
    )
    return crate, block + feed, ""


def snapshot(v):
    return dict(
        unit=v.get("unit"), torque=v["torque"], damage=v["damage"], intake=v["intake"]
    )


def install(v, crate):
    v["mass"] += (crate["unit"] or {}).get("kg", 0) - (v.get("unit") or {}).get("kg", 0)
    v.update(crate)
    if not v["unit"]:
        del v["unit"]


def buy(g, b):
    v = g["car"]
    crate, p, err = quote(g, b)
    if err:
        return err
    if g["cash"] < p:
        return "CREDITO INSUFFICIENTE"
    if b["source"] != 2:
        if len(v.get("crates", [])) >= 6:
            return "SCAFFALE PIENO   /   LIBERA UN POSTO"
        v.setdefault("crates", []).append(snapshot(v))
    if b["source"] == 1:
        g.setdefault("lots", {})[str(family(v) * 10 + b["e"])] = g["day"]
    install(v, crate)
    g["cash"] -= p
    b["source"] = 2
    return "MONTATO   /   -$%d" % p


def inventory(g):
    v = g["car"]
    return [(18, j) for j in range(len(v.get("crates", [])))] + [
        tuple(x) for x in g["stock"]
    ]


def info(v, item):
    i, j = item
    if i == 18:
        a = v["crates"][j]
        u = a["unit"]
        name = (
            blocks[family(v)][u["e"]][0] + " / " + manifolds[u["m"]]
            if u
            else "GRUPPO ORIGINALE"
        )
        return name, a["damage"], u["base"] if u else 0
    wear = v.get("spares", {}).get(f"{i}/{j}", 0) if i in consumables else 0
    price = cost[i] * (j if i in (1, 10, 11, 12, 15, 16, 17) else 1)
    if i == 2:
        price = pneumatici.prices[j]
    if i in (0, 7):
        price = rapporti.price(v, i, j)
    if i in (10, 11, 15, 16, 17):
        price *= kit(v)[1]
    label = parts[i] + " / " + options[i][j]
    if i == 7 and str(j) in v.get("gear_sets", {}):
        label += " MOD"
    return label, wear, int(price)


def compatible(v, dest, item, stock):
    i, j = item
    if i == 18:
        if not v["crates"][j]["unit"]:
            return "ORIGINALE VINCOLATO ALL AUTO"
        if len(dest.get("crates", [])) >= 6:
            return "SCAFFALE PIENO"
    elif dest[keys[i]] == j or [i, j] in stock:
        return "GIA PRESENTE"
    if i in (3, 12, 17) and mid(v) != mid(dest):
        return "RICHIEDE LO STESSO MODELLO"
    if (i, j) == (7, 5):
        return ""
    if i in (1, 7, 10, 11, 15, 18) and family(v) != family(dest):
        return "FAMIGLIA INCOMPATIBILE"
    return ""


def prices(g, item):
    v = g["car"]
    name, wear, base = info(v, item)
    rng = random.Random(g["seed"] * 73 + g["day"] * 139 + item[0] * 907 + base)
    # La valutazione resta sotto il costo minimo del recupero.
    sale = int(base * rng.randrange(24, 36) / 100 * max(0.1, 1 - wear * 0.009))
    field = consumables.get(item[0], "damage")
    rate = next(r for _, key, r, _ in groups if key == field)
    extra = pneumatici.spare_fee(v, item[1]) if item[0] == 2 else 0
    return max(0, sale - extra), ceil(wear * rate) + extra


def trade(g, index, target, action):
    v = g["car"]
    rows = inventory(g)
    if not 0 <= index < len(rows):
        return "SCAFFALE VUOTO"
    err = check(g, index, target, action)
    if err:
        return err
    i, j = item = rows[index]
    _, wear, _ = info(v, item)
    sale, repair = prices(g, item)

    if i == 7 and action in ("v", "t"):
        rapporti.transfer(v, j, g["garage"][target][0] if action == "t" else None)
    if i == 2 and action in ("v", "r", "t"):
        state = v.get("tyre_state", {}).pop(str(j), {})
        if action == "t":
            g["garage"][target][0].setdefault("tyre_state", {})[str(j)] = state
        bias = v.get("tyre_bias", {}).pop(str(j), 0)
        if action == "t":
            g["garage"][target][0].setdefault("tyre_bias", {})[str(j)] = bias

    def take():
        if i == 18:
            return v["crates"].pop(j)
        g["stock"].remove([i, j])
        v.get("spares", {}).pop(f"{i}/{j}", None)

    if action == "v":
        take()
        g["cash"] += sale
        return "VENDUTO   /   +$%d" % sale
    if action == "r":
        if i == 18:
            v["crates"][j]["damage"] = 0
        else:
            v.get("spares", {}).pop(f"{i}/{j}", None)
        g["cash"] -= repair
        return "REVISIONATO   /   -$%d" % repair
    if action == "t":
        dest, stock = g["garage"][target]
        if i == 18:
            dest.setdefault("crates", []).append(take())
        else:
            take()
            stock.append([i, j])
            if wear:
                dest.setdefault("spares", {})[f"{i}/{j}"] = wear
        return "TRASFERITO   /   " + short(dest)
    if action == "mount":
        if i == 18:
            crate = v["crates"][j]
            v["crates"][j] = snapshot(v)
            install(v, crate)
        elif i == 1 and v.get("unit"):
            return "RIMONTA IL GRUPPO ORIGINALE"
        else:
            mount(g, i, j)
        return "MONTAGGIO COMPLETATO"
    raise ValueError(action)


def check(g, index, target, action):
    v = g["car"]
    item = inventory(g)[index]
    if action == "v" and item[0] == 18 and not v["crates"][item[1]]["unit"]:
        return "ORIGINALE VINCOLATO ALL AUTO"
    if action == "r":
        p = prices(g, item)[1]
        if not p:
            return "NESSUN INTERVENTO"
        if p > g["cash"]:
            return "CREDITO INSUFFICIENTE"
    if action == "t":
        if not g["garage"]:
            return "NESSUNA AUTO DI RISERVA"
        dest, stock = g["garage"][target]
        return compatible(v, dest, item, stock)
    return ""
