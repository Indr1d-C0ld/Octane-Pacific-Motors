"""Rimessa personale. L'indice -1 identifica l'auto in uso, gli altri sono posti reali."""

from functools import lru_cache
import random
from math import sin, cos, pi
from arte import R, T, C, E, L, P, s, pg, palm
from livrea import car
from modelli import full, short, models, mid
from motore import options, parts, keys, value, torque_at, ratios
import parco, magazzino, usura, dinamica, rapporti, sospensioni, pneumatici

pages = ("SCHEDA", "MECCANICA", "ASSETTO", "RICAMBI", "DIARIO", "GESTIONE", "COMANDI")
sorts = ("POSTO", "PREFERITE", "MODELLO", "VALORE", "REVISIONE")


def start():
    return dict(
        grid=False,
        tab=0,
        sort=0,
        scroll=0,
        pin=None,
        hood=0,
        door=0,
        window=0,
        spin=0,
        lights=False,
        rollers=False,
        open=False,
        ajar=False,
        down=False,
        thumbs={},
        hint="",
        until=0,
    )


def order(g, b):
    ids = list(range(-1, len(g["garage"])))
    if b["sort"]:

        def key(i):
            v = parco.entry(g, i)[0]
            return (
                0,
                -int(v.get("favorite", False)),
                full(v),
                -value(v),
                -usura.charge(v, 0),
            )[b["sort"]]

        ids.sort(key=key)
    return ids


def step(b, dt):
    for prop, flag in (("hood", "open"), ("door", "ajar"), ("window", "down")):
        b[prop] = max(0, min(1, b[prop] + dt * (1.9 if b[flag] else -1.9)))
    if b["rollers"]:
        b["spin"] += dt * 4


def note(b, t, msg):
    b.update(hint=msg, until=t + 2.3)


def controls(g, b, i, k, d, dy, t):
    v = parco.entry(g, i)[0]
    if b["grid"]:
        if k in (pg.K_ESCAPE, pg.K_RETURN, pg.K_g):
            b["grid"] = False
            return i
        if k in (pg.K_TAB, pg.K_SPACE):
            ids = order(g, b)
            return ids[((ids.index(i) // 12 + 1) % ((len(ids) + 11) // 12)) * 12]
        d += 4 * dy
        dy = 0
    elif k == pg.K_g:
        b["grid"] = True
    if d:
        ids = order(g, b)
        i = ids[(ids.index(i) + d) % len(ids)]
        b.update(
            scroll=0,
            until=0,
            hood=0,
            door=0,
            window=0,
            open=False,
            ajar=False,
            down=False,
        )
    if k == pg.K_TAB or dy:
        b.update(tab=(b["tab"] + (dy or 1)) % len(pages), scroll=0, until=0)
    if k == pg.K_SPACE:
        b["scroll"] += 1
    if k == pg.K_o:
        b["sort"] = (b["sort"] + 1) % len(sorts)
    if k == pg.K_b:
        b["pin"] = None if b["pin"] == i else i
        note(
            b,
            t,
            "CONFRONTO LIBERO"
            if b["pin"] is None
            else "F3   RIFERIMENTO A   #%05d" % v["serial"],
        )
    for key, prop in (
        (pg.K_h, "open"),
        (pg.K_p, "ajar"),
        (pg.K_f, "lights"),
        (pg.K_r, "rollers"),
        (pg.K_z, "down"),
    ):
        if k == key:
            b[prop] = not b[prop]
    if k == pg.K_SLASH:
        b.update(tab=6, scroll=0)
    return i


@lru_cache(maxsize=1)
def room():
    # Capannone a fine giornata, serrande, vetri a riquadri e neon.
    s.fill(0)
    rng = random.Random(72)
    for y in range(23, 126):
        R(0, y, 480, 1, 16 + min(11, (y - 23) // 8))
    C(349, 81, 27, 28)
    for y in range(78, 109, 5):
        R(319, y, 61, 1 + (y - 78) // 10, 23 + (y - 78) // 9)
    for x in range(0, 480, 9):
        y = rng.randrange(84, 112)
        R(x, y, 10, 120 - y, 17)
        if x % 4 == 0:
            R(x + 3, y - 6, 1, 8, 17)
        for n in range(y + 2, 112, 5):
            if rng.randrange(3):
                R(x + 2, n, 3, 2, 24)
    for x, h in ((94, 47), (131, 32), (394, 43), (319, 28)):
        palm(x, 117, h)
    for y in (48, 76, 105, 117):
        R(0, y, 480, 2, 2)
    for x in range(34, 468, 40):
        R(x, 43, 3, 80, 1)
        R(x + 3, 43, 1, 80, 5)
    R(0, 22, 480, 21, 2)
    for x in range(0, 480, 20):
        L(x, 23, x + 14, 42, 3)
    for x in (0, 409):
        R(x, 42, 71, 81, 2)
        for y in range(45, 121, 6):
            R(x, y, 71, 1, 4)
        R(x + 3, 42, 4, 81, 0)
        R(x + 64, 42, 4, 81, 0)
    for x in (67, 405):
        R(x, 41, 9, 92, 0)
        R(x + 2, 41, 4, 90, 5)
        for y in range(91, 129, 8):
            P(25, (x, y + 4), (x + 8, y), (x + 8, y + 3), (x, y + 7))
    R(0, 120, 480, 44, 3)
    for y in range(120, 165):
        R(0, y, 480, 1, 224 + min(14, (y - 120) // 3))
    for x in range(-10, 11):
        L(240 + x * 30, 120, 240 + x * 56, 164, 4)
    for y in (126, 136, 153):
        R(0, y, 480, 1, 2)
    for i in range(260):
        R(
            rng.randrange(480),
            rng.randrange(124, 163),
            rng.randrange(1, 9),
            1,
            rng.choice([3, 5, 6]),
        )
    for x in (10, 418):
        R(x, 86, 52, 45, 0)
        R(x + 1, 88, 50, 37, 35)
        for y in range(90, 123, 6):
            R(x + 2, y, 48, 5, 37)
            R(x + 3, y, 46, 1, 40)
            R(x + 7, y + 1, 37, 1, 9)
            R(x + 3, y + 4, 46, 1, 33)
        for k in (6, 45):
            C(x + k, 130, 4, 0)
            C(x + k, 130, 2, 7)
        for j in range(5):
            u = x + 5 + j * 8
            R(u, 75, 6, 11, 48 + j * 2)
            R(u + 1, 73, 4, 3, 7)
            R(u + 1, 78, 4, 4, 10)
        R(x, 84, 52, 2, 9)
    for x in (83, 316):
        R(x - 2, 41, 90, 8, 1)
        R(x, 43, 86, 5, 53)
        R(x + 2, 44, 82, 2, 12)
    for x in (12, 422):
        R(x, 49, 46, 21, 0)
        R(x + 1, 50, 44, 19, 49)
    E(52, 142, 376, 20, 1)
    E(57, 141, 366, 17, 5)
    E(61, 142, 358, 13, 2)
    R(94, 159, 292, 1, 54)
    return s.copy()


def thumb(b, v, index):
    if index not in b["thumbs"]:
        old = s.copy()
        s.fill(0)
        car(v, 97, 96, 0, zoom=1, lights=False)
        w = models[mid(v)]["w"] + 10
        piece = s.subsurface((240 - w // 2, 6, w, 96)).copy()
        img = pg.transform.scale(piece, (int(w * 0.30), 29))
        img.set_colorkey(0)
        b["thumbs"][index] = img
        s.blit(old, (0, 0))
    return b["thumbs"][index]


def rows(g, b, i):
    v, stock = parco.entry(g, i)
    book = v.get("roadbook", {})
    page = b["tab"]
    if page == 0:
        return [
            "%s   /   %d NM   /   %d KG"
            % (magazzino.unitname(v), torque_at(v), dinamica.mass(v)),
            "VALORE $%d   REVISIONE $%d   BENZINA %.2f L"
            % (value(v), usura.charge(v, 0), v["fuel"]),
            "H COFANO  P PORTA  Z VETRO  F LUCI  R RULLI",
        ]
    if page == 1:
        gears, rpm = rapporti.setup(v)
        u = v.get("unit")
        return [
            magazzino.unitname(v)
            + "   "
            + (
                magazzino.manifolds[u["m"]] + " / " + magazzino.carbs[u["c"]]
                if u
                else options[1][v["intake"]]
            ),
            "RAPPORTI " + " ".join("%.2f" % x for x in gears),
            "PONTE %.2f   CAMBIO %d GIRI   E SEZIONE" % (ratios[v["axle"]], rpm),
        ] + [
            parts[j] + "   " + options[j][v[keys[j]]]
            for j in (7, 10, 11, 15, 16, 8, 9, 17, 4, 5, 12)
        ]
    if page == 2:
        low, kf, kr, df, dr, bar = sospensioni.spec(v)
        return [
            "MOLLE %d / %d    SMORZ. %d / %d" % (kf, kr, df, dr),
            "RIBASSO %d MM   BARRA %d%%   %s" % (low, bar, options[2][v["rubber"]]),
            "BAR A FREDDO   " + "  ".join("%.2f" % x for x in pneumatici.cold(v)),
            *[
                "%s   %d%% USURA" % (name, wear)
                for name, wear in zip(pneumatici.corners, pneumatici.individual(v))
            ],
            "D DIAGNOSI    F4 PEDANA",
        ]
    if page == 3:
        items = magazzino.inventory(dict(car=v, stock=stock))
        return ["%s   %d%%   $%d" % magazzino.info(v, item) for item in items] or [
            "NESSUN RICAMBIO IN SCORTA",
            "INVIO USA AUTO   /   B BANCO DAL GARAGE",
        ]
    if page == 4:
        rec = v.get("received")
        return [
            ("GIORNO %d   %s" % tuple(rec)) if rec else "PROVENIENZA NON REGISTRATA",
            "%.2f KM   %d EVENTI REGISTRATI"
            % (book.get("metres", 0) / 1000, book.get("events", 0)),
            "INTERVENTI / RECORD / EVENTI",
            *["G%d  RIP. %s  $%d" % tuple(row) for row in v.get("service", [])],
            *["RECORD  %s   %.3f S" % (k, x) for k, x in book.get("best", {}).items()],
            *[
                "G%d  %s  %s  %s"
                % (day, kind, result, "%.2f S" % secs if secs else "-")
                for day, kind, result, secs in book.get("rows", [])
            ],
        ]
    if page == 5:
        fleet = [g["car"]] + [v for v, _ in g["garage"]]
        return [
            "%d MODELLI    VALORE TOTALE $%d"
            % (len(set(map(mid, fleet))), sum(map(value, fleet))),
            "REVISIONI $%d   DISPONIBILI $%d"
            % (sum(usura.charge(v, 0) for v in fleet), g["cash"]),
            "U +4 POSTI $%d   V VENDI RISERVA" % parco.price(g)
            if parco.capacity(g) < 60
            else "60 POSTI   V VENDI RISERVA",
        ]
    return [
        "INVIO USA   T PROVA   V VENDI   U AMPLIA",
        "H COFANO   P PORTA   Z VETRO   F LUCI   R RULLI",
        "D DIAGNOSI E AUDIO   E MOTORE   F4 VISTA",
        "B FISSA AUTO A   F3 CONFRONTA CON B",
        "O ORDINA   X PREFERITA   SPAZIO PAGINA",
        "ESC RIENTRA   TAB SCHEDA   SU/GIU SCHEDA",
    ]


def show(g, b, i, t, mode):
    v, stock = parco.entry(g, i)
    ids = order(g, b)
    pos = ids.index(i)
    s.blit(room(), (0, 0))
    T("BOX  F8 VETRINA  F9 ATTI", 9, 7, 55)
    T("%02d / %02d POSTI" % (len(ids), parco.capacity(g)), 177, 7, 11)
    T("O  " + sorts[b["sort"]], 287, 7, 9)
    T("$%05d" % g["cash"], 418, 7, 25)
    R(0, 20, 480, 2, 53)
    if b["grid"] and mode == "boxes":
        grid(g, b, ids, pos)
        if t < b["until"]:
            R(0, 225, 480, 18, 1)
            T(b["hint"], 240, 229, 25, 1, True)
        return
    T(full(v), 240, 28, 11, 1, True)
    T("ATTIVA" if i == -1 else "BOX %02d" % (i + 1), 35, 55, 55, 1, True)
    T("#%05d" % v["serial"], 445, 55, 25, 1, True)
    for j in range(12):
        R(
            107 + int((t * 6 + j * 19) % 261),
            55 + int(16 * sin(t + j * 6.7)) + j * 4,
            1,
            1,
            27,
        )
    car(
        v,
        97,
        148,
        t,
        zoom=min(1.34, 327 / models[mid(v)]["w"], 83 / models[mid(v)]["h"]),
        hood=b["hood"],
        door=b["door"],
        window=b["window"],
        lights=b["lights"],
        spin=b["spin"],
    )
    start = pos // 4 * 4
    for j in range(4):
        x = 6 + j * 118
        R(x, 165, 114, 38, 2)
        if start + j >= len(ids):
            T(
                "LIBERO" if start + j < parco.capacity(g) else "U  AMPLIA",
                x + 56,
                180,
                6,
                1,
                True,
            )
            continue
        slot = ids[start + j]
        vv = parco.entry(g, slot)[0]
        if slot == i:
            R(x, 165, 114, 38, 50)
        image = thumb(b, vv, slot)
        s.blit(image, (x + 13 + (90 - image.get_width()) // 2, 171))
        T(
            "A" if slot == -1 else "%02d" % (slot + 1),
            x + 3,
            168,
            55 if slot == -1 else 9,
        )
        if vv.get("favorite"):
            T("+", x + 101, 168, 25)
        if b["pin"] == slot:
            T("VS", x + 3, 190, 25)
        R(x, 201, 114, 2, 55 if slot == i else 4)
    R(0, 206, 480, 45, 1)
    if mode in ("sale", "expand"):
        if mode == "sale":
            import posta

            T(
                "VENDI #%05d PER $%d   /   PASSA UN GIORNO"
                % (v["serial"], posta.resale(g, i)),
                240,
                213,
                25,
                1,
                True,
            )
            T(
                "CEDI ANCHE %d RICAMBI E %d MOTORI"
                % (len(stock), len(v.get("crates", []))),
                240,
                230,
                40,
                1,
                True,
            )
        else:
            T(
                "AMPLIA DA %d A %d POSTI   /   $%d"
                % (parco.capacity(g), min(60, parco.capacity(g) + 4), parco.price(g)),
                240,
                214,
                25,
                1,
                True,
            )
            T(
                "DISPONIBILI $%d   /   NESSUN GIORNO TRASCORSO" % g["cash"],
                240,
                231,
                11,
                1,
                True,
            )
        T("Y CONFERMA     ESC ANNULLA", 240, 256, 55, 1, True)
        return
    lines = rows(g, b, i)
    pages_n = (len(lines) + 2) // 3
    k = b["scroll"] % pages_n
    T("TAB  " + pages[b["tab"]], 8, 211, 55)
    T(
        "SPAZIO %d/%d" % (k + 1, pages_n) if pages_n > 1 else "X PREFERITA",
        8,
        226,
        25 if v.get("favorite") else 9,
    )
    T("< %02d / %02d >" % (pos + 1, len(ids)), 8, 239, 11)
    R(112, 210, 1, 37, 5)
    for n, line in enumerate(lines[k * 3 : k * 3 + 3]):
        T(line, 124, 210 + 13 * n, 11 if n == 0 else 9 if n == 1 else 25)
    T(
        b["hint"]
        if t < b["until"]
        else "G PARCO  INVIO USA  T PROVA  D DANNI  E MOTORE  F3 VS  F4 VISTA  / AIUTO",
        240,
        256,
        55 if t < b["until"] else 11,
        1,
        True,
    )


def grid(g, b, ids, pos):
    start = pos // 12 * 12
    R(0, 22, 480, 248, 1)
    T(
        "PARCO AUTO   /   %02d MODELLI" % len({mid(parco.entry(g, i)[0]) for i in ids}),
        9,
        28,
        11,
    )
    T("PAGINA %d / %d" % (pos // 12 + 1, (len(ids) + 11) // 12), 390, 28, 25)
    for n in range(12):
        x = 6 + n % 4 * 118
        y = 42 + n // 4 * 61
        sel = start + n == pos
        R(x, y, 114, 58, 50 if sel else 2)
        if start + n >= len(ids):
            T(
                "LIBERO" if start + n < parco.capacity(g) else "-",
                x + 57,
                y + 25,
                6,
                1,
                True,
            )
            continue
        slot = ids[start + n]
        v = parco.entry(g, slot)[0]
        T(
            "A" if slot == -1 else "%02d" % (slot + 1),
            x + 4,
            y + 3,
            55 if slot == -1 else 9,
        )
        if v.get("favorite"):
            T("+", x + 102, y + 3, 25)
        if b["pin"] == slot:
            T("VS", x + 22, y + 3, 25)
        img = thumb(b, v, slot)
        s.blit(img, (x + 57 - img.get_width() // 2, y + 5))
        T(short(v)[:18], x + 57, y + 32, 11, 1, True)
        T("$%d" % value(v), x + 5, y + 45, 55)
        repair = usura.charge(v, 0)
        T("OK" if not repair else "-$%d" % repair, x + 71, y + 45, 40 if repair else 55)
        R(x, y + 56, 114, 2, 55 if sel else 4)
    v = parco.entry(g, ids[pos])[0]
    T(
        "%s   #%05d    %d NM    %.2f L"
        % (full(v), v["serial"], torque_at(v), v["fuel"]),
        240,
        229,
        11,
        1,
        True,
    )
    R(0, 247, 480, 23, 0)
    T(
        "INVIO DETTAGLIO   TAB PAGINA   O ORDINA   X PREFERITA   G RIENTRA",
        240,
        254,
        55,
        1,
        True,
    )
