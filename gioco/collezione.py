"""Anteprima e tavola comparativa generate dalle stesse funzioni del gioco."""

import subprocess, sys, tempfile, wave, os
from pathlib import Path

os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.argv.append("--foto")
import pacific as p
from audio import Engine
from arte import R, L, T
from livrea import canvas, car
import arte

root = Path(__file__).resolve().parent
sound = Engine()


def atlas():
    sheet = canvas(1600, 15 * 155 + 72)
    sheet.fill(0)
    arte.s = sheet
    try:
        T("OCTANE   /   PACIFIC MOTORS", 24, 23, 55, 2)
        T("1932 - 1969     /     60 PROFILI", 1190, 23, 25, 2)
        for i in range(60):
            x = i % 4 * 400
            y = 65 + i // 4 * 155
            R(x + 6, y, 388, 148, 2)
            R(x + 6, y + 104, 388, 44, 1)
            p.select(i)
            p.demo_car.update(
                color=[0, 4, 2, 1, 3][(i + i // 4) % 5], rim=0, damage=0, wear=0
            )
            car(p.demo_car, x + 57, y + 108, 0.28, zoom=1.15)
            T("%02d" % (i + 1), x + 17, y + 8, 8)
            T(p.full(p.demo_car), x + 200, y + 116, 11, 1, True)
            m = p.models[i]
            T(
                "OCTANE   /   EXTRA"
                if i >= 48
                else "%s    /    LIB2 %03d" % (m["game"].upper(), m["sprite"]),
                x + 200,
                y + 131,
                55,
                1,
                True,
            )
    finally:
        arte.s = p.s
    p.pg.image.save(sheet, str(root.parent / "Atlante.png"))


coastfilm = "--costa" in sys.argv
titlefilm = "--libretto" in sys.argv
nightfilm = "--notte" in sys.argv
benchfilm = "--motori" in sys.argv
bodyfilm = "--carrozzeria" in sys.argv
turnfilm = "--sterzo" in sys.argv
comparefilm = "--confronto" in sys.argv
ridefilm = "--assetto" in sys.argv
gearfilm = "--rapporti" in sys.argv
flatfilm = "--forature" in sys.argv
tyrefilm = "--gomme" in sys.argv
if (
    not turnfilm
    and not comparefilm
    and not ridefilm
    and not gearfilm
    and not flatfilm
    and not tyrefilm
    and not bodyfilm
    and not coastfilm
    and not titlefilm
    and not nightfilm
    and not benchfilm
):
    atlas()
plan = {
    20: "l",
    70: "h",
    97: "v",
    113: "p",
    159: "p",
    173: "h",
    189: "v",
    205: "r",
    220: "c",
    245: "e",
    349: "TAB",
    395: "x",
    455: "x",
    490: "ESCAPE",
    520: 7,
    582: 17,
    650: 32,
    715: 36,
    720: "f",
    743: "f",
    770: "RETURN",
}
photos = {
    48: "mustang",
    142: "aperta",
    304: "ciclo",
    439: "esploso",
    545: "deuce",
    610: "impala",
    683: "shelby",
    745: "stingray",
    986: "pista",
}
if "--novita" in sys.argv:
    plan = {
        8: "n",
        39: "p",
        60: "h",
        95: "p",
        102: "h",
        130: "n",
        148: "f",
        179: "f",
        209: "t",
        247: "n",
        259: "r",
        295: "t",
        327: "t",
        360: "e",
        425: "ESCAPE",
        432: "n",
        453: "f",
        481: "f",
        503: "t",
        537: "t",
        574: "RETURN",
        832: "ESCAPE",
        842: "ESCAPE",
        847: "2",
        863: "RETURN",
        935: "k",
        950: "LEFT",
        991: "DOWN",
        995: "LEFT",
        1040: "DOWN",
        1045: "LEFT",
    }
    photos = {
        23: "belair",
        197: "riviera",
        343: "amx",
        546: "daytona",
        819: "ala",
        977: "scarico",
        1030: "camme",
        1092: "livrea",
    }
    board = canvas(960, 540)
muscle = "--muscle" in sys.argv
if muscle:
    board = canvas(960, 840)
    board.set_colorkey(None)
    p.configure(p.g["car"], 52)
    plan = {n * 66: "j" for n in range(8)}
    plan.update(
        {
            3: "r",
            21: "h",
            45: "h",
            89: "p",
            111: "p",
            161: "t",
            224: "t",
            231: "t",
            294: "v",
            310: "v",
            355: "f",
            375: "f",
            424: "t",
            485: "t",
            495: "t",
            530: "ESCAPE",
            540: "3",
            550: "LEFT",
            575: "RETURN",
            999: "ESCAPE",
            1007: "r",
            1078: "d",
            1093: "UP",
            1104: "UP",
            1133: "UP",
            1168: "UP",
            1195: "RETURN",
            1238: "DOWN",
            1255: "DOWN",
            1272: "DOWN",
            1280: "DOWN",
            1288: "RETURN",
            1330: "ESCAPE",
            1340: "k",
            1344: "DOWN",
            1348: "DOWN",
            1352: "DOWN",
            1356: "DOWN",
            1360: "RIGHT",
            1410: "DOWN",
            1420: "LEFT",
            1470: "DOWN",
            1473: "RIGHT",
            1530: "DOWN",
            1535: "LEFT",
        }
    )
    photos = {
        946: "urto",
        1074: "danno",
        1188: "diagnosi",
        1398: "assetto",
        1455: "frizione",
        1512: "pastiglie",
        1580: "presa",
    }
clubfilm = "--club" in sys.argv
if clubfilm:
    from club import portrait, drivers

    board = canvas(1320, 716)
    board.set_colorkey(None)
    board.fill(0)
    arte.s = board
    for i, entry in enumerate(drivers):
        col = i % 11
        row = i // 11
        x = col * 120 + 60
        y = 59 + row * 153 + (row // 2) * 48
        if not i % 22:
            T(
                "OCTANE   /   "
                + ("SUNSET" if i == 0 else "STARLITE")
                + "   /   SERIE "
                + str(1 + i // 22),
                14,
                y - 39,
                55,
                2,
            )
        R(x - 57, y, 114, 142, 2)
        for k in range(89):
            R(x - 55, y + 2 + k, 110, 1, 224 + k // 6)
        face = portrait(i, 4 if entry["w"] == 24 else 3)
        board.blit(face, (x - face.get_width() // 2, y + 91 - face.get_height()))
        T(entry["name"], x, y + 100, 11, 1, True)
        T("LIB2 %03d" % entry["sprite"], x, y + 121, 25, 1, True)
    arte.s = p.s
    p.pg.image.save(board, str(root.parent / "Piloti.png"))
    from volti import face

    sheet = canvas(1320, 2 * 4 * 180 + 112)
    sheet.fill(0)
    sheet.set_colorkey(None)
    arte.s = sheet
    for series, site in enumerate(["SUNSET", "STARLITE"]):
        start = series * 776
        T("OCTANE   /   " + site + "   /   CLUB", 14, start + 17, 55, 2)
        for j in range(22):
            i = j + 22 * series
            col, row = j % 6, j // 6
            x = col * 220 + 110
            if row == 3:
                x += 110 if col < 3 else 186
            y = start + 53 + row * 180
            w = 128 if j == 21 else 105
            R(x - w, y, 2 * w, 171, 2)
            for k in range(127):
                R(x - w + 2, y + 2 + k, 2 * w - 4, 1, (224 if series else 128) + k // 8)
            sprite = p.pg.transform.scale_by(face(i, 1.0 - i * 0.79), 2)
            sheet.blit(sprite, (x - sprite.get_width() // 2, y + 9))
            T(drivers[i]["name"], x, y + 141, 11, 2, True)
    arte.s = p.s
    p.pg.image.save(sheet, str(root.parent / "Volti.png"))
    plan = {
        15: "r",
        58: "v",
        137: "v",
        88: "RIGHT",
        142: "f",
        191: "c",
        224: "RIGHT",
        245: "RETURN",
        246: "RIGHT",
        292: "v",
        295: "RIGHT",
        331: "v",
        341: "RIGHT",
        389: "RIGHT",
        429: "s",
        440: "RETURN",
        589: "s",
        834: "ESCAPE",
        849: "r",
        919: "d",
        946: "DOWN",
        958: "DOWN",
        969: "DOWN",
        982: "DOWN",
    }
    photos = {
        51: "sunset",
        65: "confronto",
        215: "costa",
        163: "finale",
        365: "starlite",
        586: "contatto",
        721: "duello",
        1020: "fiancata",
    }
if coastfilm:
    plan = {
        3: "p",
        29: "RIGHT",
        43: "DOWN",
        58: "RETURN",
        86: "ESCAPE",
        91: "r",
        118: "c",
        158: "g",
        212: "RETURN",
    }
    photos = {71: "pompa", 141: "costa", 188: "itinerario"}
    stop = 0
    arrived = 0
if titlefilm:
    from copy import deepcopy

    p.g["garage"] = [[deepcopy(p.day(p.g)[2][0]), []]]
    p.g["car"].update(intake=2, cam=2, axle=2, pipes=2, box=4)
    plan = {
        2: "r",
        10: "TAB",
        17: "RIGHT",
        21: "RIGHT",
        25: "RIGHT",
        29: "RIGHT",
        33: "RIGHT",
        37: "RIGHT",
        45: "DOWN",
        69: "b",
        94: "RIGHT",
        108: "RIGHT",
        122: "RIGHT",
        149: "RIGHT",
        212: "RETURN",
        276: "y",
        907: "RETURN",
        918: "t",
        1016: "ESCAPE",
        1024: "ESCAPE",
        1043: "g",
        1075: "RIGHT",
        1129: "RETURN",
    }
    photos = {
        134: "posta",
        181: "libretto",
        249: "firma",
        870: "trofeo",
        970: "registro",
        1103: "vinta",
    }
if nightfilm:
    plan = {8: "h", 86: "RETURN", 111: "TAB", 155: "TAB", 186: "RETURN"}
    photos = {48: "raduno", 135: "iscritti"}
    completed = 0
    end = None
if benchfilm:
    # Seconda Ford e ricambi già in magazzino nella stagione di prova.
    from copy import deepcopy

    other = deepcopy(p.g["car"])
    p.configure(other, 52)
    other["serial"] = 69429
    p.g["garage"] = [[other, []]]
    p.g["stock"] = [[7, 4], [9, 1], [2, 2], [15, 1]]
    p.g["car"]["spares"] = {"9/1": 24, "2/2": 32, "15/1": 13}
    plan = {
        10: "b",
        48: "RIGHT",
        75: "DOWN",
        89: "RIGHT",
        129: "RIGHT",
        148: "DOWN",
        165: "RIGHT",
        178: "DOWN",
        196: "RIGHT",
        220: "x",
        275: "x",
        300: "RETURN",
        345: "y",
        383: "ESCAPE",
        395: "e",
        460: "TAB",
        497: "x",
        550: "ESCAPE",
        562: "b",
        585: "TAB",
        621: "RETURN",
        657: "r",
        700: "y",
        732: "DOWN",
        786: "DOWN",
        825: "DOWN",
        863: "t",
        901: "y",
        945: "UP",
        987: "UP",
        1001: "UP",
        1024: "RETURN",
        1060: "ESCAPE",
    }
    photos = {
        101: "incompatibile",
        209: "motori",
        261: "bancov8",
        482: "gruppo429",
        651: "scortemotori",
        757: "scortecambio",
        812: "scorteradiatore",
        886: "trasferisci",
    }
if bodyfilm:
    plan = {
        21: "c",
        53: "RIGHT",
        83: "DOWN",
        94: "RIGHT",
        123: "DOWN",
        135: "RIGHT",
        166: "DOWN",
        179: "RIGHT",
        213: "DOWN",
        225: "RIGHT",
        267: "TAB",
        303: "TAB",
        339: "RETURN",
        369: "y",
        413: "ESCAPE",
        458: "l",
        477: "v",
        518: "p",
        557: "p",
        582: "v",
    }
    for at, index in [(620, 7), (850, 52)]:
        for j, key in [
            (0, index),
            (18, "z"),
            (42, "RIGHT"),
            (58, "UP"),
            (68, "LEFT"),
            (89, "UP"),
            (100, "LEFT"),
            (130, "RETURN"),
            (140, "y"),
            (160, "ESCAPE"),
            (188, "h"),
        ]:
            plan[at + j] = key
        plan[at + 217] = "h"
    photos = {
        259: "carrozzeria",
        295: "prima",
        410: "kustom",
        746: "deuce",
        977: "mach",
    }
if tyrefilm:
    plan = {
        23: "w",
        88: "RIGHT",
        124: "DOWN",
        138: "DOWN",
        151: "LEFT",
        165: "LEFT",
        185: "DOWN",
        198: "RIGHT",
        602: "RETURN",
        633: "y",
        687: "ESCAPE",
        728: "w",
        748: "RIGHT",
        799: "DOWN",
        814: "DOWN",
        830: "LEFT",
        848: "DOWN",
        888: "RIGHT",
        1042: "ESCAPE",
    }
    photos = {294: "gommista", 477: "frenata", 866: "slick"}
if flatfilm:
    plan = {
        16: "1",
        29: "DOWN",
        37: "DOWN",
        45: "DOWN",
        53: "DOWN",
        77: "LEFT",
        112: "LEFT",
        152: "LEFT",
        192: "LEFT",
        232: "LEFT",
        272: "LEFT",
        304: "RETURN",
        330: "ESCAPE",
        345: "l",
        363: "r",
        407: "w",
        454: "q",
        481: "DOWN",
        501: "RIGHT",
        532: "f",
        597: "ESCAPE",
        700: "q",
        738: "RETURN",
        765: "y",
        826: "TAB",
        850: "RETURN",
        872: "y",
        930: "ESCAPE",
        983: "ESCAPE",
        1018: "h",
    }
    photos = {100: "cerchi", 568: "foratura", 680: "calo", 786: "riparata"}
if gearfilm:
    plan = {
        15: "i",
        63: "x",
        115: "DOWN",
        130: "RIGHT",
        172: "DOWN",
        197: "RIGHT",
        210: "RIGHT",
        237: "DOWN",
        263: "RIGHT",
        292: "DOWN",
        322: "RIGHT",
        362: "DOWN",
        410: "f",
        509: "f",
        552: "RETURN",
        585: "y",
        638: "ESCAPE",
        668: "l",
        692: "i",
        720: "LEFT",
        748: "DOWN",
        768: "RIGHT",
        810: "DOWN",
        840: "DOWN",
        867: "LEFT",
        901: "RETURN",
        927: "y",
        975: "ESCAPE",
        1001: "RETURN",
    }
    photos = {
        95: "marce_dos",
        345: "rapporti",
        475: "cambio_bagnato",
        892: "universale",
    }
if ridefilm:
    plan = {
        4: "o",
        96: "x",
        190: "x",
        280: "x",
        303: "RIGHT",
        314: "RIGHT",
        325: "RIGHT",
        370: "f",
        455: "x",
        540: "f",
        625: "DOWN",
        640: "RIGHT",
        662: "RETURN",
        698: "y",
        735: "ESCAPE",
        760: "l",
        790: "RETURN",
    }
    photos = {
        115: "assetto",
        344: "tamponi",
        489: "pave",
        578: "rollio",
        1080: "telaio",
    }
if comparefilm:
    plan = {
        16: "1",
        46: "DOWN",
        67: "RIGHT",
        84: "RIGHT",
        114: "F3",
        218: "f",
        324: "ESCAPE",
        345: "ESCAPE",
        369: "r",
        442: "F3",
        555: "x",
        642: "f",
        744: "ESCAPE",
        770: "RETURN",
    }
    photos = {
        34: "ponte_confronto",
        165: "compressore",
        276: "compressore_pioggia",
        417: "pilota_club",
        489: "confronto_auto",
        612: "tecnica",
        689: "tecnica_pioggia",
        1044: "duello_tecnica",
    }
if turnfilm:
    plan = {
        3: "l",
        8: "F4",
        67: "b",
        59: "d",
        196: "d",
        204: "ESCAPE",
        209: 54,
        215: "t",
        224: "F4",
        282: "b",
        380: "ESCAPE",
        388: 51,
        400: "F4",
        505: "ESCAPE",
        511: 29,
        518: "t",
        525: "RETURN",
    }
    photos = {
        51: "tre_quarti",
        70: "urto_pedana",
        148: "urto_sinistra",
        1365: "sterzo_costa",
        269: "sterzo_muscle",
        449: "sterzo_daytona",
        836: "sterzo_passo",
        1010: "curva_passo",
    }
with tempfile.TemporaryDirectory(dir=root) as d:
    silent = d + "/raw.mp4"
    audio = d + "/sound.wav"
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "480x270",
        "-r",
        "30",
        "-i",
        "-",
        "-vf",
        "scale=1440:810:flags=neighbor",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "15",
        "-pix_fmt",
        "yuv420p",
        silent,
    ]
    with (
        wave.open(audio, "wb") as wav,
        subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe,
    ):
        wav.setparams((2, 2, 44100, 0, "NONE", ""))
        for f in range(
            4000
            if nightfilm
            else 7500
            if coastfilm
            else 1590
            if muscle
            else 1215
            if titlefilm
            else 1500
            if turnfilm
            else 1100
        ):
            if turnfilm and f == 1100:
                p.select(51)
                p.g["car"] = p.demo_car
                p.trip = p.viaggio.Trip(p.g, 0, 0, False)
                p.mode = "trip"
                p.paused = False
            if nightfilm and f == end:
                break
            if f in plan:
                action = plan[f]
                if isinstance(action, int):
                    p.select(action)
                else:
                    p.event(getattr(p.pg, "K_" + action))
            if coastfilm and p.mode == "trip" and p.trip.result:
                if not stop:
                    stop = f + 43
                    arrived += 1
                if f == stop:
                    if arrived == 3:
                        break
                    for key in ["RETURN", "c", "g", "RIGHT"]:
                        p.event(getattr(p.pg, "K_" + key))
                    plan[f + 45] = "RETURN"
                    stop = 0
            for _ in range(4):
                p.t += 1 / 120
                driving = p.mode == "race" and p.race.time >= 0
                if nightfilm:
                    driving = p.mode == "race" and p.race.time >= p.race.delay
                    brake = False
                    p.step(1 / 120, driving, False)
                    continue
                if coastfilm or (turnfilm and p.mode == "trip"):
                    driving = p.mode == "trip" and not p.trip.result
                    gas = brake = False
                    if driving:
                        a = p.trip.me
                        target = (
                            p.trip.limit / 3.6 - 1
                            if any(0 < z - a.x < 145 for z in p.trip.gates)
                            else 32
                        )
                        gas = a.speed < target
                        brake = a.speed > target + 0.5
                    p.step(1 / 120, gas, brake)
                    continue
                if muscle and driving and p.race.assist and p.race.me.x >= 150:
                    p.event(p.pg.K_s)
                brake = (
                    driving and not titlefilm and not muscle and p.race.me.speed > 36
                )
                p.step(
                    1 / 120, driving, brake, -1 if clubfilm and 530 <= f < 587 else 0
                )
            if nightfilm and p.mode == "night" and p.g.get("night"):
                n = p.g["night"]
                if len(n["log"]) > completed:
                    completed = len(n["log"])
                    if n.get("closed"):
                        photos[f + 40] = "podio"
                        plan[f + 82] = "TAB"
                        photos[f + 115] = "cronometro"
                        end = f + 173
                    else:
                        plan[f + 73] = "RETURN"
                        if completed == 1:
                            for offset in (17, 26, 35):
                                plan[f + offset] = "RIGHT"
                            photos[f + 50] = "handicap"
            if nightfilm and p.mode == "race":
                r = p.race
                if r.stage == 3 and abs(r.time + 1) < 0.01:
                    photos[f] = "semaforo"
                if r.stage == 4 and abs(r.time - 12) < 0.02:
                    photos[f] = "notturna"
                if 1.3 < r.time < 12.5 and r.stage != 4:
                    continue
            if coastfilm and driving:
                q = p.trip
                x = q.me.x
                if not (
                    x < 110 or q.length - x < 104 or (q.kind == 2 and 460 < x < 640)
                ):
                    continue
                if (q.kind != 2 and 82 < x < 83.2) or (q.kind == 2 and 566 < x < 567.2):
                    photos[f] = ("litoranea", "passo_alto", "acquedotto")[q.kind]
            p.draw()
            if clubfilm and f == 601:
                assert p.race.contacts
            if muscle and f < 528 and f % 66 == 17:
                n = f // 66
                board.blit(p.s, (n % 2 * 480, n // 2 * 210), (0, 0, 480, 210))
                if n == 7:
                    p.pg.image.save(board, str(root.parent / "Muscle.png"))
            if muscle and f == 1074:
                assert p.g["car"]["nose"] > 0
            if muscle and f == 1331:
                assert not p.usura.charge(p.g["car"], 0)
            if f in photos:
                p.pg.image.save(p.s, str(root / (photos[f] + ".png")))
                if "--novita" in sys.argv and f in (23, 197, 343, 546):
                    n = [23, 197, 343, 546].index(f)
                    board.blit(p.s, (n % 2 * 480, n // 2 * 270))
                    if n == 3:
                        board.set_colorkey(None)
                        p.pg.image.save(board, str(root.parent / "Novita.png"))
            pipe.stdin.write(p.pg.image.tobytes(p.s, "RGB"))
            actor = p.trip if p.mode == "trip" else p.race
            sound.scene(actor if driving else None, p.g["car"])
            if gearfilm and p.mode == "ratios":
                wav.writeframes(sound.samples(*p.transmission["sound"], 1470))
                continue
            if (tyrefilm or flatfilm) and p.mode == "tyres" and "sound" in p.tyre_state:
                wav.writeframes(sound.samples(*p.tyre_state["sound"], 1470))
                continue
            wav.writeframes(
                sound.samples(
                    actor.me.rpm if driving else 0,
                    gas if p.mode == "trip" else driving and not brake,
                    actor.me.speed if driving else 0,
                    1470,
                )
            )
    if benchfilm:
        assert (
            p.mode == "home"
            and p.g["car"]["unit"]["e"] == 2
            and [2, 2] in p.g["garage"][0][1]
        )
    if nightfilm:
        assert completed == 5 and p.g["night"]["place"] == 1
    if titlefilm:
        assert (
            p.mode == "home"
            and p.race.won
            and p.g["car"]["serial"] == p.race.ai.v["serial"]
        )
    if coastfilm:
        assert arrived == 3
    assert pipe.returncode == 0
    subprocess.run(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-y",
            "-i",
            silent,
            "-i",
            audio,
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-movflags",
            "+faststart",
            str(
                root.parent
                / (
                    "Octane-Sterzo.mp4"
                    if turnfilm
                    else "Octane-Confronto.mp4"
                    if comparefilm
                    else "Octane-Assetto.mp4"
                    if ridefilm
                    else "Octane-Rapporti.mp4"
                    if gearfilm
                    else "Octane-Forature.mp4"
                    if flatfilm
                    else "Octane-Gomme.mp4"
                    if tyrefilm
                    else "Octane-Carrozzeria.mp4"
                    if bodyfilm
                    else "Octane-Motori.mp4"
                    if benchfilm
                    else "Octane-Grudge.mp4"
                    if nightfilm
                    else "Octane-Libretto.mp4"
                    if titlefilm
                    else "Octane-Costa.mp4"
                    if coastfilm
                    else "Octane-Club.mp4"
                    if clubfilm
                    else "Octane-Muscle.mp4"
                    if muscle
                    else "Octane-Novita.mp4"
                    if "--novita" in sys.argv
                    else "Octane-Collezione.mp4"
                )
            ),
        ],
        check=True,
    )
