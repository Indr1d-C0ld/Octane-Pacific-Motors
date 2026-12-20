"""Trasferimenti, fermate e sprite senza scritture sulla stagione del giocatore."""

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
)
from verifica_modelli import frame
import figure, club, viaggio, circolazione, arte


def cast():
    seen = set()
    for i in range(44):
        frames = set()
        for j in range(16):
            img = figure.sprite(i, 0, 37, j, "walk", False, 1, 88)
            assert img.get_bitsize() == 8 and img.get_bounding_rect().bottom <= 84
            frames.add(pg.image.tobytes(img, "P"))
        assert len(frames) >= 12
        seen.add(
            pg.image.tobytes(figure.sprite(i, 0, 37, 0, "idle", False, 1, 88), "P")
        )
    assert len(seen) == 44 and arte.s is p.s
    looks = {
        pg.image.tobytes(figure.sprite(-1, i, c, 2, "wave", False, 1, 88), "P")
        for i in range(4)
        for c in (37, 52, 69, 85, 101, 117)
    }
    assert len(looks) == 24
    print("44 figure distinte, 704 pose di camminata, 24 combinazioni del giocatore OK")


def checks():
    g = p.g = motore.fresh(71)
    p.mode = "club"
    p.driver = 8
    key("r", "v", "x", "ESCAPE")
    assert g["outfit"] == 1 and g["jacket"] == 1
    p.mode = "itinerary"
    p.route_choice = 0
    key("t", "RETURN")
    assert not p.trip.traffic.cars
    key("ESCAPE", "r", "t", "RETURN")
    q = p.trip
    t = q.traffic
    assert t.rival.v == club.vehicle_for(g, q.contact[0]) and t.enabled
    before = deepcopy(g)
    q.time = 1
    a = q.me
    a.x = t.stop
    a.speed = 20
    key("p")
    assert p.mode == "trip" and g == before
    a.speed = 8
    a.v.update(wear=13, nose=12)
    startwear = a.v["wear"] - q.tyres
    key("p")
    assert p.mode == "pit"
    start = q.time
    key("RETURN", "RETURN", "ESCAPE")
    assert t.bought > 0 and abs(q.initial + t.bought - a.v["fuel"]) < 1e-6
    key("TAB")
    for _ in range(240):
        p.step(1 / 120, 0, 0)
    key("RETURN")
    assert p.pit.open
    saved = g["cash"]
    g["cash"] = 0
    key("y")
    assert a.v["nose"] == 12
    g["cash"] = saved
    key("y", "y", "ESCAPE", "ESCAPE")
    assert (
        p.mode == "trip"
        and q.time == start
        and a.v["nose"] == 0
        and a.v["wear"] - q.tyres == startwear
    )
    assert g["cash"] == saved - 50
    assert json.loads(motore.savefile.read_text())["car"]["nose"] == 0
    assert [circolazione.fine(n) for n in (120, 121, 135, 136, 155, 156)] == [
        0,
        20,
        20,
        50,
        50,
        75,
    ]
    before = g["cash"]
    a.x = t.radar - 0.1
    a.speed = 40
    p.step(1 / 120, 0, 0)
    assert t.paid == 50 and g["cash"] == before - 50
    assert not t.settle(g) and len(g["tickets"]) == 1
    print("Traffico opzionale, sosta, fondi, rifornimento, usura, multa singola OK")
    for speed in (25, 40):
        g = p.g = motore.fresh(71)
        q = p.trip = viaggio.Trip(g, 0, 0, False)
        b = q.traffic.cars[0]
        a = q.me
        a.side = b.side
        a.speed = speed
        a.x = b.x - 4.1
        q.traffic.tick(q, a.x - 0.5, 1 / 120)
        assert q.hits == 1 and a.speed < speed and a.v["nose"] > 0
        if speed == 25:
            loss = a.v["nose"]
        else:
            assert a.v["nose"] > loss
        frame()
    print("Contatto longitudinale, impulso e gravita del danno OK")


if __name__ == "__main__":
    with (
        TemporaryDirectory() as tmp,
        patch.object(motore, "savefile", Path(tmp) / "test.json"),
    ):
        p.preview = False
        cast()
        checks()
