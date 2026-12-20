"""Scheda di provenienza, preventivo e interventi sul telaio."""

import pygame as pg
from arte import R, T, C, L, P, s, pal, sin
from livrea import car
from modelli import models, mid, short
import passaporto as docs
import usura, parco
from motore import price, day, value, offer
from bacheca import sparkle

tabs = ("ORIGINI", "PERIZIA", "DIARIO")


def summary(v):
    doc = docs.certificate(v)
    return (
        "RESTAURATA"
        if doc.get("restored")
        else "PERIZIATA"
        if doc.get("inspected")
        else "DA VERIFICARE"
        if "listed" in doc and not doc.get("checked")
        else "REGISTRATA"
    )


def market(v):
    R(309, 39, 159, 45, 1)
    R(309, 39, 2, 45, 70)
    T("F9  PASSAPORTO", 318, 43, 73)
    T("%s  /  %d KM" % (docs.rarity[docs.past(v)[1]], docs.mileage(v)), 318, 56, 11)
    T(summary(v), 318, 68, 55 if docs.certificate(v).get("inspected") else 25)


class Folder:
    def __init__(self, g, origin, choice):
        self.origin = origin
        self.slot = choice
        self.page = self.scroll = self.index = 0
        self.archive = self.confirm = False
        self.msg = ""
        self.select(g)

    def select(self, g):
        if self.archive:
            self.v = g["sold"][-1 - self.index]
        elif self.origin == "market":
            self.v = day(dict(g, rivals=g["rivals"].copy()))[2][self.slot]
        elif self.origin == "boxes":
            self.v = parco.entry(g, self.slot)[0]
        else:
            self.v = g["car"]

    def handle(self, g, k, d, dy, ok):
        if self.confirm:
            if k == pg.K_ESCAPE:
                self.confirm = False
            elif k == pg.K_y:
                self.confirm = False
                self.msg = docs.inspect(g, self.v)
                return "save"
            return
        self.msg = ""
        if k in (pg.K_ESCAPE, pg.K_F9):
            return "exit"
        if k == pg.K_x and self.origin != "market":
            if not g["sold"]:
                self.msg = "NESSUNA CESSIONE"
                return
            self.archive = not self.archive
            self.index = self.scroll = 0
            self.select(g)
        elif k == pg.K_TAB or d:
            self.page = (self.page + (d or 1)) % 3
            self.scroll = 0
        elif dy:
            if self.page == 2:
                self.scroll = (self.scroll + dy) % max(
                    1, (len(self.entries()) + 3) // 4
                )
            elif self.archive:
                self.index = (self.index + dy) % len(g["sold"])
                self.select(g)
            elif self.origin == "market":
                self.slot = (self.slot + dy) % 3
                self.select(g)
        elif ok:
            if self.origin == "market" and not docs.certificate(self.v).get("checked"):
                self.page = 1
                self.confirm = True
            else:
                self.page = (self.page + 1) % 3
                self.scroll = 0

    def entries(self):
        v = self.v
        doc = docs.certificate(v)
        events = list(doc.get("trail", []))
        if not events and v.get("received"):
            events.append(v["received"])
        events.extend(
            [d, "OFFICINA  " + name + "  $%d" % cost]
            for d, name, cost in v.get("service", [])
        )
        if doc.get("restored"):
            events.append([doc["restored"], "RESTAURO CERTIFICATO"])
        return sorted(events, key=lambda a: a[0], reverse=True)

    def show(self, g, t):
        v = self.v
        doc = docs.certificate(v)
        owners, rank = docs.past(v)
        sale = self.origin == "market"
        ink = (100, 52, 68, 84)[rank]
        s.fill(0)
        for y in range(26, 230, 4):
            R(0, y, 480, 2, 1)
        R(0, 0, 480, 23, 2)
        T("PASSAPORTO", 10, 4, 73, 2, False, True)
        T(
            (
                "CESSIONI %d/%d" % (self.index + 1, len(g["sold"]))
                if self.archive
                else "ANNUNCIO %d/3" % (self.slot + 1)
                if sale
                else "PROPRIETA"
            )
            + "   /   #%05d" % v["serial"],
            160,
            7,
            10,
        )
        T("$%05d" % g["cash"], 414, 7, 55)
        # Fotografia e scheda in cartoncino
        R(10, 32, 237, 196, 5)
        R(12, 34, 233, 192, 1)
        R(14, 36, 229, 102, 11)
        for y in range(85):
            R(17, y + 39, 223, 1, 128 + int(45 * y / 85))
        C(194, 68, 17, 73)
        for n in range(4):
            R(176, 69 + n * 4, 36, 1, 21 + n)
        for x in range(17, 238, 9):
            h = 6 + (x * 19) % 14
            R(x, 92 - h, 7, h, 3)
            R(x + 1, 94 - h, 2, 2, 24)
        R(17, 92, 223, 32, 2)
        for y in range(96, 124, 5):
            R(17, y, 223, 1, 3)
        m = models[mid(v)]
        car(v, -15, 119, t, zoom=min(208 / m["w"], 61 / m["h"]))
        T(short(v), 128, 126, 1, 1, True)
        if doc.get("restored"):
            for x in (202, 212):
                P(37, (x, 57), (x + 8, 57), (x + 9, 77), (x + 4, 73), (x, 77))
            for radius, c in ((15, 65), (14, 74), (12, 68), (11, 70), (9, 65)):
                C(211, 57, radius, c)
            T("R", 212, 49, 73, 2, True)
            sparkle(202, 48, t)

        R(20, 146, 216, 16, ink - 3)
        T(docs.rarity[rank], 26, 150, 11)
        T("%d KM" % docs.mileage(v), 155, 150, 11)
        sparkle(228, 148, t)
        extra = docs.premium(v)
        T("STIMA $%d" % value(v), 21, 171, 11)
        T("QUOTA $%+d" % extra, 133, 171, 55 if extra >= 0 else 40)
        T("RIPRISTINO $%d" % usura.charge(v, 0), 21, 188, 25)
        T(summary(v), 147, 188, 55)
        if sale:
            delta = price(dict(g, rivals=g["rivals"].copy()), v)
            row = "ACQUISTO $%d    PERMUTA $%+d" % (delta + value(g["car"]), delta)
        elif self.archive:
            row = "STIMA AL MOMENTO DELLA CESSIONE"
        else:
            row = "OFFICINA $%d   /   PERCORSI %d KM" % (
                doc.get("spent", sum(a[2] for a in v.get("service", []))),
                v.get("roadbook", {}).get("metres", 0) // 1000,
            )
        T(row, 21, 207, 10)
        for j, name in enumerate(tabs):
            R(254 + j * 72, 32, 70, 19, 10 if j == self.page else 4)
            T(name, 289 + j * 72, 37, 1 if j == self.page else 11, 1, True)
        R(254, 51, 215, 177, 10)
        R(256, 51, 211, 175, 11)
        for y in range(68, 221, 13):
            R(258, y, 207, 1, 10)
        for y in range(60, 220, 22):
            C(260, y, 2, 4)
        if self.page == 0:
            T("STORIA SIMULATA   /   %d NOMI" % len(owners), 268, 56, 34)
            for n, (name, town, use, km) in enumerate(owners):
                y = 75 + n * 32
                T(name, 269, y, 1)
                T(town, 371, y, 50)
                T(profilestr(use, km), 269, y + 12, 4)
            T("ULTIMO USO   /   " + owners[-1][1], 269, 209, 35)
        elif self.page == 1:
            T("RAPPORTO TECNICO", 268, 57, 34)
            T(docs.profiles[owners[-1][2]][3], 269, 78, 2)
            if self.confirm:
                T("APRIRE LA PERIZIA DA $20?", 269, 102, 34)
                T("NESSUN GIORNO TRASCORSO", 269, 120, 2)
                T("LA SPESA RESTA ANCHE SE", 269, 141, 3)
                T("NON COMPRI LA VETTURA", 269, 155, 3)
                T("Y  CONFERMA   ESC  ANNULLA", 269, 197, 50)
            elif sale and not doc.get("checked"):
                T("DATI DEL VENDITORE", 269, 101, 34)
                T("USURA NON VERIFICATA", 269, 116, 2)
                T("POSSIBILI DIFETTI NASCOSTI", 269, 140, 2)
                T("IL PREZZO PUO SCENDERE", 269, 156, 2)
                T("INVIO   /   PERIZIA $20", 269, 198, 50)
            else:
                finding = doc.get("finding")
                if finding:
                    j, cost = finding
                    T(
                        ("PERIZIA" if doc.get("inspected") else "ALLA CONSEGNA")
                        + "  /  "
                        + usura.groups[j - 1][0],
                        269,
                        99,
                        35,
                    )
                    T("DIFETTO INIZIALE  +$%d" % cost, 269, 114, 2)
                    T("RIPARAZIONE OGGI  $%d" % usura.charge(v, j), 269, 129, 2)
                else:
                    T(
                        "NESSUNA ANOMALIA EXTRA"
                        if doc.get("checked")
                        else "NESSUNA PERIZIA IN ARCHIVIO",
                        269,
                        104,
                        50,
                    )
                T("RESTAURO   /   SOGLIA $250", 269, 153, 3)
                T(
                    "DANNI INIZIALI $%d" % doc.get("initial", usura.charge(v, 0))
                    if sale or "initial" in doc
                    else "DANNI INIZIALI IGNOTI",
                    269,
                    168,
                    3,
                )
                T(
                    "CERTIFICATO  G%d" % doc["restored"]
                    if doc.get("restored")
                    else "AZZERA I GUASTI IN OFFICINA"
                    if doc.get("initial", usura.charge(v, 0) if sale else 0) >= 250
                    else "NON IDONEA",
                    269,
                    201,
                    50,
                )
        else:
            items = self.entries()
            T(
                "ATTI E LAVORI   %d/%d"
                % (self.scroll + 1, max(1, (len(items) + 3) // 4)),
                269,
                57,
                34,
            )
            if not items:
                T("NESSUN ATTO REGISTRATO", 269, 96, 3)
            for n, (date, what) in enumerate(
                items[4 * self.scroll : 4 * self.scroll + 4]
            ):
                T("GIORNO %d" % date, 269, 76 + n * 31, 50)
                T(what[:33], 269, 88 + n * 31, 1)
            if "paid" in doc:
                T("ESBORSO NETTO  $%+d" % doc["paid"], 269, 209, 34)
        R(0, 236, 480, 34, 2)
        T(
            self.msg
            or (
                "Y CONFERMA    ESC ANNULLA"
                if self.confirm
                else "TAB  SCHEDA    "
                + (
                    "SU / GIU  PAGINA"
                    if self.page == 2
                    else "SU / GIU  AUTO"
                    if sale or self.archive
                    else "X  ARCHIVIO CESSIONI"
                )
            ),
            10,
            241,
            73,
        )
        T(
            (
                "INVIO  PERIZIA $20"
                if sale and not doc.get("checked")
                else "INVIO  AVANTI"
            )
            + ("    X  TORNA" if self.archive else "")
            + "    ESC  INDIETRO",
            10,
            256,
            55,
        )


def profilestr(use, km):
    return "%s    %d KM" % (docs.profiles[use][0], km)
