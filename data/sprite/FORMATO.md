# Fogli di sprite

PNG a 256 colori con accanto un elenco di testo dello stesso nome, `.fgl`. Si aprono e si ritoccano con Aseprite, GIMP o Krita, **senza cambiare la tavolozza**: contano gli indici, non i colori.

Solo i fogli delle auto stanno in un formato nostro, il foglio stretto `.fgs`: gli stessi pixel e lo stesso elenco in meno di un terzo dello spazio.

| Indice | Significato |
|---|---|
| 0 | trasparente |
| 1 | ombra: scurisce quello che ha sotto |
| 192–207 | vernice dell'auto: in gioco diventa il colore scelto |
| 224–239 | seconda tinta: vinile, alettone, parafanghi |
| 80–95, 96–111, 144–159 | tetto, livrea, fianchi: di fabbrica come la vernice |
| 112–127, 128–143, 64–79 | cerchi, borchie, fascia delle gomme |
| 208–223, 16–31 | vetri, sedili |
| 241–243 | luci posteriori spente: in frenata diventano 244 e 245 |

## Auto · `auto/<id>/`

- `alta_1` … `alta_6`: viste da 2,35 m, per la vista da dietro. `bassa_0` … `bassa_10`: viste da 1,15 m, per abitacolo, specchietto e vista di fianco.
- Il numero è il gradino di misura: 133 pixel per metro divisi per √2 a ogni passo.
- Ogni foglio è un `.fgs`. **Se accanto c'è il `.png` con il suo `.fgl`, il gioco usa quelli**: valgono per i ritocchi a mano e per le mod.
- `cofano.png`: quello che si vede dal posto di guida, grande come lo schermo.
- Ogni riga dell'elenco: `angolo strato x y larghezza altezza ancora_x ancora_y`. Angolo 0 = da dietro, positivo = muso a sinistra. Le righe con lo stesso strato sono ritagli della stessa cosa: di solito le ruote davanti e quelle dietro.
- Strati: `scocca`; `ombra` e `gomme`, uguali per ogni cerchio; poi di ogni cerchio **solo i pixel suoi**, fermo (`ruote`, `ruote1`, `ruote2`, `ruote3`) e in corsa (`ruote_mosse`, `ruote1_mosse`…). Il disegno intero è ombra + gomme + cerchio. Salvarli interi raddoppiava la memoria.
- L'ancora è il punto a terra sotto il centro dell'auto, contato dal bordo del ritaglio.

Le misure sono definite in `engine/grafica/include/grafica/scala_sprite.hpp`.

Un'auto intera occupa circa 125 MB in memoria e meno di 2 MB su disco. In garage il gioco legge solo le pagine che mostra (`FoglioAuto::apri`); per guidare le legge tutte insieme, su più thread, in circa un secondo a macchina carica, e tiene pronte le ultime due auto (`fogli_interi`).

### Ritoccare un foglio a mano

Aprirlo in PNG:

```bash
python3 tools/stile/fogli.py --apri <id> bassa_0
```

Dopo il ritocco, stringerlo di nuovo. Il PNG si toglie da solo, ma soltanto se il foglio stretto, riletto, è identico:

```bash
python3 tools/stile/fogli.py --chiudi <id>
```

Senza il nome del foglio valgono tutti. Serve il simulatore compilato.

### Com'è fatto un foglio stretto

Una codifica aritmetica che indovina ogni pixel da quelli già letti: i vicini, la stessa vista dall'altro lato, lo stesso cerchio da fermo. Dove indovina, il pixel non costa quasi niente. Lavora a blocchi, che si leggono in parallelo, e ogni blocco ha la sua impronta: un file rovinato viene rifiutato, mai disegnato storto. Il codice è in `engine/grafica/src/strizza.cpp`.

## Paesaggio

- `paesaggio.png` e `.fgl`: ogni riga è `nome misura x y larghezza altezza ancora_x ancora_y`, con la misura in pixel per metro.
- `litoranea_cielo.png`: il fondale, 5120 pixel per un giro intero, con il sole al centro.

## Pista

- `pista.png` e `.fgl`: tribune, torre, tralicci, albero di partenza, cartelli dei parziali, mossiere. Stessa riga del paesaggio.
- I nomi che finiscono in `_0` e `_1` sono i due disegni di una cosa che si muove. `scorcio_…` è la tribuna vista da dietro l'auto, `tribuna_…` quella vista di fianco.
- `pista_cielo.png`: il fondale, con le stesse regole di quello della Litoranea.

## Passo

- `passo.png` e `.fgl`: alberi, rocce, barili, cartelli, case, folla, chi dà il via. Stessa riga del paesaggio, da 256 a 3 pixel per metro secondo la cosa. Un nome che finisce con `_0`, `_1`… è un disegno di una cosa che si muove. Lo fa `tools/stile/passo.py`.
- `passo_cielo.png`, 5120 × 300: il giro dell'orizzonte, con le stesse regole di quello della Litoranea. `passo_valle.png`, 5120 × 220: quello che si vede dall'orizzonte in giù dove il terreno finisce; l'ultima riga è di un colore solo e si ripete.
- `passo_sottobosco.png` e `passo_ghiaione.png`, 128 × 128: le tessiture del terreno, che si ripetono senza giunture.
- `passo_parapetto.png`, 1024 × 180: otto metri di muretto a 128, 64, 32 e 16 pixel per metro, dalle righe 0, 96, 144 e 168.
- Fondali e tessiture li fa `tools/stile/passo_sfondo.py`.

## Collina

- `collina.png` e `.fgl`: pompe a bilanciere, torri, serbatoi, tubi, baracca, cartelli, tabellone, gente e chi dà il via con la lanterna. Ogni cosa parte dal gradino più grande che si vede davvero dalla strada: se in `collina.cpp` la si avvicina, va allargata la sua fetta di `MISURE` in `tools/stile/collina.py`.
- La finestra del `tabellone` è vuota: le cifre le scrive il gioco. In metri dal piede va da −1,50 a +1,50 di traverso e da 1,60 a 2,44 in altezza.
- `collina_cielo.png`, 5120 × 300, e `collina_valle.png`, 5120 × 220: stesse regole di quelli del Passo. La città, il porto e i monti sono qui. Li fa `tools/stile/collina_sfondo.py`. Il terreno usa le tessiture del Passo e della Litoranea.

## Acquedotto

- `acquedotto.png` e `.fgl`: portali dei varchi, cartelli del limite e dei metri, traguardo, casotto e guardiano, canne, reti, rottami, capannoni, tralicci. I portali si chiamano `varco_<limite>`, i cartelli `limite_<limite>`: ce n'è uno per ogni limite di `data/luoghi/acquedotto.toml`. Le lampade le accende il gioco. Pilastri e arcate non sono sprite: li dipinge `acquedotto.cpp`.
- `acquedotto_cielo.png`, 5120 × 300: stesse regole di quello del Passo, con la città davanti.
- `acquedotto_suoli.png`, 512 × 128: quattro tessiture da 128 × 128, che si ripetono senza giunture: argine, letto, acqua, sponda. Fondali e suoli li fa `tools/stile/acquedotto_sfondo.py`.

## Passo Alto

- `passoalto.png` e `.fgl`: abeti, pini e pini contorti con la neve, rocce, cumuli, lastra di ghiaccio, paline, frecce, cartelli, rifugio, lampione, spazzaneve, traguardo, gommista. Quello che manca si cerca nel foglio del Passo. Tutto è dipinto in piena luce: la notte la mette il gioco. Quello che ha una luce sua resta com'è.
- `passoalto_cielo.png` e `passoalto_valle.png`: stesse regole di quelli del Passo.
- `passoalto_neve.png` e `passoalto_suolo.png`: le tessiture del terreno, che si ripetono senza giunture. Fondali e suoli li fa `tools/stile/passoalto_sfondo.py`.

## Volti: piloti e venditori

- `piloti.png` e `.fgl`: `<id>_<umore>`, con umore `serio`, `ride`, `storto`, `chiusi` o `parla`. 168 × 164 pixel, misura 1. `<id>_fondo` è il posto dove sta, 168 × 166.
- L'`id` è quello di `data/piloti.toml` per i rivali e di `data/venditori.toml` per chi vende. Chi non ha un ritratto si presenta con il solo nome.

## Usato

- `usato/<luogo>.png`: `vialetto`, `lotto`, `fienile`, `demolitore`, `vetrina`, 960 × 364, con l'orizzonte alla riga 214: l'auto in vendita si appoggia lì davanti. Il nome è il `luogo` di `data/venditori.toml`.
- `usato/giornale.png`: la pagina degli annunci sul tavolo, con le colonne vuote.
- Le dipinge `tools/stile/luoghi_usato.py`, nessuna usa le rampe di vernice.

## Officina

- `piazzale.png` e `interno.png`: le due scene, 960 × 364.
- `piazzale_acqua.png`: quanto riflette ogni punto del piazzale. 0 asciutto, 128 cemento bagnato, 255 pozza.
- `cose.png` e `.fgl`: icone, ponte, logo, prese d'aria e scarichi. Le icone si chiamano `icona_<nome>`, le prese `presa_<numero>`. Stessa riga del paesaggio, con misura 1: si incollano a grandezza naturale.
- `motore_<nome>.png` e `.fgl`: `fermo`, le parti che non si muovono; `moto_0` … `moto_47`, due giri di albero; `punto_…`, dove si attaccano presa d'aria e scarichi.
- Nessuna scena usa le tre rampe di vernice: cambiano con l'auto.

## Traguardi

- `traguardi.png` e `.fgl`: un'icona per obiettivo. Le serie sono `<serie>_0` … `<serie>_3`, dal bronzo al platino, e cambia la cornice; le imprese hanno il loro `id`. Gli stessi nomi di `data/obiettivi.toml`.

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
python3 tools/stile/passo.py
```

```bash
python3 tools/stile/passo_sfondo.py
```

```bash
python3 tools/stile/collina.py
```

```bash
python3 tools/stile/collina_sfondo.py
```

```bash
python3 tools/stile/acquedotto.py
```

```bash
python3 tools/stile/acquedotto_sfondo.py
```

```bash
python3 tools/stile/passoalto.py
```

```bash
python3 tools/stile/passoalto_sfondo.py
```

```bash
python3 tools/stile/luoghi_usato.py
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

```bash
python3 tools/stile/traguardi.py
```

Il primo richiede il simulatore compilato. Rifare un foglio **cancella i ritocchi a mano**.
