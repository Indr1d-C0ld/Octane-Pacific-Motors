"""Vetrina dei premi, con anteprima non distruttiva sul telaio selezionato."""

import pygame as pg
from math import sin
from arte import R, T, C, L, P, s, label
from leggende import editions
from distintivi import badge
from bacheca import sparkle
from modelli import models, mid, short
from livrea import car
from traguardi import catalog

letters = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"


def cup(i, x, y, t):
    # Anse, smalto, piedistallo di noce e rilievi dorati
    for dx in (-15, 15):
        C(x + dx, y + 14, 9, 67)
        C(x + dx, y + 13, 8, 72)
        C(x + dx, y + 13, 6, 2)
        L(x + dx - 4, y + 7, x + dx + 2, y + 7, 11)
    for dx, ink in enumerate((67, 69, 71, 74, 73, 71, 69, 68, 67)):
        R(x - 4 + dx, y + 27, 1, 11, ink)
    for n, color in enumerate((68, 71, 74, 69)):
        R(x - 8 - 2 * n, y + 36 + n, 17 + 4 * n, 1, color)
    R(x - 18, y + 40, 37, 5, 65)
    R(x - 17, y + 40, 34, 1, 78)
    R(x - 11, y + 41, 23, 3, 69)
    R(x - 8, y + 42, 16, 1, 73)
    s.blit(badge(i + 120), (x - 18, y - 1))
    sparkle(x - 11, y + 2, t + i * 0.31)
    if int(t * 12 + i) % 32 < 6:
        sparkle(x + 20, y + 10, t + 0.25)


class Cabinet:
    def __init__(self, g, v, origin, focus=None):
        self.v = v
        self.origin = origin
        self.book = g.get("awards", {})
        self.goals = catalog(g)
        self.unlocked = [i for i, e in enumerate(editions) if e.key in self.book]
        self.i = (
            focus
            if focus is not None
            else next(
                (i for i, e in enumerate(editions) if e.key == v.get("edition")),
                next(iter(self.unlocked), 0),
            )
        )
        self.edit = False
        self.back = False
        self.base = False
        self.hint = 0
        self.message = ""

    def handle(self, k, d, dy, ok):
        if self.edit:
            if k == pg.K_ESCAPE:
                self.edit = False
            elif ok:
                text = "".join(self.chars).strip()
                if text:
                    self.v["plate"] = text
                else:
                    self.v.pop("plate", None)
                self.edit = False
                self.message = "TARGA SALVATA" if text else "TARGA DI SERIE"
                return "save"
            elif k == pg.K_DELETE:
                self.chars = list("     ")
                self.cursor = 0
            elif k == pg.K_BACKSPACE:
                self.cursor = max(0, self.cursor - 1)
                self.chars[self.cursor] = " "
            elif d:
                self.cursor = (self.cursor + d) % 5
            elif dy:
                self.chars[self.cursor] = letters[
                    (letters.index(self.chars[self.cursor]) - dy) % len(letters)
                ]
            elif pg.K_a <= k <= pg.K_z or pg.K_0 <= k <= pg.K_9:
                self.chars[self.cursor] = chr(k).upper()
                self.cursor = min(4, self.cursor + 1)
            return
        self.message = ""
        if k != pg.K_h:
            self.hint = 0
        if k in (pg.K_ESCAPE, pg.K_F8):
            return "exit"
        if d or dy:
            self.base = False
            self.i = (self.i + d + dy * 6) % 12
            self.hint = 0
        elif k == pg.K_h:
            self.hint = (self.hint + 1) % (1 + len(editions[self.i].needs))
        elif k == pg.K_TAB:
            self.back = not self.back
        elif k == pg.K_p:
            if self.unlocked or self.v.get("plate"):
                self.chars = list(self.v.get("plate", "").ljust(5))
                self.cursor = 0
                self.edit = True
            else:
                self.message = "SERVE UNA LEGGENDA"
        elif k == pg.K_x:
            self.base = True
            self.v.pop("edition", None)
            self.message = "LIVREA BASE RIPRISTINATA"
            return "save"
        elif ok:
            if self.i not in self.unlocked:
                self.hint = 1
            else:
                self.base = False
                self.v["edition"] = editions[self.i].key
                self.message = "LIVREA APPLICATA"
                return "save"

    def show(self, t):
        e = editions[self.i]
        owned = self.i in self.unlocked
        v = dict(self.v)
        if owned and not self.edit and not self.base:
            v["edition"] = e.key
        if self.edit:
            v["plate"] = "".join(self.chars).strip()
        s.fill(0)
        R(0, 0, 480, 23, 2)
        T("LEGGENDE", 9, 4, 73, 2, False, True)
        T("VETRINA   /   %02d DI 12" % len(self.unlocked), 137, 7, 10)
        T("BOX    #%05d" % v["serial"], 386, 7, 55)
        for n in range(12):
            x = 45 + 78 * (n % 6)
            y = 27 + 57 * (n // 6)
            selected = n == self.i
            R(x - 38, y - 3, 76, 53, 70 if selected else 4)
            R(x - 37, y - 2, 74, 51, 2 if selected else 1)
            for j in range(4):
                w = 7 + j * 6
                P(
                    (17 if selected else 2),
                    (x - w, y + 1 + j * 11),
                    (x + w, y + 1 + j * 11),
                    (x + w + 6, y + 12 + j * 11),
                    (x - w - 6, y + 12 + j * 11),
                )
            R(x - 15, y - 2, 30, 1, 74 if selected else 7)
            if n in self.unlocked:
                cup(n, x, y, t)
                if self.v.get("edition") == editions[n].key:
                    T("+", x + 26, y + 1, 55)
            else:
                s.blit(badge(-1), (x - 18, y - 1))
                T("#%03d" % (121 + n), x, y + 36, 11 if selected else 7, 1, True)
            R(x - 39, y + 49, 78, 5, 65)
            R(x - 39, y + 49, 78, 1, 78)
            R(x - 39, y + 51, 78, 1, 66)
            if selected:
                R(x - 36, y + 47, 72, 2, 72)
        R(0, 139, 480, 99, 1)
        R(0, 139, 254, 99, 2)
        for y in range(209, 238, 4):
            R(0, y, 254, 1, 3)
        T(short(v), 128, 143, 10, 1, True)
        if self.back or self.edit:
            from motore import Run
            from riviera import tail

            run = Run(v, False)
            rear = tail(run, t, int(t * 1.5) % 4 == 1)
            s.blit(pg.transform.scale(rear, (164, 82)), (46, 153))
        else:
            m = models[mid(v)]
            car(v, -16, 226, t, zoom=min(234 / m["w"], 66 / m["h"]), spin=t * 1.4)
        R(254, 139, 2, 99, 5)
        if self.edit:
            T("TARGA PERSONALIZZATA", 367, 146, 55, 1, True)
            R(298, 162, 138, 39, 0)
            R(300, 164, 134, 35, 72)
            for j, c in enumerate(self.chars):
                x = 318 + 24 * j
                if self.cursor == j:
                    R(x - 10, 168, 21, 26, 1)
                T(c, x + 1, 173, 11 if j == self.cursor else 1, 2, True)
            T("A-Z  0-9   /   FRECCE", 367, 207, 11, 1, True)
            T("VUOTA PER TARGA DI SERIE", 367, 221, 9, 1, True)
        else:
            goal = self.goals[120 + self.i]
            title = e.name if owned else "SEGRETO"
            T(
                title,
                368,
                146,
                73 if owned else 8,
                2 if label(title, True, False).get_width() < 215 else 1,
                True,
            )
            if owned or self.hint:
                T("REQUISITI   %d/%d" % (goal.value, goal.limit), 368, 168, 10, 1, True)
                for n, key in enumerate(e.needs):
                    j = next(j for j, a in enumerate(self.goals) if a.key == key)
                    x = 368 + (2 * n + 1 - len(e.needs)) * 24
                    R(x - 21, 181, 42, 16, 50 if key in self.book else 3)
                    T("#%03d" % (j + 1), x, 185, 55 if key in self.book else 9, 1, True)
            else:
                T("H   MOSTRA I REQUISITI", 368, 178, 55, 1, True)
            info = ""
            if self.hint:
                from textwrap import wrap

                need = next(a for a in self.goals if a.key == e.needs[self.hint - 1])
                for n, line in enumerate(wrap(need.text, 34)):
                    T(line, 368, 201 + n * 11, 11, 1, True)
                R(368 + (2 * self.hint - 1 - len(e.needs)) * 24 - 21, 197, 42, 2, 72)
            else:
                info = self.message or (
                    "LIVREA MONTATA"
                    if self.v.get("edition") == e.key
                    else "ANTEPRIMA   /   INVIO APPLICA"
                    if owned
                    else "PREMIO BLOCCATO"
                )
                T(info, 368, 204, 55, 1, True)
                plate = self.v.get("plate") or str(v["serial"])[-4:]
                T("TARGA   /   " + plate, 368, 221, 9, 1, True)
        R(0, 239, 480, 31, 2)
        T(
            "FRECCE  POSIZIONE E CARATTERE    CANC  AZZERA"
            if self.edit
            else "FRECCE  COPPA    INVIO  APPLICA    TAB  VISTA    P  TARGA",
            10,
            243,
            11,
        )
        T(
            "INVIO  SALVA    ESC  ANNULLA"
            if self.edit
            else "H  REQUISITI    X  RIPRISTINA LIVREA    ESC  INDIETRO",
            10,
            256,
            55,
        )
