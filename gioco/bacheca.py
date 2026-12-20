"""Bacheca e coda di notifiche fuori dalla guida."""

from collections import deque
from textwrap import wrap
import pygame as pg
from arte import R, T, L, P, s, label
from traguardi import groups, catalog
from distintivi import badge, inks

filters = ("CATEGORIE", "NUOVI", "SBLOCCATI", "SEGRETI")


def sparkle(x, y, t):
    n = int(t * 9) % 10
    if n < 6:
        z = min(n, 5 - n) + 1
        L(x - z, y, x + z, y, 11)
        L(x, y - z, x, y + z, 11)
        R(x, y, 1, 1, 12)


def counts(g):
    book = g.get("awards", {})
    return len(book), sum(not e["read"] for e in book.values())


def shortcut(g, t):
    n, new = counts(g)
    R(14, 24, 128, 15, 1)
    R(14, 24, 2, 15, 70)
    T(f"F7 TROFEI {n}/132", 20, 27, 73)
    if new:
        T(str(new), 117, 27, 55)
        sparkle(113, 28, t)


class Album:
    def __init__(self, g, origin):
        self.origin = origin
        self.goals = catalog(g)
        self.book = g.get("awards", {})
        self.filter = self.pos = 0
        self.hint = False
        self.select()

    def select(self):
        self.ids = []
        for i, a in enumerate(self.goals):
            e = self.book.get(a.key)
            if (True, e and not e["read"], e, not e)[self.filter]:
                self.ids.append(i)
        if self.filter in (1, 2):
            order = {k: j for j, k in enumerate(self.book)}
            self.ids.sort(key=lambda i: order[self.goals[i].key], reverse=True)
        self.pos = min(self.pos, max(0, len(self.ids) - 1))
        self.hint = False

    def handle(self, k, d, dy, ok):
        if k == pg.K_f:
            self.filter = (self.filter + 1) % 4
            self.pos = 0
            self.select()
        elif self.ids:
            if ok:
                e = self.book.get(self.goals[self.ids[self.pos]].key)
                if e and not e["read"]:
                    e["read"] = True
                    self.select()
                    return True
            elif k == pg.K_h:
                self.hint = not self.hint
            else:
                n = len(self.ids)
                if k in (pg.K_TAB, pg.K_PAGEUP, pg.K_PAGEDOWN):
                    page = (self.pos // 12 + (-1 if k == pg.K_PAGEUP else 1)) % (
                        (n + 11) // 12
                    )
                    self.pos = min(n - 1, page * 12 + self.pos % 12)
                elif d or dy:
                    self.pos = (self.pos + d + 4 * dy) % n
                self.hint = False
        return False

    def show(self, t):
        s.fill(0)
        first = self.pos // 12 * 12
        total = len(self.ids)
        page = first // 12
        R(0, 0, 480, 26, 2)
        for j in range(3):
            P(
                (37, 69, 72)[j],
                (8 + j * 6, 20),
                (14 + j * 6, 5),
                (18 + j * 6, 5),
                (12 + j * 6, 20),
            )
        T("TROFEI", 36, 5, 11, 2, False, True)
        new = sum(not a["read"] for a in self.book.values())
        T(f"{len(self.book)} / 132", 133, 9, 73)
        R(196, 10, 132, 6, 0)
        if self.book:
            R(196, 10, len(self.book), 6, 70)
        T(f"NUOVI  {new}", 334, 9, 55)
        for x in range(416, 480, 5):
            for j in range(5):
                R(x, j * 5, 5, 5, 4 if (x + j) % 2 else 3)
        title = filters[self.filter]
        if not self.filter:
            n = sum(a.key in self.book for a in self.goals[first : first + 12])
            title = groups[page] + f"   {n}/12"
        T(title, 13, 35, 11)
        T(f"<  {page + 1}/{(total + 11) // 12}  >" if total else "-", 202, 35, 72)
        for pos, i in enumerate(self.ids[first : first + 12]):
            x, y = 11 + pos % 4 * 64, 51 + pos // 4 * 61
            selected = pos + first == self.pos
            a = self.goals[i]
            e = self.book.get(a.key)
            edge = inks[i // 12] if e else 4
            R(x, y, 60, 57, 72 if selected else edge)
            R(x + 1, y + 1, 58, 55, 5 if selected else 1)
            R(x + 2, y + 2, 56, 41, 2 if selected else 0)
            s.blit(badge(i if e else -1), (x + 12, y + 4))
            if selected:
                R(x + 1, y + 44, 58, 12, 72)
                sparkle(x + 49, y + 7, t)
            T(
                f"#{i + 1:03}",
                x + 30,
                y + 46,
                0 if selected else 10 if e else 7,
                1,
                True,
            )
            if e and not e["read"]:
                T("!", x + 5, y + 5, 55)
        if total:
            self.detail(self.ids[self.pos], t)
        else:
            T("NESSUN TROFEO", 240, 123, 11, 2, True)
            T("F  CAMBIA FILTRO", 240, 153, 55, 1, True)
        R(0, 238, 480, 32, 2)
        T(
            "F  " + filters[self.filter] + "    TAB / PAG  PAGINA    FRECCE  SCEGLI",
            12,
            242,
            10,
        )
        T(
            "H  INDIZIO    INVIO  SEGNA LETTO    F8  VETRINA    ESC  INDIETRO",
            12,
            256,
            55,
        )

    def detail(self, i, t):
        a = self.goals[i]
        e = self.book.get(a.key)
        ink = inks[i // 12] if e else 6
        R(273, 32, 197, 198, 4)
        R(274, 33, 195, 196, 1)
        R(274, 33, 195, 17, ink - 3)
        T(f"#{i + 1:03}    {groups[i // 12]}", 372, 37, 11, 1, True)
        for y in range(51, 131, 3):
            R(275, y, 193, 1, 2)
        for x in [282, 418]:
            for k in range(4):
                R(x, 87 + k * 4, 42, 2, ink - k)
        s.blit(pg.transform.scale(badge(i if e else -1), (72, 72)), (336, 55))
        if e:
            sparkle(348, 64, t)
            sparkle(399, 101, t + 0.45)
        title = a.title if e else "SEGRETO"
        T(
            title,
            372,
            136,
            73 if e else 9,
            2 if label(title, True, False).get_width() < 192 else 1,
            True,
        )
        if e or self.hint:
            for j, line in enumerate(wrap(a.text, 30)):
                T(line, 372, 159 + j * 11, 11, 1, True)
        else:
            T("IDENTITA NASCOSTA", 372, 163, 9, 1, True)
            T("H  MOSTRA IL REQUISITO", 372, 179, 55, 1, True)
        R(281, 204, 181, 1, 4)
        if e:
            when = "ARCHIVIO" if e["day"] is None else "GIORNO " + str(e["day"])
            T(
                when + ("   /   NUOVO" if not e["read"] else "   /   SBLOCCATO"),
                372,
                212,
                55,
                1,
                True,
            )
        elif self.hint and a.limit > 1:
            R(282, 213, 83, 5, 4)
            R(282, 213, min(83, 83 * a.value // a.limit), 5, 54)
            T(f"{a.value} / {a.limit}", 414, 211, 55, 1, True)
        else:
            T("DA SBLOCCARE", 372, 212, 8, 1, True)


class Notices:
    def __init__(self, g):
        self.seen = set(g.get("awards", {}))
        self.queue = deque()
        self.age = 0
        self.index = {a.key: (i, a.title) for i, a in enumerate(catalog(g))}

    def tick(self, g, dt, visible):
        for key in g.get("awards", {}):
            if key not in self.seen and key in self.index:
                self.seen.add(key)
                self.queue.append(key)
        while self.queue and g["awards"][self.queue[0]]["read"]:
            self.queue.popleft()
            self.age = 0
        if not self.queue or not visible:
            return
        self.age += dt
        i, title = self.index[self.queue[0]]
        x = 238 + int(242 * max(0, 1 - self.age / 0.24, (self.age - 2.95) / 0.25) ** 2)
        y = 26
        R(x, y + 2, 238, 46, 0)
        R(x, y, 238, 45, 71)
        R(x + 1, y + 1, 236, 43, 1)
        R(x + 2, y + 2, 42, 41, inks[i // 12] - 4)
        s.blit(badge(i), (x + 5, y + 4))
        T("LIVREA LEGENDARIA" if i >= 120 else "TROFEO SBLOCCATO", x + 50, y + 5, 72)
        if len(self.queue) > 1:
            T("+" + str(len(self.queue) - 1), x + 206, y + 5, 55)
        T(
            title,
            x + 50,
            y + 17,
            11,
            2 if label(title, True, False).get_width() < 184 else 1,
        )
        T(
            "VETRINA   /   F8" if i >= 120 else groups[i // 12] + "   /   F7",
            x + 50,
            y + 33,
            55,
        )
        sparkle(x + 36, y + 10, self.age)
        R(x, y + 44, int(238 * max(0, 1 - self.age / 3.2)), 1, 11)
        if self.age >= 3.2:
            self.queue.popleft()
            self.age = 0
