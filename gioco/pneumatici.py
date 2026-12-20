"""Pneumatici per ruota. Pressioni a freddo in decimi di bar, temperatura in °C."""

from pathlib import Path
import json

prices, factory = json.loads(Path(__file__).with_name("gomme.dat").read_text())
presets = (21, 17, 25)


def pressures(v):
    ref = presets[v["pressure"]]
    return v.get("front_bar", ref), v.get("rear_bar", ref)


def wear(v):
    # La media rimane leggibile da salvataggi e valutazioni precedenti.
    mean = v["wear"]
    limit = max(0, min(mean, 95 - mean))
    diff = max(-limit, min(limit, v.get("bias", 0)))
    return mean + diff, mean - diff


def change_set(v, old, new):
    reserve = dict(v.get("tyre_bias", {}))
    reserve[str(old)] = v.get("bias", 0)
    v["bias"] = reserve.pop(str(new), 0)
    v["tyre_bias"] = reserve
    sets = dict(v.get("tyre_state", {}))
    sets[str(old)] = {k: v.pop(k) for k in ("deficit", "cross") if k in v}
    v.update(sets.pop(str(new), {}))
    v["tyre_state"] = sets


def hot(cold, temp, ambient):
    return (cold / 10 + 1) * (temp + 273.15) / (ambient + 273.15) - 1


def factor(bar, wet):
    low = max(0, 2.1 - bar)
    return (
        1 - low * 0.10
        if wet and low
        else 1 + low * 0.1125 - max(0, low - 0.4) * 0.36 - max(0, bar - 2.1) * 0.0875
    )


def grip(a):
    v = a.v
    f, r = wear(v)
    pf, pr = pressures(v)
    a.pf = hot(pf, a.tf, a.ambient)
    a.pr = hot(pr, a.tr, a.ambient)
    k = v["rubber"]
    base = ((0.66, 0.86, 0.46) if a.wet else (1, 0.92, 1.23))[k]

    def contact(temp, bar, used):
        optimal = (52, 40, 74)[k]
        thermal = (
            1 + min(0.055, (temp - a.ambient) * 0.0012) - max(0, temp - optimal) * 0.003
        )
        return base * factor(bar, a.wet) * (1 - used * 0.005) * max(0.68, thermal)

    a.front = contact(a.tf, a.pf, f)
    a.rear = contact(a.tr, a.pr, r)
    a.pull = 0
    a.bars = (a.pf, a.pf, a.pr, a.pr)
    if any(losses(v)) or v.get("cross"):
        bars = [max(0.15, x - y) for x, y in zip(a.bars, losses(v))]
        a.bars = bars
        used = individual(v)
        contacts = [
            contact(a.tf if j < 2 else a.tr, bar, used[j]) * min(1, 0.18 + bar * 0.65)
            for j, bar in enumerate(bars)
        ]
        a.front = (contacts[0] + contacts[1]) * 0.5
        a.rear = (contacts[2] + contacts[3]) * 0.5 - abs(
            contacts[2] - contacts[3]
        ) * 0.22
        a.pf = (bars[0] + bars[1]) * 0.5
        a.pr = (bars[2] + bars[3]) * 0.5
        a.pull = ((bars[0] - bars[1]) * 0.85 + (bars[2] - bars[3]) * 0.43) * min(
            1, a.speed / 12
        )
    a.grip = 0.55 * a.front + 0.45 * a.rear
    a.rolling = sum(115 * max(0, 1.35 - bar) ** 2 for bar in a.bars) + sum(
        70 + max(0, 2.1 - x) * 50 - max(0, x - 2.1) * 27.5 for x in (a.pf, a.pr)
    )


def cycle(a, dt, power):
    v = a.v
    f, r = wear(v)
    k = v["rubber"]
    load = a.speed * 0.0027 * (1 + v["alignment"] * 0.01)
    cooling = (0.032 + a.speed * 0.0018) * (1.75 if a.wet else 1)

    def axle(temp, bar, brake, spin):
        flex = max(0, 2.1 - bar)
        spin = spin / (1 + spin * 0.12)
        heat = a.speed * (0.04 + flex * 0.03) + brake * 0.25 + spin * 2.6
        temp = max(
            a.ambient, min(145, temp + dt * (heat - cooling * (temp - a.ambient)))
        )
        abrasion = (1 + flex * 0.9 - max(0, bar - 2.1) * 0.3) * (
            1 + max(0, temp - 75) * 0.013
        )
        return temp, dt * (load + spin * 0.7 + brake * 0.01) * abrasion * (
            1 + 0.22 * (k == 2)
        )

    a.tf, df = axle(a.tf, a.pf, power * 0.69, 0)
    a.tr, dr = axle(a.tr, a.pr, power * 0.31, a.spin)
    f, r = min(95, f + df), min(95, r + dr)
    v["wear"] = (f + r) * 0.5
    v["bias"] = (f - r) * 0.5
    air(a, dt)


def used(v, rng):
    # La scheda SR2 guida la scelta del treno di serie. Alcuni proprietari lo sostituiscono.
    i = v["model"]
    stock = factory[i - 26] if 26 <= i < 48 else 0
    v["rubber"] = stock if rng.random() < 0.66 else rng.choice([0, 1, 2])
    v["bias"] = rng.uniform(-0.72, 0.38) * v["wear"]
    v["front_bar"] = rng.randrange(18, 25)
    v["rear_bar"] = rng.randrange(17, 25)
    v["cross"] = [rng.uniform(-0.24, 0.24) * x for x in wear(v)]
    if rng.random() < 0.08:
        damage(v, rng.randrange(4), 4, True)


# Ordine in tutta la simulazione: anteriore sinistra, destra, posteriore sinistra, destra.
corners = ("AS", "AD", "PS", "PD")
zero = (0.0, 0.0, 0.0, 0.0)


def individual(v):
    f, r = wear(v)
    df, dr = v.get("cross", (0, 0))
    f = min(95, max(0, f))
    r = min(95, max(0, r))
    df = max(-min(f, 95 - f), min(df, f, 95 - f))
    dr = max(-min(r, 95 - r), min(dr, r, 95 - r))
    return f + df, f - df, r + dr, r - dr


def distribute(v, values):
    a, b, c, d = values
    v.update(
        wear=(a + b + c + d) / 4,
        bias=(a + b - c - d) / 4,
        cross=[(a - b) / 2, (c - d) / 2],
    )


def losses(v):
    return v.get("deficit", zero)


def cold(v):
    f, r = pressures(v)
    return [max(0.15, x * 0.1 - y) for x, y in zip((f, f, r, r), losses(v))]


def damage(v, i, amount, pierce=False):
    values = list(individual(v))
    values[i] = min(95, values[i] + amount)
    distribute(v, values)
    if pierce or values[i] >= 92:
        deficit = list(losses(v))
        deficit[i] = min(2.7, deficit[i] + 0.18 + amount * 0.018)
        v["deficit"] = deficit


def rotate(v):
    v["bias"] = -v.get("bias", 0)
    if "cross" in v:
        v["cross"] = v["cross"][::-1]
    if "deficit" in v:
        v["deficit"] = v["deficit"][2:] + v["deficit"][:2]


def service(v, i, replace):
    deficit = list(losses(v))
    deficit[i] = 0
    v["deficit"] = deficit
    if replace:
        values = list(individual(v))
        values[i] = 0
        distribute(v, values)


def repair_cost(v, i, replace):
    if replace:
        return (prices[v["rubber"]] + 3) // 4 + 4
    return 9 if losses(v)[i] and individual(v)[i] < 85 else 0


def fee(v):
    return sum(9 for x in losses(v) if x)


def spare_fee(v, j):
    return fee(v.get("tyre_state", {}).get(str(j), {}))


def cornering(a, dt, demand):
    # Il lato esterno si carica in curva. La media resta quella usata dalle missioni.
    v = a.v
    stress = min(22, abs(demand)) * 0.008 * dt
    if not stress:
        return
    v["wear"] = min(95, v["wear"] + stress)
    df, dr = v.get("cross", (0, 0))
    delta = stress * (0.85 if demand > 0 else -0.85)
    v["cross"] = [df + delta, dr + delta * 0.73]


def air(a, dt):
    v = a.v
    if a.speed < 0.5:
        return
    if (
        not any(losses(v))
        and v["wear"] + abs(v.get("bias", 0)) + max(map(abs, v.get("cross", (0, 0))))
        < 92
    ):
        return
    deficit = list(losses(v))
    values = list(individual(v))
    dirty = False
    for i, bar in enumerate(deficit):
        if not bar and values[i] < 92:
            continue
        dirty = True
        deficit[i] = min(
            2.7,
            bar + dt * (0.036 + a.speed * 0.0038) * (1.75 if values[i] >= 92 else 1),
        )
        values[i] = min(95, values[i] + a.speed * dt * bar * 0.007)
    if dirty:
        v["deficit"] = deficit
        distribute(v, values)


def warning(a):
    from arte import T, R

    i = max(range(4), key=losses(a.v).__getitem__)
    R(148, 46, 184, 15, 0)
    T("FORO  %s   %.2f BAR" % (corners[i], a.bars[i]), 240, 49, 40, 1, True)
