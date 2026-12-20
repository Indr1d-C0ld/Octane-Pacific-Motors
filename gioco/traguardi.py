"""Registro per stagione. Chiavi persistenti indipendenti dall'ordine delle pagine."""

from dataclasses import dataclass
from leggende import editions
from modelli import family, mid

groups = (
    "CARRIERA",
    "AL VOLANTE",
    "DUE CLUB",
    "LA POSTA",
    "COSTA",
    "GRUDGE NIGHT",
    "RIMESSA",
    "MOTORI",
    "TELAIO",
    "CUSTOM",
    "LEGGENDE",
)


@dataclass(frozen=True)
class Goal:
    key: str
    title: str
    text: str
    value: int
    limit: int


def record(g, **flags):
    for key, yes in flags.items():
        if yes:
            g.setdefault("feats", {})[key] = 1


def race(g, r, win):
    if not win:
        return
    v = r.me.v
    record(
        g,
        drag=r.course == 0,
        hill=r.course == 1,
        passo=r.course == 2,
        rain=r.wet,
        free=r.course == 2 and not getattr(r, "used_assist", r.assist),
        storm=r.course == 2
        and r.wet
        and not getattr(r, "used_assist", r.assist)
        and not r.contacts
        and not r.crash,
        manual=r.manual and v["box"] != 3,
        close=r.ai.done is not None and r.ai.done - r.me.done <= 0.1000001,
        street=v["rubber"] == 0,
        three=v["box"] == 2,
        bonus=r.bonus,
        muscle=mid(v) >= 52,
        ten=r.stake == 10,
        quarter=r.stake == 25,
        half=r.stake == 50,
        hundred=r.stake == 100,
        big=r.stake == 150,
        wetbet=r.stake and r.wet,
        climbbet=r.stake and r.course == 1,
        passbet=r.stake and r.course == 2,
        sliprain=r.stake == "AUTO" and r.wet,
    )
    if isinstance(r.stake, int):
        f = g["feats"]
        f["stakes"] = f.get("stakes", 0) + r.stake


def trip(g, r):
    record(
        g,
        clean=not r.hits,
        fog=r.wet,
        alpine=r.kind == 1 and not r.hits and not getattr(r, "used_assist", r.assist),
        deluge=r.wet and r.earned and not r.hits,
        west=r.target == 0,
        east=r.target == 1,
    )
    f = g["feats"]
    f["trips"] = f.get("trips", 0) + 1


def catalog(g):
    out = []
    f = g.get("feats", {})

    def add(key, title, text, n=None, limit=1):
        if n is None:
            n = f.get(key, 0)
        out.append(
            Goal(key, title, text, int(bool(n)) if limit == 1 else int(n), limit)
        )

    hist = g["history"]
    wins = [r for r in hist if r[2]]
    streak = best = 0
    for row in hist:
        streak = streak + 1 if row[2] else 0
        best = max(best, streak)
    add(
        "finish",
        "BANDIERA",
        "TAGLIA IL TRAGUARDO IN UN DUELLO",
        any(r[3] for r in hist),
    )
    add("win", "PRIMA FIRMA", "VINCI UN DUELLO", g["wins"])
    add("hat", "TRIPLETTA", "VINCI TRE DUELLI DI FILA", best, 3)
    add(
        "revenge",
        "RIVINCITA",
        "BATTI CHI TI HA APPENA BATTUTO NEL DUELLO PRECEDENTE",
        any(a[1] == b[1] and not a[2] and b[2] for a, b in zip(hist, hist[1:])),
    )
    add(
        "fleetwin",
        "TRE CHIAVI",
        "VINCI DUELLI CON TRE TELAI DIVERSI",
        len({r[4] for r in wins if len(r) > 4}),
        3,
    )
    add("tenwins", "DOPPIA CIFRA", "VINCI DIECI DUELLI", g["wins"], 10)
    add(
        "record",
        "TRE CRONO",
        "REGISTRA UN TEMPO SU TUTTI I PERCORSI DA DUELLO",
        len(g["record"]),
        3,
    )
    add(
        "fast",
        "QUARTO LAMPO",
        "CORRI I 402 M IN MENO DI 15 SECONDI IN DUELLO",
        g["record"].get("402", 999) < 15,
    )
    add("cash", "TESORETTO", "METTI DA PARTE $3000", g["cash"], 3000)
    add(
        "crowd",
        "NOTORIETA",
        "BATTI DIECI AVVERSARI DIVERSI NEI DUELLI",
        len({r[1] for r in wins}),
        10,
    )
    add("vega", "RE DELLA CONTEA", "BATTI VEGA", g.get("titles"))
    add(
        "dynasty", "DINASTIA", "CONQUISTA TRE TITOLI CONTRO VEGA", g.get("titles", 0), 3
    )

    add("drag", "SEMAFORO", "VINCI SUI 402 M")
    add("hill", "SCALATORE", "VINCI IN COLLINA")
    add("passo", "TORNANTI", "VINCI SUL PASSO")
    add("rain", "ACQUAZZONE", "VINCI SOTTO LA PIOGGIA")
    add("manual", "POLSO", "VINCI CAMBIANDO A MANO CON UN CAMBIO MANUALE")
    add("street", "DI SERIE", "VINCI CON GOMME STRADALI")
    add("three", "LUNGO RESPIRO", "VINCI CON IL TRE MARCE LUNGO")
    add("bonus", "FUORI BUSTA", "VINCI CON IL BONUS DEL GIORNO")
    add("muscle", "PESO MASSIMO", "VINCI CON UNA DELLE OTTO MUSCLE EXTRA")
    add("free", "MANI LIBERE", "VINCI SUL PASSO SENZA STERZO ASSISTITO")
    add("close", "UN SOFFIO", "BATTI IL RIVALE PER UN DECIMO DI SECONDO O MENO")
    add("storm", "TEMPESTA", "VINCI SUL PASSO BAGNATO SENZA ASSISTENZA URTI O USCITE")
    club = g.get("club", {})
    beaten = {int(i) for i, a in club.items() if a["wins"]}
    for k, name in enumerate(("SUNSET", "STARLITE")):
        base = k * 22
        num = sum(base <= i < base + 22 for i in beaten)
        entries = [a for i, a in club.items() if base <= int(i) < base + 22]

        def local(key, title, text, n, target=1):
            add(key + str(k), title, name + " / " + text, n, target)

        local("debut", "AL TRAMONTO" if not k else "AL NEON", "BATTI UN PILOTA", num)
        local(
            "runs",
            "HABITUE" if not k else "SECONDA CASA",
            "AFFRONTA SEI PILOTI DIVERSI",
            len(entries),
            6,
        )
        local(
            "duels",
            "OSSERVATO" if not k else "SVEGLIA",
            "BATTI LO STESSO PILOTA TRE VOLTE",
            max([0] + [a["wins"] for a in entries]),
            3,
        )
        local(
            "allroads",
            "VECCHI AMICI" if not k else "OMBRA",
            "REGISTRA TRE TEMPI SU PERCORSI DIVERSI CON LO STESSO RIVALE",
            max([0] + [len(a["best"]) for a in entries]),
            3,
        )
        local(
            "boss",
            "SOLE ROSSO" if not k else "STELLA POLARE",
            "BATTI IL FINALISTA",
            base + 21 in beaten,
        )
        local(
            "sweep",
            "ULTIMO RAGGIO" if not k else "CIELO PIENO",
            "BATTI TUTTI I 22 PILOTI",
            num,
            22,
        )
    for key, title, n in zip(
        ("ten", "quarter", "half", "hundred", "big"),
        ("SPICCIOLI", "UN QUARTO", "MEZZO CENTONE", "BENJAMIN", "POSTA MASSIMA"),
        (10, 25, 50, 100, 150),
    ):
        add(key, title, f"VINCI UN DUELLO CON ${n} IN PALIO")
    add("wetbet", "CARTA BAGNATA", "VINCI UNA SCOMMESSA SOTTO LA PIOGGIA")
    add("climbbet", "IN SALITA", "VINCI UNA SCOMMESSA IN COLLINA")
    add("passbet", "SENZA RETE", "VINCI UNA SCOMMESSA SUL PASSO")
    add(
        "stakes", "BANCO", "VINCI $500 IN TOTALE DI SOLE POSTE", f.get("stakes", 0), 500
    )
    slips = [r for r in g.get("transfers", []) if r[2]]
    add("slip", "LIBRETTO", "VINCI UNA VETTURA IN PALIO", slips)
    add(
        "haul",
        "TRASPORTATORE",
        "VINCI TRE VETTURE DIVERSE IN PALIO",
        len({r[3] for r in slips}),
        3,
    )
    add("sliprain", "INCHIOSTRO", "VINCI UNA VETTURA SUL BAGNATO")
    for i, name in enumerate(("LITORANEA", "PASSO ALTO", "ACQUEDOTTO")):
        add(
            "road" + str(i),
            ("SALSEDINE", "IN QUOTA", "ARCHI")[i],
            "COMPLETA IL TRASFERIMENTO VIA " + name,
            str(i) in g.get("coast_best", {}),
        )
        add(
            "fee" + str(i),
            ("POSTINO", "CORRIERE", "ESPRESSO")[i],
            "INCASSA IL PREMIO SU " + name,
            str(i) in g.get("runs_coast", {}),
        )
    add("clean", "IMMACOLATA", "FINISCI UN TRASFERIMENTO SENZA URTI")
    add("fog", "TERGI", "ARRIVA A DESTINAZIONE CON LA PIOGGIA")
    add("alpine", "ALPINISTA", "PASSO ALTO SENZA URTI NE STERZO ASSISTITO")
    add(
        "return",
        "ANDATA E RITORNO",
        "COMPLETA TRASFERIMENTI IN ENTRAMBE LE DIREZIONI",
        f.get("west", 0) + f.get("east", 0),
        2,
    )
    add("miles", "PENDOLARE", "COMPLETA DIECI TRASFERIMENTI", f.get("trips", 0), 10)
    add("deluge", "DILUVIO", "OTTIENI IL PREMIO SU STRADA BAGNATA SENZA URTI")
    nights = g.get("night_history", [])
    logs = [r[4] for r in nights]
    if g.get("night") and not g["night"].get("closed"):
        logs.append(g["night"]["log"])
    heats = [a for log in logs for a in log[1:] if a["won"]]
    gap = min([999] + [a["et"] - a["limit"] for a in heats if a["et"] >= a["limit"]])
    add(
        "qual",
        "NOTTAMBULO",
        "SUPERA LA QUALIFICA NOTTURNA",
        any(log and log[0]["won"] for log in logs),
    )
    add("heat", "SFIDA AL BUIO", "VINCI UNA MANCHE DOPO LA QUALIFICA", heats)
    add(
        "dial",
        "METRONOMO",
        "VINCI ENTRO 5 CENTESIMI DAL LIMITE SENZA SCENDERE SOTTO",
        gap <= 5,
    )
    add("exact", "AL CENTESIMO", "VINCI ESATTAMENTE SUL LIMITE DICHIARATO", gap == 0)
    add(
        "break",
        "SANGUE FREDDO",
        "VINCI QUANDO IL RIVALE SCENDE SOTTO IL LIMITE E TU NO",
        any(a["reason"] == "RIVALE SOTTO LIMITE" for a in heats),
    )
    add(
        "fair",
        "TESTA A TESTA",
        "VINCI UNA MANCHE CON ENTRAMBI I TEMPI VALIDI",
        any(a["reason"] == "TRAGUARDO" for a in heats),
    )
    add(
        "nightcars",
        "DOPPIO TURNO",
        "SUPERA LE QUALIFICHE CON DUE AUTO IN TORNEI CONCLUSI",
        len({r[1] for r in nights if r[4] and r[4][0]["won"]}),
        2,
    )
    add(
        "semis",
        "ULTIMI QUATTRO",
        "CHIUDI FRA I PRIMI QUATTRO",
        any(0 < r[2] <= 4 for r in nights),
    )
    add(
        "final",
        "LUCI ALTE",
        "CHIUDI FRA I PRIMI DUE",
        any(0 < r[2] <= 2 for r in nights),
    )
    add(
        "nightwin",
        "RE DI MEZZANOTTE",
        "VINCI LA GRUDGE NIGHT",
        any(r[2] == 1 for r in nights),
    )
    add(
        "nightclub",
        "VAMPIRO",
        "VINCI DIECI MANCHE ESCLUSE LE QUALIFICHE",
        len(heats),
        10,
    )
    add(
        "repeat",
        "ECLISSE",
        "VINCI DUE TORNEI CON AUTO DIVERSE",
        len({r[1] for r in nights if r[2] == 1}),
        2,
    )

    cars = [g["car"]] + [a[0] for a in g["garage"]]
    models = {mid(v) for v in cars}
    add("garage", "IN COPPIA", "POSSIEDI DUE AUTO", len(cars), 2)
    add("bay", "MURATORE", "AMPLIA LA RIMESSA", g.get("bays", 4) > 4)
    add("fav", "PUPILLA", "SEGNA UNA PREFERITA", any(v.get("favorite") for v in cars))
    add(
        "trade",
        "PASSAGGIO",
        "ACQUISISCI UNA VETTURA IN PERMUTA",
        any(v.get("received", [0, ""])[1] == "PERMUTA" for v in cars),
    )
    add("sold", "CAMBIO VITA", "VENDI O PERMUTA TRE AUTO", len(g["sold"]), 3)
    add(
        "spares",
        "RICAMBISTA",
        "CONSERVA CINQUE RICAMBI FRA LE SCORTE",
        len(g["stock"]) + sum(len(a[1]) for a in g["garage"]),
        5,
    )
    add(
        "family",
        "DETROIT",
        "RIUNISCI GM FORD CHRYSLER E AMC",
        len({family(v) for v in cars}),
        4,
    )
    add(
        "era",
        "DUE EPOCHE",
        "RIUNISCI UN MODELLO SR1 E UNO SR2",
        min(models) < 26 and any(26 <= j < 48 for j in models),
    )
    add(
        "odo",
        "CONTACHILOMETRI",
        "ACCUMULA 10 KM CON UNA SOLA VETTURA",
        max(v.get("roadbook", {}).get("metres", 0) for v in cars),
        10000,
    )
    add("museum", "MUSEO", "RIUNISCI DODICI MODELLI DIVERSI", len(models), 12)
    add(
        "pack",
        "BRANCO",
        "RIUNISCI LE OTTO MUSCLE EXTRA",
        sum(i >= 52 for i in models),
        8,
    )
    add("sixty", "PACIFIC MOTORS", "RIUNISCI TUTTI I SESSANTA MODELLI", len(models), 60)
    units = [v["unit"] for v in cars if v.get("unit")]
    for i, title in enumerate(("SEI CILINDRI", "SMALL BLOCK", "BIG BLOCK")):
        add(
            "block" + str(i),
            title,
            "POSSIEDI UN MOTORE DA BANCO " + ("V6", "V8 PICCOLO", "V8 GRANDE")[i],
            any(u["e"] == i for u in units),
        )
    for i, title in enumerate(
        (
            "TRIADE",
            "DOPPIO QUATTRO",
            "PISTA",
            "GALLERIA",
            "DOPPIO RAM",
            "AGO",
            "SOFFIANTE",
        ),
        2,
    ):
        add(
            "feed" + str(i),
            title,
            "MONTA AL BANCO UN COLLETTORE "
            + (
                "TRIPLO 2C",
                "DOPPIO 4C",
                "CORSA",
                "TUNNEL RAM",
                "DUAL RAM",
                "INIEZIONE",
                "COMPRESSORE",
            )[i - 2],
            any(u["m"] == i for u in units),
        )
    add(
        "crate",
        "IN CASSA",
        "CONSERVA UN MOTORE SMONTATO",
        any(v.get("crates") for v in cars),
    )
    add(
        "trio",
        "SCUDERIA",
        "RIUNISCI I TRE TIPI DI BLOCCO MONTATI",
        len({u["e"] for u in units}),
        3,
    )

    def has(key, title, text, **spec):
        add(
            key,
            title,
            text,
            any(all(v.get(k, 0) == n for k, n in spec.items()) for v in cars),
        )

    has("axle", "CORTISSIMO", "MONTA IL PONTE 4.11", axle=2)
    has("pad", "MORSA", "ABBINA DISCHI E MESCOLE CORSA", brakes=1, lining=2)
    has("track", "GRIP", "ABBINA SLICK E ASSETTO RIBASSATO", rubber=2, low=1)
    has(
        "water",
        "INTAGLI",
        "ABBINA GOMME PIOGGIA E SMORZAMENTO MORBIDO",
        rubber=1,
        damping=1,
    )
    has("auto", "RELAX", "MONTA IL CAMBIO AUTOMATICO", box=3)
    has("five", "CINQUINA", "ABBINA CINQUE MARCE E FRIZIONE RINFORZATA", box=1, disc=1)
    has("racebox", "INNESTI", "ABBINA QUATTRO CORSA E BIDISCO", box=4, disc=2)
    has(
        "cool",
        "GHIACCIO",
        "ABBINA CAMME CORSA E RADIATORE IN ALLUMINIO",
        cam=2,
        cooling=1,
    )
    has(
        "firm",
        "BINARIO",
        "ABBINA SMORZAMENTO RIGIDO E ASSETTO RIBASSATO",
        damping=2,
        low=1,
    )
    add(
        "ratios",
        "SU MISURA",
        "POSSIEDI UN CAMBIO CON RAPPORTI PERSONALIZZATI",
        any(v.get("gear_sets") for v in cars),
    )
    add(
        "susp",
        "GEOMETRA",
        "POSSIEDI SOSPENSIONI PERSONALIZZATE",
        any(v.get("suspension") for v in cars),
    )
    add(
        "tuner",
        "INGEGNERE",
        "RIUNISCI RAPPORTI E SOSPENSIONI PERSONALIZZATI SULLA STESSA AUTO",
        any(v.get("gear_sets") and v.get("suspension") for v in cars),
    )
    has("stripe", "FASCE", "SFOGGIA UNA LIVREA A FASCE", livery=1)
    has("num", "NUMERO UNO", "POSSIEDI UNA LIVREA NUMERATA", livery=2)
    has("chop", "CHOP TOP", "ABBASSA IL TETTO", chop=1)
    has("bare", "NUDA", "RIMUOVI ENTRAMBI I PARAURTI", bare_front=1, bare_rear=1)
    has("ivory", "AVORIO", "SCEGLI IL PADIGLIONE AVORIO", roofpaint=1)
    has("black", "VINILE", "ABBINA IL VINILE ALLE FIANCATE ORO", roofpaint=2, darts=1)
    has(
        "bronze",
        "FONDERIA",
        "ABBINA PADIGLIONE BRONZO E FIANCATE RAME",
        roofpaint=3,
        darts=3,
    )
    has(
        "chrome",
        "SPECCHIO",
        "ABBINA COFANO CROMATO E FIANCATE GHIACCIO",
        scoop=2,
        darts=2,
    )
    has("pipes", "FIAMMATE", "ABBINA SCARICO LATERALE E PRESA ARIA", pipes=2, scoop=1)
    has(
        "seven",
        "SETTE RAZZE",
        "ABBINA CERCHI A SETTE RAZZE E SCARICO DOPPIO",
        rim=2,
        pipes=1,
    )
    add(
        "paint",
        "ARCOBALENO",
        "RIUNISCI CINQUE COLORI DI CARROZZERIA",
        len({v["color"] for v in cars}),
        5,
    )
    add(
        "rims",
        "CERCHIA",
        "RIUNISCI CINQUE TIPI DI CERCHI",
        len({v["rim"] for v in cars}),
        5,
    )
    # Contano anche i requisiti conquistati in passato con auto ormai vendute.
    earned = set(g.get("awards", {})) | {a.key for a in out if a.value >= a.limit}
    numbers = {a.key: f"#{n:03}" for n, a in enumerate(out, 1)}
    for edition in editions:
        add(
            edition.key,
            edition.name,
            "CONQUISTA I TROFEI " + " ".join(numbers[k] for k in edition.needs),
            sum(k in earned for k in edition.needs),
            len(edition.needs),
        )
    return out


def check(g, recover=False):
    new = []
    for goal in catalog(g):
        if goal.value >= goal.limit and goal.key not in g.get("awards", {}):
            g.setdefault("awards", {})[goal.key] = dict(
                day=None if recover else g["day"], read=False
            )
            new.append(goal.key)
    return new
