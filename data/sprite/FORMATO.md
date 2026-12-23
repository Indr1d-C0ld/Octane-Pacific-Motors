# Fogli di sprite

PNG a 256 colori con accanto un elenco di testo dello stesso nome, `.fgl`. Si aprono e si ritoccano con Aseprite, GIMP o Krita, **senza cambiare la tavolozza**: contano gli indici, non i colori.

| Indice | Significato |
|---|---|
| 0 | trasparente |
| 1 | ombra: scurisce quello che ha sotto |
| 192–207 | vernice dell'auto: in gioco diventa il colore scelto |
| 224–239 | seconda tinta: vinile, alettone, parafanghi |
| 241–243 | luci posteriori spente: in frenata diventano 244 e 245 |

## Auto · `auto/<id>/`

- `alta_1` … `alta_6`: viste da 2,35 m, per la vista da dietro. `bassa_0` … `bassa_10`: viste da 1,15 m, per abitacolo, specchietto e vista di fianco.
- Il numero è il gradino di misura: 133 pixel per metro divisi per √2 a ogni passo.
- `cofano.png`: quello che si vede dal posto di guida, grande come lo schermo.
- Ogni riga di `.fgl`: `angolo strato x y larghezza altezza ancora_x ancora_y`. Angolo 0 = da dietro, positivo = muso a sinistra. Strati: `scocca`, `ruote`, `ruote_mosse`.
- L'ancora è il punto a terra sotto il centro dell'auto, contato dal bordo del ritaglio.

Le misure sono definite in `engine/grafica/include/grafica/scala_sprite.hpp`.

## Paesaggio

- `paesaggio.png` e `.fgl`: ogni riga è `nome misura x y larghezza altezza ancora_x ancora_y`, con la misura in pixel per metro.
- `litoranea_cielo.png`: il fondale, 5120 pixel per un giro intero, con il sole al centro.

## Pista

- `pista.png` e `.fgl`: tribune, torre, tralicci, albero di partenza, cartelli dei parziali, mossiere. Stessa riga del paesaggio.
- I nomi che finiscono in `_0` e `_1` sono i due disegni di una cosa che si muove. `scorcio_…` è la tribuna vista da dietro l'auto, `tribuna_…` quella vista di fianco.
- `pista_cielo.png`: il fondale, con le stesse regole di quello della Litoranea.

## Piloti

- `piloti.png` e `.fgl`: `<id>_<umore>`, con umore `serio`, `ride`, `storto`, `chiusi` o `parla`. 168 × 164 pixel, misura 1.
- L'`id` è quello di `data/piloti.toml`.

## Officina

- `piazzale.png` e `interno.png`: le due scene, 960 × 364.
- `piazzale_acqua.png`: quanto riflette ogni punto del piazzale. 0 asciutto, 128 cemento bagnato, 255 pozza.
- `cose.png` e `.fgl`: icone, ponte, logo, prese d'aria e scarichi. Stessa riga del paesaggio, con misura 1: si incollano a grandezza naturale.
- `motore_<nome>.png` e `.fgl`: `fermo`, le parti che non si muovono; `moto_0` … `moto_47`, due giri di albero; `punto_…`, dove si attaccano presa d'aria e scarichi.
- Nessuna scena usa le tre rampe di vernice: cambiano con l'auto.

## Rifarli

```bash
python3 tools/stile/fogli.py <id>
```

```bash
python3 tools/stile/paesaggio.py
```

```bash
python3 tools/stile/pista.py
```

```bash
python3 tools/stile/ritratti.py
```

```bash
python3 tools/stile/officina.py
```

```bash
python3 tools/stile/officina_pezzi.py
```

Il primo richiede il simulatore compilato. Rifare un foglio **cancella i ritocchi a mano**.
