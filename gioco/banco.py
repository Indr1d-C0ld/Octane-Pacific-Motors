"""Banco di montaggio. Vista frontale in sezione e strumenti di confronto."""

from math import cos, sin, pi, sqrt, ceil
from arte import R, L, E, C, T, P, s, pg
from sezione import rod, pulley
import magazzino as w
from preparazione import torque_at, peak
from modelli import short
from motore import fit


def bolt(x, y):
    C(x, y, 3, 1)
    C(x, y, 2, 7)
    R(x - 1, y - 1, 2, 1, 11)


def engine(f, e, m, c, angle, spread, wear):
    # Vista delle due canne anteriori. Corsa 22, interasse di biella 49.
    x, y = 117, 149
    tint = {1: 35, 2: 49, 4: 67, 8: 83}[f]
    E(29, 179, 174, 11, 0)
    for side in (-1, 1):
        u = x + side * 55
        rod(u, 145, u + side * 13, 181, 5)
        R(u + side * 13 - 14, 179, 28, 5, 5)
        R(u + side * 13 - 14, 179, 28, 1, 9)
        for k in range(3 if e == 0 else 4):
            q = x + side * (54 + k * 6)
            rod(q, 103, q + side * 14, 115, 5)
            rod(q + side * 14, 115, x + side * 89, 141 + k * 3, 5)
        R(x + side * 89 - 6, 137, 12, 25, 5)
        R(x + side * 89 - 3, 137, 3, 25, 9)
        for off in (136, 158):
            R(x + side * 89 - 8, off, 16, 3, 7)
    P(1, (77, 144), (157, 144), (147, 182), (87, 182))
    R(89, 166, 56, 15, tint)
    for j in range(3):
        R(91, 167 + j * 4, 52, 1, tint + 2)
    C(x, y, 27, 6)
    C(x, y, 24, 0)
    a = angle
    crank = (x + 11 * sin(a), y - 11 * cos(a))
    for side in (-1, 1):
        phi = side * (pi / 6 if not e else pi / 4)

        def point(d, b):
            return round(x + sin(phi) * d + cos(phi) * b), round(
                y - cos(phi) * d + sin(phi) * b
            )

        def plate(d, l, b, k, color):
            P(color, point(d, b), point(d + l, b), point(d + l, b + k), point(d, b + k))

        plate(19, 66, -23, 46, 0)
        plate(22, 61, -22, 44, tint)
        plate(22, 60, -16, 32, 7)
        plate(20, 62, -13, 26, 1)
        for i in range(7):
            plate(35 + i * 6, 2, -23, 6, tint + 3)
            plate(35 + i * 6, 2, 17, 6, tint + 3)
        phase = (a - phi + (2 * pi if side < 0 else 0)) % (4 * pi)
        pin = 11 * cos(phase) + sqrt(49**2 - (11 * sin(phase)) ** 2)
        hue = (68, 122, 50, 5)[int(phase / pi)]
        plate(pin + 9, 82 - pin - 9, -12, 24, hue)
        for j in range(9):
            u, v = point(
                pin + 10 + (70 - pin) * ((a * 0.45 + j * 0.137) % 1), j * 7 % 21 - 10
            )
            R(u, v, 2, 2, hue + 2)
        ax, ay = point(pin, 0)
        rod(*crank, ax, ay, 6)
        for start, width, color in [
            (-8, 18, 6),
            (-6, 13, 9),
            (3, 2, 3),
            (7, 1, 3),
            (9, 2, 11),
        ]:
            plate(pin + start, width, -12, 24, color)
        bolt(ax, ay)
        lift = spread * 11
        plate(82 + lift, 12, -26, 52, 1)
        plate(83 + lift, 9, -25, 50, 8)
        plate(87 + lift, 6, -24, 48, tint + 1)
        plate(92 + lift, 2, -21, 42, tint + 4)
        for j in (-18, 18):
            bolt(*point(87 + lift, j))
        for j in (-6, 6):
            shift = max(0, cos((phase - (1.55 if j > 0 else 3.5) * pi) * 0.5)) ** 12 * 6
            plate(81 + lift - shift, 10, j, 2, 10)
            plate(81 + lift - shift, 2, j - 3, 8, 11)
        if phase < 0.33:
            C(*point(78, 0), 4, 27)
        if wear > 15:
            for j in range(int(wear / 4)):
                R(*point(28 + j * 11 % 51, side * 19), 2, 2, 66)
    C(*crank, 5, 7)
    bolt(*crank)
    pulley(x, y, 11, a, 16)
    h = int(74 - spread * 18)
    for side in (-1, 1):
        rod(x + side * 7, h + 5, x + side * 26, h + 12, 6)
        rod(x + side * 26, h + 12, x + side * 30, h + 20, 7)
    R(x - 31, h, 62, 7, 5)
    R(x - 30, h + 1, 60, 2, 10)
    if m == 8:
        R(x - 24, h - 18, 48, 18, 8)
        for j in range(7):
            R(x - 22 + 7 * j, h - 16, 3, 12, 5)
        for j in (-1, 1):
            pulley(x + 10 * j, h - 10, 9, a * j * 2, 8)
    elif m == 7:
        for j in range(6):
            R(x - 24 + 9 * j, h - 13, 5, 13, 38)
            R(x - 24 + 9 * j, h - 11, 2, 8, 9)
        R(x - 26, h - 15, 52, 4, 8)
    else:
        count = w.multiplicity[m]
        for j in range(count):
            u = x + int((j - (count - 1) / 2) * 23)
            z = h - 10 - (5 if m in (5, 6) else 0)
            R(u - 8, z, 16, h - z, 66)
            R(u - 6, z, 3, h - z, 71)
            R(u + 3, z, 3, h - z, 69)
            R(u - 10, z - 4, 20, 6, 36 if c == 2 else 6)
            E(u - 11, z - 7, 22, 6, 10)
            E(u - 9, z - 6, 18, 4, 3)
            for k in range(2 if not c else 4):
                R(u - 6 + 4 * k, z - 5, 3, 2, 25)
    for j in range(3 if not e else 4):
        for side in (-1, 1):
            C(x + side * 9, 109 + 5 * j, 2, 26 if int(a * 2 / pi - j) % 4 == 0 else 6)


def gear(x, y, r, angle, teeth):
    C(x, y, r + 2, 1)
    for k in range(teeth):
        q = angle + k * 2 * pi / teeth
        corners = [
            (
                round(x + (r + dr) * cos(q + offset / teeth)),
                round(y + (r + dr) * sin(q + offset / teeth)),
            )
            for dr, offset in ((-2, -2), (2, -1), (2, 1), (-2, 2))
        ]
        P(9 if sin(q) < 0 else 6, *corners)
        L(*corners[1], *corners[2], 11 if sin(q) < 0 else 7)
    for radius, c in ((r, 7), (r - 2, 9), (r - 3, 5), (r - 5, 6)):
        C(x, y, radius, c)
    for k in range(6):
        q = angle + k * pi / 3
        u = x + (r - 6) * cos(q)
        v = y + (r - 6) * sin(q)
        C(u, v, 3, 2)
        R(u - 1, v + 2, 3, 1, 10)
    bolt(x, y)


def shafts(i, j, a):
    P(
        0,
        (22, 60),
        (39, 45),
        (186, 45),
        (211, 67),
        (211, 149),
        (192, 169),
        (39, 169),
        (22, 150),
    )
    R(29, 60, 175, 92, 5)
    R(32, 61, 169, 89, 1)
    for y in (54, 158):
        R(38, y, 155, 2, 7)
        for x in range(42, 199, 25):
            bolt(x, y)
    for k in range(3):
        y = 67 + k * 39
        R(18, y - 5, 198, 10, 5)
        R(18, y - 3, 198, 3, 9)
        for x in (24, 210):
            R(x - 3, y - 9, 7, 18, 6)
            bolt(x, y)
    for k, x in enumerate((55, 96, 137, 178)):
        size = 14 + (j * 3 + k * 5) % 9
        for row in range(3):
            r = 37 - size if row == 1 else size
            gear(
                x,
                67 + row * 39,
                r,
                (-1) ** row * a * 17 / r + (pi / (r * 2) if row == 1 else 0),
                r,
            )
    R(77, 149, 81, 16, 1)
    T(("PONTE", "CAMBIO", "CAMME")[(0, 7, 11).index(i)], 117, 153, 25, 1, True)


def component(i, j, a, wear):
    E(40, 161, 154, 16, 0)
    if i == 4 and j >= 3:
        import cerchi

        cerchi.draw(117, 106, 118, 118, j, a)
    elif i in (0, 7, 11):
        shafts(i, j, a)
    elif i in (2, 4, 8, 15, 16):
        for r, col in ((58, 0), (55, 4), (51, 2), (47, 5), (44, 1), (39, 7), (36, 3)):
            C(117, 106, r, col)
        for k in range(40):
            q = a + k * pi / 20
            for r in (48, 53):
                R(117 + r * cos(q), 106 + r * sin(q), 3, 3, 5 if i == 2 else 8)
        if i in (2, 4):
            C(117, 106, 35, 9)
            C(117, 106, 32, 1)
            for k in range(5 + j):
                q = a + k * 2 * pi / (5 + j)
                rod(117, 106, 117 + 31 * cos(q), 106 + 31 * sin(q), 6)
                L(117, 106, 117 + 31 * cos(q), 106 + 31 * sin(q), 11)
            for rad, col in ((14, 3), (12, 7), (10, 9), (6, 2)):
                C(117, 106, rad, col)
            for k in range(5):
                q = a + k * 2 * pi / 5
                bolt(117 + 9 * cos(q), 106 + 9 * sin(q))
        else:
            for r, col in (
                (48, 6),
                (44, 9),
                (43, 7),
                (37, 6),
                (34, 8),
                (31, 6),
                (26, 4),
            ):
                C(117, 106, r, col)
            for k in range(24):
                q = a + k * pi / 12
                C(117 + 40 * cos(q), 106 + 40 * sin(q), 2, 3)
            pulley(117, 106, 24, a, 16 if i == 15 else 0)
        if i in (8, 16):
            R(146, 83, 18, 49, 35)
            R(147, 86, 16, 40, 38)
            R(148, 89, 3, 34, 41)
            bolt(155, 91)
            bolt(155, 119)
    elif i == 9:
        R(40, 52, 153, 108, 5)
        for k in range(29):
            R(44 + k * 5, 59, 2, 94, 8)
        for y in range(57, 155, 4):
            R(44, y, 146, 1, 3)
        for x in (82, 151):
            C(x, 107, 33, 1)
            for k in range(6):
                q = a + k * pi / 3
                P(
                    8,
                    (x, 107),
                    (x + 31 * cos(q), 107 + 31 * sin(q)),
                    (x + 26 * cos(q + 0.54), 107 + 26 * sin(q + 0.54)),
                )
            pulley(x, 107, 10, a)
        for y in (48, 156):
            R(40, y, 153, 9, 5)
            R(40, y + 1, 153, 2, 9)
            for x in (45, 187):
                bolt(x, y + 4)
        R(158, 43, 20, 5, 7)
        R(157, 40, 22, 4, 36)
        if wear > 0:
            for k in range(5):
                phase = (a * 0.45 + k * 0.2) % 1
                C(54 + k * 4, 162 + 22 * phase, 2, 55)
    elif i in (1, 10, 3):
        for k in range(4):
            x = 59 + k * 38
            if i == 3:
                rod(x, 59, x, 157, 7)
                for z in range(10):
                    y = 64 + z * (8 + sin(a))
                    L(x - 10, y, x + 10, y + 6, 25)
                    L(x - 10, y + 1, x + 10, y + 7, 68)
            else:
                rod(x, 63, x, 102, 12)
                rod(x, 102, 112 + k * 4, 136, 12)
                E(x - 11, 56, 22, 14, 9)
                E(x - 8, 58, 16, 9, 1)
        if i != 3:
            rod(119, 134, 119, 157, 18)
    else:
        P(7, (36, 69), (148, 53), (200, 137), (75, 158))
        P(36, (38, 71), (147, 56), (196, 135), (76, 154))
        for k in range(3):
            L(64 + k * 29, 75 - k * 4, 93 + k * 29, 135 - k * 5, 25)
    if wear:
        for k in range(int(wear / 2)):
            R(93 + k * 13 % 52, 72 + k * 19 % 62, 2, 2, 66)


def listen(g, b, proposal):
    """Usa una copia anche per il motore montato, senza consumi o acquisti."""
    if b.pop("listen", None) and proposal == b["proposal"]:
        return
    car = dict(g["car"], fuel=1)
    if proposal:
        crate, _, err = w.quote(g, b)
        if crate:
            w.install(car, crate)
        elif err != "CONFIGURAZIONE GIA MONTATA":
            b["message"] = err
            return
    b.update(listen=car, proposal=proposal, elapsed=0, stop=False)


def show(g, b):
    v = g["car"]
    s.fill(1)
    R(0, 0, 480, 24, 0)
    T("PACIFIC   /   " + ("SCORTE" if b["tab"] else "MOTORI"), 9, 8, 55)
    T(w.families[w.family(v)] + "  " + short(v), 173, 8, 11)
    T("$%06d" % g["cash"], 398, 8, 25)
    R(0, 23, 480, 1, 55)
    R(5, 29, 226, 164, 2)
    for x in range(9, 229, 12):
        R(x, 30, 1, 162, 3)
    for y in range(32, 192, 12):
        R(6, y, 224, 1, 3)
    rows = w.inventory(g)
    a = b["angle"]
    message = b["message"]
    preview = dict(v)
    if not b["tab"]:
        e, m, c, src = (b[k] for k in ("e", "m", "c", "source"))
        crate, price, err = w.quote(g, b)
        if crate:
            w.install(preview, crate)
        if err == "CONFIGURAZIONE GIA MONTATA":
            crate = w.snapshot(v)
        if "listen" in b and not b["proposal"]:
            from acustica import profile

            _, oe, om, oc = profile(v)
            engine(w.family(v), oe, om, oc, a, b["spread"], v["damage"])
        else:
            engine(
                w.family(v), e, m, c, a, b["spread"], crate["damage"] if crate else 0
            )
        T("IN AUTO   " + w.unitname(v), 242, 33, 55)
        for k, (label, value) in enumerate(
            zip(
                ("BLOCCO", "COLLETTORE", "CARBURATORI", "ORIGINE"),
                (
                    w.blocks[w.family(v)][e][0],
                    w.manifolds[m],
                    (str(w.multiplicity[m]) + " X " if c != 3 else "") + w.carbs[c],
                    w.sources[src],
                ),
            )
        ):
            y = 49 + k * 23
            R(240, y, 233, 20, 55 if k == b["row"] else 3)
            T(label, 246, y + 6, 1 if k == b["row"] else 9)
            T("< " + value + " >", 389, y + 6, 1 if k == b["row"] else 11, 1, True)
        if crate:
            T(
                "USURA %d%%    MASSA %+d KG"
                % (ceil(crate["damage"]), preview["mass"] - v["mass"]),
                243,
                146,
                9,
            )
            T("PICCO %d GIRI" % peak(preview), 243, 162, 11)
            T(
                "IN USO   /   CAMBIA COLLETTORE" if not price else "TOTALE $%d" % price,
                243,
                179,
                25 if price <= g["cash"] else 40,
            )
        else:
            T(err, 242, 151, 40)
            T("CAMBIA BLOCCO O COLLETTORE", 242, 170, 9)
        hint = "SU/GIU VOCE   SIN/DES SCELTA   INVIO MONTA   X ESPLOSO   SPAZIO PAUSA"
    elif rows:
        item = rows[b["index"] % len(rows)]
        i, j = item
        name, wear, base = w.info(v, item)
        sale, price = w.prices(g, item)
        if i == 18:
            crate = v["crates"][j]
            u = crate["unit"] or dict(e=1, m=0, c=0)
            engine(w.family(v), u["e"], u["m"], u["c"], a, b["spread"], wear)
            w.install(preview, crate)
        else:
            component(i, j, a, wear)
            fit(preview, i, j)
        T("SCAFFALE  %02d / %02d" % (b["index"] + 1, len(rows)), 243, 34, 55)
        T(name, 243, 55, 11)
        T(
            "USURA %d%%    REVISIONE $%d" % (ceil(wear), price)
            if i in w.consumables or i == 18
            else "RICAMBIO PRONTO AL MONTAGGIO",
            243,
            79,
            9,
        )
        T(
            "VENDITA $%d" % sale
            if i != 18 or base
            else "ORIGINALE   /   SOLO RIMONTAGGIO",
            243,
            98,
            25,
        )
        R(240, 118, 233, 72, 3)
        T("TRASFERISCI A", 248, 125, 9)
        if g["garage"]:
            dest, stock = g["garage"][b["target"]]
            err = w.compatible(v, dest, item, stock)
            T(short(dest) + "   #%d" % dest["serial"], 248, 145, 11)
            T(err or "COMPATIBILE", 248, 166, 40 if err else 55)
        else:
            T("NESSUNA AUTO DI RISERVA", 248, 148, 8)
        hint = "SU/GIU PEZZO   SIN/DES AUTO   T SPOSTA   V VENDI   R REVISIONA   INVIO MONTA"
    else:
        T("SCAFFALE VUOTO", 351, 66, 25, 1, True)
        T("SMONTA UN PEZZO IN OFFICINA", 351, 95, 11, 1, True)
        T("O MONTA UN NUOVO MOTORE", 351, 114, 11, 1, True)
        engine(w.family(v), 1, 0, 0, a, b["spread"], 0)
        hint = "TAB   BANCO MOTORI     ESC   ESCI"
    R(0, 197, 480, 27, 0)
    for k, rpm in enumerate((2200, 4000, 5800)):
        old, new = round(torque_at(v, rpm)), round(torque_at(preview, rpm))
        T(
            "%d   %d > %d NM" % (rpm, old, new),
            10 + 158 * k,
            207,
            55 if new > old else 40 if new < old else 9,
        )
    if b["confirm"]:
        message = {
            "buy": "ACQUISTA E MONTA PER $%d" % price,
            "v": "CEDI IL PEZZO",
            "r": "REVISIONA PER $%d" % price,
            "t": "SPOSTA NEL BOX SCELTO",
        }[b["confirm"]] + "    Y CONFERMA   ESC ANNULLA"
    if "listen" in b:
        from acustica import pull

        rpm, gas = pull(b["elapsed"])
        T("PROPOSTA" if b["proposal"] else "IN AUTO", 10, 231, 55)
        T("%04d GIRI" % rpm, 92, 231, 11)
        for i in range(26):
            R(
                168 + 7 * i,
                230,
                5,
                10,
                (55 if i < 18 else 25 if i < 23 else 40) if i * 240 < rpm else 4,
            )
        T(
            "PAUSA"
            if b["stop"]
            else "ACCELERA"
            if gas
            else "RILASCIO"
            if rpm > 1200
            else "MINIMO",
            371,
            231,
            25,
        )
        T(
            "A PROPOSTA   S IN AUTO   SPAZIO PAUSA   RIPETI PER FERMARE",
            240,
            253,
            11,
            1,
            True,
        )
        return
    if not b["tab"] and not message:
        message = "A ASCOLTA PROPOSTA   S IN AUTO   TAB SCORTE   ESC ESCI"
    T(
        message
        or "TAB   "
        + ("MOTORI" if b["tab"] else "SCORTE %d" % len(rows))
        + "     ESC   ESCI",
        240,
        231,
        25,
        1,
        True,
    )
    T(hint, 240, 253, 11, 1, True)
