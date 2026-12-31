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
| `capote` | facoltativo, [rosso, verde, blu]: l'auto è una **scoperta**, e questa è la tela di fabbrica. Vedi sotto |
| `tagliata` | facoltativo, `true`: l'auto ha una **seconda forma**, con il tetto tagliato. Vedi sotto |
| `cassone` | facoltativo, `[da, a, mezza_larghezza, fondo]` in metri: l'auto è un **pick-up**. Vedi sotto |
| `sedili` | facoltativo, [rosso, verde, blu]: la selleria di fabbrica, se non è scura |
| `livrea`, `fianchi` | facoltativi, [rosso, verde, blu]: le decorazioni con cui l'auto esce di fabbrica, vedi le zone da ritingere |
| `cerchi` | facoltativo, [rosso, verde, blu]: la vernice delle ruote di serie quando non è quella della carrozzeria; serve `verniciata = true` in `[ruota]` |
| `panche` | facoltativo, `[x, …]`, al massimo tre: i divani dietro ai sedili davanti. `[]` se dietro non c'è posto. Senza, uno solo, dove il tetto è ancora alto |
| `seduta` | facoltativo: altezza da terra del piano dei sedili, quando la sagoma non basta a dirla (un furgone, una scoperta bassissima) |
| `[ruota]` | `raggio`, `larghezza`, `raggio_dietro` e `larghezza_dietro` (solo se dietro la gomma è un'altra), `cerchio`, `fascia` (`bianca`, `nera`, `rossa`), `fascia_bianca = [r0, r1]`, `fessure`, `fessure_raggi`, `fessure_larghezza`, `borchia`, `dadi`, `dadi_raggio`, `verniciata`, `anello` (l'anello lucido attorno resta cromato, di qualunque tinta sia il cerchio) |
| `[[altra_ruota]]` | un altro disegno di cerchio, con i soli campi che cambiano rispetto a `[ruota]`. Al massimo tre. I pezzi del gruppo `ruote` dell'officina li richiamano per numero: 1 è il primo |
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
- `materia`: `vetro`, `cromo`, `nero`, `griglia` (con `passo` e `verticale`), `faro`, `rosso`, `ambra`, `retromarcia`, `targa`, `vernice`, `vernice2`, `livrea`, `fianchi`, `tela`, `aperto` (solo le scoperte), `fuga` (giunto fra lamiere), `piega` (con `tono`: positivo prende luce, negativo resta in ombra).
- `bordo`: cornice cromata. `testo`: la materia riempie solo le lettere.
- `parola = [da, a]`: per una scritta fatta di linee, le due `x` fra cui sta tutta, uguali per ogni suo segno. Sul fianco destro si ribalta lì dentro e si legge dritta; il `testo` lo fa già da solo.

## Zone da ritingere

L'officina cambia tinta a queste parti senza rifare gli sprite. Finché nessuno le tinge sono come uscite di fabbrica.

- `livrea` e `fianchi`: segni con quella materia. Di fabbrica hanno il colore della carrozzeria e **non si vedono**, a meno che la testata non ne dica il colore (`livrea = [190, 30, 30]`). Ogni auto ci mette le sue: strisce Le Mans, fiamme, fascia fra le lame, pinne. Una scritta va in positivo, perché ritagliata non si può.
- **Tetto, vetri, cerchi, borchie, fascia delle gomme, sedili**: li riconosce da solo il programma che fotografa la maquette.

Per vederle: `--prova` accetta in coda una veste, per esempio `"livrea=20,20,24;tetto=240,230,200"`, e il numero del cerchio.

## Le scoperte

Una scoperta ha **una forma sola**, quella con la capote alzata: `gronda` e `colmo` seguono la tela. Poi ogni `[[segno]]` e ogni `[[tubo]]` può dire `quando`:

- `quando = "su"`: c'è solo a capote alzata. La tela sul tetto e sui fianchi (`materia = "tela"`), il lunotto, i cristalli laterali.
- `quando = "giu"`: c'è solo a capote abbassata. I buchi (`materia = "aperto"`), la capote ripiegata (un `[[tubo]]` di `tela`), il suo coperchio.
- senza `quando`: c'è sempre.

`aperto` toglie la lamiera, e si vedono i sedili e chi guida. Servono due buchi, uno di `lato` sopra la cintura e uno `sopra`, dalla testa del parabrezza alla capote ripiegata; vincono su ogni altro segno. Il parabrezza con la sua cornice resta fuori dai buchi. La `tela` di una scoperta prende la tinta di `capote`, e l'officina la ritinge con la zona `tetto`.

I fogli di una scoperta hanno due strati in più: `guida`, chi sta al volante, e `capote`, la capote alzata. In garage l'auto è vuota, in strada c'è qualcuno. Si parte a capote giù; la alza una voce di stile con `arredo = { capote = "su" }`.

## Il tetto tagliato

Con `tagliata = true` la carrozzeria ha due forme: quella intera, com'è uscita di fabbrica, e quella passata dal carrozziere. L'officina la accende con una scelta di stile, `arredo = { tetto = "tagliato" }`. Una scoperta non può averla.

- `[[linea]]` con `quando = "tagliata"`: prende il posto di quella intera con lo stesso `nome`, che va scritta prima. Di solito bastano `gronda` e `colmo`.
- `[[segno]]`, `[[tubo]]` e `[[blocco]]` con `quando = "intera"` o `quando = "tagliata"`; senza `quando` ci sono sempre. Quello che sta appoggiato al tetto (visiera, antenna, faro) va scritto due volte, se no resta sospeso.
- `tetto_tagliata`: come `tetto`, se la zona da ritingere cambia.
- La scheda si confronta con la forma intera. Ruote, ombra e targa sono le stesse.

I fogli hanno uno strato in più, `tagliata`: una scocca completa, non solo i pixel che cambiano. Si guarda con `--prova … tagliata` in fondo.

## I pick-up

`cassone = [da, a, mezza_larghezza, fondo]` apre il dorso dietro la cabina: `da` e `a` sono le `x` della testa e della coda, `mezza_larghezza` è quella interna e `fondo` l'altezza del pianale da terra. Dentro il gioco disegna otto assi di legno e le quattro sponde, e toglie il divano di dietro. Il bordo delle sponde è quello della carrozzeria in quel tratto. Un pick-up non può avere anche `capote`.

- Con sponde alte un pianale alla quota vera, di tre quarti da dietro, non si vede: se serve si alza `fondo` di qualche centimetro e lo si scrive nel file.
- La parete dietro della cabina scende con `gronda` e `colmo`, senza spigoli nel `colmo` in quel tratto: con uno spigolo chi guida finisce disegnato nel cassone.
- Nei passaruota il rovescio della lamiera può restare scoperto: lo chiudono due `[[segno]]` neri.

## Tubi

`[[tubo]]`: pezzi in rilievo lungo un percorso `asse`, con sezione ellittica `alto` × `largo` (semiassi).

- `specchio = true` ne fa uno per lato; `chiudi_a_specchio = true` prosegue sull'altro lato: paraurti, alettoni.
- `uovo = true` arrotonda le estremità: fari.
- Un tubo largo e sottile è un parafango.

## Blocchi

`[[blocco]]`: una scatola in rilievo, per prese d'aria, batterie di strumenti, portapacchi, motori a vista.

- `centro = [x, y, z]`, `mezzi = [x, y, z]`: il mezzo e le mezze misure, in metri. `smusso` arrotonda gli spigoli (0,01 di norma) e non può superare la mezza misura più piccola.
- `materia`: le stesse dei segni, `nero` se manca. `specchio = true` ne fa uno per lato. Vale anche `quando`.

## Controllo

La maquette non si vede in gioco: serve all'officina per scattare le fotografie da cui nascono gli sprite. Una tavola di prova:

```bash
python3 tools/stile/fogli.py --prova <id> /tmp/<id>.png 0,20,-35,90 1,3,5 alta
```

In coda accetta anche una veste, il numero del cerchio e, per una scoperta, `guida`, `vuota` o `su`.

Per rifare tutti i fogli di un'auto, dopo averne cambiato la forma:

```bash
python3 tools/stile/fogli.py <id>
```
