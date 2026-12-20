"""Litoranea, passo e canale. Rendering a scanline e sprite indicizzati."""

from math import sin, cos
from functools import lru_cache
import random
import arte, viaggio, dettagli
from arte import R, T, C, E, L, P, s, pg, pal
from livrea import car, canvas
import prospettiva


@lru_cache(8)
def sky(kind, night):
    old = arte.s
    a = canvas(480, 122)
    a.set_colorkey(None)
    arte.s = a
    try:
        rng = random.Random(12)
        for y in range(90):
            R(0, y, 480, 1, 224 + int(y / 6) if night else 128 + min(47, int(y * 0.56)))
        for j in range(75):
            x = rng.randrange(480)
            y = rng.randrange(19, 81)
            if night or y < 42:
                R(x, y, 1, 1, rng.choice([9, 7, 5]))
        cx = 108 if kind == 2 else 363
        if night:
            C(cx, 53, 17, 11)
            C(cx - 7, 48, 16, 2)
        else:
            C(cx, 63, 29, 25)
            C(cx, 63, 27, 27)
            for y in (57, 61, 66, 72, 78, 84):
                R(cx - 31, y, 62, 1 + (y - 57) // 10, 23)
        for i in range(15):
            x = rng.randrange(480)
            y = rng.randrange(27, 73)
            for j in range(3):
                R(
                    x - 4 * j,
                    y + j * 2,
                    rng.randrange(17, 70),
                    1,
                    5 if night else 19 + j,
                )
        R(0, 86, 480, 36, 113)
    finally:
        arte.s = old
    return a


def panorama(kind, t, heading, night, roadside=1):
    s.blit(sky(kind, night), (0, 0))
    offset = int(heading * 119)
    if kind == 0:
        for y in range(86, 196):
            R(0, y, 480, 1, (112 if night else 113) + min(4, (y - 86) // 7))
            for n in range(3):
                x = (y * 73 + n * 151 + int(t * (y % 4 + 3))) % 504 - 12
                R(x, y, 2 + (n + 1) * (y % 7), 1, 117 if night else 119)
            if y < 114:
                R(360 + sin(t * 3 + y * 2) * 9, y, 5 + y % 12, 1, 9 if night else 25)
        for n in range(4):
            x = int((n * 128 - offset + t * (n + 1) * 1.3) % 530) - 20
            y = 92 + n % 2 * 4
            L(x, y, x + 13, y, 1)
            L(x + 7, y - 14, x + 7, y, 2)
            P(10, (x + 6, y - 12), (x + 6, y - 2), (x, y - 2))
            P(39, (x + 9, y - 8), (x + 12, y - 2), (x + 9, y - 2))
        x = 121 - offset
        E(x - 58, 86, 125, 11, 2)
        E(x - 33, 82, 49, 12, 4)
        P(10, (x - 6, 86), (x - 3, 58), (x + 4, 58), (x + 7, 86))
        for y in [63, 76]:
            R(x - 4, y, 10, 5, 37)
        R(x - 5, 56, 11, 4, 0)
        R(x - 3, 56, 7, 3, 26)
        P(35, (x - 6, 55), (x, 50), (x + 6, 55))
        if sin(t * 2.7) > 0.24:
            L(x - 20, 57, x + 21, 57, 25)
            L(x, 52, x, 63, 11)
        for n in range(5):
            x = (65 + n * 8 - int(t * 12) - offset) % 480
            y = 50 + n % 3 * 3
            L(x - 3, y, x, y + int(2 * sin(t * 7 + n)), 1)
            L(x, y + int(2 * sin(t * 7 + n)), x + 3, y, 1)
    else:
        for j in range(2):
            for x in range(480):
                q = x + offset * (j + 1)
                h = int(
                    67
                    + 12 * j
                    + sin(q / 32 + j) * 8
                    + cos(q / 18) * 6
                    + sin(q * 0.31) * 2
                    + sin(q * 0.7)
                )
                R(
                    x,
                    h,
                    1,
                    106 - h,
                    (3 if night else 30) if j == 0 else (1 if night else 17),
                )
                if h < 61 and j == 0:
                    R(x, h, 1, 1 + (61 - h) // 2, 8 if night else 23)
        if kind == 2:
            for n in range(12):
                x = (n * 49 - offset) % 588 - 54
                R(x, 62, 50, 5, 2)
                R(x, 62, 50, 1, 7)
                for j in range(49):
                    h = int(24 * (1 - (max(0, 1 - ((j - 24) / 24) ** 2)) ** 0.5))
                    R(x + j, 67, 1, h + 1, 4)
                    R(x + j, 68 + h, 1, 3, 1)
                R(x - 3, 78, 7, 23, 2)
                R(x - 5, 88, 11, 3, 6)


@lru_cache(64)
def prop(kind, night):
    old = arte.s
    a = canvas(96, 128)
    arte.s = a
    try:
        if kind == "palm":
            for n in range(79):
                x = 45 + int(n * n * 0.0018)
                R(x, 127 - n, 6, 1, 2)
                R(x + 1, 127 - n, 2, 1, 65 if n % 4 else 4)
            for j in range(13):
                angle = j * 2.4
                for n in range(1, 37):
                    x = 57 + n * cos(angle)
                    y = 50 + n * sin(angle) * 0.76 + n * n * 0.015
                    R(x, y, 2, 1 + (36 - n) // 6 if n % 3 else 3, 1 if j % 3 else 49)
                    if n % 2:
                        R(x, y, 1, 1, 51)
        elif kind == "pine":
            R(45, 34, 6, 94, 1)
            for j in range(6):
                w = 12 + j * 4
                y = 11 + j * 12
                P(0, (48, y), (48 - w, y + 40), (48, y + 34), (48 + w, y + 39))
                P(49, (48, y + 1), (48 - w + 1, y + 38), (45, y + 25), (52, y + 29))
                L(47, y + 4, 48 - w + 6, y + 28, 51)
                for k in range(6):
                    L(49, y + 12 + k * 4, 50 + k * 3, y + 17 + k * 4, 2)
        elif kind == "arch":
            R(35, 0, 26, 128, 2)
            R(37, 0, 20, 128, 5)
            for y in range(6, 122, 10):
                R(37, y, 20, 1, 3)
                R(37, y + 1, 20, 1, 6)
                R(38 + (y // 10 % 2) * 10, y, 1, 10, 4)
            for x, y, w in [(28, 117, 40), (29, 47, 38), (15, 12, 66), (8, 0, 80)]:
                R(x, y, w, 11, 2)
                R(x, y, w, 3, 7)
                R(x + 2, y + 3, w - 7, 3, 5)
        elif kind == "barrel":
            R(27, 65, 42, 60, 34)
            R(30, 65, 31, 60, 37)
            R(35, 65, 5, 59, 39)
            for y in (74, 102):
                R(27, y, 42, 10, 9)
                R(30, y, 30, 9, 11)
            E(26, 60, 44, 12, 40)
            E(29, 62, 38, 7, 35)
        elif kind == "lamp":
            R(46, 27, 5, 101, 1)
            R(47, 27, 1, 101, 8)
            L(47, 28, 61, 17, 8)
            L(47, 31, 63, 19, 2)
            R(59, 16, 21, 6, 1)
            R(60, 20, 19, 3, 26 if night else 10)
            if night:
                R(55, 22, 32, 1, 26)
                R(68, 16, 2, 14, 27)
        else:
            R(45, 85, 6, 43, 1)
            R(46, 83, 2, 43, 8)
            R(3, 53, 90, 36, 0)
            R(4, 54, 88, 33, 10)
            R(6, 56, 84, 29, 51)
            T(kind, 48, 60, 11, 1, True)
            L(42, 78, 48, 72, 11)
            L(48, 72, 54, 78, 11)
            R(47, 73, 3, 10, 11)
    finally:
        arte.s = old
    return a


def drive(trip, t, auto):
    a = trip.me
    course = trip.kind
    horizon = 86
    heading = trip.heading(a.x)
    base = trip.road(a.x)
    night = trip.world(a.x) > trip.length * 0.63
    panorama(course, t, heading, night)

    def project(z, u=0):
        d = z - a.x
        sc = 345 / (9 + d)
        return (
            int(240 + sc * (trip.road(z) - base - heading * d + u - a.side * 0.63)),
            int(horizon + 2.55 * sc),
            sc,
        )

    for y in range(horizon + 1, 196):
        z = a.x + 345 * 2.55 / (y - horizon) - 9
        x, _, sc = project(z)
        half = 5.2 * sc
        stripe = int(z / 5) % 2
        if course == 0:
            coast = 1 if not trip.origin else -1
            if coast > 0:
                R(0, y, x + half + sc, 1, 2 if night else 65 + stripe)
            else:
                R(x - half - sc, y, 640, 1, 2 if night else 65 + stripe)
        else:
            R(0, y, 480, 1, 1 + stripe if night else [0, 124, 5][course] + stripe)
        R(
            x - half,
            y,
            half * 2 + 1,
            1,
            (2 if night else 3) + stripe if not trip.wet else 98 + stripe,
        )
        if night and y > 110:
            extent = min(5, 1.3 + (184 - y) * 0.06)
            R(x + sc * (a.side - extent), y, sc * 2 * extent, 1, 4 + stripe)
        for side in (-1, 1):
            R(x + side * half - 0.19 * sc, y, 0.38 * sc + 1, 1, 9 if stripe else 6)
            R(x + side * 4.65 * sc, y, max(1, 0.08 * sc), 1, 10)
            if stripe:
                R(x + side * 0.12 * sc, y, max(1, 0.09 * sc), 1, 26)
            if trip.wet:
                R(x + sc * (side * 3 + sin(y * 4 + t)), y, max(1, 0.37 * sc), 1, 102)
        if trip.length - 2 < z < trip.length:
            for n in range(-10, 10):
                R(
                    x + n * sc * 0.5,
                    y,
                    sc * 0.5 + 1,
                    1,
                    11 if (n + int(z * 2)) % 2 else 0,
                )
    objects = list(trip.traffic.objects(trip))
    for n in range(int(a.x / 12), int(a.x / 12) + 16):
        for side in (-1, 1):
            kind = ("palm", "pine", "arch")[course]
            if n % 5 == 1:
                kind = "lamp"
            elif course == 0 and side == (1 if not trip.origin else -1) and n % 3:
                continue
            objects.append((n * 12, side * 6.8, kind))
    objects.extend((z, u, "barrel") for z, u in trip.hazards)
    objects.extend((z, 0, "gate") for z in trip.gates)
    for remaining in (900, 600, 300, 70):
        objects.append(
            (
                trip.length - remaining,
                5.9,
                str(remaining) + " M" if remaining > 70 else viaggio.towns[trip.target],
            )
        )
    for z, u, kind in sorted(objects, reverse=True):
        if z < a.x - 1:
            continue
        x, y, sc = project(z, u)
        if kind == "pit" or kind.startswith("car"):
            trip.traffic.paint(trip, kind, x, y, sc, t)
            continue
        if kind == "gate":
            span = int(sc * 5.5)
            top = y - int(sc * 5)
            for u in (-span, span):
                R(x + u, top, max(1, int(sc * 0.25)), y - top, 9)
            R(x - span, top, 2 * span, max(1, int(sc * 0.55)), 1)
            for i in range(12):
                R(
                    x - span + i * span // 6,
                    top,
                    max(1, span // 6),
                    max(1, int(sc * 0.35)),
                    40 if i % 2 else 11,
                )
            continue
        height = int(
            sc
            * (
                2.5
                if kind == "barrel"
                else 5.2
                if kind.endswith(" M") or kind in viaggio.towns
                else 8.3
            )
        )
        w = max(2, height * 3 // 4)
        if x < -w // 2 or x > 480 + w // 2:
            continue
        s.blit(
            pg.transform.scale(prop(kind, night), (w, height)), (x - w // 2, y - height)
        )
    x, y, _ = project(a.x, a.side)
    x = prospettiva.draw(a, t, trip.braking, trip, a, x, y)
    dettagli.trailing(a, x, y, t)
    import pneumatici

    if any(pneumatici.losses(a.v)):
        pneumatici.warning(a)
    if a.cool > 0.6:
        T("URTO", 240, 58, 40, 1.5, True)
        for n in range(16):
            u = (int(t * 63) + n * 7) % 27
            L(
                x + a.v["side_hit"] * (45 + u),
                y - u,
                x + a.v["side_hit"] * (50 + u),
                y - u + 2,
                26,
            )
    if trip.wet:
        for n in range(180):
            x = (n * 53 - int(t * 110)) % 480
            y = (n * 41 + int(t * 216)) % 196
            L(x, y, x - 2, y + 5, 7)
    R(0, 0, 480, 24, 0)
    T(viaggio.names[course], 9, 7, 55)
    R(106, 11, 204, 3, 4)
    R(106, 11, 204 * min(1, a.x / trip.length), 3, 55)
    C(106 + 204 * min(1, a.x / trip.length), 12, 3, 11)
    T(
        "%s   %04d M" % (viaggio.towns[trip.target], max(0, trip.length - a.x)),
        324,
        7,
        25,
    )
    R(0, 196, 480, 74, 0)
    R(0, 196, 480, 2, 55)
    T("%03d KM/H" % int(a.speed * 3.6), 10, 204, 11, 1.5)
    T(("A" if auto else "M") + str(a.gear + 1), 119, 205, 25)
    T("%04d RPM" % a.rpm, 151, 205, 9)
    T("%.2f L" % a.v["fuel"], 226, 205, 55 if a.v["fuel"] >= 1 else 40)
    T("%d C" % (80 + a.heat), 298, 205, 25)
    T("%.1f S" % trip.time, 365, 205, 11)
    T(viaggio.mission(course, trip.limit), 10, 229, 55 if trip.qualifies() else 40)
    T("URTI %d   USURA +%.1f%%" % (trip.hits, a.v["wear"] - trip.tyres), 322, 229, 9)
    T(
        "SPAZIO GAS   B FRENO   S AIUTO "
        + ("SI" if trip.assist else "NO")
        + "   A CAMBIO   ESC PAUSA",
        240,
        253,
        10,
        1,
        True,
    )
    for n, z in enumerate(trip.gates):
        if 0 < z - a.x <= 165:
            color = 40 if int(a.speed * 3.6) > trip.limit else 55
            R(150, 29, 180, 17, 0)
            T(
                "VARCO %d   %d M   MAX %d" % (n + 1, z - a.x, trip.limit),
                240,
                34,
                color,
                1,
                True,
            )
        elif 0 <= a.x - z < 65 and n < len(trip.readings):
            speed = trip.readings[n]
            R(164, 29, 152, 17, 0)
            T(
                "RADAR %d   %d KM/H" % (n + 1, speed),
                240,
                34,
                40 if speed > trip.limit else 55,
                1,
                True,
            )
    if trip.contact and trip.contact[2] <= a.x < trip.contact[2] + 200:
        import raduno

        R(5, 29, 85, 66, 1)
        s.blit(raduno.face(trip.contact[0], t), (8, 31))
        R(99, 55, 282, 17, 1)
        T(
            raduno.name(trip.contact[0]) + " / TI ASPETTO AL RADUNO",
            240,
            59,
            73,
            1,
            True,
        )
    trip.traffic.hud(trip)
    if not trip.time:
        R(143, 43, 195, 23, 1)
        T("SPAZIO   PARTI", 240, 50, 25, 1, True)


def station(g, grade, amount, t, message):
    v = g["car"]
    panorama(0, t, 0, False)
    R(0, 116, 480, 154, 3)
    for j in range(120):
        R(j * 57 % 480, 120 + j * 43 % 70, 2 + j % 10, 1, 4 if j % 2 else 1)
    R(0, 50, 253, 75, 7)
    for i in range(11):
        R(0, 52 + i * 7, 253, 1, 5)
    R(15, 60, 117, 60, 2)
    for i in range(6):
        x = 17 + i * 19
        R(x, 62, 17, 51, 50)
        R(x + 1, 63, 15, 28, 52)
        L(x + 2, 79, x + 12, 63, 54)
        L(x + 7, 81, x + 13, 72, 54)
    R(0, 35, 281, 18, 1)
    R(0, 37, 278, 10, 37)
    R(0, 47, 278, 2, 11)
    for j in range(15):
        R(6 + j * 18, 50, 9, 1, 26 if (j + int(t * 4)) % 7 else 5)
    for x in (167, 224):
        C(x, 69, 13, 1)
        C(x, 69, 11, 11)
        C(x, 69, 9, 37 if x == 167 else 52)
        T("R" if x == 167 else "H", x, 65, 11, 1, True)
        R(x - 15, 80, 30, 54, 1)
        R(x - 13, 81, 26, 51, 37 if x == 167 else 52)
        R(x - 11, 83, 22, 17, 10)
        R(x - 9, 85, 18, 7, 0)
        for n in range(4):
            R(x - 7 + n * 4, 87, 2, 3, 25)
        R(x - 11, 108, 3, 20, 11)
        path = [(x + 14, 90), (x + 18, 90), (x + 21, 118), (x + 18, 129), (x + 14, 126)]
        pg.draw.lines(s, 0, False, path, 2)
    R(0, 0, 480, 24, 0)
    T("PACIFIC   /   SERVICE", 11, 7, 55)
    T("$ %05d" % g["cash"], 392, 7, 25)
    car(v, 115, 180, t, zoom=1.15)
    R(0, 191, 480, 79, 1)
    R(0, 191, 480, 2, 25)
    litres, cost, price = viaggio.quote(g, grade, amount)
    T("< " + ["REGULAR", "HIGH OCTANE"][grade] + " >", 10, 201, 55)
    T("$%d/L" % price, 120, 201, 9)
    T(["2 L", "5 L", "PIENO"][amount] + "   +%.2f L" % litres, 193, 201, 11)
    T("TOTALE $%d" % cost, 365, 201, 25)
    T(
        "SERBATOIO   %.2f / 16 L     QUOTA HIGH OCTANE  %d%%"
        % (v["fuel"], round(v["octane"] * 100)),
        10,
        219,
        10,
    )
    R(331, 219, 136, 8, 4)
    R(331, 219, v["fuel"] * 8.5, 8, 55)
    T(
        message or "HIGH OCTANE RIDUCE IL CALORE CON CAMME E ASPIRAZIONE MODIFICATE",
        240,
        237,
        25,
        1,
        True,
    )
    T(
        "SIN / DES  TIPO    SU / GIU  LITRI    INVIO  RIFORNISCI    ESC  ESCI",
        240,
        256,
        11,
        1,
        True,
    )


def menu(g, origin, kind, t, weather, auto):
    panorama(kind, t, 0, bool(origin))
    R(0, 0, 480, 24, 0)
    T("DA " + viaggio.towns[origin] + "   A " + viaggio.towns[1 - origin], 12, 7, 55)
    T(weather, 266, 7, 9)
    T("BENZINA %.2f L" % g["car"]["fuel"], 365, 7, 25)
    R(0, 115, 480, 155, 1)
    R(0, 115, 480, 1, 55)
    for i in range(3):
        x = 7 + i * 158
        R(x, 121, 151, 47, 4 if i == kind else 2)
        T(viaggio.names[i], x + 75, 127, 11, 1, True)
        T("%d M" % viaggio.lengths[i], x + 75, 142, 55, 1, True)
        best = g.get("coast_best", {}).get(str(i))
        T("RECORD %.1f S" % best if best else "RECORD --", x + 75, 155, 9, 1, True)
        if i == kind:
            R(x, 168, 151, 2, 25)
    limit, fee = viaggio.offer(g, kind)
    T(
        ("BONUS $%d    " % fee + viaggio.mission(kind, limit))
        if fee
        else "BONUS GIA RISCOSSO OGGI   /   VIAGGIO LIBERO",
        240,
        180,
        25,
        1,
        True,
    )
    T(
        "A CAMBIO "
        + ("AUTO" if auto else "MANUALE")
        + "      S STERZO "
        + ("ASSISTITO" if g["assist"] else "LIBERO"),
        240,
        200,
        9,
        1,
        True,
    )
    T(
        "IL VIAGGIO CONSUMA BENZINA E GOMME   /   I DANNI RESTANO"
        if g["car"]["fuel"] >= 1
        else "SERVE ALMENO 1 L   /   P PER RIFORNIRE",
        240,
        224,
        40 if g["car"]["fuel"] < 1 else 10,
        1,
        True,
    )
    T(
        "T TRAFFICO "
        + ("SI" if g.get("traffic", True) else "NO")
        + "    P SOSTA IN VIAGGIO A 35 KM/H",
        240,
        238,
        73,
        1,
        True,
    )
    T(
        "SIN / DES  PERCORSO    INVIO  PARTI    P  POMPA    ESC  MAPPA",
        240,
        252,
        55,
        1,
        True,
    )


def overlay(trip):
    R(64, 55, 352, 90, 0)
    R(66, 57, 348, 86, 3)
    R(68, 59, 344, 82, 1)
    if not trip.result:
        T("PAUSA", 240, 69, 25, 2, True)
        T("ESC  RIPRENDI    R  INTERROMPI IL VIAGGIO", 240, 97, 11, 1, True)
        T("DANNI E CONSUMI RESTANO", 240, 117, 9, 1, True)
    else:
        arrived = trip.result == "ARRIVO"
        T(
            viaggio.towns[trip.target] if arrived else trip.result,
            240,
            65,
            55,
            1.5,
            True,
        )
        T(
            "%.1f S     %.2f L USATI     PREMIO $%d"
            % (
                trip.time,
                trip.initial + trip.traffic.bought - trip.me.v["fuel"],
                trip.earned,
            ),
            240,
            91,
            25,
            1,
            True,
        )
        if arrived and trip.contact:
            import raduno

            T(
                raduno.name(trip.contact[0]) + " / SFIDA COSTIERA +$75",
                240,
                130,
                73,
                1,
                True,
            )
        T(
            "INVIO CLUB    R RADUNO" if arrived else "INVIO  TORNA ALLA PARTENZA",
            240,
            115,
            11,
            1,
            True,
        )
