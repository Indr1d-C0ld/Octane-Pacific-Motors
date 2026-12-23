# Formato delle carrozzerie

Un file per auto: `data/modelli/<id>.toml`, con lo stesso `<id>` della scheda in `data/auto/`. La prova `modelli` confronta passo, carreggiate, ingombri e ruote con la scheda: se le due non dicono le stesse misure, fallisce.

**Riferimento.** Metri. `x` cresce all'indietro e vale 0 sull'asse anteriore, quindi il muso è negativo. `y` è la distanza dal centro: si descrive solo il lato sinistro, il destro è lo specchio. `z` è l'altezza da terra.

## Testata

| Campo | Significato |
|---|---|
| `nome`, `colore` | nome per esteso; tinta con cui l'auto si presenta, una di `[colori]` |
| `passo`, `carreggiata = [ant, post]` | come nella scheda |
| `arco = [[raggio, rialzo], [raggio, rialzo]]` | passaruota anteriore e posteriore; raggio 0 se i parafanghi sono pezzi a sé |
| `bombatura_muso`, `bombatura_coda` | quanto il centro sporge rispetto ai lati, visto dall'alto |
| `targa` | testo scritto sulla targa negli sprite: lettere maiuscole, cifre e spazi, al massimo sette caratteri |
| `seconda_tinta` | fasce, parafanghi, tetto: materia `vernice2` |
| `[ruota]` | `raggio`, `larghezza`, `cerchio`, `fascia_bianca = [r0, r1]`, `fessure`, `fessure_raggi`, `fessure_larghezza`, `borchia`, `verniciata` |
| `[colori]` | nome = [rosso, verde, blu]. I nomi sono quelli dei listini dell'epoca, i valori sono stime a occhio: grado C |

## Linee

`[[linea]]`, dal basso verso l'alto: `fondo`, `soglia`, `spigolo`, `cresta`, `cintura`, `gronda`, `colmo`. Fra due linee si stende la lamiera.

- `punti = [[x, y, z], …]` con `x` crescente. Un quarto numero, `1`, segna uno spigolo: base e testa del parabrezza.
- `spigolo = false` se la lamiera passa liscia sopra la linea. Il valore predefinito è `true`.
- `gronda` e `colmo` corrono sul cofano, salgono lungo il parabrezza, fanno il tetto e scendono sul baule. L'ultimo spigolo del `colmo` è la testa del parabrezza: da lì si collocano sedili e guidatore.

- **Pinne**: se dopo la `cresta` la lamiera scende di oltre 4 cm verso il centro, muso e coda si chiudono pinna per pinna e in mezzo resta la valle. Si veda l'Imperial.

## Segni

`[[segno]]`: disegni sulla lamiera, in metri. Valgono nell'ordine in cui sono scritti, l'ultimo copre.

- `vista`: `lato` (x, z), `sopra` (x, y), `fronte` e `retro` (y, z). Per le forme che attraversano il centro, `y` parte da un valore negativo.
- una forma: `poligono = […]`, `linea = […]` con `spessore`, `cerchio = [a, b, raggio]`.
- `materia`: `vetro`, `cromo`, `nero`, `griglia` (con `passo` e `verticale`), `faro`, `rosso`, `ambra`, `retromarcia`, `targa`, `vernice`, `vernice2`, `tela`, `fuga` (giunto fra lamiere), `piega` (con `tono`: positivo prende luce, negativo resta in ombra).
- `bordo`: cornice cromata. `testo`: la materia riempie solo le lettere.

## Tubi

`[[tubo]]`: pezzi in rilievo lungo un percorso `asse`, con sezione ellittica `alto` × `largo` (semiassi).

- `specchio = true` ne fa uno per lato; `chiudi_a_specchio = true` prosegue sull'altro lato: paraurti, alettoni.
- `uovo = true` arrotonda le estremità: fari.
- Un tubo largo e sottile è un parafango.

## Controllo

La maquette non si vede in gioco: serve all'officina per scattare le fotografie da cui nascono gli sprite. Una tavola di prova:

```bash
python3 tools/stile/fogli.py --prova <id> /tmp/<id>.png 0,20,-35,90 1,3,5 alta
```

Per rifare tutti i fogli di un'auto, dopo averne cambiato la forma:

```bash
python3 tools/stile/fogli.py <id>
```
