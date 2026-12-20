"""Percorso reale fra i Club e interazioni a piedi con salvataggi isolati."""

from verifica_scuderie import (
    key,
    p,
    motore,
    pg,
    deepcopy,
    patch,
    TemporaryDirectory,
    Path,
    json,
    teams,
    recupero,
)
import raduno, legami, club, viaggio, assetto
from verifica_modelli import frame


def walk(seconds, dx=0):
    for _ in range(round(120 * seconds)):
        p.t += 1 / 120
        p.step(1 / 120, 0, 0, dx)
    frame()


def run():
    g = p.g = motore.fresh(71)
    before = deepcopy(g)
    p.mode = "club"
    p.driver = 8
    key("r")
    lot = p.lot_walk
    assert lot.host == 8 and p.mode == "lot"
    first = frame()
    walk(0.5)
    assert frame() != first
    key("RETURN", "RIGHT", "RETURN")
    assert p.mode == "teams" and p.desk.page == 3 and p.desk.i == 8
    key("ESCAPE", "RETURN", "RETURN")
    assert (
        p.driver == 8
        and p.club_route == lot.course
        and p.mode == "club"
        and g == before
    )
    key("r", "DOWN")
    walk(1, -1)
    assert p.lot_walk.y == 213 and p.lot_walk.near() == 1
    key("RETURN")
    walk(3)
    key("RETURN", "RIGHT", "ESCAPE")
    assert p.lot_walk.near() == 0 and g == before
    key("RETURN", "LEFT")
    setup = p.lot_walk.setup["values"]
    g["cash"] = 0
    key("y")
    assert not g["car"].get("adjustable")
    g["cash"] = 950
    key("y", "x")
    assert g["cash"] == 855 and assetto.spec(g["car"]) == setup and g["jacket"] == 1
    assert json.loads(motore.savefile.read_text())["car"]["suspension"] == setup
    key("RETURN", "RIGHT", "y")
    assert g["cash"] == 855 and assetto.spec(g["car"]) != setup
    print("Dialogo, camminata, preventivo, annullamento, assetto e abbigliamento OK")
    g = p.g = motore.fresh(71)
    g["cash"] = 5000
    recupero.bid(g, 0, 0)
    for _ in range(9):
        teams.advance(g)
    p.mode = "club"
    p.driver = 8
    key("r")
    lot = p.lot_walk
    slot = next(
        j for j, (b, a) in enumerate(lot.bays) if b == "USATO" and a["driver"] == 8
    )
    while lot.near() != slot:
        key("TAB")
        walk(1.6)
    car = lot.vehicle(g, slot)
    key("RETURN", "RETURN", "y", "ESCAPE")
    assert p.mode == "lot" and g["garage"][-1][0] is car and car["serial"] == 89002
    assert all(lot.vehicle(g, j) is not car for j in range(len(lot.bays)))
    print("GTO #89002, trattativa e uscita dal piazzale OK")
    g = p.g = motore.fresh(71)
    p.mode = "trip"
    p.driver = 8
    p.paused = False
    q = p.trip = viaggio.Trip(g, 0, 0, False)
    i, r, z = q.contact
    assert raduno.call(g, i) is None
    for _ in range(12000):
        p.step(1 / 120, q.me.speed < 32, q.me.speed > 33, 0)
        if z < q.me.x < z + 1:
            frame()
        if q.result:
            break
    assert q.result == "ARRIVO" and raduno.call(g, i) == r
    frame()
    key("r", "RETURN", "RETURN")
    assert p.mode == "club" and p.driver == i and p.club_route == r
    base = deepcopy(g)
    del base["road_calls"]
    key("RETURN")
    assert p.race.reward == club.reward(base, i, r) + 75
    p.race.me.done = 15
    p.race.ai.done = 16
    p.race.finish(g)
    assert raduno.call(g, i) is None
    print("Trasferimento, chiamata, invito e scadenza OK")
    places = set()
    for seed in range(60):
        p.g = motore.fresh(seed)
        p.driver = seed % 44
        p.mode = "club"
        key("r")
        lot = p.lot_walk
        places.add(lot.place)
        lot.x = 448
        frame()
        assert lot.vehicle(p.g, 2) == club.vehicle_for(p.g, lot.host)
    assert len(places) == 6
    print("60 piazzali VGA e 6 luoghi OK")


if __name__ == "__main__":
    with (
        TemporaryDirectory() as tmp,
        patch.object(motore, "savefile", Path(tmp) / "test.json"),
    ):
        p.preview = False
        run()
