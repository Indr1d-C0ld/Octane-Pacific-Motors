"""Tribune, tabelloni, semafori e sala iscrizioni del dragstrip."""

from math import sin, tanh
from arte import R, T, C, L, s
from livrea import car
from volti import face
from modelli import short
import notte as nt


def stadium(x, t):
    s.fill(0)
    for y in range(24, 105):
        R(0, y, 480, 1, 224 + min(15, (y - 24) // 4) if y < 75 else 17)
    for i in range(54):
        R(
            (i * 97 - int(x * 0.12)) % 480,
            24 + i * 29 % 48,
            1,
            1,
            10 if (i + int(t * 4)) % 6 == 0 else 6,
        )
    C(378, 52, 16, 10)
    C(371, 48, 15, 2)
    for i in range(42):
        u = (i * 13 - int(x * 0.35)) % 546 - 23
        y = 82 - i * 17 % 22
        R(u, y, 14, 28, 2)
        for j in range(5):
            R(
                u + 2 + 4 * (j % 3),
                y + 3 + j // 3 * 5,
                2,
                2,
                23 if (i + j * 3) % 7 == 1 else 5,
            )
    for i in range(4):
        u = int((i * 163 - x * 1.1 + 32) % 652) - 15
        for z in range(5):
            y = 45 + z * 9
            L(u, y, u + 7, y + 9, 6)
            L(u + 7, y, u, y + 9, 5)
        R(u, 46, 1, 44, 7)
        R(u + 7, 46, 1, 44, 7)
        R(u - 12, 36, 32, 12, 1)
        for k in range(12):
            q = u - 9 + (k % 6) * 5
            v = 39 + k // 6 * 5
            C(q, v, 3, 7)
            R(q - 1, v - 1, 3, 3, 11)
        if int(t * 4 + i) % 4 == 0:
            L(u - 9, 33, u - 9, 47, 12)
            L(u - 15, 39, u - 2, 39, 12)
    for i in range(4):
        u = int((i * 157 - x * 3) % 628) - 130
        R(u, 68, 142, 40, 1)
        R(u, 67, 142, 2, 6)
        for j in range(3):
            y = 79 + j * 9
            R(u, y, 142, 2, 5)
            for k in range(23):
                w = u + k * 6 + 2
                if not -5 < w < 480:
                    continue
                z = (k * 97 + j * 23 + i * 19 + j * k * 5) ** 2 % 997
                if z % 11 == 1:
                    continue
                h = y - 3 - z % 3 - int(1.5 * sin(t * 5 + z))
                R(
                    w,
                    h,
                    4,
                    y - h,
                    (20, 4, 50, 6, 36, 17, 3, 7, 23, 82, 9, 38, 53)[z % 13],
                )
                R(w + 1, h - 3, 2, 3, 67 + z % 4)
                R(w, h - 3, 3, 1, 1)
                if z % 6 == 2:
                    L(w + 3, h, w + 5, h - 3 + int(2 * sin(t * 9)), 69)
                if (int(t * 14) + z) % 179 == 0:
                    L(w - 4, h, w + 4, h, 12)
                    L(w, h - 4, w, h + 4, 12)
        R(u + 7, 50, 1, 18, 8)
        for z in range(17):
            h = 50 + int(2 * sin(z * 0.35 - t * 8))
            R(u + 8 + z, h, 1, 8, 11 if (z // 4) % 2 else 1)
            R(u + 8 + z, h + 4, 1, 4, 1 if (z // 4) % 2 else 11)
    R(0, 100, 480, 96, 2)
    for j in range(12):
        u = int((j * 50 - 17 * x) % 600) - 55
        R(u, 100, 49, 10, 5)
        R(u, 100, 49, 1, 9)
        R(u, 103, 24, 5, 36)
        R(u + 24, 103, 25, 5, 11)
        R(u, 148, 34, 2, 9)
        R(u, 191, 50, 1, 25)
    for i in range(136):
        u = int((i * 73 - 17 * x) % 515) - 18
        y = 112 + i * 43 % 78
        R(u, y, 2 + i % 13, 1, 3 if i % 2 else 4)
    for y in (139, 176):
        R(0, y, 480, 2, 1)
        R(0, y + 5, 480, 1, 1)
    for y in range(110, 191, 4):
        u = 130 + 17 * (402 - x)
        R(u, y, 8, 4, 11)
        R(u + (y // 4 % 2) * 4, y, 4, 4, 0)


def banner(t):
    R(113, 28, 254, 45, 0)
    R(115, 30, 250, 41, 84)
    R(117, 32, 246, 37, 1)
    for x in range(120, 363, 6):
        for y in (34, 65):
            R(x, y, 2, 2, 27 if (x // 6 + int(t * 9)) % 5 else 36)
    T("GRUDGE NIGHT", 241, 43, 84, 2, True)
    T("GRUDGE NIGHT", 240, 41, 89, 2, True)
    for x in (132, 328):
        for j in range(4):
            for k in range(3):
                R(
                    x + 5 * j,
                    42 + k * 5 + int(sin(t * 6 + j)),
                    5,
                    5,
                    11 if (j + k) % 2 else 3,
                )


def header(g, caption):
    R(0, 0, 480, 24, 0)
    T(caption, 9, 8, 55)
    T("GIORNO %02d" % g["day"], 260, 8, 9)
    T("$%06d" % g["cash"], 392, 8, 25)
    R(0, 23, 480, 1, 55)


def board(g, t, auto, leave):
    n = g.get("night")
    stadium(0, t)
    if not n:
        header(g, "PACIFIC DRAGSTRIP   /   402 M")
        banner(t)
        R(0, 110, 480, 160, 1)
        for k, i in enumerate(nt.roster(g)):
            f = face(i, t)
            x = 4 + k * 53
            s.set_clip((x, 112, 48, 51))
            s.blit(f, (x + 24 - f.get_width() // 2, 108))
            s.set_clip(None)
            R(x, 163, 48, 2, 55 if i < 22 else 87)
        T("10 PILOTI   /   QUALIFICA E 4 TURNI   /   QUOTA $30", 240, 175, 25, 1, True)
        T("PREMI   1  $150       2  $100       3  $50", 240, 193, 11, 1, True)
        T("VERDI SFALSATI   /   NON SCENDERE SOTTO IL TUO TEMPO", 240, 212, 9, 1, True)
        wins = sum(z[2] == 1 for z in g.get("night_history", []))
        T(
            "VITTORIE %d    /    BENZINA %.2f L" % (wins, g["car"]["fuel"]),
            240,
            230,
            55,
            1,
            True,
        )
        help = (
            "CREDITO INSUFFICIENTE"
            if g["cash"] < 30
            else "SERVE ALMENO 1 L"
            if g["car"]["fuel"] < 1
            else "INVIO PAGA E ISCRIVITI"
        )
        T(help + "    P BENZINA    ESC GARAGE", 240, 253, 25, 1, True)
        return
    if n.get("closed"):
        header(g, "GRUDGE NIGHT   /   CLASSIFICA")
        banner(t)
        R(0, 108, 480, 162, 1)
        for k, j in enumerate(n["podium"]):
            x = 60 + k * 120
            if j:
                f = face(n["drivers"][j], t, 2 if not k else 0)
                s.blit(f, (x - f.get_width() // 2, 110))
            else:
                car(g["car"], x - 143, 159, t, zoom=0.4)
            T("%d  %s" % (k + 1, nt.label(n, j)), x, 176, 25 if not k else 11, 1, True)
            T("$%d" % (nt.prizes[k] if j else n["reward"]), x, 190, 9, 1, True)
        result = n.get("out") or (
            "POSIZIONE %d" % n["place"] if n["place"] else "ELIMINATO"
        )
        T(result + "    /    PREMIO $%d" % n["reward"], 240, 211, 55, 1, True)
        lastline(n)
        T("TAB   TEMPI      INVIO   TORNA IN GARAGE", 240, 254, 25, 1, True)
        return
    j = nt.opponent(n)
    header(g, "GRUDGE NIGHT   /   " + nt.title(n))
    if not j:
        banner(t)
    else:
        f = face(n["drivers"][j], t)
        R(4, 28, 124, 69, 1)
        s.blit(f, (66 - f.get_width() // 2, 32))
        R(128, 28, 215, 42, 1)
        T(nt.label(n, j), 137, 34, 25, 2)
        T(short(n["cars"][j]), 137, 56, 11)
    car(g["car"], -23, 157, t, zoom=0.74)
    if j:
        car(n["cars"][j], 217, 157, t, zoom=0.74)
    else:
        R(250, 119, 216, 34, 1)
        T("PROVA IN SOLITARIA", 358, 126, 25, 1, True)
        T("TEMPO MAX 30 S", 358, 141, 11, 1, True)
    R(0, 162, 480, 108, 1)
    if j:
        T("TU  < " + nt.seconds(nt.dial(n, 0)) + " S >", 13, 170, 55)
        T("RIVALE   " + nt.seconds(nt.dial(n, j)) + " S", 319, 170, 25)
        diff = (nt.dial(n, j) - nt.dial(n, 0)) / 100
        T(
            "VIA INSIEME"
            if not diff
            else ("PARTI DOPO" if diff > 0 else "PARTI PRIMA") + " %.2f S" % abs(diff),
            240,
            188,
            11,
            1,
            True,
        )
        T(
            "SIN / DES  LIMITE DI 0.05 S    /    NON SCENDERE SOTTO",
            240,
            204,
            9,
            1,
            True,
        )
        lastline(n)
    else:
        T("PARTI AL VERDE E PERCORRI I 402 M", 240, 171, 55, 1, True)
        T("IL TUO LIMITE SARA IL TEMPO DI PROVA MENO 0.15 S", 240, 189, 11, 1, True)
        T("FALSA PARTENZA O TEMPO SCADUTO   /   ELIMINAZIONE", 240, 207, 25, 1, True)
        T("SEI ISCRITTO    /    SALVATAGGIO DOPO OGNI MANCHE", 240, 228, 9, 1, True)
    T(
        "R ABBANDONA EVENTO    ESC ANNULLA"
        if leave
        else "INVIO CORRI   A CAMBIO "
        + ("AUTO" if auto else "MANUALE")
        + "   TAB TEMPI   P BENZINA   ESC RITIRO",
        240,
        253,
        40 if leave else 55,
        1,
        True,
    )


def lastline(n):
    if not n["log"]:
        return
    a = n["log"][-1]

    def delta(k, limit):
        return "%+.2f" % ((a[k] - a[limit]) / 100) if a[k] is not None else "--"

    timing = (
        ("TU " + delta("et", "limit") + "    AVV " + delta("opponent", "other"))
        if a["driver"]
        else "PROVA " + nt.seconds(a["et"])
    )
    T(
        ("OK" if a["won"] else "KO") + "   " + a["reason"] + "   /   " + timing,
        240,
        230,
        25 if a["won"] else 40,
        1,
        True,
    )


def track(r, t, runner):
    a, b = r.me, r.ai
    stadium(a.x, t)
    for i in range(3):
        q = int((i * 251 - 17 * a.x) % 753) - 37
        for k in range(15):
            R(
                q + (k * 29) % 27 - 13,
                114 + (k * 17) % 76,
                7 + k % 19,
                1,
                6 if r.wet else 4,
            )
    if r.j:
        runner(b, 132 + 242 * tanh((b.x - a.x) / 46), 144, 157)
    runner(a, 132, 183, 196)
    R(0, 0, 480, 24, 0)
    T("TU   " + (nt.seconds(r.limit) if r.j else "PROVA"), 9, 8, 55)
    T("402 M   /   " + ("GRUDGE NIGHT" if r.j else "QUALIFICA"), 240, 8, 9, 1, True)
    if r.j:
        T(r.name + "  " + nt.seconds(r.other), 354, 8, 25)
    if r.time < max(r.delay, r.theirs) + 0.6:
        R(198, 29, 84, 69, 0)
        R(199, 30, 82, 67, 3)
        for x, start, player in [(220, r.delay, True), (260, r.theirs, False)]:
            if not r.j and not player:
                continue
            u = r.time - start
            T("TU" if player else "AVV", x, 34, 55 if player else 25, 1, True)
            for k in range(4):
                active = u >= (-1.5 + 0.5 * k) and (k == 3 or u < -1 + 0.5 * k)
                for side in (-6, 6):
                    y = 50 + 12 * k
                    C(x + side, y, 6, 0)
                    C(
                        x + side,
                        y,
                        5,
                        (26 if k < 3 else 55) if active else (65 if k < 3 else 48),
                    )
                    if active:
                        C(x + side - 1, y - 1, 2, 12)
    elapsed = a.done if a.done is not None else r.time - r.delay
    R(7, 31, 135, 31, 0)
    T("ATTENDI" if elapsed < 0 else "TEMPO", 13, 36, 9)
    T("%.2f S" % abs(elapsed), 13, 48, 11)
    T("%03d M" % min(402, a.x), 86, 48, 55)
    if 0 <= elapsed < 0.55 and not r.false_start:
        R(7, 64, 135, 17, 55)
        T("VIA", 75, 69, 1, 1, True)
    if r.false_start:
        R(150, 77, 180, 18, 0)
        T("FALSA PARTENZA", 240, 82, 40, 1, True)
    elif a.speed > 10 and r.j:
        projection = elapsed + (402 - a.x) / a.speed
        R(310, 31, 163, 31, 0)
        T("STIMA A VELOCITA FISSA", 318, 36, 9)
        T(
            "%.2f S    %+.2f" % (projection, projection - r.limit / 100),
            318,
            48,
            40 if projection < r.limit / 100 else 55,
        )


def scores(g, t):
    n = g["night"]
    s.fill(1)
    header(g, "GRUDGE NIGHT   /   CRONOMETRAGGIO")
    T("TURNO", 12, 34, 8)
    T("PILOTA", 112, 34, 8)
    T("TEMPO", 245, 34, 8)
    T("LIMITE", 319, 34, 8)
    T("SCARTO", 400, 34, 8)
    for k, a in enumerate(n["log"]):
        y = 49 + 38 * k
        R(8, y, 464, 35, 2 if k % 2 else 3)
        T(a["round"], 14, y + 5, 9)
        T("OK" if a["won"] else "KO", 14, y + 21, 55 if a["won"] else 40)
        for j, (et, dial) in enumerate(
            [(a["et"], a["limit"]), (a["opponent"], a["other"])]
        ):
            if j and not a["driver"]:
                continue
            u = y + 5 + j * 16
            T(nt.label(n, a["driver"]) if j else "TU", 112, u, 25 if j else 55)
            T(nt.seconds(et), 245, u, 11)
            if dial:
                T(nt.seconds(dial), 319, u, 9)
                if et is not None:
                    T("%+.2f" % ((et - dial) / 100), 400, u, 40 if et < dial else 11)
    if not n["log"]:
        T("ISCRITTI   /   402 M", 240, 72, 25, 1, True)
        for j in range(10):
            x = 22 + 228 * (j // 5)
            y = 98 + (j % 5) * 24
            T("%02d" % (j + 1), x, y, 9)
            T(nt.label(n, j), x + 27, y, 55 if not j else 11)
            T(nt.seconds(n["times"][j]) if j else "PROVA", x + 144, y, 25)
    T("TAB / ESC   TORNA ALLA PISTA", 240, 253, 55, 1, True)
