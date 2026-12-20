"""Premi di stagione. Il codice resta sul telaio anche se cambia proprietario."""

from typing import NamedTuple


class Edition(NamedTuple):
    key: str
    name: str
    needs: tuple
    ink: int
    trim: int
    emblem: str


editions = (
    Edition("sunfire", "FUOCO DEL SOLE", ("hat", "bonus"), 38, 72, "sun/SOL"),
    Edition("lightning", "FULMINE", ("fast", "manual", "close"), 54, 11, "bolt/100"),
    Edition(
        "tempest",
        "OCCHIO DEL CICLONE",
        ("storm", "alpine", "deluge"),
        102,
        55,
        "rain/SOS",
    ),
    Edition("duke", "DOPPIA CORONA", ("boss0", "boss1", "vega"), 71, 38, "crown/II"),
    Edition("phantom", "FANTASMA", ("nightwin", "exact"), 86, 104, "moon/00"),
    Edition(
        "dealer", "ASSO DI CUORI", ("haul", "stakes", "sliprain"), 37, 11, "key/ACE"
    ),
    Edition(
        "pacific",
        "ONDA PACIFICA",
        ("fee0", "fee1", "fee2", "miles"),
        53,
        71,
        "bridge/PCH",
    ),
    Edition(
        "iron",
        "FERRO E FUOCO",
        ("trio", "tuner", "racebox", "cool"),
        69,
        103,
        "gear/V8",
    ),
    Edition(
        "opal", "OPALE NERO", ("black", "chrome", "bronze", "paint"), 85, 72, "star/GEM"
    ),
    Edition("buffalo", "MANDRIA", ("pack", "muscle", "fleetwin"), 68, 74, "car/USA"),
    Edition(
        "legend", "MITO DEI CLUB", ("sweep0", "sweep1", "dynasty"), 70, 55, "flag/44"
    ),
    Edition("empire", "IMPERO", ("sixty", "repeat", "family"), 103, 72, "cup/LX"),
)
by_key = {e.key: e for e in editions}


def finish(v):
    return by_key.get(v.get("edition"))


def decorate(layer, e, colour, rear, front, dark):
    """Maschera sulla sola vernice prima di danni, aperture e proiezione."""
    b = 32 + 16 * colour
    i = editions.index(e)
    h = layer.get_height()
    # Strisce sagomate tra i passaruota, con filetti e ombre della carrozzeria.
    for x in range(rear + 18, front - 17):
        u = (x - rear - 18) / max(1, front - rear - 36)
        wave = abs((x % 24) - 12)
        dy = (
            int(7 * u),
            -int(u * 9) + (6 if u > 0.53 else 0),
            wave // 3,
            int(abs(u - 0.5) * 12),
            int(u * u * 9),
            int(7 * (1 - u)),
            wave // 2,
            0,
            int(8 * abs(2 * u - 1)),
            int(u * 4),
            0,
            0,
        )[i]
        for j in range(10):
            y = h - 28 + dy + j
            if not 0 <= y < h:
                continue
            old = layer.get_at_mapped((x, y))
            if not (old in (0, 2, 5) if dark else b <= old <= b + 11):
                continue
            color = e.trim if j in (0, 8) else e.ink if 2 <= j <= 6 else None
            if i == 10 and 1 <= j <= 8:
                color = (e.ink, e.trim)[((x + j) // 4 + j // 4) % 2]
            if i == 7 and (x + j // 2) % 12 < 4:
                color = 1
            if i == 11 and j in (3, 4, 5):
                color = 1
            if i == 9 and (x + j) % 19 < 4:
                color = None
            if i in (0, 4, 5) and (x + 2 * j) % 36 < 3:
                color = e.trim
            if color is not None:
                layer.set_at(
                    (x, y), color - (2 if not dark and color > 2 and old < b + 4 else 0)
                )
