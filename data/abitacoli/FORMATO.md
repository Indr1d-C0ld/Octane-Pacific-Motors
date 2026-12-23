# Il posto di guida

Un file per auto, con lo **stesso nome della scheda** in `data/auto/`. Le misure sono in pixel della tela, 960 × 540, con l'origine in alto a sinistra. Lo legge `engine/grafica/src/abitacolo_lettura.cpp`; la prova `grafica_abitacolo` controlla ogni file.

| Voce | Significato |
|---|---|
| `sguardo = [x, y, focale]` | dove cade l'orizzonte e quanto si vede; una focale più grande avvicina |
| `occhio = [avanti, sinistra, alto]` | metri, spostamento rispetto agli occhi calcolati dalla sagoma dell'auto |
| `specchio = [x, y, w, h]` | il vetro dello specchietto interno |
| `esterno = [x, y, raggio]` | specchietto tondo sulla porta; se manca non c'è |
| `plancia` | `nero` (vinile a buccia) o `vernice` (lamiera del colore dell'auto) |
| `sopra`, `sotto` | bordo alto della plancia e bordo basso della sua fascia |
| `gruppo`, `gruppo_materia` | il pannello degli strumenti: `nero`, `alluminio`, `legno`, `vernice` |
| `cassetto`, `scritta`, `radio` | facoltativi |
| `leva = [x, y]` | il pomello in folle |
| `dadi` | `true` per i dadi appesi allo specchietto |

`[volante]`: `x`, `y`, `r`, `spessore`, `corona` (`nero`, `legno`, `cromo`), `razze`, `razze_giro_gradi` (dove punta la prima razza con le ruote dritte), `razze_materia`, `fori`, `stemma`, `clacson`.

`[[vetro]]`: `punti`, ciascuno `[x, y]` o `[x, y, raggio]` per smussare l'angolo, `cornice` (`cromo`, `nero`, `vernice`), `spessore`. Dai vetri si vede il mondo. Almeno uno.

`[[strumento]]`: `tipo` (`velocita`, `giri`, `benzina`, `acqua`, `olio`, `ampere`, `orologio`), `x`, `y`, `r`, `massimo` (miglia orarie o giri al minuto). Uno strumento fuori dal pannello prende un sostegno e un guscio propri.
