"""Piazzola con pompa e ponte di servizio. Una singola auto per l'intera sosta."""

from math import sin
import pygame as pg
import figure, raduno, usura, viaggio
from arte import R, T, E, C, L, s
from livrea import car
from modelli import short


class Stop:
    def __init__(self):
        self.x = self.tx = 179
        self.phase = 0
        self.direction = 1
        self.walking = False
        self.open = False
        self.part = 0
        self.note = ""

    def step(self, dt, d):
        if self.open:
            return
        if d:
            self.tx = self.x + 42 * d
        self.tx = min(409, max(78, self.tx))
        dx = min(143 * dt, max(-143 * dt, self.tx - self.x))
        self.walking = abs(dx) > 0.001
        if self.walking:
            self.direction = 1 if dx > 0 else -1
            self.phase += abs(dx) * 0.14
        self.x += dx

    def event(self, g, k, d, dy, ok):
        self.note = ""
        if self.open:
            if k == pg.K_ESCAPE:
                self.open = False
            elif k == pg.K_y:
                from motore import mount

                cost = usura.charge(g["car"], self.part)
                if not cost:
                    self.note = "GIA IN ORDINE"
                elif mount(g, 6, self.part):
                    self.note = "RIPARAZIONE ESEGUITA  -$%d" % cost
                    return "save"
                else:
                    self.note = "CREDITO INSUFFICIENTE"
            else:
                self.part = (self.part + d + dy) % (1 + len(usura.groups))
        elif k == pg.K_ESCAPE:
            return "exit"
        elif k == pg.K_TAB:
            self.tx = 359 if self.tx < 240 else 108
        elif d:
            self.tx = self.x + d * 50
        elif ok:
            self.tx = self.x
            if self.x < 240:
                return "pump"
            self.open = True

    def show(self, g, t, q):
        v = g["car"]
        s.fill(1)
        for j in range(95):
            R(0, j, 480, 1, (224 if q.origin else 128) + j // 6)
        for j in range(53):
            R(j * 97 % 480, 20 + j * 17 % 44, 1, 1, 9)
        R(0, 142, 480, 110, 3)
        for j in range(85):
            R(j * 131 % 480, 150 + j * 23 % 77, j % 14, 1, 4)
        for x in (4, 156, 307, 463):
            R(x, 64, 12, 93, 35)
            R(x + 1, 64, 3, 93, 39)
        R(0, 36, 480, 27, 34)
        for j in range(4):
            R(0, 38 + j * 7, 480, 2, 37 if j % 2 else 73)
        R(114, 25, 252, 31, 1)
        T("PACIFIC SERVICE", 240, 31, 55, 2, True, True)
        for x in (17, 176, 333):
            R(x, 67, 132, 6, 0)
            R(x + 2, 68, 128, 3, 11)
        R(248, 74, 215, 83, 2)
        for j in range(8):
            R(259, 82 + j * 8, 192, 7, 5)
            R(260, 82 + j * 8, 190, 1, 6)
        for x in (44, 119):
            R(x - 6, 99, 39, 68, 1)
            R(x - 4, 101, 35, 62, 36)
            R(x, 104, 27, 53, 39)
            R(x, 107, 27, 21, 11)
            R(x + 2, 110, 23, 13, 1)
            T("$%d" % viaggio.quote(g, int(x > 50), 0)[2], x + 13, 112, 73, 1, True)
            C(x + 13, 96, 11, 35)
            C(x + 13, 96, 8, 73)
            T("P", x + 13, 92, 1, 1, True)
            L(x - 6, 114, x - 14, 125, 0)
            L(x - 14, 125, x - 11, 155, 0)
            L(x - 11, 155, x - 6, 150, 0)
        for x in (260, 427):
            R(x, 101, 13, 78, 50)
            R(x + 1, 101, 3, 78, 55)
        lift = round(14 + 9 * sin(t * 1.6)) if self.open else 0
        R(217, 171 - lift, 227, 6, 6)
        R(220, 172 - lift, 221, 2, 73)
        car(
            v,
            188,
            171 - lift,
            t,
            zoom=0.76,
            parked=True,
            hood=int(self.open),
            lights=False,
        )
        figure.draw(21, 179, t, -3, 1, 77, gesture="wave", color=37)
        figure.draw(429, 187, t, -2, -1, 80, gesture="tools", color=53)
        figure.draw(
            self.x,
            213,
            t,
            -1,
            self.direction,
            92,
            self.phase if self.walking else None,
            cut=g.get("outfit", 0),
            color=raduno.jackets[g.get("jacket", 0)],
        )
        R(0, 0, 480, 19, 1)
        T("SOSTA / " + short(v), 9, 5, 55)
        T("%.2f L      $%d" % (v["fuel"], g["cash"]), 337, 5, 73)
        if self.open:
            R(9, 65, 194, 137, 0)
            R(11, 67, 190, 133, 2)
            T("OFFICINA   /   PREVENTIVO", 20, 76, 55)
            T(
                "< "
                + ("COMPLETA" if not self.part else usura.groups[self.part - 1][0])
                + " >",
                20,
                102,
                11,
            )
            T("$%d" % usura.charge(v, self.part), 20, 125, 73, 2)
            T("FRECCE SCEGLI", 20, 161, 9)
            T("Y RIPARA   ESC CHIUDI", 20, 181, 11)
        R(0, 221, 480, 49, 1)
        T(
            self.note
            or ("OFFICINA" if self.x >= 240 else "POMPA / REGULAR E HIGH OCTANE"),
            9,
            230,
            73,
        )
        T(
            "FRECCE CAMMINA  TAB POSTO  INVIO ENTRA  ESC RIPARTI"
            if not self.open
            else "IL COSTO INCLUDE I RICAMBI",
            9,
            253,
            55,
        )
