"""Due campionati paralleli. Grafica e valori sorgente nel file piloti.dat."""

from pathlib import Path
from functools import lru_cache
import random, json, zlib
from arte import R, T, C, E, P, L, s, pg, pal, sin
from livrea import car
from modelli import configure, short

drivers = json.loads(
    zlib.decompress(Path(__file__).with_name("piloti.dat").read_bytes())
)


def code(i):
    return str(1 + i // 22) + " " + drivers[i]["name"]


def stats(i):
    # Scala propria del Club, espressa in decimi. Il significato DOS non è provato.
    x, y, z = drivers[i]["stats"]
    return (max(1, 11 - y // 2), max(1, 13 - z), 2 + 4 * x) if i < 22 else (x, y, z)


def vehicle_for(g, i):
    from motore import vehicle

    if code(i) in g["rivals"]:
        return g["rivals"][code(i)]
    generation = g.get("club", {}).get(str(i), {}).get("rebuild", 0)
    rng = random.Random(g["seed"] * 193 + 913 + i + generation * 9199)
    pool = list(range(25) if i < 22 else range(26, 47))
    random.Random(g["seed"] * 19 + i // 22).shuffle(pool)
    model = (
        (25 if i == 21 else 47)
        if i % 22 == 21
        else pool[(i % 22 + generation) % len(pool)]
    )
    v = configure(vehicle(rng, rng.randrange(3)), model)
    import pilota

    elite = i % 22 == 21
    level = 2 if elite else rng.randrange(3)
    v.update(
        wear=rng.randrange(6 if elite else 24),
        damage=rng.randrange(4 if elite else 14),
        axle=rng.choice((0, 1, 2)),
        brakes=int(elite or rng.random() < 0.54),
        cam=rng.randrange(level + 1),
        pipes=level,
        livery=i % 3,
        disc=level,
        intake=2 if elite else rng.choice((0, 0, 1, 1, 2)),
    )
    pilota.prepare(v, elite)
    from scocca import custom

    custom(v)
    return v


def progress(g, i):
    start = i // 22 * 22
    return sum(
        bool(g.get("club", {}).get(str(j), {}).get("wins"))
        for j in range(start, start + 21)
    )


def locked(g, i):
    return i % 22 == 21 and progress(g, i) < 3


def reward(g, i, route):
    bonus = 0 if g.get("club", {}).get(str(i), {}).get("wins") else 150
    import legami

    return (
        sum(legami.bonuses(g, i, route))
        + bonus
        + (1100 if i % 22 == 21 else 260 + sum(stats(i)) * 4 + route * 110)
    )


def record(g, i, win, course, elapsed):
    entry = g.setdefault("club", {}).setdefault(str(i), dict(wins=0, runs=0, best={}))
    entry["runs"] += 1
    entry["wins"] += int(win)
    if elapsed:
        key = str(course)
        entry["best"][key] = min(elapsed, entry["best"].get(key, 999))


@lru_cache(88)
def portrait(i, scale=3):
    d = drivers[i]
    ramp = (
        [255, 0, 4, 6, 9, 11, 52, 55, 50, 68, 22, 25, 39, 85, 54, 10]
        if i < 22
        else [255, 0, 4, 6, 9, 11, 52, 55, 50, 69, 55, 25, 38, 86, 22, 68]
    )
    if i in (4, 16):
        ramp[14] = 67
    a = pg.Surface((d["w"], d["h"]), depth=8)
    a.set_palette(pal)
    a.set_colorkey(255)
    for n, c in enumerate(bytes.fromhex(d["pixels"])):
        a.set_at((n % d["w"], n // d["w"]), ramp[c])
    return pg.transform.scale(a, (d["w"] * scale, d["h"] * scale))


@lru_cache(2)
def diner(series):
    s.fill(0)
    rng = random.Random(926 + series)
    for y in range(25, 151):
        R(
            0,
            y,
            480,
            1,
            (224 + min(15, (y - 25) // 5)) if series else 128 + min(44, (y - 25) // 3),
        )
    for j in range(54):
        R(rng.randrange(140, 480), rng.randrange(25, 71), 1, 1, 9)
    if series:
        C(426, 53, 18, 10)
        C(418, 47, 17, 3)
        for x, y in [(378, 40), (467, 68), (399, 55), (154, 48)]:
            L(x - 2, y, x + 2, y, 9)
            L(x, y - 2, x, y + 2, 9)
            R(x, y, 1, 1, 12)
    else:
        C(424, 63, 23, 26)
    for y in () if series else (67, 71, 76, 80):
        R(397, y, 55, 2, 19)
    for j in range(58):
        x = j * 9
        h = rng.randrange(56, 112)
        R(x, h, 10, 135 - h, 2)
        for k in range(h + 2, 130, 6):
            if rng.randrange(3):
                R(x + 2, k, 3, 2, rng.choice((20, 23, 5)))
    if series:
        for x in range(411, 480):
            h = int(91 + 6 * sin(x / 9) + 2 * sin(x / 3))
            R(x, h, 1, 142 - h, 17)
        for x in (420, 461):
            R(x, 92, 3, 53, 0)
            R(x - 8, 105, 19, 3, 0)
            for u in (-8, 8):
                R(x + u, 98, 3, 9, 0)
    else:
        from arte import palm

        palm(463, 138, 76)
    R(139, 85, 259, 59, 1)
    R(139, 89, 255, 41, 4)
    for x in range(141, 390, 23):
        R(x, 92, 20, 33, 1)
        R(x + 2, 93, 16, 24, 18)
        L(x + 3, 110, x + 13, 94, 20)
        L(x + 7, 111, x + 17, 95, 20)
        R(x + 2, 94, 16, 1, 55)
        R(x + 2, 112, 16, 2, 22)
        C(x + 9, 110, 3, 1)
        R(x + 6, 113, 7, 5, 1)
    for y, c in enumerate((2, 54, 56, 51, 2, 38, 25, 37, 2)):
        R(124, 78 + y, 286, 1, c)
    R(176, 40, 189, 39, 0)
    R(178, 42, 185, 35, 3)
    R(180, 44, 181, 31, 1)
    T("SUNSET" if not series else "STARLITE", 270, 47, 55, 2, True)
    T("D R I V E    I N", 270, 64, 23, 1, True)
    R(0, 142, 480, 47, 2)
    for j in range(155):
        x = rng.randrange(140, 480)
        y = rng.randrange(145, 188)
        R(x, y, rng.randrange(2, 15), 1, rng.choice((1, 3, 4, 5)))
    for x in range(158, 480, 78):
        L(x, 147, x - 29, 184, 6)
    return s.copy()


def show(g, i, route, t, weather, auto):
    series = i // 22
    s.blit(diner(series), (0, 0))
    for n in range(30):
        for y in (41, 76):
            R(182 + n * 6, y, 2, 2, 26 if (n + int(t * 7)) % 4 else 36)
    if series:
        for j in range(18):
            u = 142 + int((t * 91 + j * 19) % 338)
            y = 146 + int((t * 36 + j * 7) % 41)
            R(u, y, 2 + j % 7, 1, 5 if j % 2 else 4)
    if weather == "PIOGGIA":
        for j in range(125):
            u = 142 + int((j * 91 - t * 68) % 338)
            y = 25 + int((j * 71 + t * 183) % 153)
            L(u, y, u - 2, y + 5, 7)
    v = vehicle_for(g, i)
    car(v, 166, 178, t, zoom=1.09, lights=1, brake=(t % 4 < 1))
    R(0, 0, 480, 24, 1)
    R(0, 23, 480, 1, 55)
    T("CLUB  /  SERIE %d    %02d / 22" % (series + 1, i % 22 + 1), 10, 7, 55)
    T("BATTUTI %02d / 21" % progress(g, i), 211, 7, 25)
    T(
        "CORONA"
        if g.get("club", {}).get(str(series * 22 + 21), {}).get("wins")
        else weather,
        400,
        7,
        11,
    )
    R(6, 29, 133, 156, 0)
    R(8, 31, 129, 152, 4)
    R(10, 33, 125, 148, 1)
    for y in range(36, 96):
        R(13, y, 119, 1, 224 + int((y - 36) / 4))
    import volti

    face = volti.face(i, t)
    s.blit(
        face,
        (73 - face.get_width() // 2, 96 - face.get_height()),
    )
    T(drivers[i]["name"], 73, 99, 11, 1.5, True)
    for n, (label, value) in enumerate(zip(("SCATTO", "CURVA", "TECNICA"), stats(i))):
        y = 121 + n * 14
        T(label, 16, y, 9)
        for j in range(10):
            R(66 + 6 * j, y + 2, 5, 5, (55, 25, 39)[n] if j < value else 4)
    entry = g.get("club", {}).get(str(i), {})
    T(
        "VINTE %d SU %d" % (entry.get("wins", 0), entry.get("runs", 0)),
        72,
        165,
        25,
        1,
        True,
    )
    import legami

    event, rematch, street = legami.bonuses(g, i, route)
    if event or rematch or street:
        R(147, 29, 235, 16, 1)
        T(
            ("COSTA " if street else "")
            + ("RADUNO " if event else "")
            + ("RIVINCITA " if rematch else "")
            + "+$%d INCLUSI" % (event + rematch + street),
            154,
            33,
            73,
        )
    R(0, 188, 480, 82, 1)
    R(0, 188, 480, 1, 7)
    T(short(v), 10, 195, 11)
    T(["DRAG 402 M", "COLLINA 805 M", "PASSO 1350 M"][route], 160, 195, 55)
    best = entry.get("best", {}).get(str(route))
    T("RECORD  " + ("%.2f S" % best if best else "--"), 310, 195, 9)
    if locked(g, i):
        T(
            "FINALE BLOCCATA    /    BATTI TRE RIVALI DIVERSI IN QUESTA SERIE",
            240,
            212,
            25,
            1,
            True,
        )
    else:
        T("PREMIO $%d" % reward(g, i, route), 10, 212, 25)
        T("A CAMBIO " + ("AUTO" if auto else "MANUALE"), 160, 212, 9)
        T(
            "S STERZO " + ("ASSISTITO" if g["assist"] else "LIBERO")
            if route == 2
            else "PARTENZA DA FERMO",
            310,
            212,
            9,
        )
    R(0, 229, 480, 1, 4)
    T(
        "FRECCE PILOTA/PISTA  F1 SCUDERIE  F3 VS  TAB LOCALE  F FINALE  T REGISTRO",
        240,
        236,
        11,
        1,
        True,
    )
    T(
        "INVIO SFIDA  R RADUNO  B POSTA  SPAZIO AUTO  V VOLTO  C MAPPA  ESC GARAGE",
        240,
        254,
        55,
        1,
        True,
    )


def rival_panel(g, i, t):
    from volti import face

    entry = drivers[i]
    series = i // 22
    s.fill(0)
    T(
        "CLUB    /    "
        + ("STARLITE" if series else "SUNSET")
        + "    /    PILOTA %02d" % (i % 22 + 1),
        12,
        8,
        55,
    )
    T(entry["name"], 382, 5, 11, 2, True)
    R(0, 24, 480, 1, 6)
    for x, w in [(10, 253), (273, 197)]:
        R(x, 35, w, 155, 4)
        for y in range(151):
            R(x + 2, 37 + y, w - 4, 1, (224 if series else 128) + y // 10)
    enhanced = pg.transform.scale_by(face(i, t), 2)
    old = portrait(i, 4 if i % 22 == 21 else 6)
    s.blit(enhanced, (136 - enhanced.get_width() // 2, 186 - enhanced.get_height()))
    s.blit(old, (372 - old.get_width() // 2, 186 - old.get_height()))
    T("OCTANE   /   RITRATTO", 136, 43, 11, 1, True)
    T("DOS   /   LIB2 %03d" % entry["sprite"], 372, 43, 11, 1, True)
    T("AUTO    " + short(vehicle_for(g, i)), 12, 201, 55)
    results = g.get("club", {}).get(str(i), {})
    T("VINTE %d SU %d" % (results.get("wins", 0), results.get("runs", 0)), 300, 201, 25)
    for pos, (label, n) in enumerate(zip(("SCATTO", "CURVA", "TECNICA"), stats(i))):
        x = 13 + 158 * pos
        T(label, x, 221, 10)
        for j in range(10):
            R(x + 47 + 8 * j, 222, 7, 6, (55, 25, 39)[pos] if j < n else 4)
    R(0, 242, 480, 1, 4)
    T(
        "SIN / DES  PILOTA     TAB  LOCALE     V / ESC  TORNA AL CLUB",
        240,
        254,
        11,
        1,
        True,
    )


def reaction(race, t):
    from volti import face

    win = race.me.done is not None and (
        race.ai.done is None or race.me.done < race.ai.done
    )
    image = face(race.driver, t, -2 if win else 2)
    R(7, 28, 125, 81, 1)
    for y in range(60):
        R(10, 31 + y, 119, 1, 224 + y // 4)
    s.blit(image, (70 - image.get_width() // 2, 31))
    T(drivers[race.driver]["name"], 70, 95, 55, 1, True)
