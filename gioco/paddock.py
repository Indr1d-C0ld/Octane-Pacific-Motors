"""Visita alle officine dei due club. La consultazione non fa avanzare la stagione."""

from math import sin
import legami
import pygame as pg
from arte import R, T, C, E, L, P, s
from modelli import models, mid, short
from livrea import car
from volti import face
from preparazione import torque_at
import scuderie as teams, club, usura, recupero, parco


def name(i):
    return club.drivers[i]["name"]


def scene(v, t, i):
    # Portone a stecche, finestre al tramonto e parete degli attrezzi.
    R(6, 47, 274, 124, 1)
    for y in range(50, 150, 6):
        R(9, y, 268, 5, 3)
        R(9, y, 268, 1, 4)
    for x in range(18, 263, 19):
        for y in range(58, 96, 12):
            R(x, y, 17, 10, 145 + (y - 58) // 2 if i < 22 else 17 + (y - 58) // 6)
            L(x + 1, y + 8, x + 8, y + 1, 19 if i < 22 else 5)
    for x in (11, 265):
        R(x, 47, 9, 112, 96)
        R(x + 1, 48, 2, 109, 101)
        for n in range(5):
            L(x, 144 + n * 5, x + 7, 138 + n * 5, 70)
    for x in (31, 168):
        R(x, 50, 82, 5, 0)
        R(x + 2, 51, 78, 2, 56 if i >= 22 else 74)
    for n in range(3):
        E(17, 114 - 7 * n, 31, 10, 0)
        E(17, 115 - 7 * n, 31, 4, 5)
    R(209, 94, 53, 33, 34)
    for n in range(4):
        R(211, 95 + n * 7, 49, 6, 37)
        R(224, 96 + n * 7, 22, 1, 10)
    R(8, 128, 270, 42, 2)
    for y in (129, 134, 144, 157, 166):
        R(8, y, 270, 1, 4)
    for x in range(12, 276, 24):
        L(x, 129, x + (x - 144) * 0.25, 169, 1)
    for j in range(18):
        R(20 + int((t * 8 + 23 * j) % 237), 62 + int(21 * sin(t + j) + j * 3), 1, 1, 10)
    m = models[mid(v)]
    car(
        v,
        0,
        158,
        t,
        zoom=min(242 / m["w"], 75 / m["h"]),
        hood=1 if 0 in v.get("missing", []) else 0,
        lights=False,
        parked=True,
    )


class Desk:
    def __init__(self, g, origin, i, project=False):
        self.origin = origin
        self.route = None
        self.cut = 0
        self.i = i
        self.page = 0
        self.row = 0
        self.follow = False
        self.confirm = False
        self.msg = ""
        self.slot = (
            1 if project and g.get("teams", {}).get(str(i), {}).get("queue") else 0
        )

    def rows(self, g):
        items = g.get("bulletin" if self.page == 1 else "club_sales", [])
        if self.follow:
            return [
                a
                for a in items
                if (a[1] if self.page == 1 else a["driver"]) in g.get("watch", [])
            ]
        return items

    def cars(self, g):
        team = g.get("teams", {}).get(str(self.i), {})
        vehicles = [("PISTA", club.vehicle_for(g, self.i))]
        vehicles.extend(("PROGETTO", v) for v in team.get("queue", []))
        if "reserve" in team:
            vehicles.append(("RISERVA", team["reserve"]))
        return vehicles

    def event(self, g, k, d, dy, ok):
        self.msg = ""
        if self.confirm:
            if self.page == 2 and d:
                self.cut = (self.cut + d) % 13
                self.counter = False
            if k == pg.K_ESCAPE:
                self.confirm = False
            elif k == pg.K_y:
                self.confirm = False
                if self.page == 3:
                    success, self.msg = legami.order(g, self.i)
                else:
                    limit = legami.discount(g, self.rows(g)[self.row]["driver"])
                    if self.cut > limit:
                        self.cut = limit
                        self.counter = self.confirm = True
                        return
                    success, self.msg = teams.purchase(
                        g, self.rows(g)[self.row], self.cut
                    )
                if success:
                    self.row = 0
                    return "save"
            return
        if k in (pg.K_ESCAPE, pg.K_F1):
            return "exit"
        if k == pg.K_TAB:
            self.page = (self.page + 1) % 4
            self.row = self.slot = 0
            return
        if k == pg.K_f:
            self.follow = not self.follow
            self.row = 0
            if self.follow and g.get("watch"):
                self.i = g["watch"][0]
                self.slot = 0
            return
        if self.page in (0, 3):
            ids = g.get("watch", []) if self.follow else range(44)
            if not ids:
                return
            if d:
                self.i = ids[(ids.index(self.i) + d) % len(ids)]
                self.slot = 0
            if self.page == 3:
                self.row = (self.row + dy) % 5
                if ok:
                    if self.row == 0:
                        invite = legami.invitation(g, self.i)
                        if invite:
                            self.route = invite[0]
                        return "club"
                    if self.row in (1, 2):
                        success, self.msg = legami.answer(g, self.i, self.row == 2)
                        return "save" if success else None
                    if self.row == 3:
                        self.i, self.route, _, _ = legami.meeting(g, self.i)
                        return "club"
                    if legami.part(g, self.i):
                        self.confirm = True
                    else:
                        self.msg = "SERVE AMICIZIA E UN PEZZO DISPONIBILE"
            elif dy:
                self.slot = (self.slot + dy) % len(self.cars(g))
            if self.page == 0 and ok:
                return "club"
        else:
            items = self.rows(g)
            if not items:
                return
            self.row = (self.row + dy + d) % len(items)
            selected = items[self.row]
            self.i = selected[1] if self.page == 1 else selected["driver"]
            self.slot = 0
            if ok:
                if self.page == 2:
                    self.counter = False
                    self.cut = 0
                    self.confirm = True
                else:
                    self.page = 0
                    self.slot = next(
                        (
                            j
                            for j, (_, v) in enumerate(self.cars(g))
                            if v["serial"] == selected[2]
                        ),
                        0,
                    )
                return
        if k == pg.K_x:
            pins = g.setdefault("watch", [])
            if self.i in pins:
                pins.remove(self.i)
                self.msg = "RIMOSSO DAI SEGUITI"
            else:
                pins.append(self.i)
                self.msg = "PILOTA SEGUITO"
            if self.follow:
                self.row = self.slot = 0
                if pins:
                    self.i = pins[0]
            return "save"

    def show(self, g, t):
        s.fill(0)
        R(0, 0, 480, 25, 2)
        T("SCUDERIE", 9, 4, 73, 2, False, True)
        T("GIORNO %d" % g["day"], 140, 8, 11)
        T(
            "SEGUITI %d" % len(g.get("watch", [])) if self.follow else "TUTTI I CLUB",
            240,
            8,
            55,
        )
        T("$%05d" % g["cash"], 408, 8, 73)
        for j, title in enumerate(("OFFICINA", "NOTIZIE", "USATO CLUB", "LEGAMI")):
            R(6 + 117 * j, 28, 115, 16, 50 if self.page == j else 2)
            T(title, 63 + 117 * j, 32, 11 if self.page == j else 8, 1, True)
        rows = self.rows(g)
        if (self.page in (1, 2) and not rows) or (self.follow and not g.get("watch")):
            T("NESSUN RISULTATO", 240, 111, 11, 2, True)
            T(
                "F   MOSTRA TUTTI" if self.follow else "TORNA DOPO IL CAMBIO DI GIORNO",
                240,
                144,
                55,
                1,
                True,
            )
        elif self.page == 3:
            self.social(g, t)
        elif self.page == 1:
            self.news(g, rows)
        else:
            listing = rows[self.row] if self.page == 2 else None
            i = listing["driver"] if listing else self.i
            title, v = (
                ("IN VENDITA", listing["car"]) if listing else self.cars(g)[self.slot]
            )
            scene(v, t, i)
            R(14, 61, 103, 14, 1)
            T(title, 19, 64, 73)
            R(6, 172, 274, 58, 2)
            T(short(v), 13, 178, 11)
            T("#%05d" % v["serial"], 214, 178, 73)
            if v.get("missing"):
                T(
                    "MANCANO %d   PROSSIMO / " % len(v["missing"])
                    + recupero.name(v["missing"][0]),
                    13,
                    196,
                    40,
                )
            else:
                T(
                    "%d NM    MOTORE %d%%   GOMME %d%%"
                    % (torque_at(v), 100 - v["damage"], 100 - v["wear"]),
                    13,
                    196,
                    55,
                )
            T(
                "LAVORI $%d    RIPRISTINO $%d"
                % (v.get("passport", {}).get("spent", 0), usura.charge(v, 0)),
                13,
                212,
                10,
            )
            R(285, 47, 189, 183, 2)
            s.blit(face(i, t), (289, 52))
            T(name(i), 373, 56, 11)
            T("SUNSET" if i < 22 else "STARLITE", 373, 71, 55)
            T(teams.styles[teams.style(g, i)][0], 373, 86, 73)
            T("FONDI $%d" % teams.funds(g, i), 373, 101, 9)
            if i in g.get("watch", []):
                T("+", 461, 55, 73)
            R(292, 116, 174, 1, 5)
            team = g.get("teams", {}).get(str(i), {})
            if listing:
                T("OFFERTA %d/%d" % (self.row + 1, len(rows)), 294, 124, 55)
                T("$%d" % listing["price"], 294, 143, 73, 2)
                T("ULTIMO GIORNO  %d" % (listing["end"] - 1), 294, 168, 10)
                T(
                    "RIMESSA %d/%d" % (1 + len(g["garage"]), parco.capacity(g)),
                    294,
                    186,
                    10,
                )
                T("INVIO  ACQUISTA", 294, 206, 55)
            else:
                T("AUTO %d/%d" % (self.slot + 1, len(self.cars(g))), 294, 124, 55)
                if g.get("club", {}).get(str(i), {}).get("custody"):
                    state = "LIBRETTO IN CUSTODIA"
                elif "reserve" in team:
                    state = "VENDITA DA G%d" % team["until"]
                elif team.get("queue"):
                    state = "LAVORI IN CORSO"
                else:
                    state = "IN ATTESA"
                T(state, 294, 139, 73)
                for n, r in enumerate(team.get("log", [])[:3]):
                    T(
                        ("G%d  " % r[0] + r[4])[:30],
                        294,
                        163 + n * 19,
                        11 if n == 0 else 9,
                    )
        R(0, 233, 480, 37, 2)
        if self.confirm and self.page == 3:
            T(
                "ORDINA IL RICAMBIO PER $%d?   Y CONFERMA   ESC ANNULLA"
                % legami.part(g, self.i)[2],
                10,
                242,
                73,
            )
        elif self.confirm:
            T(
                "FRECCE SCONTO %d%%   LIMITE DEL PILOTA %d%%"
                % (self.cut, legami.discount(g, i)),
                10,
                253,
                55,
            )
            T(
                (
                    (
                        "CONTROFFERTA"
                        if self.counter
                        else "FRECCE SCONTO " + str(self.cut) + "%%"
                    )
                    + "   #%05d  $%d   Y CONFERMA   ESC ANNULLA"
                )
                % (
                    listing["car"]["serial"],
                    listing["price"] * (100 - self.cut) // 100,
                ),
                10,
                238,
                73,
            )
        else:
            T(
                self.msg
                or (
                    "< > PILOTA   SU GIU AUTO   INVIO VAI AL CLUB",
                    "FRECCE NOTIZIA   INVIO VISITA OFFICINA",
                    "FRECCE ANNUNCIO   INVIO TRATTA",
                    "< > PILOTA   SU GIU AZIONE   INVIO SCEGLI",
                )[self.page],
                10,
                239,
                73,
            )
            T("TAB SCHEDA    X SEGUI    F FILTRO    ESC INDIETRO", 10, 255, 55)

    def news(self, g, rows):
        start = self.row // 9 * 9
        for n, row in enumerate(rows[start : start + 9]):
            day, i, serial, model, what = row
            y = 48 + n * 20
            sel = self.row == start + n
            R(6, y, 468, 18, 5 if sel else 1 + n % 2)
            T("G%d" % day, 12, y + 5, 9)
            T(("+" if i in g.get("watch", []) else " ") + name(i), 53, y + 5, 55)
            T("#%05d" % serial, 128, y + 5, 73)
            T(short(dict(model=model, body=0))[:15], 177, y + 5, 10)
            T(what[:33], 274, y + 5, 11)

    def social(self, g, t):
        import motore

        i = self.i
        m = legami.memory(g, i)
        trust, heat = m.get("trust", 0), m.get("heat", 0)
        color = 55 if i >= 22 else 39
        R(6, 47, 238, 183, 2)
        R(246, 47, 228, 183, 1)
        # Cabina del locale, insegna al neon, tazzina e vapore.
        for y in range(65):
            R(9, 50 + y, 99, 1, (224 if i >= 22 else 144) + min(14, y // 3))
        C(87, 71, 11, 73)
        for y in range(72, 85, 3):
            R(74, y, 26, 1, 147 if i < 22 else 230)
        for j in range(17):
            x = 9 + j * 6
            h = 5 + (j * 19 + i) % 17
            R(x, 95 - h, 6, h, 2)
            for y in range(98 - h, 94, 4):
                if (y + j) % 3:
                    R(x + 1, y, 2, 1, 73 if j % 2 else 55)
        R(9, 95, 99, 20, 1)
        for y in (95, 98, 102):
            R(9, y, 99, 1, color if y == 95 else 5)
        for x in (16, 89):
            L(x, 99, x + 3, 72, 1)
            for dx, dy in ((-10, 6), (9, 5), (6, -3), (-7, -3), (-4, 8)):
                L(x + 3, 72, x + dx, 72 + dy, 1)
                L(x + 2, 71, x + dx, 72 + dy, 1)

        for x in (9, 104):
            R(x, 50, 4, 68, 1)
            R(x + 1, 50, 1, 68, color)
        for j in range(10):
            R(10 + j * 10, 50, 8, 2, color if (int(t * 4) + j) % 10 else 11)
        s.blit(face(i, t, -2 if heat >= 50 else 2 if trust >= 40 else 0), (18, 58))
        R(9, 115, 99, 6, 36)
        R(9, 115, 99, 1, 73)
        E(80, 115, 23, 4, 1)
        E(81, 114, 21, 3, 9)
        E(94, 108, 7, 6, 11)
        E(95, 109, 4, 3, 1)
        R(85, 106, 11, 9, 10)
        R(86, 107, 2, 7, 11)
        E(85, 105, 11, 3, 1)
        for j in range(13):
            y = (j + int(t * 12)) % 17
            R(90 + int(2 * sin(y * 0.5 + t * 4)), 103 - y, 1, 1, 9 if y < 7 else 6)
        T(name(i), 115, 53, 73)
        T(legami.traits[legami.trait(g, i)], 115, 67, 10)
        T(legami.state(g, i), 115, 81, 39 if heat >= 50 else 55)
        for n, (label, value, c) in enumerate(
            (("FIDUCIA", trust, 55), ("SFIDA", heat, 39))
        ):
            y = 95 + n * 13
            T(label + " %+d" % value, 115, y, 10)
            R(190, y + 2, 46, 5, 4)
            R(190, y + 2, round(46 * abs(value) / 100), 5, c if value >= 0 else 39)
        R(10, 125, 230, 18, 1)
        T(m.get("line", "CI VEDIAMO ALLA PARTENZA."), 14, 130, 73)
        T("GARA   PISTA    ESITO    MARGINE", 13, 149, 55)
        for j, (day, r, outcome, gap, own, other, clean) in enumerate(
            m.get("history", [])[:4]
        ):
            y = 164 + 16 * j
            R(10, y - 2, 230, 14, 3 if j % 2 == 0 else 1)
            T("G%d" % day, 14, y, 9)
            T(legami.routes[r], 54, y, 11)
            T(outcome, 110, y, 55 if outcome == "VINTA" else 39)
            T("%+.2f S" % gap if gap is not None else "--", 166, y, 10)
            if not clean:
                T("!", 227, y, 39)
        if not m.get("history"):
            T("NESSUN DUELLO", 125, 182, 9, 1, True)
        host, r, place, end = legami.meeting(g, i)
        R(248, 49, 224, 64, 3)
        T(
            ("SUNSET" if i < 22 else "STARLITE")
            + "    REPUTAZIONE %+d" % legami.rep(g, i),
            255,
            54,
            color,
        )
        T("RADUNO / " + place, 255, 69, 11)
        T(name(host) + "   " + legami.routes[r] + "   FINO A G%d" % end, 255, 84, 73)
        bonus = legami.extra(g, host, r)[0]
        T("VITTORIA +$%d" % bonus if bonus else "PREMIO RITIRATO", 255, 98, 55)
        duel = legami.invitation(g, i)
        deal = legami.part(g, i)
        supply = "BOX / SERVE AMICIZIA"
        if deal:
            n, j, cost = deal
            supply = motore.parts[n] + " " + motore.options[n][j] + " $%d" % cost
        elif legami.state(g, i) == "AMICIZIA":
            supply = (
                "BOX / ORDINE GIA FATTO"
                if g.get("crew_day") == g["day"]
                else "BOX / NESSUN PEZZO"
            )
        labels = (
            "RIVINCITA " + legami.routes[duel[0]] + " G%d +$100" % duel[1]
            if duel
            else "VAI AL CLUB",
            "STRINGI LA MANO",
            "PROVOCA",
            "VAI AL RADUNO",
            supply,
        )
        for j, label in enumerate(labels):
            y = 117 + j * 19
            R(249, y, 222, 17, 50 if self.row == j else 2)
            T(
                ("> " if self.row == j else "  ") + label,
                253,
                y + 4,
                11 if self.row == j else 9,
            )
        T("SCONTO USATO %d%%  AMICI DA 40" % legami.discount(g, i), 254, 216, 73)
