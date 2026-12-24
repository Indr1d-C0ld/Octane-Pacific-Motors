#!/usr/bin/env python3
"""Il parco auto progettato: controlla data/parco e ne ricava le schede da leggere.

  python3 tools/stile/parco.py                controlla i dati e riscrive docs/schede/*.md e le tabelle di docs/03_PARCO_AUTO.md
  python3 tools/stile/parco.py --controlla    controlla soltanto; esce con 1 se c'è un errore

I dati sono la fonte, le pagine si rifanno: non si correggono a mano. Il formato di una voce è in data/parco/LEGGIMI.md.
"""
import re
import sys
import tomllib
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

RADICE = Path(__file__).resolve().parents[2]
DATI, DOCS = RADICE / "data/parco", RADICE / "docs"
EPOCHE = {"1923_1953": "Dal 1923 al 1953: hot rod, lead sled, gasser", "1954_1958": "Dal 1954 al 1958: l'età del cromo", "1959_1963": "Dal 1959 al 1963: pinne, compatte e le prime da pista",
          "1964_1967": "Dal 1964 al 1967: nascono muscle e pony car", "1968_1969": "1968 e 1969: il culmine"}
CLASSI = ["hot rod", "lead sled", "gasser", "tri-five", "station wagon", "furgone", "ammiraglia", "berlina", "utilitaria", "compatta sportiva", "sportiva", "coupé di lusso", "muscle", "pony car", "factory drag", "fuoristrada"]
N = (int, float)
CAMPI = {
    "motore": dict(sigla=str, schema=str, cc=N, cilindri=int, compressione=N, hp=N, hp_giri=int, lbft=N, lbft_giri=int, alimentazione=str),
    "trasmissione": dict(tipo=str, rapporti=list, ponte=N, trazione=str),
    "misure": dict(massa_lb=N, passo_in=N, lunghezza_in=N, larghezza_in=N, altezza_in=N, carreggiata_ant_in=N, carreggiata_post_in=N, gomme=str, freni=str, sospensioni=str),
    "prove": dict(da_0_a_60_s=N, quarto_miglio_s=N, quarto_miglio_mph=N, massima_mph=N, prova_di=str),
    "mercato": dict(prezzo_nuovo_usd=N, prodotte=int, usato_1969_usd=list, rarita=int, dove=str),
    "officina": dict(motori=list, pezzi=list, ricambi=list, tarature=list),
    "stile": dict(colori=list, personalizzazioni=list, interni=str),
    "rivale": dict(nome=str, chi=str, sfida=str, frase=str), "impresa": dict(titolo=str, testo=str), "fonti": dict(tecnica=str, prove=str, link=list, note=str)}
# Quello che può mancare perché nessuno l'ha trovato: si dice, non si inventa
FACOLTATIVI = {("motore", k) for k in ("compressione", "hp_giri", "lbft", "lbft_giri")} | {("trasmissione", "rapporti"), ("trasmissione", "ponte"), ("mercato", "prodotte"), ("mercato", "prezzo_nuovo_usd"), ("fonti", "note"), ("fonti", "prove")} | \
              {("misure", k) for k in CAMPI["misure"]} | {("prove", k) for k in CAMPI["prove"]}
MINIMI = {("officina", "motori"): 2, ("officina", "pezzi"): 7, ("officina", "ricambi"): 4, ("officina", "tarature"): 3, ("stile", "colori"): 4, ("stile", "personalizzazioni"): 6}


IN_GIOCO = {f.stem for f in (RADICE / "data/modelli").glob("*.toml")}          # chi ha la carrozzeria si guida


def leggi():
    return {f.stem: tomllib.loads(f.read_text())["auto"] for f in sorted(DATI.glob("*.toml"))}


def controlla(epoche):
    errori, avvisi = [], []
    tutte = [a for v in epoche.values() for a in v]
    piloti = {p["nome"] for p in tomllib.loads((RADICE / "data/piloti.toml").read_text())["pilota"]}
    for che, conta in (("id", Counter(a["id"] for a in tutte)), ("rivale", Counter(a["rivale"]["nome"] for a in tutte)), ("impresa", Counter(a["impresa"]["titolo"] for a in tutte))):
        errori += [f"{che} doppio: {k}" for k, n in conta.items() if n > 1]
    for a in tutte:
        i = a["id"]
        if i in IN_GIOCO and a["rivale"]["nome"] not in piloti:
            errori.append(f"{i}: è in gioco ma {a['rivale']['nome']} non è fra i piloti")
        if i not in IN_GIOCO and a["rivale"]["nome"] in piloti:
            errori.append(f"{i}: {a['rivale']['nome']} è già un pilota del gioco")
        if a["classe"] not in CLASSI:
            errori.append(f"{i}: classe sconosciuta «{a['classe']}»")
        if a["impresa"]["titolo"] != a["impresa"]["titolo"].upper():
            errori.append(f"{i}: il titolo dell'impresa va in maiuscolo")
        for s, campi in CAMPI.items():
            if s not in a:
                (avvisi if s == "prove" else errori).append(f"{i}: manca [{s}]")
                continue
            for k, tipo in campi.items():
                if k not in a[s]:
                    if (s, k) not in FACOLTATIVI:
                        errori.append(f"{i}: manca {s}.{k}")
                elif not isinstance(a[s][k], tipo):
                    errori.append(f"{i}: {s}.{k} è del tipo sbagliato")
            errori += [f"{i}: {s}.{k} non esiste" for k in a[s] if k not in campi]
        errori += [f"{i}: {s}.{k}, ne servono {n}" for (s, k), n in MINIMI.items() if len(a[s][k]) < n]
        errori += [f"{i}: servono tre difetti"] * (len(a["difetti"]) < 3)
        basso, alto = a["mercato"]["usato_1969_usd"]
        errori += [f"{i}: usato_1969_usd vuole [basso, alto]"] * (basso >= alto)
        errori += [f"{i}: rarità fra 1 e 5"] * (not 1 <= a["mercato"]["rarita"] <= 5)
        errori += [f"{i}: grado A, B o C"] * (a["fonti"]["tecnica"] not in ("A", "B", "C"))
        # La coppia al regime di potenza non può superare quella massima: di solito vuol dire che una è lorda e l'altra no
        m = a["motore"]
        if {"hp_giri", "lbft"} <= m.keys() and m["hp"] * 5252 / m["hp_giri"] > m["lbft"]:
            errori.append(f"{i}: {m['hp']} hp a {m['hp_giri']} giri chiedono più dei {m['lbft']} lb-ft dichiarati")
        if {"hp_giri", "lbft_giri"} <= m.keys() and m["lbft_giri"] >= m["hp_giri"]:
            errori.append(f"{i}: la coppia massima viene dopo la potenza massima")
        for d in a.get("dos", []):
            annuncio = d.get("annuncio_usd")
            if annuncio and not basso * 0.5 <= annuncio <= alto * 2.6:
                avvisi.append(f"{i}: l'annuncio DOS (${annuncio}) è lontano dall'usato stimato ({basso}-{alto})")
    return errori, avvisi


# ---------------------------------------------------------------- le pagine
def num(v, d=0):
    return f"{v:,.{d}f}".replace(",", " ").replace(".", ",") if v is not None else "–"


def soldi(v):
    return "$" + f"{v:,}".replace(",", ".")


def kg(a):
    m = a["misure"].get("massa_lb")
    return round(m * 0.45359237 / 5) * 5 if m else None


def quarto(a):
    p = a.get("prove", {})
    return f"{num(p['quarto_miglio_s'], 1 if p['quarto_miglio_s'] * 10 % 1 < 0.01 else 2)} s" if "quarto_miglio_s" in p else "–"


def elenco(v):
    return "; ".join(v)


SIGLE = {"SS", "GT", "GTO", "GTX", "GTS", "GS", "SST", "SJ", "AMC", "AMX", "SC", "RT", "GT500", "XR", "V8", "T10", "F100", "HP", "MG", "BMC", "II", "S", "Z"}


def bello(nome):
    """«CHEVROLET CHEVELLE SS 396 1968» diventa «Chevrolet Chevelle SS 396 1968»."""
    return re.sub(r"[^\W_]+", lambda m: m[0] if m[0] in SIGLE or any(k.isdigit() for k in m[0]) else m[0].capitalize(), nome)


def ancora(nome):
    return re.sub(r"[^\w\- ]", "", nome.lower()).replace(" ", "-")


def scheda(a):
    m, t, s, c, o, y, r = a["motore"], a["trasmissione"], a["misure"], a["mercato"], a["officina"], a["stile"], a["rivale"]
    giri = lambda k: f" a {num(m[k])} giri" if k in m else ""
    usato = c["usato_1969_usd"]
    righe = [f"### {a['nome']}", "", f"*{a['classe']} · {a['allestimento']}*", "", a["carattere"], ""]
    if a["id"] in IN_GIOCO:
        d = "../../data"
        righe += [f"**Si guida.** Valgono i file del gioco, con i dati riverificati: [scheda tecnica]({d}/auto/{a['id']}.toml), [officina]({d}/officina/{a['id']}.toml), [carrozzeria]({d}/modelli/{a['id']}.toml), [posto di guida]({d}/abitacoli/{a['id']}.toml). Quello che segue è il progetto da cui è partita.", ""]
    for d in a.get("dos", []):
        righe += [f"Da Street Rod{' II' if d['gioco'] == 2 else ''}" + (f", l'auto di {d['pilota'].title()}" if d["pilota"] else ", in vendita sul giornale") + (f", annuncio a {soldi(d['annuncio_usd'])}." if "annuncio_usd" in d else "."), ""]
    motore = f"{m['sigla']}: {m['schema']}, {num(m['cc'])} cc, {num(m['hp'])} hp lordi{giri('hp_giri')}" + (f", {num(m['lbft'])} lb-ft{giri('lbft_giri')}" if "lbft" in m else "") + (f", compressione {num(m['compressione'], 1)}:1" if "compressione" in m else "") + f"; {m['alimentazione']}"
    cambio = f"{t['tipo']}" + (f", {len(t['rapporti'])} marce ({' · '.join(num(x, 2) for x in t['rapporti'])})" if "rapporti" in t else "") + (f", ponte {num(t['ponte'], 2)}" if "ponte" in t else "") + f", trazione {t['trazione']}"
    corpo = ", ".join(x for x in (f"{num(kg(a))} kg" if kg(a) else "", f"passo {num(s['passo_in'] * 0.0254, 2)} m" if "passo_in" in s else "",
                                  f"{num(s['lunghezza_in'] * 0.0254, 2)} × {num(s['larghezza_in'] * 0.0254, 2)} × {num(s['altezza_in'] * 0.0254, 2)} m" if {"lunghezza_in", "larghezza_in", "altezza_in"} <= s.keys() else "") if x)
    sotto = "; ".join(s[k] for k in ("sospensioni", "freni", "gomme") if k in s)
    righe += ["| | |", "|---|---|", f"| Motore | {motore} |", f"| Trasmissione | {cambio} |", f"| Corpo | {corpo or '–'} |", f"| Telaio | {sotto or '–'} |"]
    if "prove" in a:
        p = a["prove"]
        voci = []
        if "da_0_a_60_s" in p:
            voci.append(f"0-60 mph in {num(p['da_0_a_60_s'], 1)} s")
        if "quarto_miglio_s" in p:
            voci.append(f"quarto di miglio in {quarto(a)}" + (f" a {num(p['quarto_miglio_mph'] * 1.609344)} km/h" if "quarto_miglio_mph" in p else ""))
        if "massima_mph" in p:
            voci.append(f"massima {num(p['massima_mph'] * 1.609344)} km/h")
        righe.append(f"| Prove | {', '.join(voci) or '–'}" + (f" ({p['prova_di']})" if "prova_di" in p else "") + " |")
    righe.append(f"| Mercato | {'nuova ' + soldi(c['prezzo_nuovo_usd']) + ', ' if 'prezzo_nuovo_usd' in c else ''}usata nel 1969 {soldi(usato[0])}-{soldi(usato[1])}, rarità {c['rarita']} su 5" + (f", {num(c['prodotte'])} costruite" if "prodotte" in c else "") + f". Dove: {c['dove']} |")
    righe += ["", f"**Officina.** *Motori:* {elenco(o['motori'])}. *Pezzi:* {elenco(o['pezzi'])}. *Ricambi:* {elenco(o['ricambi'])}. *Tarature:* {elenco(o['tarature'])}.", "",
              f"**Stile.** *Colori:* {', '.join(x.capitalize() for x in y['colori'])}. *Si può mettere:* {elenco(y['personalizzazioni'])}. *Dentro:* {y['interni']}", "", "**Difetti da scoprire prima di comprarla**", "", "| Difetto | Da che cosa si capisce | Ripararlo |", "|---|---|---|"]
    righe += [f"| {d['cosa']} | {d['segno']} | {soldi(d['costo_usd'])} |" for d in a["difetti"]]
    righe += ["", f"**Rivale: {r['nome']}**, {r['chi'].lower()}. «{r['frase']}» {r['sfida']}", "", f"**Impresa: {a['impresa']['titolo'].capitalize()}.** {a['impresa']['testo']}", ""]
    f = a["fonti"]
    righe += [f"<sub>Dati tecnici di grado {f['tecnica']}. Fonti: " + ", ".join(f"[{urlparse(u).netloc.removeprefix('www.') or 'fonte'}]({u})" for u in f["link"]) + (f". {f['note']}" if f.get("note") else "") + "</sub>", ""]
    return "\n".join(righe)


def tabella(voci, epoca):
    righe = ["| Auto | Classe | Motore | hp | kg | Quarto | Usata nel 1969 | Rarità | Rivale |", "|---|---|---|--:|--:|--:|--:|:-:|---|"]
    for a in voci:
        u = a["mercato"]["usato_1969_usd"]
        dos = "".join(sorted({" ¹" if d["gioco"] == 1 else " ²" for d in a.get("dos", [])}))
        righe.append(f"| [{'**' * (a['id'] in IN_GIOCO)}{bello(a['nome'])}{'**' * (a['id'] in IN_GIOCO)}](schede/{epoca}.md#{ancora(a['nome'])}){dos} | {a['classe']} | {a['motore']['schema'].split(',')[0]}, {num(a['motore']['cc'] / 1000, 1)} l | {num(a['motore']['hp'])} | {num(kg(a))} | {quarto(a)} | {soldi(u[0])}-{soldi(u[1])} | {a['mercato']['rarita']} | {bello(a['rivale']['nome'])} |")
    return "\n".join(righe)


# Le auto dei due giochi che OCTANE ha già: annuncio e pilota
GIA = [(1, "1963 Corvette", "KIRK", 3770, "Corvette Sting Ray 1963"), (1, "1932 Ford Sedan", "VINNIE", 2680, "Ford V8 Tudor 1932"), (1, "1961 Valiant V-200", "JIM", 1350, "Plymouth Valiant V-200 1961"), (1, "1963 Corvette", "THE KING", None, "Corvette Sting Ray 1963"),
       (2, "1965 Ford Mustang", "TOM", 2000, "Ford Mustang Fastback 1965"), (2, "1963 Corvette", "RICHARD", 1150, "Corvette Sting Ray 1963"), (2, "1961 Chrysler Imperial", "EDGAR", 1650, "Chrysler Imperial 1961")]


PRIME = IN_GIOCO - {a["id"] for v in leggi().values() for a in v}          # le prime sei sono nate prima di questo progetto


def tabella_dos(epoche):
    righe = ["| Gioco | Auto | Pilota | Annuncio | In OCTANE |", "|---|---|---|--:|---|"]
    voci = [(g, nome, p, c, f"**in gioco** ({dove})") for g, nome, p, c, dove in GIA]
    for e, v in epoche.items():
        for a in v:
            for d in a.get("dos", []):
                voci.append((d["gioco"], f"{a['anno']} {bello(a['nome']).rsplit(' ', 1)[0]}", d["pilota"], d.get("annuncio_usd"), f"{'**in gioco**: [progetto]' if a['id'] in IN_GIOCO else '[progettata]'}(schede/{e}.md#{ancora(a['nome'])})"))
    for g, nome, p, c, dove in sorted(voci, key=lambda x: (x[0], x[1])):
        righe.append(f"| {'I' * g} | {nome} | {p.title() or '–'} | {soldi(c) if c else '–'} | {dove} |")
    return "\n".join(righe), len(voci)


def scrivi(epoche):
    (DOCS / "schede").mkdir(parents=True, exist_ok=True)
    for e, v in epoche.items():
        testa = f"# {EPOCHE[e]}\n\nSchede di progetto, {len(v)} auto. Questa pagina nasce da [data/parco/{e}.toml](../../data/parco/{e}.toml) con `python3 tools/stile/parco.py`: si corregge là. Il quadro d'insieme è in [03_PARCO_AUTO.md](../03_PARCO_AUTO.md).\n\n"
        testa += " · ".join(f"[{bello(a['nome'])}](#{ancora(a['nome'])})" for a in v) + "\n\n"
        (DOCS / "schede" / f"{e}.md").write_text(testa + "\n".join(scheda(a) for a in v))
    pagina = DOCS / "03_PARCO_AUTO.md"
    if not pagina.exists():
        return
    tutte = [a for v in epoche.values() for a in v]
    dos, quante = tabella_dos(epoche)
    blocchi = {"dos": dos, "auto": "\n\n".join(f"### {EPOCHE[e]}\n\n{tabella(v, e)}" for e, v in epoche.items())}
    somma = lambda s, k: sum(len(a[s][k]) for a in tutte)
    diversi = lambda s, k: len({x for a in tutte for x in a[s][k]})
    classi = Counter(a["classe"] for a in tutte)
    blocchi["numeri"] = "\n".join(["| | |", "|---|--:|", f"| Auto previste in tutto | {len(tutte) + len(PRIME)} |", f"| Si guidano già | {len(IN_GIOCO)} |", f"| Progettate qui, comprese {len(IN_GIOCO) - len(PRIME)} che si guidano | {len(tutte)} |", f"| Pezzi di officina (diversi fra loro) | {somma('officina', 'pezzi')} ({diversi('officina', 'pezzi')}) |",
        f"| Motori e trapianti | {somma('officina', 'motori')} |", f"| Ricambi | {somma('officina', 'ricambi')} |", f"| Tarature | {somma('officina', 'tarature')} |", f"| Voci di stile | {somma('stile', 'personalizzazioni')} |", f"| Colori diversi | {diversi('stile', 'colori')} |",
        f"| Difetti da scoprire | {sum(len(a['difetti']) for a in tutte)} |", f"| Rivali, tutti diversi | {len(tutte)} |", f"| Schede di Street Rod I e II coperte | {quante} su 48 |", "", "Per classe: " + ", ".join(f"{k} {classi[k]}" for k in CLASSI if classi[k]) + "."])
    testo = pagina.read_text()
    for k, v in blocchi.items():
        testo, n = re.subn(rf"(<!-- {k} -->\n).*?(<!-- /{k} -->)", lambda q: q.group(1) + v + "\n" + q.group(2), testo, flags=re.S)
        if n != 1:
            raise SystemExit(f"{pagina.name}: manca il segnaposto {k}")
    pagina.write_text(testo)


def main():
    epoche = leggi()
    errori, avvisi = controlla(epoche)
    for x in errori:
        print("ERRORE", x)
    senza = [x for x in avvisi if x.endswith("manca [prove]")]
    for x in avvisi:
        if x not in senza:
            print("!", x)
    print(f"{sum(map(len, epoche.values()))} auto, {len(errori)} errori, {len(senza)} senza prove d'epoca")
    if errori:
        raise SystemExit(1)
    if "--controlla" not in sys.argv:
        scrivi(epoche)


if __name__ == "__main__":
    main()
