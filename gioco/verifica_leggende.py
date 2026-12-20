"""Verifiche della vetrina su stagione isolata, 60 scocche e 5 tinte."""

from verifica_modelli import p, frame, deepcopy, pg
import livrea, leggende, comandi, motore, traguardi, parco
from riviera import tail
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
import json


def key(*names):
    for name in names:
        p.event(comandi.key(name))
        frame()


def graphics():
    for i in range(60):
        for c in range(5):
            ref = livrea.layers(i, c)[0]
            raw = pg.image.tobytes(ref, "P")
            seen = {raw}
            for e in leggende.editions:
                a = livrea.enamel(i, c, 0, 0, 0, e)
                data = pg.image.tobytes(a, "P")
                assert data not in seen, (i, c, e.key)
                assert data.count(b"\xff") == raw.count(b"\xff")
                seen.add(data)
            assert raw == pg.image.tobytes(ref, "P")
    print("3600 combinazioni distinte per scocca e tinta, trasparenze intatte")


def test():
    g = p.g = motore.fresh(71)
    original = deepcopy(g)
    key("F8", "RETURN", "h", "p", "ESCAPE")
    assert p.mode == "home" and g == original
    g["awards"] = {k: dict(day=1, read=True) for k in ("hat", "bonus")}
    assert traguardi.check(g) == ["sunfire"] and not traguardi.check(g)
    g["garage"] = [[dict(g["car"], serial=23, model=25, livery=2), []]]
    saved = deepcopy(g)
    key("g", "F7", "PAGEUP", "F8")
    assert p.cabinet.i == 0 and p.cabinet.v is g["garage"][0][0]
    key("TAB", "RIGHT", "RETURN", "LEFT", "p", "m", "u", "s", "ESCAPE")
    assert g == saved
    with (
        TemporaryDirectory() as d,
        patch.object(motore, "savefile", Path(d) / "save.json"),
    ):
        p.preview = False
        key("RETURN", "p", "m", "u", "s", "6", "5", "RETURN")
        v = g["garage"][0][0]
        assert v["plate"] == "MUS65" and v["edition"] == "sunfire"
        assert g["car"] == original["car"] and g["cash"] == 950 and g["day"] == 1
        assert json.loads(motore.savefile.read_text())["garage"][0][0] == v
        for yaw in (-0.4, 0, 0.4):

            def shot(v):
                return pg.image.tobytes(tail(motore.Run(v), 1, False, yaw), "P")

            assert shot(v) != shot(dict(v, plate="ABC")) and shot(v) != shot(
                dict(v, edition=None)
            )
        key("p", "DELETE", "UP", "RIGHT", "UP", "RETURN")
        assert v["plate"] == "AA"
        key("p", "DELETE", "RETURN", "x")
        assert v == saved["garage"][0][0]
        key("RETURN", "ESCAPE", "ESCAPE", "RETURN")
        assert p.mode == "home" and g["car"] is v
        assert motore.mount(g, 12, 2) and "edition" not in v
        p.preview = True
    print("Premi, riserva, targa, annullamento, persistenza, ripristino e 3 angoli OK")


if __name__ == "__main__":
    test()
    graphics()
