"""Archivio del telaio. Le dichiarazioni del venditore restano separate dalla perizia."""

from random import Random
from functools import lru_cache
import usura
from modelli import mid, models

towns = (
    "OAKLAND",
    "LONG BEACH",
    "SANTA CRUZ",
    "SAN DIEGO",
    "FRESNO",
    "MONTEREY",
    "RENO",
    "SAN JOSE",
    "PASADENA",
    "BAKERSFIELD",
)
names = (
    "JO",
    "MARLENE",
    "AL",
    "FRANK",
    "SUE",
    "TONY",
    "DAN",
    "SAM",
    "LOU",
    "NELL",
    "MEL",
    "RAY",
    "RITA",
    "ANN",
    "LEN",
    "ED",
)
surnames = (
    "WELLS",
    "COLE",
    "PRICE",
    "MASON",
    "CROSS",
    "VALE",
    "KING",
    "HILL",
    "COOK",
    "DALE",
    "WOOD",
    "GARCIA",
    "KIM",
    "MILLS",
)
# Uso dichiarato, chilometraggio annuo, organi esposti e traccia visibile.
profiles = (
    ("CASA E LAVORO", 10500, (5, 6), "TRAFFICO IN CITTA"),
    ("CONSEGNE", 17200, (5, 8, 6), "CARICHI PESANTI"),
    ("CLUB DRAG", 4200, (1, 5, 7), "SEGNI DI PARTENZE"),
    ("GITE SULLA COSTA", 5900, (7, 8), "SALSEDINE SUL TELAIO"),
    ("SALITE DI MONTAGNA", 8200, (6, 7, 3), "DISCESE RIPIDE"),
    ("AUTO DA SALONE", 2100, (7, 6), "LUNGA SOSTA"),
    ("STRADE BIANCHE", 7700, (3, 8), "POLVERE NEI PASSARUOTA"),
    ("VIAGGI INTERSTATALI", 20800, (1, 7, 8), "LUNGHE PERCORRENZE"),
)
rarity = ("COMUNE", "RICERCATA", "RARA", "ECCEZIONALE")
fee = 20


@lru_cache(1024)
def history(model, serial):
    r = Random(model * 100000 + serial)
    age = max(1, 1970 - int(models[model]["name"][:4]))
    count = r.randint(1, min(4, age))
    years = sorted(r.sample(range(1, age), count - 1)) + [age]
    owners = []
    prev = 0
    for n in years:
        use = r.randrange(len(profiles))
        km = int(profiles[use][1] * r.uniform(0.55, 1.18) * (n - prev))
        owners.append(
            (r.choice(names) + " " + r.choice(surnames), r.choice(towns), use, km)
        )
        prev = n
    draw = r.randrange(100)
    rank = (
        3
        if model in (25, 47) or draw < 3
        else 2
        if draw < 15
        else 1
        if draw < 45
        else 0
    )
    return tuple(owners), rank


def past(v):
    return history(mid(v), v["serial"])


def mileage(v):
    return (
        sum(a[3] for a in past(v)[0]) + v.get("roadbook", {}).get("metres", 0) // 1000
    )


def certificate(v):
    return v.get("passport", {})


def premium(v):
    # Le vetture preesistenti senza provenienza attestata mantengono la stima precedente.
    if "listed" not in certificate(v) and not certificate(v).get("acquired"):
        return 0
    rank = past(v)[1]
    wear = usura.charge(v, 0)
    bonus = (0, 65, 155, 285)[rank]
    bonus += max(-90, 50 - mileage(v) // 1500)
    if certificate(v).get("restored"):
        bonus += 110
    return int(bonus * max(0, 1 - wear / 850)) if bonus > 0 else bonus


def issue(v):
    # Un solo esito deterministico per ogni coppia modello / matricola.
    owners, _ = past(v)
    profile = profiles[owners[-1][2]]
    r = Random(v["serial"] * 149 + mid(v))
    if r.randrange(100) >= min(72, 28 + sum(a[3] for a in owners) // 6000):
        return None
    return r.choice(profile[2]), r.randint(12, 30)


def reveal(v):
    doc = certificate(v)
    if doc.get("checked"):
        return
    doc["checked"] = True
    finding = issue(v)
    if finding:
        j, amount = finding
        field = usura.groups[j - 1][1]
        before = usura.charge(v, j)
        usura.add(v, field, amount)
        if field == "alignment":
            v["drift"] = -1 if v["serial"] % 2 else 1
        doc["finding"] = [j, usura.charge(v, j) - before]


def lot_id(v):
    return f"{mid(v)}-{v['serial']}"


def advertise(g, v):
    v["passport"] = {"listed": g["day"]}
    checks = g.get("appraisals", {})
    if checks.get("day") == g["day"] and lot_id(v) in checks.get("lots", []):
        reveal(v)
        v["passport"]["inspected"] = True


def inspect(g, v):
    if certificate(v).get("checked"):
        return "GIA PERIZIATA"
    if g["cash"] < fee:
        return "CREDITO INSUFFICIENTE"
    if certificate(v).get("listed") != g["day"]:
        return "ANNUNCIO SCADUTO"
    if g.get("appraisals", {}).get("day") != g["day"]:
        g["appraisals"] = dict(day=g["day"], lots=[])
    lots = g["appraisals"]["lots"]
    if lot_id(v) not in lots:
        lots.append(lot_id(v))
        g["cash"] -= fee
    reveal(v)
    v["passport"]["inspected"] = True
    return "PERIZIA COMPLETATA"


def transfer(g, v, event):
    doc = v.setdefault("passport", {})
    doc["trail"] = [*doc.get("trail", []), [g["day"], event]]
    if "listed" in doc and not doc.get("checked"):
        reveal(v)
    if event.startswith(("ACQUISTO", "PERMUTA", "VINTA DA", "RIVINCITA")):
        doc["acquired"] = True
        if "initial" not in doc:
            doc["initial"] = usura.charge(v, 0)


def service(g, v, j, cost):
    if not cost:
        return
    v["service"] = [
        [g["day"], "COMPLETA" if not j else usura.groups[j - 1][0], cost],
        *v.get("service", [])[:11],
    ]
    doc = certificate(v)
    if not doc:
        return
    doc["spent"] = doc.get("spent", 0) + cost
    if (
        doc.get("initial", 0) >= 250
        and not doc.get("restored")
        and not usura.charge(v, 0)
    ):
        doc["restored"] = g["day"]
