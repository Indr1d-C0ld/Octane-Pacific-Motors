"""Lungomare percorribile a piedi, con auto e transazioni della stagione."""

from random import Random
from math import sin
import pygame as pg
import figure
import club, legami, assetto, passaporto
from arte import R, T, C, E, L, P, s
from modelli import models, mid, short
from livrea import car
from volti import face

pitch = 224
jackets = (37, 52, 69, 85, 101, 117)
shops = ("RAY / SPEED SHOP", "NORA / ROAD SPORT", "MAX / CANYON", "JO / RALLY")


def name(i):
    return club.drivers[i]["name"]


def encounter(g, target, kind):
    rng = Random(g["seed"] * 997 + g["day"] * 101 + kind * 11 + target)
    if rng.random() > 0.62:
        return
    host = legami.meeting(g, target * 22)[0]
    return (
        rng.choice([i for i in range(target * 22, target * 22 + 21) if i != host]),
        rng.randrange(3),
        rng.randrange(330, 760),
    )


def arrive(g, trip):
    if trip.contact and trip.result == "ARRIVO":
        i, r, _ = trip.contact
        g.setdefault("road_calls", {})[str(i)] = [g["day"], r]


def call(g, i):
    a = g.get("road_calls", {}).get(str(i))
    if a and a[0] == g["day"]:
        return a[1]


class Lot:
    def __init__(self, g, i, wet=False):
        self.series = i // 22
        host, self.course, self.place, self.end = legami.meeting(g, i)
        self.wet = wet
        self.host = host
        self.page = ""
        self.note = ""
        self.row = 0
        self.phase = 0
        self.facing = 1
        self.walking = False
        self.y = self.ty = 192

        self.rng = Random(g["seed"] * 733 + g["day"] * 17 + self.series)
        self.shop = self.rng.randrange(4)
        self.index = (1, 0, 2, 3)[self.shop]
        ids = list(range(self.series * 22, self.series * 22 + 21))
        self.rng.shuffle(ids)
        sales = [
            a
            for a in g.get("club_sales", [])
            if a["driver"] // 22 == self.series and a["end"] > g["day"]
        ]
        self.rng.shuffle(sales)
        self.bays = [("BOX", None), ("AUTO", None), ("RADUNO", host)]
        seen = {host}
        for j in [i, *g.get("watch", []), *ids]:
            if j in seen or j // 22 != self.series or club.locked(g, j) and j != i:
                continue
            seen.add(j)
            self.bays.append(("PILOTA", j))
            if len(self.bays) == 7:
                break
        for n, a in enumerate(sales[:2]):
            self.bays.insert(4 + n * 2, ("USATO", a))
        self.x = self.tx = (
            self.bays.index(("PILOTA", i)) * pitch
            if ("PILOTA", i) in self.bays
            else 2 * pitch
        )
        self.cache = {}
        self.bound = (len(self.bays) - 1) * pitch

    def refresh(self, g):
        self.bays = [
            (b, a) for b, a in self.bays if b != "USATO" or a in g.get("club_sales", [])
        ]
        self.bound = (len(self.bays) - 1) * pitch
        self.x = min(self.bound, self.x)
        self.tx = self.x

    def near(self):
        return round(self.x / pitch)

    def vehicle(self, g, n):
        kind, a = self.bays[n]
        if kind == "USATO":
            return a["car"]
        if kind == "AUTO":
            return g["car"]
        if a is not None:
            if a not in self.cache:
                self.cache[a] = club.vehicle_for(g, a)
            return self.cache[a]

    def step(self, dt, steer):
        if self.page:
            return
        if steer:
            self.tx = self.x + steer * 45
        self.tx = max(0, min(self.tx, self.bound))
        self.ty = max(172, min(self.ty, 213))
        dx = max(-158 * dt, min(158 * dt, self.tx - self.x))
        dy = max(-75 * dt, min(75 * dt, self.ty - self.y))
        self.walking = abs(dx) + abs(dy) > 0.001
        if self.walking:
            self.phase += (abs(dx) + abs(dy)) * 0.135
            self.note = ""
        if dx:
            self.facing = 1 if dx > 0 else -1
        self.x += dx
        self.y += dy

    def tune(self, g):
        v = g["car"]
        self.setup = assetto.start(v, "lot", self.wet)
        values = list(assetto.profiles[self.index][1])
        # Regolazione locale in passi supportati dal banco.
        values[5] = min(100, values[5] + 5 * (1 + self.series))
        values[3 if self.wet else 4] -= 2
        # Ray irrigidisce il retrotreno, Nora privilegia il comfort.
        # Max controlla il beccheggio, Jo recupera corsa sullo sconnesso.
        component, delta = ((2, 2), (1, -2), (3, 2), (0, -5))[self.shop]
        values[component] = max(assetto.limits[component][0], values[component] + delta)
        self.setup["values"] = values
        self.quote = assetto.price(v, self.setup)
        self.before = assetto.run(v, 2, 100)[3]
        self.after = assetto.run(dict(v, suspension=values), 2, 100)[3]

    def event(self, g, k, d, dy, ok):
        self.note = ""
        if k == pg.K_ESCAPE:
            if self.page:
                self.page = ""
            else:
                return "exit"
            return
        if self.page == "tune":
            if d or dy:
                self.index = (self.index + d + dy) % 4
                self.tune(g)
            if k == pg.K_y:
                v = g["car"]
                if self.setup["values"] == assetto.spec(v):
                    self.note = "GIA MONTATO"
                    return
                self.setup["confirm"] = True
                if assetto.event(g, v, self.setup, k, 0, 0, False) == "save":
                    passaporto.transfer(
                        g,
                        v,
                        "RADUNO "
                        + assetto.profiles[self.index][0]
                        + " $%d" % self.quote,
                    )
                    doc = v["passport"]
                    doc["spent"] = doc.get("spent", 0) + self.quote
                    self.page = ""
                    self.note = "ASSETTO MONTATO"
                    return "save"
                self.note = self.setup["msg"]
            return
        if self.page == "talk":
            self.row = (self.row + d + dy) % 3
            if ok:
                self.page = ""
                if self.row == 1:
                    return "social"
                if self.row == 2:
                    return "shop"
                return "club"
            return
        if k == pg.K_TAB:
            current = round(self.tx / pitch)
            if current == len(self.bays) - 1:
                self.x = self.tx = 0
            else:
                self.tx = (current + 1) * pitch
        if k == pg.K_v:
            g["outfit"] = (g.get("outfit", 0) + 1) % len(figure.cuts)
            self.note = "STILE / " + figure.cuts[g["outfit"]]
            return "save"
        if k == pg.K_x:
            g["jacket"] = (g.get("jacket", 0) + 1) % len(jackets)
            return "save"
        if d:
            self.tx = self.x + d * 44
        if dy:
            self.ty = self.y + dy * 24
        if ok:
            self.tx = self.x
            self.ty = self.y
            kind, data = self.bays[self.near()]
            if abs(self.x - self.near() * pitch) > 86:
                self.note = "AVVICINATI AL POSTO AUTO"
            elif kind == "BOX":
                self.page = "tune"
                self.tune(g)
            elif kind == "AUTO":
                self.tx = 0
            elif kind == "USATO":
                self.sale = data
                self.driver = data["driver"]
                return "sale"
            else:
                self.driver = data
                invite = legami.invitation(g, data)
                route = call(g, data)
                self.route = (
                    self.course
                    if data == self.host
                    else route
                    if route is not None
                    else invite[0]
                    if invite
                    else (data + g["day"]) % 3
                )
                self.row = 0
                self.page = "talk"

    def show(self, g, t):
        scene(self, g, t)
        n = self.near()
        kind, a = self.bays[n]
        v = self.vehicle(g, n)
        R(0, 0, 480, 19, 1)
        T(("STARLITE" if self.series else "SUNSET") + " / " + self.place, 7, 5, 55)
        T("G%d" % g["day"], 395, 5, 10)
        T("$%d" % g["cash"], 432, 5, 73)
        for j, (b, _) in enumerate(self.bays):
            x = 245 + j * 15
            R(
                x,
                8,
                11,
                4,
                73 if j == n else 55 if b == "RADUNO" else 38 if b == "USATO" else 6,
            )
        R(0, 222, 480, 48, 1)
        R(0, 222, 480, 1, 55)
        title = (
            shops[self.shop]
            if not v
            else (
                "LA TUA AUTO"
                if kind == "AUTO"
                else "USATO $%d" % a["price"]
                if kind == "USATO"
                else kind + " / " + name(a)
            )
        )
        T(title, 8, 228, 73)
        if v:
            T(short(v) + "  #%05d" % v["serial"], 160, 228, 11)
            T("GOMME %d%%" % (100 - v["wear"]), 389, 228, 9)
        else:
            T("PREPARATORE INDIPENDENTE", 172, 228, 11)
        T(
            self.note
            or "FRECCE CAMMINA  TAB PROSSIMO  INVIO "
            + {"BOX": "ASSETTO", "AUTO": "VAI AI BOX", "USATO": "TRATTA"}.get(
                kind, "PARLA"
            ),
            8,
            241,
            10,
        )
        T("X TINTA   V ABBIGLIAMENTO   ESC CLUB", 8, 255, 55)
        if self.page:
            R(0, 222, 480, 48, 1)
        if self.page == "talk":
            self.dialog(g, t)
        if self.page == "tune":
            self.workshop(g)

    def dialog(self, g, t):
        i = self.driver
        bonus = sum(legami.bonuses(g, i, self.route))
        line = legami.memory(g, i).get("line")
        if call(g, i) is not None:
            line = "TI HO VISTO SULLA COSTA. CORRIAMO?"
        elif i == self.host:
            line = "BENVENUTO A " + self.place + ". FINO A G%d." % self.end
        elif not line:
            line = (
                "FACCIAMO UNA CORSA PULITA?",
                "VEDIAMO CHI RESTA DAVANTI.",
                "CHE ASSETTO HAI SCELTO?",
                "OGGI SI FA SUL SERIO!",
            )[legami.trait(g, i)]
        T("FRECCE SCEGLI   INVIO CONFERMA   ESC TORNA", 10, 255, 55)
        R(13, 145, 454, 104, 0)
        R(15, 147, 450, 100, 2)
        R(15, 147, 450, 2, 55)
        s.blit(face(i, t), (22, 157))
        T(name(i) + " / " + legami.state(g, i), 111, 158, 73)
        T(line, 111, 174, 11)
        T(
            legami.routes[self.route]
            + ("   BONUS +$%d" % bonus if bonus else "")
            + "   FIDUCIA %+d" % legami.memory(g, i).get("trust", 0),
            111,
            192,
            55,
        )
        for j, title in enumerate(("SFIDA AL CLUB", "LEGAMI", "SCUDERIA")):
            R(22 + j * 146, 222, 143, 18, 50 if j == self.row else 1)
            T(title, 93 + j * 146, 227, 11 if j == self.row else 9, 1, True)

    def workshop(self, g):
        T("PREPARAZIONE LOCALE   /   PROVA CURVA E FRENO", 10, 255, 55)
        R(44, 34, 392, 214, 1)
        R(46, 36, 388, 24, 50)
        T(shops[self.shop], 54, 44, 11)
        T("< " + assetto.profiles[self.index][0] + " >", 306, 44, 73)
        T("ASSETTO", 57, 69, 55)
        T("ATTUALE    PROPOSTO", 244, 69, 55)
        for n, (old, new) in enumerate(
            zip(assetto.spec(g["car"]), self.setup["values"])
        ):
            y = 84 + n * 16
            R(50, y, 379, 14, 2 + n % 2)
            T(assetto.names[n] + " / " + assetto.units[n], 57, y + 3, 10)
            T(str(old), 252, y + 3, 9)
            T(str(new), 322, y + 3, 73 if old != new else 11)
        T(
            "ROLLIO IN GRADI A 100 KM/H   %.2f  >  %.2f" % (self.before, self.after),
            56,
            188,
            55,
        )
        T(
            "KIT REGOLABILE INCLUSO   $%d" % self.quote
            if self.quote
            else "REGOLAZIONE GRATUITA",
            56,
            205,
            73,
        )
        T(self.note or "FRECCE PROFILO   Y MONTA   ESC ANNULLA", 56, 226, 11)


def landmark(lot, x, t, accent):
    """Elemento centrale del parcheggio che identifica il luogo del raduno."""
    place = lot.place
    if place == "AUTOCINEMA":
        for u in (25, 218):
            R(x + u, 46, 6, 62, 4)
        R(x, 24, 251, 73, 4)
        R(x + 3, 27, 245, 67, 0)
        for j in range(47):
            R(x + 6, 30 + j, 239, 1, 128 + j // 3)
        C(x + 103, 52, 15, 73)
        for j in range(6):
            R(x + 86, 52 + j * 3, 34, 1, 21)
        for j in range(22):
            u = x + 6 + int((j * 37 - t * 43) % 229)
            h = 5 + j * 7 % 14
            R(u, 77 - h, 8, h, 16)
        R(x + 6, 77, 239, 14, 3)
        for j in range(7):
            R(x + 6 + int((j * 35 - t * 90) % 219), 84, 20, 1, 10)
        u = x + 120 + int(sin(t) * 44)
        R(u, 72, 37, 8, 36)
        P(37, (u + 3, 72), (u + 9, 66), (u + 22, 66), (u + 29, 72))
        R(u + 10, 67, 10, 5, 1)
        R(u + 33, 73, 4, 2, 73)
        for a in (7, 29):
            C(u + a, 79, 4, 0)
            C(u + a, 79, 2, 9)
        return
    if place == "VECCHIA STAZIONE":
        R(x, 57, 250, 51, 65)
        P(34, (x - 7, 57), (x + 34, 34), (x + 213, 34), (x + 257, 57))
        for a in range(10):
            R(x + a * 25, 61, 23, 37, 67)
            R(x + a * 25 + 2, 64, 18, 31, 1)
            R(x + a * 25 + 3, 65, 16, 24, 70)
            R(x + a * 25 + 10, 65, 2, 24, 65)
            R(x + a * 25 + 3, 76, 16, 2, 65)
        C(x + 125, 49, 21, 0)
        C(x + 125, 49, 18, 10)
        for j in range(12):
            C(
                x + 125 + int(15 * sin(j * 0.524)),
                49 + int(15 * sin(j * 0.524 + 1.57)),
                1,
                1,
            )
        L(x + 125, 49, x + 116, 47, 0)
        L(x + 125, 49, x + 125, 36, 0)
        L(
            x + 125,
            49,
            x + 125 + sin(t * 0.105) * 12,
            49 - sin(t * 0.105 + 1.57) * 12,
            37,
        )
        return
    if place == "MOLO 7":
        for a in range(9):
            R(x + 11 + 27 * a, 75, 5, 32, 1)
        R(x + 7, 81, 232, 5, 65)
        R(x + 29, 41, 9, 47, 1)
        R(x + 184, 41, 9, 47, 1)
        R(x + 18, 36, 188, 28, 2)
        T(place, x + 111, 41, 73, 2, True, True)
        for j in range(22):
            C(x + 24 + j * 8, 63, 2, 55 if (j + int(t * 4)) % 3 else 11)
        return
    # Insegne al neon, palmeti e terrazza panoramica.
    R(x, 77, 253, 29, 1)
    for a in range(12):
        R(x + 4 + a * 21, 81, 15, 22, 82 if lot.series else 66)
    R(x - 5, 72, 263, 4, accent)
    R(x + 6, 39, 241, 29, 1)
    R(x + 8, 40, 237, 1, accent)
    T(place, x + 126, 45, accent, 2, True, True)
    R(x + 8, 65, 237, 1, accent)
    for j in range(15):
        C(x + 13 + j * 16, 70, 2, 11 if (j + int(t * 6)) % 4 else 38)
    if place == "PIAZZA DEL NEON":
        for a in range(3):
            u = x + 220 + a * 8
            L(u, 46, u + 5, 53, 87)
            L(u + 5, 53, u, 60, 87)
    if place == "BELVEDERE":
        for u in (x + 24, x + 206):
            R(u, 22, 2, 17, 5)
            P(38, (u + 2, 22), (u + 18, 27), (u + 2, 31))


def backdrop(lot, t):
    night = lot.series
    cam = lot.x
    accent = 55 if night else 87
    s.fill(1)
    for j in range(19, 111):
        R(0, j, 480, 1, (224 if night else 128) + min(15, (j - 19) // 5))
    for j in range(64):
        R(
            (j * 117 - int(cam * 0.07)) % 480,
            22 + (j * j * 17) % 47,
            1,
            1,
            10 if j % 5 else 55,
        )
    moon = 410 - int(cam * 0.1)
    C(moon, 54, 23, 10 if night else 73)
    if night:
        C(moon - 7, 47, 19, 225)
    else:
        for j in range(6):
            R(moon - 24, 54 + 4 * j, 48, 1 + j // 3, 21)
    for j in range(36):
        x = j * 15 - int(cam * 0.18) % 540
        if x < -20:
            x += 540
        h = 12 + (j * 31) % 35
        R(x, 104 - h, 15, h, 2)
        for a in range(2, h, 5):
            for b in (2, 6, 10):
                if (a * b + j) % 7 < 3:
                    R(x + b, 104 - h + a, 2, 2, 69 if (a + j) % 3 else 53)
    if lot.place in ("MOLO 7", "BELVEDERE"):
        R(0, 83, 480, 20, 49)
        for j in range(103):
            x = int((j * 71 + t * 7) % 480)
            R(x, 84 + j * 13 % 18, 3 + j % 12, 1, 71 if abs(x - moon) < 38 else 52)
    for j in range(-1, 5):
        x = int(j * 143 - cam * 0.35 % 143)
        if not night:
            L(x, 104, x + 6, 53, 0)
            L(x + 2, 104, x + 7, 53, 0)
            for dx, dy in (
                (-24, 10),
                (24, 7),
                (-13, -12),
                (13, -11),
                (-7, 17),
                (14, 17),
            ):
                for a in range(13):
                    u = a / 12
                    xx = x + 6 + dx * u
                    yy = 53 + dy * u - 7 * sin(3.14 * u)
                    L(xx, yy, xx + dx * 0.13, yy + 4, 1)
        else:
            L(x, 106, x, 40, 4)
            L(x, 40, x + 10, 34, 8)
            R(x + 8, 33, 12, 3, 55)
            R(x + 10, 34, 8, 1, 11)
    for j in range(-1, 4):
        x = j * 350 - int(cam * 0.62) % 350
        block = (j + int(cam * 0.62) // 350) % 3
        if block == 1:
            landmark(lot, x, t, accent)
            continue
        if block == 2:
            # Officina a serrande e pompe di benzina.
            R(x, 60, 247, 46, 3)
            for a in range(3):
                u = x + 6 + a * 80
                R(u, 66, 73, 40, 1)
                for h in range(7):
                    R(u + 1, 68 + h * 5, 71, 4, 4)
                R(u + 15, 63, 42, 2, 73)
            for a in range(3):
                R(x - 4, 53 + a * 3, 255, 3, (37, 11, 36)[a])
            T("PACIFIC   /   SERVICE", x + 123, 39, 73, 1, True)
            for a in (44, 195):
                R(x + a, 79, 14, 30, 35)
                R(x + a + 1, 80, 12, 10, 11)
                R(x + a + 3, 83, 8, 4, 1)
                L(x + a + 16, 85, x + a + 17, 104, 1)
            continue
        R(x, 54, 258, 54, 1)
        R(x + 3, 57, 252, 48, 3)
        for a in range(12):
            xx = x + 6 + a * 21
            R(xx, 70, 19, 28, 66)
            R(xx + 1, 71, 17, 24, 71 if not night else 84)
            L(xx + 2, 85, xx + 13, 72, 72 if not night else 86)
            if a % 2:
                C(xx + 7, 87, 3, 1)
                R(xx + 3, 90, 9, 7, 1)
        for yy in (56, 61, 100, 104):
            R(x - 4, yy, 266, 2, accent)
            R(x - 3, yy, 264, 1, 11 if yy == 56 else accent - 2)
        for a in range(25):
            R(x + 4 + 10 * a, 65, 3, 2, 73 if (a + int(t * 6)) % 5 else 11)
        R(x + 39, 30, 180, 31, 0)
        R(x + 41, 32, 176, 27, accent)
        R(x + 43, 34, 172, 23, 1)
        T("STARLITE" if night else "SUNSET", x + 129, 37, accent, 2, True, True)
        for a in (55, 197):
            C(x + a, 45, 5, 37)
            C(x + a, 45, 3, 73)
    R(0, 106, 480, 116, 2)
    for j in range(160):
        x = int((j * 97 - cam) % 480)
        y = 108 + (j * 73) % 112
        R(x, y, 1 + j % 10, 1, 3 if j % 3 else 1)
    for j in range(4):
        x = int((j * 128 - cam * 0.62) % 512) - 16
        for a in range(17):
            R(x + sin(a + t) * 3, 108 + a * 6, 7 + a % 7, 1, 50 if night else 81)
    for j in range(9):
        x = int((j * 137 - cam * 0.78) % 610) - 58
        figure.draw(
            x,
            113 + (j * 13) % 7,
            t,
            (j * 7 + lot.series * 23 + 4) % 44,
            1 if j % 2 else -1,
            41 + j % 3,
            gesture="fold" if j % 2 else "pocket",
        )
    for j in range(2):
        x = int((j * 289 + t * (29 if j % 2 else -27) - cam * 0.8) % 660) - 70
        figure.draw(x, 130, t, 17 + j * 3, 1 if j % 2 else -1, 50, t * 4 + j)


def scene(lot, g, t):
    backdrop(lot, t)
    here = lot.near()
    for n, (kind, a) in enumerate(lot.bays):
        x = round(240 + n * pitch - lot.x)
        if not -135 < x < 615:
            continue
        L(x - 94, 120, x - 112, 170, 7)
        R(x - 89, 169, 178, 2, 5)
        v = lot.vehicle(g, n)
        if not v:
            R(x - 81, 91, 162, 72, 1)
            for j in range(6):
                R(x - 79, 95 + j * 11, 158, 10, 36)
                R(x - 20, 97 + j * 11, 40, 2, 9)
            R(x - 86, 74, 172, 18, 50)
            T(shops[lot.shop], x, 79, 11, 1, True)
            for j in range(3):
                E(x - 93, 144 - 9 * j, 44, 16, 0)
                E(x - 89, 145 - 9 * j, 36, 7, 5)
            figure.draw(
                x + 49, 170, t, -2 - lot.shop, -1, 76, gesture="tools", color=53
            )
            continue
        model = models[mid(v)]
        scale = min(181 / model["w"], 54 / model["h"])
        half = round(model["w"] * scale / 2)
        lights = kind != "USATO"
        if lights:
            P(4, (x + half - 4, 141), (x + half + 61, 154), (x + half + 26, 158))
            R(x + half - 3, 148, 19, 1, 73)
        car(
            v,
            x - 143,
            160,
            t,
            zoom=scale,
            lights=lights,
            parked=not lights,
            brake=n == here,
            hood=int(kind == "USATO"),
        )
        if lights:
            for j in range(9):
                f = (t * 1.1 + j / 9) % 1
                u = x - half + 4 - 27 * f
                z = 151 - 11 * f + sin(7 * f + n)
                E(u, z, 2 + f * 10, 1 + f * 4, 5 if f < 0.4 else 3)
            for j in range(3):
                R(x + half + j * 7, 145 + j, 10, 1, 73 - j)
        if kind == "USATO":
            R(x - 76, 102, 50, 13, 36)
            T("$%d" % a["price"], x - 72, 104, 11)
        if n == here:
            y = 87 + round(sin(t * 5) * 2)
            P(73, (x - 6, y), (x + 6, y), (x, y + 6))
    # Riflessi dei pixel della vettura corrente con increspature sul bagnato.
    import numpy as np

    pixels = pg.surfarray.pixels2d(s)
    for j in range(46 if lot.wet else 15):
        if j % 3 == 1:
            continue
        row = np.roll(pixels[:, 159 - j], round(sin(t * 3 + j * 4) * (1 + j * 0.08)))
        mask = (row >= 32) & (row < 128)
        pixels[mask, 164 + j] = (row[mask] // 16) * 16 + (row[mask] % 16) // (
            2 if j < 17 else 4
        )
    del pixels
    for n, (kind, a) in enumerate(lot.bays):
        x = round(240 + n * pitch - lot.x)
        if -120 < x < 490 and kind in ("RADUNO", "PILOTA"):
            gesture = (
                "talk"
                if n == here and lot.page == "talk"
                else "wave"
                if n == here and t % 5 < 1.6
                else "idle"
            )
            figure.draw(
                x + 87,
                177,
                t,
                a,
                -1 if x + 87 > 240 else 1,
                75 + a % 5,
                gesture=gesture,
            )
    # Segnale a terra sul posto raggiungibile.
    for a in (-1, 1):
        R(240 + a * 14, lot.y + 2, 4, 1, 55)
        R(240 + a * 11, lot.y + 3, 5, 1, 54)
    figure.draw(
        240,
        lot.y,
        t,
        -1,
        lot.facing,
        round(77 + (lot.y - 172) * 0.35),
        lot.phase if lot.walking else None,
        "talk" if lot.page == "talk" else "idle",
        g.get("outfit", 0),
        jackets[g.get("jacket", 0)],
    )
    if lot.wet:
        for j in range(116):
            x = int((j * 71 - t * 63) % 480)
            y = int((j * 43 + t * 213) % 222)
            L(x, y, x - 1, y + 4, 7)
            if y > 173 and j % 2:
                E(x, y, 5, 2, 6)
