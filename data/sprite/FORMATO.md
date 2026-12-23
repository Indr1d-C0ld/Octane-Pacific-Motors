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

## Rifarli

```bash
python3 tools/stile/fogli.py <id>
```

```bash
python3 tools/stile/paesaggio.py
```

Il primo richiede il simulatore compilato. Rifare un foglio **cancella i ritocchi a mano**.
