"""Area del demolitore. Comandi comuni per pad e tastiera."""

from math import sin, cos
import pygame as pg
from arte import R, T, C, E, L, P, s, palm
from modelli import models, mid, short, family
from livrea import car
from volti import face
import club, recupero as yard, passaporto, usura

steps = (25, 50, 100, 200)


def backdrop(t, site):
    # Controluce, travi e finestra della rimessa. Le particelle restano nel rettangolo.
    for y in range(116):
        R(6, 29 + y, 274, 1, 128 + min(52, y // 2))
    C(203, 83, 27, 73)
    for y in range(83, 112, 5):
        R(174, y, 58, 1, 22 + (y - 83) // 6)
    for x in range(6, 280, 12):
        h = 4 + (x * 19) % 27
        R(x, 121 - h, 11, h, 17)
        for n in range(h // 6):
            R(x + 3, 122 - h + n * 6, 2, 2, 23)
    palm(171, 114, 52)
    palm(242, 112, 68)
    for x in range(6, 280, 8):
        L(x, 103, x + 18, 121, 5)
        L(x, 121, x + 18, 103, 5)
    R(6, 102, 274, 2, 4)
    for x in range(6, 280, 36):
        R(x, 99, 3, 28, 2)
    if site == 0:
        for x in list(range(6, 75, 8)) + list(range(236, 282, 8)):
            R(x, 30, 7, 102, 65)
            R(x + 1, 36, 1, 86, 66)
            R(x + 3, 52 + x % 10, 3, 1, 69)
        L(8, 116, 69, 38, 66)
        L(237, 38, 278, 112, 66)
    elif site == 1:
        for x, h in ((9, 59), (226, 39)):
            R(x, 127 - h, 47, h, 98)
            for y in range(131 - h, 125, 5):
                R(x, y, 46, 2, 100)
            R(x + 3, 121 - h, 42, 6, 6)
    else:
        for x, n in ((13, 5), (47, 4), (231, 6)):
            for j in range(n):
                E(x, 114 - 9 * j, 36, 14, 0)
                E(x, 114 - 9 * j, 36, 7, 4)
                E(x + 7, 115 - 9 * j, 23, 4, 0)
                for dx in range(5, 32, 5):
                    L(x + dx, 121 - j * 9, x + dx + 2, 125 - j * 9, 3)
    R(6, 121, 274, 54, 1)
    for y in (123, 126, 133, 145, 163, 171):
        R(6, y, 274, 1, 3)
    for i in range(60):
        x = 10 + i * 43 % 260
        y = 125 + (i * 29) % 50
        R(x, y, i % 6 + 1, 1, 4 if i % 3 else 0)
    R(6, 29, 274, 8, 1)
    for x in (8, 271):
        R(x, 32, 7, 131, 0)
        R(x + 1, 35, 2, 124, 5)
        for j in range(5):
            L(x, 137 + j * 5, x + 6, 133 + j * 5, 69)
    # Lampada sospesa
    u = 103 + int(4 * sin(t * 1.6))
    L(103, 32, u, 52, 1)
    P(2, (u - 4, 49), (u + 4, 49), (u + 12, 56), (u - 12, 56))
    R(u - 9, 56, 18, 2, 72)
    R(u - 6, 57, 12, 2, 11)
    for j in range(18):
        x = u - 33 + int(66 * ((j * 0.17 + t * 0.039) % 1))
        y = 60 + int(40 * ((j * 0.29 + t * 0.18) % 1))
        if abs(x - u) < (y - 42) * 0.6:
            R(x, y, 1, 1, 74)


class Yard:
    def __init__(self, g, origin):
        self.origin = origin
        self.bench = False
        self.lot = self.step = self.part = self.source = 0
        self.target = 0 if g.get("projects") else -1
        self.pending = self.msg = ""
        self.board = yard.current(g)
        self.flash = -1
        self.inventory = False
        self.row = 0

    def vehicle(self, g):
        if not self.bench:
            return self.board["lots"][self.lot]["car"]
        return g["car"] if self.target == -1 else g["projects"][self.target]

    def quote(self, g):
        rows = yard.quotes(g, self.vehicle(g), self.part)
        return rows[self.source % len(rows)]

    def handle(self, g, k, d, dy, ok, t):
        self.msg = ""
        if self.pending:
            if k == pg.K_ESCAPE:
                self.pending = ""
            elif k == pg.K_y:
                cmd = self.pending
                self.pending = ""
                if cmd in ("bid", "pass"):
                    changed, self.msg = yard.bid(
                        g, self.lot, steps[self.step] if cmd == "bid" else 0
                    )
                    self.board = yard.current(g)
                    if self.board["lots"][self.lot]["leader"] == -1:
                        self.target = len(g.get("projects", [])) - 1
                elif cmd == "fit":
                    changed, self.msg = yard.install(
                        g, self.target, self.part, self.quote(g)
                    )
                else:
                    changed, self.msg = (
                        yard.deliver if cmd == "deliver" else yard.dismantle
                    )(g, self.target)
                    self.target = min(self.target, len(g.get("projects", [])) - 1)
                self.source = 0
                if changed:
                    self.flash = t
                    return "save"
            return
        if self.inventory:
            donors = g.get("donors", [])
            if k in (pg.K_ESCAPE, pg.K_i, pg.K_TAB):
                self.inventory = False
            elif d:
                self.target = (self.target + 1 + d) % (
                    len(g.get("projects", [])) + 1
                ) - 1
            elif dy and donors:
                self.row = (self.row + dy) % len(donors)
            elif ok and donors:
                self.part = donors[self.row]["spec"][0]
                v = self.vehicle(g)
                for n, item in enumerate(yard.quotes(g, v, self.part)):
                    if item.get("donor") == self.row:
                        self.source = n
                        self.inventory = False
                        self.pending = "fit"
                        return
                self.msg = "INCOMPATIBILE CON QUESTO TELAIO"
            return
        if k == pg.K_i:
            self.inventory = True
            self.bench = True
            self.row = self.source = 0
            return
        if k in (pg.K_F10, pg.K_ESCAPE):
            return "exit"
        if k == pg.K_TAB:
            self.bench = not self.bench
            self.source = 0
            if self.bench:
                self.part = next(iter(self.vehicle(g).get("missing", [])), 0)
            return
        if not self.bench:
            if d:
                self.lot = (self.lot + d) % 3
                self.step = 0
            if dy:
                self.step = (self.step - dy) % 4
            if ok or k == pg.K_p:
                if self.board["lots"][self.lot]["closed"]:
                    self.msg = "ASTA CHIUSA"
                else:
                    self.pending = "bid" if ok else "pass"
        else:
            if d:
                self.target = (self.target + 1 + d) % (
                    len(g.get("projects", [])) + 1
                ) - 1
                self.part = next(iter(self.vehicle(g).get("missing", [])), 0)
                self.source = 0
            if dy:
                self.part = (self.part + dy) % 6
                self.source = 0
            if k == pg.K_f:
                self.source += 1
            elif ok:
                self.pending = "fit"
            elif k in (pg.K_c, pg.K_r):
                if self.target == -1:
                    self.msg = "SOLO PER PROGETTI"
                elif k == pg.K_c and self.vehicle(g)["missing"]:
                    self.msg = "COMPLETA I GRUPPI MANCANTI"
                else:
                    self.pending = "deliver" if k == pg.K_c else "scrap"

    def show(self, g, t):
        if self.inventory:
            return self.store(g)
        v = self.vehicle(g)
        lot = self.board["lots"][self.lot]
        s.fill(0)
        R(0, 0, 480, 23, 2)
        T("RECUPERO", 9, 4, 73, 2, False, True)
        T(
            "PONTI %d/2    GIORNO %d" % (len(g.get("projects", [])), g["day"]),
            186,
            7,
            11,
        )
        T("$%05d" % g["cash"], 408, 7, 55)
        s.set_clip((6, 29, 274, 146))
        try:
            backdrop(t, 1 if self.bench else self.lot)
            m = models[mid(v)]
            car(
                v,
                0,
                159,
                t,
                zoom=min(248 / m["w"], 79 / m["h"]),
                hood=1
                if 0 in v.get("missing", []) or self.bench and self.part in (0, 4)
                else 0,
                lights=False,
                parked=True,
            )
            if self.bench and 0 <= t - self.flash < 0.7:
                for j in range(24):
                    a = t - self.flash
                    R(
                        150 + int(sin(j) * 78 * a),
                        128 + int(89 * a * a - 60 * a * cos(j)),
                        2,
                        1,
                        72 + j % 3,
                    )
        finally:
            s.set_clip(None)
        R(14, 36, 110, 14, 1)
        T(
            ("ATTIVA" if self.target < 0 else "PONTE %d" % (self.target + 1))
            if self.bench
            else yard.locations[self.lot],
            19,
            39,
            73,
        )
        R(6, 177, 274, 41, 2)
        T(short(v), 13, 182, 11)
        T("#%05d  %s" % (v["serial"], yard.brands[family(v)]), 177, 182, 55)
        T(
            passaporto.rarity[passaporto.past(v)[1]]
            + "   %d KM" % passaporto.mileage(v),
            13,
            198,
            9,
        )
        T(
            "ASSENTI %d" % len(v.get("missing", [])),
            204,
            198,
            40 if v.get("missing") else 55,
        )
        R(286, 29, 188, 189, 2)
        if self.bench:
            self.work(g, v)
        else:
            self.auction(lot, t)
        R(0, 221, 480, 17, 3)
        if self.pending:
            if self.pending == "fit":
                row = self.quote(g)
                msg = "MONTA " + yard.name(self.part) + " $%d" % row["price"]
            elif self.pending == "scrap":
                msg = "DISTRUGGI AUTO / %d PEZZI" % len(yard.recoverable(v))
            elif self.pending == "pass":
                msg = "LASCIA DEFINITIVAMENTE IL LOTTO"
            elif self.pending == "deliver":
                msg = "TRASFERISCI IN RIMESSA"
            else:
                msg = "OFFRI $%d PER IL LOTTO" % (lot["price"] + steps[self.step])
            T(msg, 10, 225, 73)
            T("Y CONFERMA   ESC ANNULLA", 308, 225, 55)
        else:
            T(
                self.msg
                or (
                    "C  CONSEGNA    R  SMONTA PROGETTO"
                    if self.bench
                    else "+ STESSA FAMIGLIA    /    RILANCI IMMEDIATI"
                ),
                10,
                225,
                73,
            )
        T(
            "TAB  ASTE    < > AUTO    SU GIU  GRUPPO    F  FONTE    INVIO  MONTA"
            if self.bench
            else "TAB  CANTIERE    < > LOTTO    SU GIU  RILANCIO    INVIO  OFFRI",
            9,
            242,
            11,
        )
        T(
            "C RIMESSA    R SMONTA    I SCORTE    ESC INDIETRO"
            if self.bench
            else "P LASCIA IL LOTTO   F1 SCUDERIE    I SCORTE    ESC INDIETRO",
            9,
            256,
            55,
        )

    def auction(self, lot, t):
        T("ASTA  %d/3     TURNO  %d" % (self.lot + 1, lot["round"]), 295, 35, 55)
        for j, b in enumerate(lot["bidders"]):
            i = b["id"]
            x = 293 + j * 59
            R(x, 50, 55, 43, 72 if lot["leader"] == i else 4)
            s.blit(pg.transform.scale(face(i, t), (52, 39)), (x + 2, 52))
            T(
                club.drivers[i]["name"][:9],
                x + 28,
                96,
                11 if b["cap"] >= lot["price"] else 7,
                1,
                True,
            )
            if b["match"]:
                T("+", x + 2, 52, 72)
        T(
            (
                "BASE  $%d" % lot["base"]
                if not lot["round"]
                else "OFFERTA  $%d" % lot["price"]
            ),
            295,
            111,
            10,
        )
        if not lot["closed"]:
            T("+%d" % steps[self.step], 430, 111, 73)
            T("OFFRI  $%d" % (lot["price"] + steps[self.step]), 295, 125, 73, 2)
        else:
            who = lot["leader"]
            T(
                "INVENDUTA"
                if who is None
                else "AGGIUDICATA A TE"
                if who == -1
                else "VINCE " + club.drivers[who]["name"],
                295,
                128,
                55,
            )
        T("GRUPPI MANCANTI", 295, 151, 40)
        for j, n in enumerate(lot["car"]["missing"]):
            T(yard.name(n), 295 + 90 * (j % 2), 166 + 13 * (j // 2), 11)
        T(
            "NUOVI  $%d" % sum(yard.parts[n][1] for n in lot["car"]["missing"]),
            295,
            201,
            9,
        )

    def work(self, g, v):
        T("CANTIERE    /    USURA", 295, 35, 55)
        for n in range(6):
            y = 50 + n * 16
            absent = n in v.get("missing", [])
            if n == self.part:
                R(291, y, 178, 15, 5)
            T(yard.name(n), 296, y + 3, 11)
            T(
                "ASSENTE" if absent else "%d%%" % v[yard.field(n)],
                408,
                y + 3,
                40 if absent else 55,
            )
        row = self.quote(g)
        R(291, 150, 178, 62, 1)
        T(
            "F  " + row["label"] + ("  #%05d" % row["serial"] if row["serial"] else ""),
            297,
            156,
            73,
        )
        T("USURA %d%%    $%d" % (row["wear"], row["price"]), 297, 172, 11)
        T(
            "SCORTE COMPATIBILI  %d"
            % sum(a["spec"] == yard.spec(v, self.part) for a in g.get("donors", [])),
            297,
            193,
            9,
        )

    def store(self, g):
        from motore import options

        v = self.vehicle(g)
        donors = g.get("donors", [])
        s.fill(1)
        R(0, 0, 480, 26, 2)
        T("SCORTE", 10, 5, 73, 2, False, True)
        T(
            "DEMOLIZIONI  %d    PEZZI  %d" % (len(g.get("scrapped", [])), len(donors)),
            144,
            8,
            11,
        )
        T("<   " + short(v) + "   #" + str(v["serial"]) + "   >", 10, 33, 55)
        T(
            "ATTIVA" if self.target == -1 else "PONTE %d" % (self.target + 1),
            380,
            33,
            73,
        )
        for x, title in zip(
            (14, 105, 230, 301, 378),
            ("GRUPPO", "TIPO", "DONATORE", "USURA", "MONTAGGIO"),
        ):
            T(title, x, 53, 9)
        page = self.row // 8
        if not donors:
            T("NESSUN RICAMBIO", 240, 114, 11, 2, True)
            T("SMONTA UN PROGETTO CON R NEL CANTIERE", 240, 145, 55, 1, True)
        for j, part in enumerate(donors[8 * page : 8 * page + 8]):
            n, brand, variant = part["spec"]
            y = 66 + 19 * j
            sel = self.row == 8 * page + j
            R(8, y, 464, 18, 5 if sel else 2)
            spec = yard.brands.get(brand, "")
            if n in (1, 2, 3, 4):
                spec += " " + options[{1: 2, 2: 15, 3: 16, 4: 9}[n]][variant]
            status = "OK"
            if yard.spec(v, n) != part["spec"] or n == 0 and v.get("unit"):
                status = "NON ADATTO"
            elif n not in v.get("missing", []) and part["wear"] >= v[yard.field(n)]:
                status = "PEGGIORE / PARI"
            for x, text in zip(
                (14, 105, 230, 301),
                (yard.name(n), spec, "#%05d" % part["serial"], "%d%%" % part["wear"]),
            ):
                T(text, x, y + 5, 11)
            T(status, 378, y + 5, 55 if status == "OK" else 40)
        T(
            self.msg or "PAGINA %d/%d" % (page + 1, max(1, (len(donors) + 7) // 8)),
            10,
            223,
            73,
        )
        T("< > AUTO   SU GIU PEZZO    INVIO MONTA    ESC CANTIERE", 10, 241, 11)
