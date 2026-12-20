"""Contratti dei Club. La posta viene regolata una volta sola al traguardo."""

from copy import deepcopy
import parco
import random
import club
from modelli import short
from arte import R, T, C, E, L, P, s, sin, cos
from livrea import car
from volti import face


def options(i):
    return (0, 10, 25, 50, 100 if i < 22 else 150, "AUTO")


def refusal(g, i, route, stake):
    if club.locked(g, i):
        return "FINALE BLOCCATA"
    if g["car"]["fuel"] < 1:
        return "SERVE BENZINA   /   P DISTRIBUTORE"
    if not stake:
        return ""
    entry = g.get("club", {}).get(str(i), {})
    if stake == "AUTO":
        if not g["garage"]:
            return "SERVE UN'AUTO DI RISERVA   /   ACQUISTALA NELL'USATO"
        if parco.full(g):
            return "BOX PIENI   /   G RIMESSA   U AMPLIA"
        if entry.get("custody"):
            return ""
        if entry.get("next_title", 0) > g["day"]:
            return "NUOVO LIBRETTO DAL GIORNO %d" % entry["next_title"]
    elif g["cash"] < stake:
        return "CREDITO INSUFFICIENTE"
    if stake == 10:
        return ""
    from motore import torque_at

    def rating(v):
        return torque_at(v, 4200) * 500 / v["mass"] - v["wear"] * (0.1 + route * 0.12)

    gap = rating(g["car"]) - rating(club.vehicle_for(g, i))
    skill = club.stats(i)[route]
    limit = round(76 + skill * 3 - gap * 0.55)
    roll = random.Random(g["seed"] * 901 + g["day"] * 53 + i * 3 + route).randrange(100)
    if roll > limit - 5 * options(i).index(stake):
        return "IL RIVALE RIFIUTA   /   RIDUCI LA POSTA O CAMBIA PISTA"
    return ""


def settle(g, race, win):
    stake = race.stake
    if not stake:
        return
    entry = g["club"][str(race.driver)]
    if stake != "AUTO":
        delta = stake if win else -stake
        g["cash"] += delta
        entry["balance"] = entry.get("balance", 0) + delta
        race.receipt = ("POSTA +$" if win else "POSTA -$") + str(stake)
        return
    stack = entry.setdefault("custody", [])
    name = race.name
    if win:
        # La macchina consegnata porta i danni e il carburante effettivi della corsa.
        trophy = g["rivals"].pop(name)
        trophy["fuel"] = race.ai.v["fuel"]
        stock = entry.pop("spares", [])
        import passaporto

        passaporto.transfer(g, trophy, ("RIVINCITA " if stack else "VINTA DA ") + name)
        parco.acquire(trophy, g, ("RIVINCITA " if stack else "LIBRETTO ") + name)
        g["garage"].append([trophy, stock])
        if stack:
            g["rivals"][name], entry["spares"] = stack.pop()
            race.receipt = "RICONQUISTATA"
        else:
            entry["rebuild"] = entry.get("rebuild", 0) + 1
            entry["next_title"] = g["day"] + 7
            import scuderie

            if scuderie.release(g, race.driver):
                scuderie.log(g, race.driver, trophy, "LIBRETTO PERSO")
            else:
                g["rivals"][name] = club.vehicle_for(g, race.driver)
            race.receipt = "AUTO VINTA"
    else:
        stack.append([g["rivals"][name], entry.get("spares", [])])
        trophy = g["car"]
        import passaporto

        passaporto.transfer(g, trophy, "PERSA CON " + name)
        g["rivals"][name] = trophy
        entry["spares"] = g["stock"]
        g["car"], g["stock"] = g["garage"].pop(0)
        race.receipt = "AUTO CEDUTA"
    race.receipt += "   " + short(trophy) + "   #" + str(trophy["serial"])
    g.setdefault("transfers", []).append(
        [g["day"], name, win, trophy["serial"], trophy["model"], deepcopy(trophy)]
    )


def resale(g, n):
    from motore import value

    return max(50, int(value(g["garage"][n][0]) * 0.58))


def sell(g, n):
    price = resale(g, n)
    import passaporto

    passaporto.transfer(g, g["garage"][n][0], "VENDUTA $%d" % price)
    g["sold"].append(g["garage"].pop(n)[0])
    g["cash"] += price
    import scuderie

    scuderie.advance(g)
    return price


def keyring(x, y, t):
    # Anello cromato e chiave in ottone con denti e riflesso mobile.
    for off, c in [(2, 1), (0, 6)]:
        C(x, y + off, 9, c)
        C(x, y + off, 7, 2)
    for a in range(13):
        R(x + 8 * cos(a * 0.16 + 3.1), y + 8 * sin(a * 0.16 + 3.1), 2, 1, 11)
    u = x + 6
    P(
        65,
        (u, y + 1),
        (u + 6, y - 5),
        (u + 13, y - 4),
        (u + 15, y + 2),
        (u + 10, y + 7),
        (u + 3, y + 7),
    )
    R(u + 11, y, 26, 6, 66)
    R(u + 11, y, 25, 3, 71)
    R(u + 11, y, 24, 1, 75)
    for j in (20, 24, 25, 30, 31, 34):
        R(u + j, y + 3, 1, 2, 2)
    C(u + 7, y, 6, 70)
    C(u + 6, y, 4, 71)
    C(u + 4, y, 2, 2)
    L(x + 6, y - 4, x + 8, y, 10)
    r = int((t * 18) % 38)
    if r < 6:
        L(u + 9 - r, y - 4, u + 9 + r, y - 4, 12)
        L(u + 9, y - 4 - r, u + 9, y - 4 + r, 12)


def contract(g, i, route, n, t, confirm):
    stake = options(i)[n]
    denied = refusal(g, i, route, stake)
    entry = g.get("club", {}).get(str(i), {})
    opponent = club.vehicle_for(g, i)
    s.blit(club.diner(i // 22), (0, 0))
    R(0, 0, 480, 24, 0)
    T("SUNSET" if i < 22 else "STARLITE", 10, 8, 55)
    T(("DRAG 402 M", "COLLINA 805 M", "PASSO 1350 M")[route], 118, 8, 11)
    T("GIORNO %02d" % g["day"], 276, 8, 9)
    T("$%06d" % g["cash"], 398, 8, 25)
    R(0, 24, 480, 1, 55)
    for j in range(30):
        for y in (41, 76):
            R(182 + j * 6, y, 2, 2, 26 if (j + int(7 * t)) % 4 else 36)
    R(0, 25, 134, 79, 1)
    for y in range(60):
        R(6, 27 + y, 122, 1, 224 + y // 4)
    head = face(i, t, -1 if denied else 1)
    s.blit(head, (67 - head.get_width() // 2, 27))
    T(club.drivers[i]["name"], 67, 91, 11, 1, True)
    R(0, 103, 480, 84, 2)
    if i >= 22:
        for j in range(75):
            x = (j * 31 + int(9 * t)) % 480
            R(x, 109 + j * 7 % 54, 2 + j % 11, 1, 5 if j % 2 else 4)
    R(0, 103, 480, 2, 5)
    for j in range(32):
        R((j * 91) % 480, 108 + j * 17 % 61, 2 + j % 7, 1, 3)
    for j, v in enumerate((g["car"], opponent)):
        x = 120 + 240 * j
        E(x - 94, 154, 188, 11, 0)
        car(v, x - 143, 159, t, zoom=0.69, lights=True, brake=(t + j) % 3 < 0.45)
        R(x - 111, 166, 222, 16, 1)
        T(
            ("TU" if not j else "AVV" if not entry.get("custody") else "EX")
            + "  "
            + short(v),
            x - 105,
            170,
            55 if not j else 25,
        )
        T("#%05d" % v["serial"], x + 61, 170, 10)
    R(228, 117, 24, 17, 1)
    T("VS", 240, 122, 11, 1, True)
    R(0, 186, 480, 84, 0)
    if confirm:
        R(10, 189, 460, 58, 87)
        R(13, 192, 454, 52, 90)
        for j in range(28):
            R(16 + j * 16, 194, 8, 1, 86)
            R(16 + j * 16, 241, 8, 1, 86)
        keyring(28, 215 + 2 * sin(t * 4), t)
        T("PINK SLIPS   /   CESSIONE DEL LIBRETTO", 240, 199, 80, 1, True)
        T("SE PERDI O TI RITIRI CEDI AUTO E SCORTE AL RIVALE", 240, 214, 80, 1, True)
        T(
            "GUIDERAI "
            + short(g["garage"][0][0])
            + "   #%05d" % g["garage"][0][0]["serial"],
            240,
            228,
            80,
            1,
            True,
        )
        T("Y   FIRMA E CORRI           ESC   ANNULLA", 240, 254, 25, 1, True)
        return
    for j, m in enumerate(options(i)):
        x = 9 + 77 * j
        R(x, 189, 73, 20, 55 if n == j else 3)
        T(
            "LIBERA" if not j else "LIBRETTO" if j == 5 else "$%d" % m,
            x + 36,
            195,
            0 if j == n else 11,
            1,
            True,
        )
    if stake == "AUTO":
        keyring(25, 228, t)
    if denied:
        T(denied, 258, 225, 40, 1, True)
    else:
        text = (
            (
                "RIVINCITA   /   RIPRENDI LA TUA AUTO"
                if entry.get("custody")
                else "IN PALIO LE DUE AUTO E LE SCORTE"
            )
            if stake == "AUTO"
            else (
                "VITTORIA +$%d   /   SCONFITTA -$%d" % (stake, stake)
                if stake
                else "CORSA SENZA POSTA"
            )
        )
        T(text, 240, 217, 25, 1, True)
        T(
            "PREMIO GARA $%d   /   SALDO SFIDE %+d"
            % (club.reward(g, i, route), entry.get("balance", 0)),
            240,
            233,
            10,
            1,
            True,
        )
    T(
        "SIN / DES POSTA    SU / GIU PISTA    INVIO SCEGLI    ESC CLUB",
        240,
        254,
        55,
        1,
        True,
    )


def receipt(g, race, t, msg):
    win = race.won
    s.blit(club.diner(race.driver // 22), (0, 0))
    club.reaction(race, t)
    R(0, 0, 480, 24, 0)
    T(msg, 10, 8, 25)
    T("CASSA $%d" % g["cash"], 375, 8, 55)
    title = race.stake == "AUTO"
    car(race.ai.v if win and title else race.me.v, 112, 179, t, zoom=1.11, brake=True)
    R(0, 186, 480, 84, 0)
    R(0, 187, 480, 1, 25)
    if title:
        keyring(27, 205 + sin(t * 3), t)
        # Timbro a doppia corona con stella sul documento di passaggio.
        for radius, color in ((19, 0), (18, 70), (16, 66), (14, 72), (13, 68)):
            C(448, 160, radius, color)
        for j in range(12):
            u = j * 0.523599
            R(448 + 15 * cos(u), 160 + 15 * sin(u), 1, 1, 74)
        P(
            74,
            *[
                (
                    448 + int((11 if j % 2 == 0 else 5) * sin(j * 0.62832)),
                    160 - int((11 if j % 2 == 0 else 5) * cos(j * 0.62832)),
                )
                for j in range(10)
            ],
        )
        if int(t * 3) % 6 == 0:
            L(432, 148, 440, 148, 12)
            L(436, 144, 436, 152, 12)
    T(race.receipt, 245, 201, 55 if win else 40, 1, True)
    T(
        "RIVALE "
        + ("%.2f S" % race.ai.done if race.ai.done else "RITIRO")
        + "   /   BONUS $%d   /   CONTATTI %d" % (race.bonus, race.contacts),
        240,
        221,
        11,
        1,
        True,
    )
    T(
        (
            "AUTO NEI BOX   /   G DAL GARAGE"
            if win
            else "RIVINCITA DISPONIBILE CON LO STESSO PILOTA"
        )
        if title
        else "POSTA REGOLATA OLTRE AL PREMIO DI GARA",
        240,
        237,
        9,
        1,
        True,
    )
    T("INVIO CLUB       ESC GARAGE", 240, 254, 55, 1, True)


def signer(row):
    return next(i for i in range(44) if club.code(i) == row[1])


def registry(g, index, t):
    rows = g.get("transfers", [])
    s.fill(1)
    R(0, 0, 480, 24, 0)
    T("PACIFIC MOTORS   /   REGISTRO LIBRETTI", 10, 8, 55)
    T("%03d / %03d" % (index + 1 if rows else 0, len(rows)), 393, 8, 25)
    R(0, 23, 480, 1, 55)
    if not rows:
        keyring(223, 105 + 2 * sin(4 * t), t)
        T("NESSUN PASSAGGIO DI PROPRIETA", 240, 135, 11, 1, True)
        T("NEL CLUB PREMI B E SCEGLI LIBRETTO", 240, 154, 9, 1, True)
        T("ESC  CLUB", 240, 254, 55, 1, True)
        return
    row = rows[-1 - index]
    day, name, won, serial, model, vehicle = row
    i = signer(row)
    owner = club.vehicle_for(g, i)
    R(9, 34, 464, 124, 0)
    R(7, 31, 464, 124, 90)
    for x in range(14, 467, 11):
        R(x, 35, 6, 1, 85)
        R(x, 150, 6, 1, 85)
    for y in range(39, 146, 5):
        R(319, y, 1, 3, 85)
    R(13, 40, 300, 16, 81)
    T(
        "GIORNO %02d   /   " % day
        + ("VINTA" if won else "CEDUTA")
        + "   /   #%05d" % serial,
        20,
        44,
        90,
    )
    for y in range(60):
        R(326, 41 + y, 138, 1, 224 + y // 4)
    head = face(i, t, -1 if won else 1)
    s.blit(head, (395 - head.get_width() // 2, 41))
    T(club.drivers[i]["name"], 395, 107, 80, 1, True)
    T("STARLITE" if i >= 22 else "SUNSET", 395, 123, 83, 1, True)
    T("SERIE %d" % (i // 22 + 1), 395, 137, 80, 1, True)
    E(48, 120, 225, 10, 87)
    car(vehicle, 20, 125, t, zoom=0.85, lights=False)
    T(short(vehicle), 163, 136, 80, 1, True)
    R(9, 164, 462, 33, 3)
    T("ORA IN PISTA   /   " + short(owner) + "   #%05d" % owner["serial"], 18, 169, 11)
    entry = g["club"][str(i)]
    if entry.get("custody"):
        T(
            "RIVINCITA   /   AUTO DA RECUPERARE %d   /   PRIMA #%05d"
            % (len(entry["custody"]), owner["serial"]),
            18,
            184,
            25,
        )
    else:
        T(
            "SFIDE %d   /   VITTORIE %d   /   SALDO POSTE %+d"
            % (entry["runs"], entry["wins"], entry.get("balance", 0)),
            18,
            184,
            9,
        )
    for j in range(max(0, index - 1), min(len(rows), index + 2)):
        record = rows[-1 - j]
        y = 221 + (j - index) * 13
        if j == index:
            R(10, y - 3, 460, 12, 4)
        T(
            "%03d    GIORNO %02d    %-18s   #%05d   %s"
            % (
                j + 1,
                record[0],
                record[1],
                record[3],
                "VINTA" if record[2] else "CEDUTA",
            ),
            19,
            y,
            55 if j == index else 8,
        )
    T("SU / GIU   ATTO     INVIO   VAI AL PILOTA     ESC   CLUB", 240, 254, 55, 1, True)
