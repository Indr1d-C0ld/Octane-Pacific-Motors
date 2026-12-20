import paddock, raduno, sosta
import scuderie
import cortile
import registro, passaporto
import vetrina
import bacheca, traguardi
import parco, rimessa
import confronto, ispezione, acustica, ambiente
from arte import *
from motore import *
import sys
import assetto, carrozzeria, gommista, trasmissione
import notte, pista, magazzino, banco
from riviera import view, dyno
from audio import Engine
from modelli import models, mid, full, short, configure
from livrea import car
from copy import deepcopy
import posta, viaggio, litorale, costa, club, dettagli, salone, sezione, preparazione

gallery = dict(
    door=0,
    ajar=False,
    hood=0,
    window=0,
    lights=True,
    beam=1.0,
    spin=0,
    brake=False,
    open=False,
    down=False,
    rollers=False,
)
bench_state = dict(outside=False, spread=False, exploded=0, stop=False, rpm=36, turn=0)
exhibit = 0
demo_car = {}
practice = False
practice_return = "gallery"
collection = rimessa.start()
previous = "home"


def select(n):
    global exhibit, demo_car
    exhibit = n % len(models)
    demo_car = vehicle(random.Random(653 + exhibit), exhibit % 3)
    demo_car.update(model=exhibit, color=exhibit % 5, damage=0, wear=0, rim=0)
    configure(demo_car, exhibit)
    if exhibit == mid(g["car"]):
        demo_car = deepcopy(g["car"])


preview = "--foto" in sys.argv
g = fresh(71) if preview or not savefile.exists() else json.loads(savefile.read_text())
if not preview and not savefile.exists():
    g = fresh(random.randrange(100000))
migrate(g)
bg = garage()
coast()
sky = s.copy()
mode = "night" if g.get("night") else "home"
shelf = None
soundcheck = None
night_times = False
leave_night = False
idx = part = choice = 0
race = None
auto = True
msg = ""
lasting = 0
paused = False
rebate = 50
destination = 0
driver = 22 * g.get("venue", 0)
trip = None
route_choice = grade = amount = 0
pump_message = ""
return_mode = "home"
register_index = 0
stake_index = 0
signing = False
club_route = 2
tabs = ["OFFICINA", "USATO", "GARE", "DIARIO"]


def note(st):
    global msg, lasting
    msg = st
    lasting = t + 2


def home():
    global mode
    mode = "home"


def event(k):
    global \
        idx, \
        mode, \
        choice, \
        part, \
        race, \
        auto, \
        paused, \
        rebate, \
        trip, \
        route_choice, \
        grade, \
        amount, \
        pump_message, \
        return_mode
    global shelf, soundcheck
    global leave_night, night_times
    global stake_index, signing, register_index
    global \
        practice, \
        previous, \
        diagnostic, \
        driver, \
        club_route, \
        destination, \
        practice_return, \
        collection
    v = g["car"]
    if mode in ("diagnosis", "club_car") and k == pg.K_a:
        if soundcheck:
            soundcheck = None
        else:
            car = (
                club.vehicle_for(g, driver)
                if mode == "club_car"
                else parco.entry(g, choice)[0]
                if previous == "boxes"
                else day(dict(g, rivals=g["rivals"].copy()))[2][choice]
                if previous == "market"
                else v
            )
            soundcheck = ambiente.Check(car)
        return
    if mode in ("diagnosis", "club_car") and k not in (
        pg.K_UP,
        pg.K_DOWN,
        pg.K_LEFT,
        pg.K_RIGHT,
    ):
        soundcheck = None
    d = int(k == pg.K_RIGHT) - int(k == pg.K_LEFT)
    dy = int(k == pg.K_DOWN) - int(k == pg.K_UP)
    ok = k in (pg.K_RETURN, pg.K_SPACE)
    global stand, album, cabinet, folder, yard, desk, lot_walk
    global pit
    if mode == "pit":
        wear_before = v["wear"]
        action = pit.event(g, k, d, dy, ok)
        # Conserva il consumo accumulato dalla partenza anche dopo la sostituzione.
        trip.tyres += v["wear"] - wear_before
        if action == "exit":
            mode = "trip"
            paused = False
        elif action == "pump":
            mode = "pump"
            return_mode = "pit"
            pump_message = ""
        elif action == "save" and not preview:
            save(g)
        return
    if mode == "lot":
        result = lot_walk.event(g, k, d, dy, ok)
        if result == "exit":
            mode = "club"
        if result == "save" and not preview:
            save(g)
        if result == "club":
            driver, club_route = lot_walk.driver, lot_walk.route
            mode = "club"
        if result in ("sale", "social", "shop"):
            desk = paddock.Desk(g, "lot", lot_walk.driver)
            if result == "sale":
                desk.page = 2
                desk.row = g["club_sales"].index(lot_walk.sale)
            if result == "social":
                desk.page = 3
            mode = "teams"
        return
    if k == pg.K_r and (mode == "club" or mode == "trip" and trip.result == "ARRIVO"):
        focus = trip.contact[0] if mode == "trip" and trip.contact else driver
        lot_walk = raduno.Lot(g, focus, day(dict(g, rivals={}))[3] == "PIOGGIA")
        mode = "lot"
        paused = False
        return
    if mode == "teams":
        action = desk.event(g, k, d, dy, ok)
        if action == "exit":
            mode = desk.origin
            if mode == "lot":
                lot_walk.refresh(g)
        elif action == "club":
            driver = desk.i
            if desk.route is not None:
                club_route = desk.route
            mode = "club"
        elif action == "save" and not preview:
            save(g)
        return
    if k == pg.K_F1 and (
        mode in ("home", "club", "market", "book")
        or (mode == "yard" and not yard.pending)
    ):
        selected = driver
        focus = False
        if mode == "yard":
            lot = yard.board["lots"][yard.lot]
            selected = (
                lot["leader"]
                if lot["leader"] not in (None, -1)
                else lot["bidders"][0]["id"]
            )
            focus = lot["closed"]
        elif mode != "club":
            if g.get("watch"):
                selected = g["watch"][0]
            elif g.get("bulletin"):
                selected = g["bulletin"][0][1]
        desk = paddock.Desk(g, mode, selected, focus)
        if mode == "market":
            desk.page = 2
        mode = "teams"
        return
    if mode == "yard":
        action = yard.handle(g, k, d, dy, ok, t)
        if action == "exit":
            mode = yard.origin
        elif action == "save" and not preview:
            save(g)
        return
    if k == pg.K_F10 and mode in ("home", "market", "boxes"):
        yard = cortile.Yard(g, mode)
        mode = "yard"
        return
    if mode == "passport":
        action = folder.handle(g, k, d, dy, ok)
        if action == "exit":
            mode = folder.origin
            if mode == "market":
                choice = folder.slot
        elif action == "save" and not preview:
            save(g)
        return
    if k == pg.K_F9 and mode in ("boxes", "market", "home"):
        folder = registro.Folder(g, mode, choice)
        mode = "passport"
        return
    if mode == "cabinet":
        action = cabinet.handle(k, d, dy, ok)
        if action == "exit":
            mode = cabinet.origin
        elif action == "save" and not preview:
            save(g)
        return
    if k == pg.K_F8 and mode in ("home", "boxes", "awards"):
        origin = album.origin if mode == "awards" else mode
        focus = None
        if mode == "awards" and album.ids and album.ids[album.pos] >= 120:
            focus = album.ids[album.pos] - 120
        target = parco.entry(g, choice)[0] if origin == "boxes" else v
        cabinet = vetrina.Cabinet(g, target, mode, focus)
        mode = "cabinet"
        return
    if mode == "awards":
        if k in (pg.K_ESCAPE, pg.K_F7):
            mode = album.origin
        elif album.handle(k, d, dy, ok) and not preview:
            save(g)
        return
    if k == pg.K_F7 and mode in ("home", "boxes"):
        album = bacheca.Album(g, mode)
        mode = "awards"
        return
    if mode == "angles":
        if ispezione.event(stand, k, d, dy):
            mode = stand["origin"]
        return
    if k == pg.K_F4 and mode in ispezione.modes:
        stand = ispezione.start(sys.modules[__name__])
        mode = "angles"
        return
    global comparison
    if mode == "compare":
        if confronto.event(comparison, k):
            mode = comparison["origin"]
        return
    if k == pg.K_F3 and mode in confronto.modes:
        comparison = confronto.start(sys.modules[__name__])
        if comparison:
            mode = "compare"
        return
    global ride
    if mode in ("home", "parts", "gallery") and k == pg.K_o:
        ride = assetto.start(
            demo_car if mode == "gallery" else v,
            mode,
            day(dict(g, rivals={}))[3] == "PIOGGIA",
        )
        mode = "setup"
        return
    if mode == "setup":
        origin = ride["origin"]
        result = assetto.event(
            g, demo_car if origin == "gallery" else v, ride, k, d, dy, ok
        )
        if result == "exit":
            mode = origin
            if mode == "parts" and part != 6:
                choice = v[keys[part]]
        if result == "save" and not preview and origin != "gallery":
            save(g)
        return
    global transmission
    if mode in ("home", "parts", "gallery") and k == pg.K_i:
        transmission = trasmissione.start(
            demo_car if mode == "gallery" else v,
            mode,
            day(dict(g, rivals={}))[3] == "PIOGGIA",
        )
        mode = "ratios"
        return
    if mode == "ratios":
        origin = transmission["origin"]
        result = trasmissione.event(
            g, demo_car if origin == "gallery" else v, transmission, k, d, dy, ok
        )
        if result == "exit":
            mode = origin
            if mode == "parts" and part != 6:
                choice = v[keys[part]]
        if result == "save" and not preview and origin != "gallery":
            save(g)
        return
    global tyre_state
    if mode in ("home", "parts", "gallery") and k == pg.K_w:
        tyre_state = gommista.start(
            demo_car if mode == "gallery" else v,
            mode,
            day(dict(g, rivals={}))[3] == "PIOGGIA",
        )
        mode = "tyres"
        return
    if mode == "tyres":
        origin = tyre_state["origin"]
        result = gommista.event(
            g, demo_car if origin == "gallery" else v, tyre_state, k, d, dy, ok
        )
        if result == "exit":
            mode = origin
            if mode == "parts" and part != 6:
                choice = v[keys[part]]
        if result == "save" and not preview and origin != "gallery":
            save(g)
        return
    global booth_state
    if (mode == "home" and k == pg.K_c) or (mode == "gallery" and k == pg.K_z):
        booth_state = carrozzeria.start(v if mode == "home" else demo_car, mode)
        mode = "body"
        return
    if mode == "body":
        origin = booth_state["origin"]
        result = carrozzeria.event(
            g, v if origin == "home" else demo_car, booth_state, k, d, dy, ok
        )
        if result == "exit":
            mode = origin
        if result == "save" and origin == "home" and not preview:
            save(g)
        return
    if mode in ("home", "parts") and k == pg.K_b:
        shelf = magazzino.initial(g)
        shelf["back"] = mode
        mode = "shelf"
        return
    if mode == "shelf":
        b = shelf
        b["message"] = ""
        rows = magazzino.inventory(g)
        if b["confirm"]:
            action = b["confirm"]
            if k not in (pg.K_ESCAPE, pg.K_y):
                return
            b["confirm"] = ""
            if k == pg.K_y:
                b["message"] = (
                    magazzino.buy(g, b)
                    if action == "buy"
                    else magazzino.trade(g, b["index"], b["target"], action)
                )
                b["index"] = min(b["index"], max(0, len(magazzino.inventory(g)) - 1))
                if not preview:
                    save(g)
            return
        if not b["tab"] and k in (pg.K_a, pg.K_s):
            banco.listen(g, b, k == pg.K_a)
            return
        if d or k in (pg.K_RETURN, pg.K_TAB, pg.K_ESCAPE):
            b.pop("listen", None)
        if k == pg.K_ESCAPE:
            mode = b["back"]
            if mode == "parts" and part != 6:
                choice = v[keys[part]]
        elif k == pg.K_TAB:
            b["tab"] = 1 - b["tab"]
            b["index"] = 0
            if not b["tab"]:
                b.update(magazzino.initial(g))
        elif k == pg.K_SPACE:
            b["stop"] = not b["stop"]
        elif k == pg.K_x:
            b["open"] = not b["open"]
        elif not b["tab"]:
            b["row"] = (b["row"] + dy) % 4
            if d:
                magazzino.change(g, b, d)
            if k == pg.K_RETURN:
                crate, total, err = magazzino.quote(g, b)
                if err:
                    b["message"] = err
                elif total > g["cash"]:
                    b["message"] = "CREDITO INSUFFICIENTE"
                else:
                    b["confirm"] = "buy"
        elif rows:
            b["index"] = (b["index"] + dy) % len(rows)
            b["target"] = (b["target"] + d) % max(1, len(g["garage"]))
            if k == pg.K_RETURN:
                b["message"] = magazzino.trade(g, b["index"], b["target"], "mount")
                if not preview:
                    save(g)
            elif k in (pg.K_r, pg.K_v, pg.K_t):
                err = magazzino.check(g, b["index"], b["target"], chr(k))
                if err:
                    b["message"] = err
                else:
                    b["confirm"] = chr(k)
        return
    if mode == "home" and k == pg.K_h:
        mode = "night"
        leave_night = False
        return
    if mode == "night":
        n = g.get("night")
        if n and not leave_night and k == pg.K_TAB:
            night_times = not night_times
            return
        if night_times:
            if k in (pg.K_ESCAPE, pg.K_RETURN):
                night_times = False
            return
        if n and n.get("closed"):
            if k in (pg.K_RETURN, pg.K_ESCAPE):
                del g["night"]
                home()
                if not preview:
                    save(g)
            return
        if k == pg.K_ESCAPE:
            if not n:
                home()
            else:
                leave_night = not leave_night
        elif leave_night:
            if k == pg.K_r:
                notte.close(g, "RITIRO")
                leave_night = False
                if not preview:
                    save(g)
        elif n and d:
            notte.adjust(n, d)
            if not preview:
                save(g)
        elif k == pg.K_a:
            auto = not auto
        elif k == pg.K_p:
            return_mode = mode
            mode = "pump"
            pump_message = ""
        elif k == pg.K_RETURN:
            if not n:
                if notte.setup(g) and not preview:
                    save(g)
            elif v["fuel"] <= 0:
                return_mode = mode
                mode = "pump"
                pump_message = "SERBATOIO VUOTO"
            else:
                race = notte.Heat(g)
                mode = "race"
                practice = paused = False
        return
    if mode == "race" and isinstance(race, notte.Heat):
        if k == pg.K_ESCAPE:
            paused = not paused
        elif paused and k == pg.K_r:
            race.finish(g, True)
            mode = "night"
            paused = False
            if not preview:
                save(g)
        elif not paused:
            if k == pg.K_a:
                auto = not auto
            if not auto and dy:
                race.me.shift(-dy)
        return
    if mode in ("home", "itinerary", "coast", "start", "club", "contract") and (
        k == pg.K_p
        or (
            (k == pg.K_RETURN or (k == pg.K_SPACE and mode != "club"))
            and mode in ("club", "start", "itinerary")
            and v["fuel"] < 1
        )
    ):
        return_mode = mode
        mode = "pump"
        pump_message = "SERVE ALMENO 1 L" if v["fuel"] < 1 else ""
        return
    if mode == "pump":
        if d or dy:
            pump_message = ""
        grade = (grade + d) % 2
        amount = (amount + dy) % 3
        if ok:
            initial = v["fuel"]
            pump_message = viaggio.refill(g, grade, amount)
            if return_mode == "pit":
                trip.traffic.bought += v["fuel"] - initial
            if not preview:
                save(g)
        elif k == pg.K_ESCAPE:
            mode = return_mode
        return
    if mode == "itinerary" and k == pg.K_t:
        g["traffic"] = not g.get("traffic", True)
        if not preview:
            save(g)
        return
    if mode == "itinerary":
        route_choice = (route_choice + d + dy) % 3
        if k == pg.K_ESCAPE:
            mode = "coast"
        if k == pg.K_s:
            g["assist"] = not g["assist"]
        if k == pg.K_a:
            auto = not auto
        if ok and v["fuel"] >= 1:
            trip = viaggio.Trip(
                g, driver // 22, route_choice, day(dict(g, rivals={}))[3] == "PIOGGIA"
            )
            mode = "trip"
            paused = False
        return
    if mode == "trip":
        if k == pg.K_p and trip.traffic.available(trip):
            pit = sosta.Stop()
            trip.me.speed = trip.me.vy = trip.me.gear = 0
            trip.me.side = 1.85
            trip.me.rpm = 950
            mode = "pit"
            paused = False
            return
        if trip.result:
            if k in (pg.K_ESCAPE, pg.K_RETURN):
                mode = "club" if trip.result == "ARRIVO" else "itinerary"
                paused = False
            return
        if k == pg.K_ESCAPE:
            paused = not paused
        elif paused and k == pg.K_r:
            paused = False
            mode = "itinerary"
            if not preview:
                save(g)
        elif not paused:
            if k == pg.K_a:
                auto = not auto
            if k == pg.K_s:
                trip.assist = not trip.assist
            if not auto and dy:
                trip.me.shift(-dy)
        return
    if mode == "home" and k == pg.K_r:
        mode = "club"
        return
    if mode == "coast":
        if k == pg.K_g:
            mode = "itinerary"
            return
        if d or dy or k == pg.K_TAB:
            destination = 1 - destination
        if k in (pg.K_ESCAPE, pg.K_c):
            mode = "club"
        if ok:
            driver = destination * 22 + driver % 22
            mode = "club"
        return
    if mode == "rival":
        driver = driver // 22 * 22 + (driver % 22 + d) % 22
        if k == pg.K_TAB:
            driver = (driver + 22) % 44
        if k in (pg.K_v, pg.K_ESCAPE, pg.K_RETURN):
            mode = "club"
        return
    if mode == "contract":
        stake = posta.options(driver)[stake_index]
        if k == pg.K_ESCAPE:
            if signing:
                signing = False
            else:
                mode = "club"
            return
        if signing:
            if k != pg.K_y:
                return
        elif k != pg.K_RETURN:
            stake_index = (stake_index + d) % 6
            club_route = (club_route + dy) % 3
            return
        if posta.refusal(g, driver, club_route, stake):
            return
        if stake == "AUTO" and not signing:
            signing = True
            return
        signing = False
        race = Race(g, club_route, driver, stake)
        mode = "race"
        practice = paused = False
        return
    if mode == "registry":
        rows = g.get("transfers", [])
        if rows:
            register_index = (register_index + d + dy) % len(rows)
            if k == pg.K_RETURN:
                driver = posta.signer(rows[-1 - register_index])
                mode = "club"
        if k in (pg.K_ESCAPE, pg.K_t):
            mode = "club"
        return
    if mode == "club":
        if k == pg.K_t:
            register_index = 0
            mode = "registry"
            return
        if k == pg.K_b:
            mode = "contract"
            stake_index = 1
            signing = False
            return
        if k == pg.K_c:
            destination = driver // 22
            mode = "coast"
            return
        if k == pg.K_v:
            mode = "rival"
            return
        driver = driver // 22 * 22 + (driver % 22 + d) % 22
        club_route = (club_route + dy) % 3
        if k == pg.K_TAB:
            driver = (driver + 22) % 44
        if k == pg.K_f:
            driver = driver // 22 * 22 + 21
        if k == pg.K_a:
            auto = not auto
        if k == pg.K_s:
            g["assist"] = not g["assist"]
        if k == pg.K_ESCAPE:
            home()
        if not preview and k == pg.K_s:
            save(g)
        if k == pg.K_SPACE:
            mode = "club_car"
        if k == pg.K_RETURN and not club.locked(g, driver):
            race = Race(g, club_route, driver)
            mode = "race"
            practice = False
            paused = False
        return
    if mode == "club_car":
        if k in (pg.K_ESCAPE, pg.K_SPACE, pg.K_RETURN):
            mode = "club"
        return
    if mode in ("home", "market", "boxes") and k == pg.K_d:
        previous = mode
        diagnostic = 0
        mode = "diagnosis"
        return
    if mode == "service":
        if k == pg.K_ESCAPE:
            mode = "diagnosis"
        elif k == pg.K_y:
            car = parco.entry(g, choice)[0]
            cost = usura.charge(car, diagnostic)
            if g["cash"] >= cost and cost:
                g["cash"] -= cost
                usura.fix(car, diagnostic)
                passaporto.service(g, car, diagnostic, cost)
                collection["thumbs"].pop(choice, None)
                if not preview:
                    save(g)
                note("INTERVENTO ESEGUITO   -$%d" % cost)
            else:
                note("CREDITO INSUFFICIENTE" if cost else "NESSUN LAVORO")
            mode = "diagnosis"
        return
    if mode == "diagnosis":
        diagnostic = (diagnostic + dy + d) % len(options[6])
        if k in (pg.K_ESCAPE, pg.K_d):
            mode = previous
        elif ok and previous == "boxes":
            if usura.charge(parco.entry(g, choice)[0], diagnostic):
                mode = "service"
            else:
                note("NESSUN LAVORO NECESSARIO")
        elif ok and previous == "home":
            if mount(g, 6, diagnostic):
                if not preview:
                    save(g)
                note("INTERVENTO ESEGUITO")
            else:
                note("CREDITO INSUFFICIENTE")
        return
    if mode in ("home", "gallery", "parts", "boxes") and k == pg.K_e:
        previous = mode
        mode = "section"
        return
    if mode == "section":
        if k == pg.K_ESCAPE or k == pg.K_e:
            mode = previous
        if k == pg.K_TAB:
            bench_state["outside"] = not bench_state["outside"]
        if k == pg.K_x:
            bench_state["spread"] = not bench_state["spread"]
        if k == pg.K_SPACE:
            bench_state["stop"] = not bench_state["stop"]
        if d:
            bench_state["turn"] = (bench_state["turn"] + d / 72) % 2
            bench_state["stop"] = True
        if dy:
            bench_state["rpm"] = max(6, min(120, bench_state["rpm"] - dy * 6))
        return
    if mode in ("home", "gallery") and k == pg.K_n:
        select(
            48
            if mode == "home" or exhibit < 48
            else 48 + (exhibit - 47) % (len(models) - 48)
        )
        mode = "gallery"
        return
    if mode in ("home", "gallery") and k == pg.K_j:
        select(52 if mode == "home" or exhibit < 52 else 52 + (exhibit - 51) % 8)
        mode = "gallery"
        return
    if mode == "home" and k == pg.K_k:
        mode = "parts"
        part = 10
        choice = v["pipes"]
        return
    if mode == "home" and k == pg.K_l:
        select(mid(v))
        mode = "gallery"
        return
    if mode == "gallery":
        if k == pg.K_ESCAPE:
            home()
        if d or dy:
            select(exhibit + d + dy * 6)
        for key, prop in [
            (pg.K_p, "ajar"),
            (pg.K_h, "open"),
            (pg.K_v, "down"),
            (pg.K_f, "lights"),
            (pg.K_b, "brake"),
            (pg.K_r, "rollers"),
        ]:
            if k == key:
                gallery[prop] = not gallery[prop]
        if k == pg.K_t:
            preparazione.preset(demo_car)
        if k == pg.K_c:
            demo_car["color"] = (demo_car["color"] + 1) % 5
        if k == pg.K_RETURN:
            session = deepcopy(g)
            session["car"] = deepcopy(demo_car)
            session["car"]["fuel"] = viaggio.capacity
            race = Race(session, 2)
            mode = "race"
            paused = False
            practice_return = "gallery"
            practice = True
        return
    if mode == "race" and practice:
        if paused:
            if k == pg.K_ESCAPE:
                paused = False
            elif k == pg.K_r:
                paused = practice = False
                mode = practice_return
            return
        if k == pg.K_ESCAPE:
            mode = practice_return
            practice = False
        elif k == pg.K_s:
            race.assist = not race.assist
        elif k == pg.K_a:
            auto = not auto
        elif not auto and dy:
            race.me.shift(-dy)
        return
    if mode == "home" and k == pg.K_g:
        mode = "boxes"
        collection = rimessa.start()
        choice = 0 if g["garage"] else -1
        return
    if mode in ("sale", "expand"):
        if k == pg.K_ESCAPE:
            mode = "boxes"
        elif k == pg.K_y:
            if mode == "sale":
                note("VENDUTA PER $%d" % posta.sell(g, choice))
                home()
            else:
                rimessa.note(collection, t, parco.expand(g))
                mode = "boxes"
            if not preview:
                save(g)
        return
    if mode == "boxes":
        selected = parco.entry(g, choice)[0]
        if collection["grid"] and k in (pg.K_ESCAPE, pg.K_RETURN):
            collection["grid"] = False
        elif k == pg.K_ESCAPE:
            home()
        elif k == pg.K_RETURN:
            if choice != -1:
                swap(g, choice)
                if not preview:
                    save(g)
                note("AUTO ATTIVA CAMBIATA")
            home()
        elif k == pg.K_v:
            if choice == -1:
                rimessa.note(collection, t, "ATTIVA UN ALTRA AUTO PRIMA DI VENDERE")
            else:
                mode = "sale"
        elif k == pg.K_u:
            if parco.capacity(g) < parco.MAX:
                mode = "expand"
            else:
                rimessa.note(collection, t, "CAPIENZA MASSIMA")
        elif k == pg.K_x:
            selected["favorite"] = not selected.get("favorite", False)
            if not preview:
                save(g)
        elif k == pg.K_t:
            session = deepcopy(g)
            session["car"] = deepcopy(selected)
            session["car"]["fuel"] = viaggio.capacity
            race = Race(session, 2)
            practice_return = "boxes"
            mode = "race"
            paused = False
            practice = True
        else:
            choice = rimessa.controls(g, collection, choice, k, d, dy, t)
        return
    name, rival, cars, weather, special = day(g)
    if mode == "race":
        if k == pg.K_ESCAPE:
            paused = not paused
        elif paused and k == pg.K_r:
            paused = False
            race.me.done = None
            note(race.finish(g))
            if race.stake:
                mode = "result"
            else:
                home()
        elif not paused:
            if k == pg.K_s and race.route:
                race.assist = not race.assist
                g["assist"] = race.assist
            if k == pg.K_a:
                auto = not auto
            if not auto and k in (pg.K_UP, pg.K_DOWN):
                race.me.shift(-dy)
    elif k == pg.K_ESCAPE:
        home()
    elif mode == "home":
        idx = (idx + d) % 4
        if k in range(pg.K_1, pg.K_5):
            idx = k - pg.K_1
            ok = True
        if ok:
            mode = ["parts", "market", "start", "book"][idx]
            choice = 0
            part = 0
            if mode == "parts":
                choice = v["axle"]
    elif mode == "parts":
        if part == 1 and v.get("unit") and not dy:
            note("B   MODIFICA ALIMENTAZIONE SUL BANCO MOTORI")
            return
        if k == pg.K_u and part >= 10:
            deal = salvage(g)
            note(reclaim(g))
            if deal and g.get("reclaimed") == g["day"]:
                part, choice = deal[:2]
            if not preview:
                save(g)
            return
        part = (part + dy) % len(parts)
        if dy:
            choice = v[keys[part]] if part != 6 else 0
        choice = (choice + d) % len(options[part])
        if ok:
            note(
                "LAVORO COMPLETATO"
                if mount(g, part, choice)
                else "CREDITO INSUFFICIENTE"
            )
    elif mode == "market":
        choice = (choice + d) % len(cars)
        if k == pg.K_o and offer(g, cars[choice]) is None:
            mode = "bid"
            rebate = 50
        if ok or k == pg.K_c:
            trade = k != pg.K_c
            if purchase(g, cars[choice], trade):
                home()
                doc = passaporto.certificate(g["car"])
                if doc.get("finding") and not doc.get("inspected"):
                    note(
                        "ACQUISTATA   /   DIFETTO "
                        + usura.groups[doc["finding"][0] - 1][0]
                        + "   F9"
                    )
                else:
                    note("PERMUTA CONCLUSA" if trade else "AUTO ACQUISTATA")
            else:
                note(
                    "GARAGE PIENO"
                    if not trade and parco.full(g)
                    else "CREDITO INSUFFICIENTE"
                )
    elif mode == "bid":
        rebate = min(150, max(25, rebate + 25 * d))
        if ok:
            amount = bid(g, cars[choice], rebate)
            note("SCONTO ACCETTATO   $%d" % amount if amount else "OFFERTA RESPINTA")
            mode = "market"
    elif mode == "start":
        choice = (choice + d) % 3
        if k == pg.K_s:
            g["assist"] = not g["assist"]
        if k == pg.K_a:
            auto = not auto
        if ok:
            race = Race(g, choice)
            mode = "race"
            paused = False
    elif mode == "book" and ok:
        scuderie.advance(g)
        g["cash"] += 50
        home()
        note("TURNO IN OFFICINA   +$50")
    elif mode == "result" and ok:
        mode = "club" if race.driver is not None else "home"
    if not preview and mode != "race":
        save(g)


def header():
    R(0, 0, 480, 23, 0)
    R(0, 22, 480, 1, 5)
    for j in range(3):
        P(
            [37, 40, 26][j],
            (10 + j * 5, 16),
            (15 + j * 5, 6),
            (18 + j * 5, 6),
            (13 + j * 5, 16),
        )
    T("OCTANE", 28, 4, 11, 1.5, False, True)
    T("GIORNO  %02d" % g["day"], 137, 7, 9)
    T(day(dict(g, rivals=g["rivals"].copy()))[3], 238, 7, 55)
    T(day(dict(g, rivals=g["rivals"].copy()))[4], 314, 7, 25)
    T("$ %05d" % g["cash"], 396, 5, 56, 1.3)


def panel():
    R(0, 196, 480, 74, 1)
    R(0, 196, 480, 1, 6)
    R(0, 197, 480, 1, 0)
    R(0, 253, 480, 17, 0)


def rain():
    for i in range(140):
        x = (i * 67 - int(t * 95)) % 480
        y = (i * 137 + int(t * 224)) % 195
        L(x, y, x - 2, y + 5, 7 if i % 2 else 6)


def bench():
    v = g["car"]
    name, rival, cars, weather, special = day(dict(g, rivals=g["rivals"].copy()))
    s.blit(bg, (0, 0))
    if int(t * 3) % 17 == 1:
        R(179, 81, 29, 16, 2)
    for i in range(12):
        R(312 + (i * 29 + int(9 * t)) % 80, 122 + i % 8 * 2, 4, 1, 26)
    if mode in ("market", "bid"):
        v = cars[choice]
    if mode == "parts":
        v = dict(v)
        if part == 6:
            repair(v, choice)
        else:
            fit(v, part, choice)
    if mode == "start":
        v = rival
    if mode == "home":
        R(14, 79, 128, 29, 1)
        R(14, 41, 128, 16, 1)
        T("W   GOMMISTA", 20, 45, 55)
        R(14, 60, 128, 16, 1)
        T("F2 PAD  F3 VS  F4 VISTA", 20, 64, 25)
        R(321, 92, 147, 16, 1)
        T("I CAMBIO   O ASSETTO", 328, 96, 55)
        R(321, 73, 147, 16, 1)
        T("B  MOTORI E SCORTE", 328, 77, 55)
        R(321, 54, 147, 17, 1)
        T("H  GRUDGE NIGHT   $30", 328, 59, 25)
        R(321, 35, 147, 17, 1)
        T("P  BENZINA   %.2f L" % v["fuel"], 328, 39, 55 if v["fuel"] >= 1 else 40)
        T(short(v), 20, 81, 11, 1.25)
        if any(pneumatici.losses(v)):
            R(14, 41, 128, 16, 1)
            T("W  FORATURA", 20, 45, 40)
        T(f"{int(torque_at(v))} NM    {dinamica.mass(v):.0f} KG", 20, 96, 55)
    for j in range(22):
        u = 381 + j * 4
        R(u, 147 + j // 5, 4, 1 + j // 5, 126 if j > 8 else 127)
        if (j + int(t * 4)) % 6 == 0:
            R(u, 156 + j % 3, 6, 1, 20)
    car(v, 97, 181, t, hood=lift)
    if mode == "parts" and part in (0, 1, 7):
        dyno(v, part, t)
    if weather == "PIOGGIA":
        rain()
    header()
    if mode == "home":
        bacheca.shortcut(g, t)
        R(147, 24, 169, 15, 1)
        T("F1 SCUDERIE    USATO %d" % len(g.get("club_sales", [])), 154, 27, 55)
        R(321, 24, 147, 10, 1)
        T("F9 ATTI   F10 RECUPERO", 328, 24, 73)
    if mode == "parts" and part >= 10:
        preparazione.card(v, part, choice, t)
        deal = salvage(g)
        R(318, 36, 151, 43, 1)
        R(318, 36, 151, 2, 55)
        T("RECUPERO  /  " + kit(v)[0], 324, 41, 55)
        if deal:
            i, j, quote = deal
            T(parts[i] + " " + options[i][j], 324, 54)
            T("U   IN SCORTA   $%d" % quote, 324, 66, 25)
        else:
            T("LOTTO ESAURITO", 324, 57, 8)
    if mode == "start":
        R(11, 54, 302, 17, 1)
        T("BONUS $100   " + tasks[task(g, choice)], 17, 58, 25)
    panel()
    if mode == "home":
        T("PONTE %.2f" % ratios[v["axle"]], 14, 202, 9)
        T("GOMME  %d%%" % (100 - v["wear"]), 123, 202, 9)
        T("MOTORE %d%%" % (100 - v["damage"]), 239, 202, 40 if v["damage"] else 9)
        T("TITOLI %d   VINTE %d" % (g.get("titles", 0), g["wins"]), 350, 202, 25)
        for i, tab in enumerate(tabs):
            x = 12 + i * 115
            R(x, 218, 110, 27, 70 if i == idx else 3)
            R(x, 243, 110, 2, 68 if i == idx else 5)
            T(str(i + 1), x + 8, 226, 2 if i == idx else 8)
            T(tab, x + 61, 226, 0 if i == idx else 11, 1.1, True)
        help = (
            "R CLUB L AUTO J MUSCLE N EXTRA K KIT D DANNI C VERNICE E MOTORE  G RIMESSA %d/%d"
            % (1 + len(g["garage"]), parco.capacity(g))
        )
    elif mode == "parts":
        p = bill(g, part, choice)
        T(f"{part + 1}/{len(parts)}   " + parts[part], 14, 203, 55, 1.15)
        T("<  " + options[part][choice] + "  >", 253, 203, 11, 1.15, True)
        T(
            "SCORTA" if [part, choice] in g["stock"] else "$ " + str(p),
            400,
            203,
            25,
            1.15,
        )
        text = [
            "I TRASMISSIONE   /   O ASSETTO",
            "PIU COPPIA, PIU CALORE AI REGIMI ALTI",
            "W GOMMISTA   /   SLICK POCO ADATTE ALLA PIOGGIA",
            "LA VETTURA PIU BASSA RIDUCE LA RESISTENZA",
            "%.1f KG PER CERCHIO   /   VENTILAZIONE FRENI %d%%"
            % (dinamica.rims[v["rim"]][0], round(dinamica.rims[v["rim"]][1] * 100)),
            "VERNICIATURA COMPLETA     /     5 COLORI",
            "STATO ATTUALE   MOTORE %d%%   GOMME %d%%   ASSE %d"
            % (100 - g["car"]["damage"], 100 - g["car"]["wear"], g["car"]["alignment"]),
            "I RAPPORTI    " + "   ".join("%.2f" % n for n in rapporti.setup(v)[0]),
            "I DISCHI AUMENTANO LA DECELERAZIONE IN FRENATA",
            "PIU RAFFREDDAMENTO LIMITA I DANNI DA CALORE",
            "KIT " + kit(v)[0] + "    /    RIDUCE LA RESISTENZA ALLO SCARICO",
            "PICCO A %d GIRI    /    PIU CALORE E MENO TIRO AI BASSI" % peak(v),
            "NUMERO DAL TELAIO    /    SOLO ESTETICA",
            "PRESET SU ENTRAMBI GLI ASSI   /   W PRESSIONI SEPARATE",
            "MORBIDO SUI DOSSI   /   RIGIDO IN CURVA SULL ASCIUTTO",
            "INNESTI PIU RAPIDI   /   MINORE USURA DELLA FRIZIONE",
            "CORSA FRENA MEGLIO A CALDO MA MENO A FREDDO",
            "PRESA D ARIA   /   PIU RAFFREDDAMENTO E RESISTENZA",
        ][part]
        if part == 1 and v.get("unit"):
            text = "B   MODIFICA ALIMENTAZIONE SUL BANCO MOTORI"
        T(text, 14, 223, 10)
        if part in consumables:
            T("USURA %d%%" % math.ceil(v[consumables[part]]), 386, 237, 25)
        T(
            "ANTEPRIMA    /    COPPIA %d NM     PONTE %.2f     DANNI %d%%"
            % (
                torque_at(v),
                ratios[v["axle"]],
                v["damage"],
            ),
            14,
            237,
            8,
        )
        help = "FRECCE PEZZO   F3 CONFRONTO   INVIO MONTA   B MOTORI   ESC ESCI"
    elif mode == "bid":
        T("OFFERTA    /    " + short(v), 14, 202, 55)
        T("<  SCONTO $%d  >" % rebate, 250, 202, 25)
        T(
            "CHIEDE $%d     OFFRI $%d"
            % (price(g, v) + value(g["car"]), price(g, v) + value(g["car"]) - rebate),
            14,
            220,
        )
        T("UNA SOLA PROPOSTA. IL VENDITORE RICORDA LA RISPOSTA.", 14, 236, 8)
        help = (
            "SIN / DES   SCONTO      INVIO   PROPONI SENZA ACQUISTARE      ESC   ESCI"
        )
    elif mode == "market":
        T(
            f"<  {choice + 1}/3   {short(v)}   #{v['serial']}  >",
            14,
            202,
            55,
            1.25,
        )
        registro.market(v)
        R(14, 39, 164, 45, 1)
        T("GOMME / " + options[2][v["rubber"]], 20, 43, 55)
        if any(pneumatici.losses(v)):
            T("FORO", 144, 43, 40)
        for j, (bar, used) in enumerate(
            zip(pneumatici.pressures(v), pneumatici.wear(v))
        ):
            T(
                "%s  %.1f BAR   %d%%" % (["ANT ", "POST"][j], bar / 10, 100 - used),
                20,
                56 + 12 * j,
                25 if used > 40 else 11,
            )
        T("PERMUTA   $%+d" % price(g, v), 310, 202, 25, 1.15)
        T(
            "%d NM   %d KG   PONTE %.2f   USURA %d%%   DANNI %d%%   %s"
            % (
                torque_at(v),
                round(dinamica.mass(v)),
                ratios[v["axle"]],
                v["wear"],
                v["damage"],
                "ELABORATA" if v.get("pipes") else "SERIE",
            ),
            14,
            222,
        )
        T(
            "C   ACQUISTA $%d      INVIO   PERMUTA AUTO E SCORTE"
            % (price(g, v) + value(g["car"])),
            14,
            237,
            25,
        )
        T(options[7][v["box"]] + (" MOD" if v.get("gear_sets") else ""), 368, 237, 55)
        status = offer(g, v)
        help = (
            "< > AUTO   F1 CLUB  D DIAGNOSI  "
            + (
                "O   TRATTA"
                if status is None
                else ("SCONTO $%d" % status if status else "PREZZO FISSO")
            )
            + "   C COMPRA   INVIO PERMUTA   ESC ESCI"
        )
    elif mode == "start":
        T(
            "<  "
            + ["DRAG   402 M", "COLLINA   805 M", "PASSO   1350 M"][choice]
            + "  >",
            14,
            202,
            25,
            1.25,
        )
        T("CONTRO   " + name + "  /  " + short(rival), 256, 203, 55)
        T(
            (
                "S   STERZO "
                + ("ASSISTITO" if g["assist"] else "LIBERO")
                + "     FRECCE PER STERZARE    EVITA I FUSTI"
            )
            if choice == 2
            else "FRENA PRIMA DEL DOSSO AL METRO 500   /   MAX 120 KM/H"
            if choice
            else "RETTILINEO SUL LUNGOMARE   /   PARTENZA DA FERMO",
            14,
            222,
        )
        T(
            "A   CAMBIO "
            + ("AUTOMATICO" if auto else "MANUALE")
            + "     PREMIO $"
            + str(Race(g, choice).reward),
            14,
            237,
            8,
        )
        T(
            "FINALE"
            if name == "VEGA"
            else "VINTE %d/2" % min(2, g["medals"][min(choice, 1)]),
            385,
            237,
            25,
        )
        help = "SIN / DES   PISTA    INVIO   PARTI    SPAZIO   GAS    B   FRENO    ESC   ESCI"
    elif mode == "book":
        T("STAGIONE  #" + str(g["seed"]), 14, 203, 25, 1.15)
        T(
            "RECORD     402 M   %s      805 M   %s"
            % tuple(
                "%.2f S" % g["record"][k] if k in g["record"] else "--"
                for k in ("402", "805")
            ),
            185,
            204,
        )
        for i, (daynum, who, won, secs, code) in enumerate(g["history"][-2:]):
            T(
                f"GIORNO {daynum}     #{code}    VS {who}     "
                + ("VINTA" if won else "PERSA"),
                14,
                221 + i * 14,
                55 if won else 40,
            )
        help = "INVIO   LAVORA UN GIORNO  +$50 E NUOVI ANNUNCI         ESC   ESCI"
    elif mode == "result":
        T(msg, 14, 202, 25, 1.25)
        T(
            "RIVALE    " + ("%.2f S" % race.ai.done if race.ai.done else "RITIRO"),
            320,
            203,
        )
        T(
            (
                "URTO   /   DISALLINEAMENTO %d" % v.get("alignment", 0)
                if race.route
                else "URTO SUL DOSSO   /   CONTROLLA I DANNI"
            )
            if race.crash
            else "TRAGUARDO   /   " + race.name,
            14,
            223,
            40 if race.crash else 55,
        )
        T("USURA %d%%      DANNI %d%%" % (v["wear"], v["damage"]), 14, 237)
        T("BONUS +$100" if race.bonus else "BONUS MANCATO", 320, 237, 25)
        if race.driver is not None:
            club.reaction(race, t)
            if hasattr(race, "comment"):
                R(135, 31, 335, 17, 1)
                T(race.comment, 142, 36, 73)
        if race.contacts:
            T("CONTATTI %d" % race.contacts, 209, 237, 40)
        help = (
            "INVIO   TORNA AL CLUB     ESC   GARAGE"
            if race.driver is not None
            else "INVIO   TORNA IN OFFICINA"
        )
    T(help, 240, 257, 8, 1, True)
    if t < lasting and mode != "result":
        R(135, 31, 210, 17, 1)
        T(msg, 240, 35, 55, 1, True)


import arte

sprite = pg.Surface((330, 93), depth=8)
sprite.set_palette(pal)
sprite.set_colorkey(255)


def runner(a, x, y, w):
    sprite.fill(255)
    arte.s = sprite
    try:
        car(
            a.v,
            22,
            89,
            t,
            a.x,
            a.speed,
            slip=a.slip_angle,
            susp=a.susp,
            brake=race.braking if a is race.me else race.ai_braking,
        )
    finally:
        arte.s = s
    if a.spin > 0.15:
        for i in range(10):
            u = (i / 10 + t * 3) % 1
            C(x + 37 - u * 45, y - 4 - u * 13, 1 + u * 5, 7 if i % 2 else 6)
    s.blit(
        pg.transform.scale(sprite, (w, round(w * 93 / 330))),
        (x - w * 0.1, y - round(w * 89 / 330)),
    )


def track():
    a, b = race.me, race.ai
    if isinstance(race, notte.Heat):
        pista.track(race, t, runner)
        if race.wet:
            rain()
    else:
        if race.route:
            view(race, sky, t)
        else:
            s.blit(sky, (0, -30))
            dettagli.strip(a.x, t, g["seed"] + g["day"])
            for i in range(4):
                palm((i * 165 - a.x * 2) % 660 - 85, 111, 55 + i * 5)
            R(0, 109, 480, 88, 3)
            for i in range(10):
                x = int((i * 61 - a.x * 17) % 610 - 65)
                R(x, 108, 60, 6, 6)
                R(x, 109, 28, 4, 36)
                R(x + 29, 109, 29, 4, 10)
                R(x, 148, 34, 2, 9)
                R(x, 191, 60, 2, 24)
            for i in range(128):
                x = int((i * 137 - a.x * 17) % 520 - 25)
                y = 114 + i * 23 % 77
                R(x, y, 3 + i % 11, 1, 4 if i % 2 else 2)
            if race.hill:
                x = 132 + (500 - a.x) * 17
                if -100 < x < 500:
                    R(x, 114, 12, 77, 68)
            for i in range(19):
                x = 132 + (race.length - a.x) * 17
                if -20 < x < 480:
                    R(x + 4 * (i % 2), 114 + 4 * i, 4, 4, 11)
            runner(b, 132 + 220 * math.tanh((b.x - a.x) / 46), 144, 157)
            runner(a, 132, 183, 196)
            if race.crash and a.x < 526:
                for i in range(24):
                    u = (i + int(t * 90)) % 25
                    L(
                        298 - u * 3,
                        162 + (i * 17) % 19,
                        293 - u * 3,
                        163 + (i * 17) % 19,
                        25 if i % 2 else 39,
                    )
        if race.wet:
            rain()
        R(0, 0, 480, 23, 0)
        T("TU", 10, 7, 25)
        T(race.name, 408, 7, 56)
        for i, u in enumerate([a, b]):
            R(51, 5 + i * 8, 350, 4, 4)
            R(51, 5 + i * 8, 350 * min(1, u.x / race.length), 4, [25, 55][i])
        if race.false_start and race.time < 1.6:
            R(152, 82, 176, 15, 0)
            T("FALSA PARTENZA   +1 S", 240, 85, 40, 1, True)
        if race.time < 0.65:
            R(200, 40, 80, 40, 0)
            T(
                str(math.ceil(-race.time)) if race.time < 0 else "VIA",
                240,
                45,
                25 if race.time < 0 else 56,
                3,
                True,
            )
        if race.hill and 325 < a.x < 500:
            R(120, 43, 240, 20, 0)
            T(
                "DOSSO TRA %d M    MAX 120 KM/H" % (500 - a.x),
                240,
                49,
                39 if a.speed > 33 else 56,
                1,
                True,
            )
    panel()
    T("%03d KM/H" % (a.speed * 3.6), 13, 202, 11, 1.55)
    T("A" if auto else "M", 138, 208, 8)
    T(str(a.gear + 1), 150, 202, 25, 1.55)
    T("%04d GIRI" % a.rpm, 190, 206, 11)
    T("%d M" % a.x, 302, 206, 55)
    T(
        "%.2f S"
        % max(0, race.time - (race.delay if isinstance(race, notte.Heat) else 0)),
        400,
        206,
        11,
    )
    for i in range(46):
        R(
            12 + 10 * i,
            226,
            8,
            7,
            (55 if i < 32 else 25 if i < 39 else 38) if i < a.rpm / 140 else 4,
        )
    warning = (
        "FRENI IN CALO"
        if a.fade < 0.94
        else "PERDITA ACQUA"
        if a.v["leak"] >= 25
        else "FRIZIONE"
        if a.v["clutch"] > 55
        else "FRENI %d C" % (20 + a.rotor)
    )
    T(warning, 193, 239, 40 if a.fade < 0.94 or a.v["leak"] >= 25 else 8)
    if any(pneumatici.losses(a.v)):
        pneumatici.warning(a)
    if a.v["fuel"] < 1:
        T("BENZINA %.2f L" % a.v["fuel"], 190, 32, 40)
    T("TEMPERATURA   %d C" % (80 + a.heat), 14, 239, 40 if a.heat > 15 else 9)
    T(
        "GOMME CALDE"
        if max(a.tf, a.tr) > 90
        else "SLITTAMENTO"
        if a.spin > 0.1
        else (
            "CAMBIA!"
            if a.rpm >= a.shift_rpm and a.gear + 1 < len(a.gears)
            else "IN PRESA"
        ),
        340,
        239,
        25,
    )
    T(
        "FRECCE   STERZO    S   AIUTO    SPAZIO   GAS    B   FRENO    ESC   PAUSA"
        if race.route
        else "SPAZIO   GAS AL VIA    B   FRENO    SU / GIU   MARCIA    A   AUTO    ESC   PAUSA",
        240,
        257,
        8,
        1,
        True,
    )
    if paused:
        R(90, 60, 300, 32, 0)
        T(
            "R  RITIRO E PERDITA POSTA    ESC  RIPRENDI"
            if race.stake
            else "R   ABBANDONA EVENTO    ESC   RIPRENDI"
            if isinstance(race, notte.Heat)
            else "ESC   RIPRENDI       R   RITIRATI",
            240,
            71,
            11,
            1,
            True,
        )


def step(dt, gas, brake, steer=0):
    global mode, msg, lift, practice, driver, destination, soundcheck
    if mode == "pit":
        pit.step(dt, steer)
        return
    if mode == "lot":
        lot_walk.step(dt, steer)
        return
    if soundcheck and (mode not in ("diagnosis", "club_car") or soundcheck.step(dt)):
        soundcheck = None
    if mode == "shelf":
        if not shelf["stop"]:
            speed = 4.4
            if "listen" in shelf:
                shelf["elapsed"] += dt
                rpm, _ = acustica.pull(shelf["elapsed"])
                speed = rpm * math.tau / 1200
                if shelf["elapsed"] >= 7:
                    shelf.pop("listen")
            shelf["angle"] = (shelf["angle"] + dt * speed) % (4 * math.pi)
        shelf["spread"] = max(
            0, min(1, shelf["spread"] + dt * (3 if shelf["open"] else -3))
        )
        return
    if mode == "trip" and not paused and not trip.result:
        trip.tick(dt, gas, brake, auto, steer)
        if trip.traffic.settle(g) and not preview:
            save(g)
        if trip.result:
            trip.settle(g)
            if trip.result == "ARRIVO":
                destination = trip.target
                driver = destination * 22 + driver % 22
            if not preview:
                save(g)
        return
    if mode == "angles":
        ispezione.step(stand, dt)
        return
    if mode == "compare":
        comparison["elapsed"] += dt
        return
    if mode == "setup":
        ride["elapsed"] += dt
        return
    if mode == "ratios":
        transmission["elapsed"] += dt
        return
    if mode == "tyres":
        tyre_state["work"] = max(0, tyre_state.get("work", 0) - dt)
        tyre_state["elapsed"] += dt
        return
    if mode == "body":
        booth_state["age"] = booth_state.get("age", 0) + dt
        return
    if mode == "boxes":
        rimessa.step(collection, dt)
        return
    if mode == "gallery":
        for key, target in [
            ("beam", "lights"),
            ("door", "ajar"),
            ("hood", "open"),
            ("window", "down"),
        ]:
            gallery[key] = min(
                1, max(0, gallery[key] + dt * (1.55 if gallery[target] else -1.55))
            )
        if gallery["rollers"] and not gallery["brake"]:
            gallery["spin"] += dt * 4
    if mode == "section":
        bench_state["exploded"] = max(
            0,
            min(
                1,
                bench_state["exploded"] + dt * (1.6 if bench_state["spread"] else -1.6),
            ),
        )
    if mode == "section" and not bench_state["stop"]:
        bench_state["turn"] = (bench_state["turn"] + dt * bench_state["rpm"] / 60) % 2
    lift = max(0, min(1, lift + dt * (3 if mode == "parts" and part == 1 else -3)))
    if mode == "race" and not paused:
        race.tick(dt, gas, brake, auto, steer)
        if isinstance(race, notte.Heat):
            if (
                (race.me.done is not None and race.ai.done is not None)
                or race.time >= race.timeout
                or (race.false_start and race.time >= race.delay + 0.6)
            ):
                race.finish(g)
                mode = "night"
                if not preview:
                    save(g)
            return
        if (race.me.done and race.ai.done) or race.time > race.timeout:
            if practice:
                practice = False
                mode = practice_return
                return
            msg = race.finish(g)
            mode = "result"
            if not preview:
                save(g)


def draw():
    if mode == "pit":
        pit.show(g, t, trip)
        return
    if mode == "lot":
        lot_walk.show(g, t)
        return
    if mode == "teams":
        desk.show(g, t)
        return
    if mode == "yard":
        yard.show(g, t)
        return
    if mode == "passport":
        folder.show(g, t)
        return
    if mode == "cabinet":
        cabinet.show(t)
        return
    if mode == "awards":
        album.show(t)
        return
    if mode in ("boxes", "sale", "expand"):
        rimessa.show(g, collection, choice, t, mode)
    elif mode == "angles":
        ispezione.show(stand)
    elif mode == "compare":
        confronto.show(comparison, t)
    elif mode == "setup":
        assetto.show(g, demo_car if ride["origin"] == "gallery" else g["car"], ride, t)
    elif mode == "ratios":
        trasmissione.show(
            g,
            demo_car if transmission["origin"] == "gallery" else g["car"],
            transmission,
            t,
        )
    elif mode == "tyres":
        gommista.show(
            g,
            demo_car if tyre_state["origin"] == "gallery" else g["car"],
            tyre_state,
            t,
        )
    elif mode == "body":
        carrozzeria.show(
            g, g["car"] if booth_state["origin"] == "home" else demo_car, booth_state, t
        )
    elif mode == "shelf":
        banco.show(g, shelf)
    elif mode == "night" and night_times:
        pista.scores(g, t)
    elif mode == "night":
        pista.board(g, t, auto, leave_night)
    elif mode == "pump":
        litorale.station(g, grade, amount, t, pump_message)
    elif mode == "itinerary":
        litorale.menu(
            g, driver // 22, route_choice, t, day(dict(g, rivals={}))[3], auto
        )
    elif mode == "trip":
        litorale.drive(trip, t, auto)
        if paused or trip.result:
            litorale.overlay(trip)
    elif mode == "coast":
        costa.show(g, destination * 22, t)
    elif mode == "rival":
        club.rival_panel(g, driver, t)
    elif mode == "registry":
        posta.registry(g, register_index, t)
    elif mode == "contract":
        posta.contract(g, driver, club_route, stake_index, t, signing)
    elif mode == "result" and race.stake:
        posta.receipt(g, race, t, msg)
    elif mode == "club":
        club.show(g, driver, club_route, t, day(dict(g, rivals={}))[3], auto)
    elif mode == "club_car":
        usura.report(club.vehicle_for(g, driver), 0, t, g["cash"], True, True)
        R(0, 225, 480, 22, 1)
        T("BONUS $100   " + tasks[task(g, club_route)], 240, 232, 25, 1, True)
        R(0, 250, 480, 20, 0)
        T("A PROVA SONORA     SPAZIO TORNA AL CLUB", 240, 255, 55, 1, True)
    elif mode in ("diagnosis", "service"):
        reading = previous in ("market", "boxes")
        usura.report(
            parco.entry(g, choice)[0]
            if previous == "boxes"
            else day(dict(g, rivals=g["rivals"].copy()))[2][choice]
            if reading
            else g["car"],
            diagnostic,
            t,
            g["cash"],
            previous == "market",
        )
        if previous == "boxes":
            R(0, 250, 480, 20, 0)
            T(
                "SU/GIU DETTAGLIO   A ASCOLTA   INVIO RIPARA   ESC RIMESSA",
                240,
                255,
                11,
                1,
                True,
            )
            if mode == "service":
                car_v = parco.entry(g, choice)[0]
                R(0, 224, 480, 46, 0)
                T(
                    "RIPARA #%05d    %s    $%d    SALDO $%d"
                    % (
                        car_v["serial"],
                        options[6][diagnostic],
                        usura.charge(car_v, diagnostic),
                        g["cash"],
                    ),
                    240,
                    231,
                    25,
                    1,
                    True,
                )
                T("Y CONFERMA   ESC ANNULLA", 240, 253, 55, 1, True)
            elif t < lasting:
                R(0, 225, 480, 21, 1)
                T(msg, 240, 231, 25, 1, True)
        elif t < lasting:
            R(105, 226, 270, 18, 1)
            T(msg, 240, 231, 25, 1, True)
    elif mode == "gallery":
        salone.show(demo_car, exhibit, t, gallery)
    elif mode == "section":
        (sezione.external if bench_state["outside"] else sezione.show)(
            demo_car
            if previous == "gallery"
            else parco.entry(g, choice)[0]
            if previous == "boxes"
            else g["car"],
            bench_state,
        )
    elif mode == "race":
        track()
        if practice:
            R(0, 253, 480, 17, 0)
            T(
                "PROVA LIBERA    SPAZIO GAS   B FRENO    S AIUTO   ESC RIENTRA",
                240,
                257,
                55,
                1,
                True,
            )
    else:
        bench()

    if soundcheck and mode in ("diagnosis", "club_car"):
        R(0, 225, 480, 22, 1)
        T(
            "PROVA   %s    %3d KM/H    A STOP"
            % (soundcheck.label, soundcheck.me.speed * 3.6),
            240,
            229,
            55,
            1,
            True,
        )
        R(40, 243, 400, 2, 4)
        R(40, 243, 400 * soundcheck.time / 9, 2, 25)


def photo():
    global t
    for fn, buttons in [
        ("garage", []),
        ("motore", [pg.K_1, pg.K_DOWN, pg.K_RIGHT]),
        ("usato", [pg.K_ESCAPE, pg.K_2, pg.K_RIGHT]),
        ("gara", [pg.K_ESCAPE, pg.K_3, pg.K_RETURN]),
        ("arrivo", []),
    ]:
        for k in buttons:
            event(k)
        for _ in range(48 if fn == "motore" else 0):
            step(1 / 120, 0, 0)
        if fn in ("gara", "arrivo"):
            for _ in range(920 if fn == "gara" else 2400):
                step(1 / 120, race.time >= 0, 0)
                t += 1 / 120
        draw()
        pg.image.save(s, str(Path(__file__).with_name(fn + ".png")))
    assert mode == "result"


def play():
    global t, paused
    engine = Engine()
    pg.display.init()
    pg.display.set_caption("OCTANE   /   Pacific Motors")
    full = False
    screen = pg.display.set_mode((1440, 810), pg.RESIZABLE)
    import gamepad, comandi

    context = sys.modules[__name__]
    pad = gamepad.Pad()
    if not preview and traguardi.check(g, recover=True):
        save(g)
    notices = bacheca.Notices(g)
    timer = pg.time.Clock()
    acc = 0

    banner, until = "", 0
    listening = None
    started = None

    def dispatch(k):
        nonlocal full, screen, banner, until
        if k == "QUIT":
            return True
        if isinstance(k, str):
            k = comandi.key(k)
        if mode == "cabinet" and cabinet.edit and k == pg.K_m:
            event(k)
        elif k == pg.K_m:
            engine.muted = not engine.muted
            banner, until = ("AUDIO OFF" if engine.muted else "AUDIO ON"), t + 2
        elif k == pg.K_F6:
            engine.inside = not engine.inside
            banner, until = (
                ("ASCOLTO   ABITACOLO" if engine.inside else "ASCOLTO   ESTERNO"),
                t + 2,
            )
        elif k == pg.K_F5:
            banner, until = "MUSICA  " + engine.cycle(), t + 2
        elif k == pg.K_F11:
            full = not full
            screen = pg.display.set_mode(
                (0, 0) if full else (1440, 810), pg.FULLSCREEN if full else pg.RESIZABLE
            )
        elif k is not None:
            was_driving = mode in ("race", "trip") and not paused
            old_mode, cash = mode, g["cash"]
            work = yard.pending if mode == "yard" else ""
            previous_flash = yard.flash if mode == "yard" else None
            event(k)
            if work in ("fit", "scrap") and yard.flash != previous_flash:
                engine.hit("tools", 0.78)
            if (
                old_mode
                in (
                    "parts",
                    "tyres",
                    "ratios",
                    "setup",
                    "body",
                    "shelf",
                    "diagnosis",
                    "service",
                )
                and g["cash"] < cash
            ):
                engine.hit("tools", 0.78)
            if not was_driving and mode in ("race", "trip") and not paused:
                pad.ready = False

    while True:
        dt = min(0.08, timer.tick(60) / 1000)
        t += dt
        for e in pg.event.get():
            if e.type == pg.QUIT:
                return
            pad.device(e)
            if e.type == pg.KEYDOWN and dispatch(pad.keyboard(context, e.key)):
                return
        command = pad.poll(context, dt)
        if pad.disconnect or not pad.focus:
            if mode == "race" or (mode == "trip" and not trip.result):
                paused = True
            pad.disconnect = False
        elif dispatch(command):
            return
        keysdown = pg.key.get_pressed()
        gas, brake, steer = pad.drive()
        if not pad.page and pad.focus:
            gas = max(gas, keysdown[pg.K_SPACE])
            brake = max(brake, keysdown[pg.K_b])
            steer = keysdown[pg.K_RIGHT] - keysdown[pg.K_LEFT] or steer
            if mode in ("lot", "pit") and pad.cfg["enabled"] and pad.j:
                steer = steer or int("RIGHT" in pad.previous) - int(
                    "LEFT" in pad.previous
                )
            acc += dt
        actor = race if mode == "race" else trip if mode == "trip" else None
        before = (actor.me.cool, getattr(actor, "contacts", 0)) if actor else None
        while acc >= 1 / 120:
            step(1 / 120, gas, brake, steer)
            acc -= 1 / 120
        if actor and (
            actor.me.cool > before[0] or getattr(actor, "contacts", 0) > before[1]
        ):
            pad.buzz(1)
        moving = mode == "trip" and not paused and not trip.result
        racing = mode == "race" and not paused
        driving = moving or racing
        active = trip if moving else race
        quiet = paused or pad.page or not pad.focus
        audition = shelf.get("listen") if mode == "shelf" else None
        car = g["car"]
        if (
            mode == "ratios"
            and transmission["origin"] == "gallery"
            or mode == "tyres"
            and tyre_state["origin"] == "gallery"
        ):
            car = demo_car
        if audition is not listening:
            if audition:
                engine.ignite(audition)
            else:
                engine.shots.clear()
            listening = audition
        if driving and active is not started:
            started = active
            if active.me.speed < 1:
                engine.ignite(active.me.v)
        quiet = quiet or (audition is not None and shelf["stop"])
        engine.scene(
            (active if driving else soundcheck) if not quiet else None, audition or car
        )
        engine.music(
            "audition" if audition or soundcheck else mode,
            quiet,
            getattr(race, "won", False),
        )
        if quiet:
            engine.play(0, 0, 0)
        elif soundcheck:
            test = soundcheck.me
            engine.play(test.rpm, test.throttle, test.speed)
        elif audition:
            engine.play(*acustica.pull(shelf["elapsed"]), 0)
        elif mode == "ratios" and "sound" in transmission:
            engine.play(*transmission["sound"])
        elif mode == "tyres" and not pad.page and "sound" in tyre_state:
            engine.play(*tyre_state["sound"])
        else:
            engine.play(
                active.me.rpm if driving else 0,
                getattr(active.me, "throttle", gas) if driving else 0,
                active.me.speed if driving else 0,
            )
        draw()
        notices.tick(
            g,
            dt,
            mode in ("home", "result", "night", "boxes", "club", "book")
            and not pad.page
            and pad.focus
            and t >= until,
        )
        pad.overlay(context)
        if t < until:
            R(135, 31, 210, 17, 1)
            T(banner, 240, 35, 55, 1, True)
        w, h = screen.get_size()
        z = min(w / W, h / H)
        if z >= 1:
            z = int(z)
        screen.fill((7, 8, 15))
        screen.blit(
            pg.transform.scale(s, (int(W * z), int(H * z))),
            ((w - W * z) // 2, (h - H * z) // 2),
        )
        pg.display.flip()


t = 0.0
lift = 0.0
if __name__ == "__main__":
    if preview:
        photo()
    else:
        play()
