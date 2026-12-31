# Il posto di guida

Un file per auto, con lo **stesso nome della scheda** in `data/auto/`. Le misure sono in pixel della tela, 960 × 540, con l'origine in alto a sinistra. Lo legge `engine/grafica/src/abitacolo_lettura.cpp`; la prova `grafica_abitacolo` controlla ogni file.

| Voce | Significato |
|---|---|
| `sguardo = [x, y, focale]` | dove cade l'orizzonte e quanto si vede; una focale più grande avvicina |
| `occhio = [avanti, sinistra, alto]` | metri, spostamento rispetto agli occhi calcolati dalla sagoma dell'auto |
| `specchio = [x, y, w, h]` | il vetro dello specchietto interno |
| `specchio_in_piedi` | facoltativo, `true`: non pende dal tetto, sta su un gambo che poggia sulla plancia (Corvette 1956) |
| `manovella` | facoltativo, `false`: sulla porta non c'è la manovella, perché i vetri scorrono |
| `porta` | facoltativo, `false`: non ci sono portiere (le dune buggy). Al posto del pannello si vede il bordo del guscio, nella materia della plancia, e di là la strada |
| `scoperta` | facoltativo, `true`: sopra il parabrezza e ai lati si vede il cielo; con la capote alzata si vede la tela con le sue centine. Lo specchietto pende dal bordo del parabrezza |
| `esterno = [x, y, raggio]` | specchietto tondo sulla porta; se manca non c'è |
| `plancia` | `nero` (vinile a buccia) o `vernice` (lamiera del colore dell'auto) |
| `sopra`, `sotto` | bordo alto della plancia e bordo basso della sua fascia |
| `gruppo`, `gruppo_materia` | il pannello degli strumenti: `nero`, `alluminio`, `legno`, `vernice` |
| `cassetto`, `scritta`, `radio` | facoltativi. Una radio più alta che larga è l'autoradio in piedi della Corvette |
| `leva = [x, y]` | il pomello in folle |
| `leva_da = [x, y]` | facoltativo, con `leva`: il punto della plancia da cui esce una leva corta, invece del pavimento. Il pomello è piccolo e senza lettera: la marcia la dice una `[[tastiera]]` con `cambio = true` |
| `pomello` | facoltativo: quello di fabbrica, se non è la solita pallina. I nomi sono quelli dell'arredo: `traversa` (la T delle Hurst), `pistola`, `legno`, `avorio`, `cromo`… |
| `dadi` | `true` per i dadi rossi appesi allo specchietto |
| `statuina_x` | dove sta la statuina sulla plancia, se se ne compra una; predefinita 640 |

`[volante]`: `x`, `y`, `r`, `spessore`, `corona` (`nero`, `legno`, `cromo`), `razze`, `razze_giro_gradi` (dove punta la prima razza con le ruote dritte), `razze_materia`, `fori`, `stemma`, `clacson`, `schiaccia` (da 0 a 0,6: quanto è più basso che largo, come sull'Imperial; oltre 0,4 è il volante quasi orizzontale di un furgone).

**Arredo.** Lo stile dell'officina può cambiare queste voci senza toccare il file: `corona`, `razze` (2–5), `razze_materia`, `fori` (0–3), `schiaccia` (0 o 1), `clacson`, `plancia`, `gruppo`, `pomello`, `dadi`, `statuina`, `capote` (solo `su`, per le scoperte), `tela` (di che colore è la capote vista da sotto: `sabbia`, `nera`, `bianca`, `crema`, `azzurra`, `blu`, `vino`, `rossa`, `tabacco`, `turchese`, `verde`, `arancio`, `gialla`, `oro`), `tetto` (solo `tagliato`, per chi ha la seconda forma: il bordo alto dei vetri scende di 30 pixel).

- Materie di corona e razze: `cromo`, `nero`, `legno`, `teak`, `vernice`, `bianco`, `avorio`, `rosso`, `azzurro`, `verde`, `pelle`.
- Plancia: `nero`, `vernice`, `legno`, `alluminio`, `pelle`, `bianco`, `trapuntato`, `trapuntato_bianco`, `trapuntato_rosso`.
- Dallo specchietto: `niente`, dadi `rossi`, `bianchi`, `neri`, `azzurri`, `verdi`, oppure `alberello`. Sulla plancia: `cane`, `tiki`, `palma`, `bussola`.
- Pomello: `bianco`, `otto`, `teschio`, `traversa`, `pistola`, `cromo`, `legno`, `teak`, `rosso`, `avorio`.

Una voce o un valore sconosciuti fermano il caricamento del catalogo.

`[[vetro]]`: `punti`, ciascuno `[x, y]` o `[x, y, raggio]` per smussare l'angolo, `cornice` (`cromo`, `nero`, `vernice`), `spessore`. Dai vetri si vede il mondo. Almeno uno.

`[[strumento]]`: `tipo` (`velocita`, `giri`, `benzina`, `acqua`, `olio`, `ampere`, `orologio`, `soffio`), `x`, `y`, `r`, `massimo` (miglia orarie o giri al minuto). Uno strumento fuori dal pannello prende un sostegno e un guscio propri, come un contagiri aggiunto; con `incassato = true` no: è l'orologio nel cassetto o nello scudo del passeggero. `fondo` è `nero`, `chiaro` o `cono` (nero con il centro d'argento). Con `largo` lo strumento non è tondo: è un nastro orizzontale, largo due volte tanto. Il contagiri si mette solo se quell'auto l'aveva.
Con `tamburo = true` e `largo` il tachimetro è un cilindro coi numeri che gira dietro a una finestra, come sulla Toronado. `soffio` è il manometro del turbo: a metà c'è l'aria di fuori, a sinistra il vuoto, a destra la spinta. Su un motore ad aria `acqua` segna la temperatura delle teste.

`[[spia]]`: una gemma rossa in `x`, `y`; `che = "miscela"` si accende quando nel serbatoio del turbo ne resta meno del 15%, `che = "olio"` quando manca la pressione, `che = "dinamo"` quando non carica: al minimo e a motore spento. In officina, senza chiave, sono spente. Olio e dinamo si mettono solo se quell'auto aveva le spie al posto delle lancette.

`riduttore = [x, y]`, accanto a `leva`: la leva corta dei fuoristrada, che segna 2H, 4H e 4L.

`[[tastiera]]`: `posto = [x, y, w, h]` e `tasti`, una colonna di pulsanti. Con `cambio = true` si accende il tasto della marcia: è la leva delle Chrysler a pulsanti.

`[[cupola]]`: `punti`, una gobba della plancia che sporge davanti al parabrezza.
