"""Comandi contestuali. Le azioni passano tutte per lo stesso gestore della tastiera."""

import pygame as pg


def actions(p):
    m = p.mode
    if m == "pit":
        if p.pit.open:
            return "y RIPARA,ESCAPE CHIUDI"
        return "RETURN ENTRA,TAB POSTO,ESCAPE RIPARTI"
    if m == "lot":
        if p.lot_walk.page == "tune":
            return "y MONTA,ESCAPE ANNULLA"
        if p.lot_walk.page:
            return "RETURN SCEGLI,ESCAPE CHIUDI"
        return "RETURN INTERAGISCI,TAB PROSSIMO,x GIACCA,v STILE,ESCAPE CLUB"
    if m == "trip" and p.trip.result == "ARRIVO":
        return "RETURN CLUB,r RADUNO,ESCAPE INDIETRO"
    if m == "teams":
        if p.desk.confirm:
            return "y CONFERMA,ESCAPE ANNULLA"
        return (
            "RETURN "
            + ("VAI AL CLUB", "VISITA", "ACQUISTA", "SCEGLI")[p.desk.page]
            + ",TAB SCHEDA,x SEGUI,f FILTRO,ESCAPE INDIETRO"
        )
    if m == "yard":
        if p.yard.pending:
            return "y CONFERMA,ESCAPE ANNULLA"
        if p.yard.inventory:
            return "RETURN MONTA,ESCAPE INDIETRO"
        if p.yard.bench:
            return "RETURN MONTA,TAB ASTE,f FONTE,c CONSEGNA,r SMONTA,i SCORTE,ESCAPE INDIETRO"
        return "RETURN OFFRI,TAB CANTIERE,p LASCIA,i SCORTE,ESCAPE INDIETRO"
    if m == "passport":
        if p.folder.confirm:
            return "y CONFERMA,ESCAPE ANNULLA"
        return (
            "RETURN PERIZIA,TAB SCHEDA,ESCAPE INDIETRO"
            if p.folder.origin == "market" and not p.folder.v["passport"].get("checked")
            else "RETURN AVANTI,TAB SCHEDA"
            + (",x CESSIONI" if p.folder.origin != "market" else "")
            + ",ESCAPE INDIETRO"
        )
    if m == "cabinet":
        if p.cabinet.edit:
            return "RETURN SALVA,DELETE AZZERA,BACKSPACE CANCELLA,ESCAPE ANNULLA"
        return (
            "RETURN APPLICA,TAB VISTA,p TARGA,h REQUISITI,x RIPRISTINA,ESCAPE INDIETRO"
        )
    if m == "awards":
        return "RETURN SEGNA LETTO,f FILTRO,h INDIZIO,PAGEUP PRECEDENTE,PAGEDOWN SUCCESSIVA,ESCAPE INDIETRO"
    if m == "race" or (m == "trip" and not p.trip.result):
        if p.paused:
            return "ESCAPE RIPRENDI,r RITIRO" + (
                ",p SOSTA" if m == "trip" and p.trip.traffic.available(p.trip) else ""
            )
        if m == "race" and p.practice:
            return "ESCAPE RIENTRA,a CAMBIO,s ASSISTENZA"
        if m == "trip" and p.trip.traffic.available(p.trip):
            return "ESCAPE PAUSA,a CAMBIO,s ASSISTENZA,p SOSTA"
        return "ESCAPE PAUSA,a CAMBIO" + (
            ",s ASSISTENZA" if m == "trip" or p.race.route else ""
        )
    if (
        m == "setup"
        and p.ride["confirm"]
        or m == "ratios"
        and p.transmission["confirm"]
        or m == "tyres"
        and p.tyre_state["confirm"]
        or m == "contract"
        and p.signing
        or m == "body"
        and p.booth_state["confirm"]
        or m == "shelf"
        and p.shelf["confirm"]
        or m in ("sale", "expand", "service")
    ):
        return "y CONFERMA,ESCAPE ANNULLA"
    if m == "tyres" and p.tyre_state.get("detail"):
        return (
            "RETURN ESEGUI,TAB LAVORO"
            + (",f FORATURA" if p.tyre_state["origin"] == "gallery" else "")
            + ",ESCAPE BANCO"
        )
    if m == "diagnosis" and p.previous == "boxes":
        return "RETURN PREVENTIVO,a PROVA SONORA,ESCAPE INDIETRO"
    if m == "diagnosis" and p.previous != "home" or m == "club_car":
        return "ESCAPE INDIETRO,a PROVA SONORA"
    if m == "night":
        if p.leave_night:
            return "ESCAPE ANNULLA,r RITIRO"
        if p.night_times:
            return "RETURN CHIUDI"
        return "RETURN CONTINUA,TAB TEMPI,a CAMBIO,p BENZINA,ESCAPE INDIETRO"
    if m == "boxes" and p.collection["grid"]:
        return "RETURN DETTAGLIO,TAB PAGINA,x PREFERITA,o ORDINA,b FISSA PER F3,ESCAPE INDIETRO"
    if m == "shelf":
        return (
            "RETURN MONTA,TAB BANCO E SCORTE,x ESPLOSO,SPACE FERMA"
            + (
                ",r REVISIONA,t TRASFERISCI,v VENDI"
                if p.shelf["tab"]
                else ",a ASCOLTA PROPOSTA,s ASCOLTA IN AUTO"
            )
            + ",ESCAPE INDIETRO"
        )
    if m == "angles":
        return "RETURN OSCILLA,b STOP,r RUOTE,TAB CENTRA,d SIMULA URTO,ESCAPE ESCI"
    if m == "compare":
        return (
            "RETURN INDIETRO,"
            + ("x PILOTA B," if p.comparison["skills"] else "")
            + "f METEO,ESCAPE ESCI"
        )
    return {
        "setup": "RETURN MONTA,x PROFILO,TAB SERIE,f FONDO,r PROVA,ESCAPE ESCI",
        "ratios": "RETURN MONTA,x DOS,TAB SERIE,f METEO,r PROVA,ESCAPE ESCI",
        "tyres": "RETURN APPLICA,TAB RIPETI PROVA,q QUATTRO RUOTE,ESCAPE INDIETRO",
        "home": "RETURN APRI,r CLUB,c CARROZZERIA,l COLLEZIONE,b MOTORI E SCORTE,w GOMMISTA,i TRASMISSIONE,o ASSETTO,g RIMESSA,p BENZINA,h GRUDGE NIGHT,d DIAGNOSI,e MOTORE,k KIT,j MUSCLE,n EXTRA",
        "parts": "RETURN MONTA,b MOTORI E SCORTE,e MOTORE,u RECUPERO,w GOMMISTA,i TRASMISSIONE,o ASSETTO,ESCAPE INDIETRO",
        "market": "RETURN PERMUTA,o OFFERTA,d DIAGNOSI,c COMPRA SENZA PERMUTA,ESCAPE INDIETRO",
        "boxes": "RETURN USA AUTO,TAB SCHEDA,g PARCO AUTO,SPACE PAGINA,t PROVA LIBERA,d DIAGNOSI,e MOTORE,h COFANO,p PORTA,z VETRO,f LUCI,r RULLI,x PREFERITA,o ORDINA,b FISSA PER F3,u AMPLIA,v VENDI,ESCAPE INDIETRO",
        "body": "RETURN APPLICA,TAB CONFRONTA,ESCAPE INDIETRO",
        "gallery": "RETURN GUIDA,h COFANO,p PORTA,v VETRI,f FARI,b FRENO,r RUOTE,c VERNICE,t KIT,e MOTORE,z CARROZZERIA,w GOMMISTA,i TRASMISSIONE,o ASSETTO,j MUSCLE,n EXTRA,ESCAPE INDIETRO",
        "section": "SPACE FERMA,TAB VISTA,x ESPLOSO,ESCAPE INDIETRO",
        "club": "RETURN GARA,b POSTA,TAB CAMBIA CLUB,v RIVALE,c COSTA,SPACE AUTO,t REGISTRO,f FINALE,a CAMBIO,s ASSISTENZA,p BENZINA,r RADUNO,ESCAPE INDIETRO",
        "contract": "RETURN SFIDA,p BENZINA,ESCAPE INDIETRO",
        "itinerary": "RETURN PARTI,a CAMBIO,s ASSISTENZA,t TRAFFICO,p BENZINA,ESCAPE INDIETRO",
        "start": "RETURN PARTI,a CAMBIO,s ASSISTENZA,p BENZINA,ESCAPE INDIETRO",
        "coast": "RETURN VISITA,g VIAGGIA,p BENZINA,TAB DESTINAZIONE,ESCAPE INDIETRO",
        "rival": "RETURN INDIETRO,TAB CAMBIA CLUB,ESCAPE INDIETRO",
        "diagnosis": "RETURN RIPARA,a PROVA SONORA,ESCAPE INDIETRO",
        "pump": "RETURN RIFORNISCI,ESCAPE INDIETRO",
        "book": "RETURN LAVORA,ESCAPE INDIETRO",
        "bid": "RETURN OFFRI,ESCAPE INDIETRO",
    }.get(m, "RETURN CONTINUA,ESCAPE INDIETRO")


def menu(p):
    items = [s.split(" ", 1) for s in actions(p).split(",")]
    import confronto

    if (
        p.mode in confronto.modes
        and items[0][0] != "y"
        and not (p.mode == "tyres" and p.tyre_state.get("detail"))
    ):
        items.append(("F3", "CONFRONTO"))
    import ispezione

    if p.mode in ispezione.modes:
        items.append(("F4", "VISTA IN CORSA"))
    if p.mode in ("home", "boxes"):
        items.append(("F7", "TROFEI"))
    if p.mode in ("home", "boxes", "awards"):
        items.append(("F8", "VETRINA"))
    if p.mode in ("market", "boxes", "home"):
        items.append(("F9", "PASSAPORTO"))
        items.append(("F10", "RECUPERO"))
    if p.mode in ("home", "market", "book", "club") or (
        p.mode == "yard" and not p.yard.pending
    ):
        items.append(("F1", "SCUDERIE"))
    items.extend(
        [
            ("F2", "CONFIGURA PAD"),
            ("m", "AUDIO"),
            ("F5", "MUSICA"),
            ("F6", "ABITACOLO / ESTERNO"),
            ("F11", "SCHERMO INTERO"),
        ]
    )
    if p.mode == "home":
        items.append(("QUIT", "ESCI DAL GIOCO"))
    return items


def shortcuts(p):
    items = menu(p)
    if items[0][0] == "y":
        return {"Y": items[0], "B": items[1]}
    if p.paused or (p.mode == "night" and p.leave_night):
        return {"A": items[0], "B": items[0], "Y": items[1]}
    if p.mode == "race" or (p.mode == "trip" and not p.trip.result):
        result = {
            "RB": ("UP", "MARCIA +"),
            "LB": ("DOWN", "MARCIA -"),
            "X": items[1],
            "START": items[0],
        }
        if p.mode == "trip" and p.trip.traffic.available(p.trip):
            result["X"] = ("p", "SOSTA")
        if len(actions(p).split(",")) > 2:
            result["Y"] = items[2]
        return result
    result = {"A": items[0], "B": ("ESCAPE", "INDIETRO")}
    for name, pair in zip(("X", "Y", "LB", "RB"), items[1:]):
        if pair[0] in ("ESCAPE", "F2"):
            break
        result[name] = pair
    return result


def key(code):
    return getattr(pg, "K_" + code)
