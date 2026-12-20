"""Memoria sociale, premi, mercato e controlli in una stagione temporanea."""

from verifica_scuderie import (
    key,
    p,
    motore,
    club,
    teams,
    deepcopy,
    patch,
    TemporaryDirectory,
    Path,
    json,
)
import legami as b


def duel(g, i, r=0, win=True, clean=True):
    race = motore.Race(g, r, i)
    race.me.done = 15.1 if win else 15.4
    race.ai.done = 15.25
    race.contacts = int(not clean)
    race.me.x = race.ai.x = race.length
    before = g["cash"]
    race.finish(g)
    saved = deepcopy(g)
    race.finish(g)
    assert (
        g == saved and g["cash"] == before + (race.reward if win else 65) + race.bonus
    )
    return race


def checks():
    g = p.g = motore.fresh(71)
    g["cash"] = 5000
    p.mode = "home"
    p.driver = 8
    saved = deepcopy(g)
    key("F1", "TAB", "TAB", "TAB")
    assert p.desk.page == 3 and g == saved
    key("DOWN", "RETURN", "ESCAPE")
    assert g == saved
    host, r, _, end = b.meeting(g, 0)
    assert b.extra(g, host, r) == (125, 0)
    key("F1", "TAB", "TAB", "TAB", "UP", "UP", "RETURN")
    assert p.driver == host and p.club_route == r and p.mode == "club"
    duel(g, host, r)
    assert b.extra(g, host, r)[0] == 0 and b.rep(g, 0) == 8 and b.rep(g, 22) == 0
    m = b.memory(g, host)
    assert len(m["history"]) == 1
    key("F1", "TAB", "TAB", "TAB", "DOWN", "DOWN", "RETURN")
    assert m["reply"] and b.state(g, host) == "RIVALITA" and b.discount(g, host) == 0
    assert not b.answer(g, host, False)[0]
    invite = b.invitation(g, host)
    assert b.extra(g, host, invite[0])[1] == 100
    key("UP", "UP", "RETURN")
    assert p.club_route == invite[0]
    duel(g, host, p.club_route, False, False)
    assert not b.invitation(g, host) and b.rep(g, 0) == 2
    assert b.memory(motore.migrate(json.loads(json.dumps(g))), host) == m
    i = 8
    for _ in range(3):
        duel(g, i, 0, False)
        assert b.answer(g, i, False)[0]
    assert b.state(g, i) == "AMICIZIA" and b.discount(g, i) > 0
    p.driver = i
    key("F1", "TAB", "TAB", "TAB", "UP", "RETURN")
    n, j, cost = b.part(g, i)
    assert p.desk.confirm
    before = g["cash"]
    key("ESCAPE", "RETURN", "y")
    assert [n, j] in g["stock"] and g["cash"] == before - cost and not b.order(g, i)[0]
    assert motore.bill(g, n, j) == 0
    assert motore.mount(g, n, j) and g["car"][motore.keys[n]] == j
    key("ESCAPE")
    v = deepcopy(club.vehicle_for(g, 2))
    v["passport"] = {}
    listing = dict(driver=i, car=v, price=1300, end=g["day"] + 3)
    g["club_sales"] = [listing]
    before = g["cash"]
    assert not teams.purchase(g, listing, 13)[0]
    key("F1", "TAB", "TAB", "RETURN", "LEFT", "y")
    assert p.desk.confirm and p.desk.counter and g["cash"] == before
    key("ESCAPE", "RETURN", "RIGHT", "y")
    assert g["cash"] == before - 1287 and v["passport"]["paid"] == 1287
    assert (
        json.loads(motore.savefile.read_text())["garage"][-1][0]["serial"]
        == v["serial"]
    )
    for _ in range(8):
        duel(g, i)
    assert len(b.memory(g, i)["history"]) == 6 and b.memory(g, i)["heat"] <= 100
    for _ in range(4):
        teams.advance(g)
    assert b.invitation(g, i) is None
    print("Legami, raduno, rivincita, reputazione, ricambi e prezzo privato OK")


if __name__ == "__main__":
    with (
        TemporaryDirectory() as tmp,
        patch.object(motore, "savefile", Path(tmp) / "save.json"),
    ):
        p.preview = False
        checks()
