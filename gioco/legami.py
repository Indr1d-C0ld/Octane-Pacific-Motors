"""Rapporti con i piloti. Solo il risultato ufficiale aggiorna la memoria."""

from random import Random
import club

traits = ("LEALE", "ORGOGLIOSO", "TECNICO", "TEMERARIO")
routes = ("DRAG", "COLLINA", "PASSO")
places = (
    ("MOLO 7", "VIA DEI PALMETI", "BELVEDERE"),
    ("AUTOCINEMA", "PIAZZA DEL NEON", "VECCHIA STAZIONE"),
)


def trait(g, i):
    return (g["seed"] + i * 7 + sum(club.stats(i))) % 4


def memory(g, i):
    return g.get("bonds", {}).get(str(i), {})


def edit(g, i):
    return g.setdefault("bonds", {}).setdefault(str(i), {})


def rep(g, i):
    return g.get("respect", {}).get(str(i // 22), 0)


def bound(n):
    return min(100, max(-100, n))


def state(g, i):
    m = memory(g, i)
    if m.get("heat", 0) >= 50:
        return "RIVALITA"
    if m.get("trust", 0) >= 40:
        return "AMICIZIA"
    if m.get("trust", 0) < 0:
        return "DIFFIDENZA"
    return "CONOSCENTE" if m else "SCONOSCIUTO"


def meeting(g, i):
    series = i // 22
    week = (g["day"] - 1) // 3
    rng = Random(g["seed"] * 911 + week * 13 + series)
    return (
        22 * series + rng.randrange(21),
        rng.randrange(3),
        rng.choice(places[series]),
        week * 3 + 3,
    )


def invitation(g, i):
    m = memory(g, i)
    if m.get("until", 0) >= g["day"]:
        return m["route"], m["until"]
    return None


def extra(g, i, route):
    host, course, _, end = meeting(g, i)
    m = memory(g, i)
    rally = host == i and course == route and m.get("rally") != end
    duel = invitation(g, i)
    return (
        125 + max(0, rep(g, i)) if rally else 0,
        100 if duel and duel[0] == route else 0,
    )


def bonuses(g, i, route):
    import raduno

    return (*extra(g, i, route), 75 if raduno.call(g, i) == route else 0)


def record(g, r, win):
    i = r.driver
    m = edit(g, i)
    clean = bool(r.me.done and not (r.contacts or r.crash or r.false_start))
    close = bool(r.me.done and r.ai.done and abs(r.me.done - r.ai.done) <= 0.25)
    a = trait(g, i)
    rally, duel = extra(g, i, r.course)
    if rally and win:
        m["rally"] = meeting(g, i)[3]
    if duel:
        m.pop("until", None)
    m.pop("reply", None)
    m["trust"] = bound(
        m.get("trust", 0)
        + ((16 if a == 0 else 10) if clean else -12)
        + (5 if close and clean else 0)
    )
    m["heat"] = max(
        0,
        bound(
            m.get("heat", 0)
            + (20 if win else -8)
            + (10 if a == 1 and win else 0)
            + (12 if close else 0)
            + (0 if clean else 15)
        ),
    )
    key = str(i // 22)
    g.setdefault("respect", {})[key] = bound(
        rep(g, i) + (5 if clean else -6) + (3 if win else 0)
    )
    m["streak"] = (
        max(0, m.get("streak", 0)) + 1 if win else min(0, m.get("streak", 0)) - 1
    )
    if win and not duel and (close or m["heat"] >= 50):
        m.update(route=(r.course + 1 + a % 2) % 3, until=g["day"] + 3)
    result = "VINTA" if win else "PERSA" if r.me.done else "RITIRO"
    gap = round(r.ai.done - r.me.done, 3) if r.me.done and r.ai.done else None
    row = [g["day"], r.course, result, gap, r.me.v["serial"], r.ai.v["serial"], clean]
    m["history"] = [row, *m.get("history", [])[:5]]
    if not clean:
        line = "LA PROSSIMA VOLTA CORRI PULITO."
    elif duel:
        line = "TI DEVO UN CAFFE." if win else "E ADESSO SIAMO PARI."
    elif any(old[5] == row[4] for old in m["history"][1:]):
        line = "QUELLA ERA LA MIA! COME VA?"
    elif len(m["history"]) > 1 and m["history"][1][4] != row[4]:
        line = "HAI CAMBIATO AUTO. BELLA SCELTA!"
    elif close:
        line = "UN SOFFIO. RIFACCIAMOLA!"
    elif m["streak"] <= -2:
        line = "STAVOLTA STUDIA LE MIE TRAIETTORIE."
    elif m["streak"] >= 2:
        line = "ANCORA TU! DEVO RIVEDERE I RAPPORTI."
    else:
        line = (
            (
                "BELLA GARA. MI HAI BATTUTO.",
                "CHE FORTUNA!",
                "CHE RAPPORTI MONTI?",
                "LA PROSSIMA SI FA SUL PASSO!",
            ),
            (
                "BELLA CORSA. CI RIVEDIAMO.",
                "GUARDA BENE I MIEI FANALI.",
                "PROVA UN PONTE PIU CORTO.",
                "NON ALZARE IL PIEDE!",
            ),
        )[not win][a]
    m["line"] = line
    r.comment = line


def answer(g, i, taunt):
    m = memory(g, i)
    if not m.get("history"):
        return False, "PRIMA CORRI CONTRO QUESTO PILOTA"
    if m.get("reply"):
        return False, "HAI GIA RISPOSTO. CORRI ANCORA"
    a = trait(g, i)
    m["reply"] = True
    if taunt:
        m["heat"] = bound(m["heat"] + (35 if a in (1, 3) else 25))
        m["trust"] = bound(m["trust"] - 10)
        m.update(until=g["day"] + 2, route=(m["history"][0][1] + 1 + a % 2) % 3)
        m["line"] = "AFFARE FATTO. SCEGLI TU LA MACCHINA."
    else:
        m["heat"] = max(0, m["heat"] - 20)
        m["trust"] = bound(m["trust"] + (20 if a in (0, 2) else 12))
        m["line"] = "PASSA PURE AI BOX QUANDO VUOI."
    return True, m["line"]


def discount(g, i):
    if state(g, i) == "RIVALITA":
        return 0
    return min(12, max(0, memory(g, i).get("trust", 0)) // 10 + max(0, rep(g, i)) // 25)


def part(g, i):
    import scuderie, motore

    if state(g, i) != "AMICIZIA" or g.get("crew_day") == g["day"]:
        return
    for n, j in scuderie.styles[scuderie.style(g, i)][2]:
        if n == 1 and g["car"].get("unit"):
            continue
        cost = motore.bill(g, n, j)
        if cost:
            return n, j, max(1, cost * 3 // 4)


def order(g, i):
    import scuderie, motore

    deal = part(g, i)
    if not deal:
        return False, "RICAMBIO NON DISPONIBILE"
    n, j, cost = deal
    if g["cash"] < cost:
        return False, "CREDITO INSUFFICIENTE"
    g["cash"] -= cost
    scuderie.team(g, i)["cash"] += cost
    g["stock"].append([n, j])
    g["crew_day"] = g["day"]
    return True, "IN SCORTA / " + motore.parts[n] + " " + motore.options[n][j]
