# Il catalogo dell'officina

Un file per auto, `data/officina/<id>.toml`, con lo stesso `id` della scheda tecnica. Dice quali pezzi si possono montare e **quali numeri della scheda cambiano**. Il nucleo simula l'auto che ne esce: non ci sono bonus fuori dalla fisica.

## Come è scritto

Ogni catalogo ha quattro elenchi: `[[pezzo]]`, `[[taratura]]`, `[[ricambio]]`, `[[stile]]`. In fondo c'è `[messa_a_punto]`.

```toml
motore = "ford_289"                 # il disegno in sezione: data/sprite/officina/motore_<nome>, da tools/stile/officina_pezzi.py
scoppi = "DSDDSDSS"                 # la bancata di ogni scoppio, nell'ordine d'accensione: D destra, S sinistra
```

`scoppi` decide il timbro. Un V8 americano borbotta perché due scoppi di fila finiscono ogni tanto nella stessa bancata.

### Pezzi

```toml
[[pezzo]]
id = "aspirazione"
nome = "ASPIRAZIONE"                # facoltativo, come `icona` e `alzata` (pixel di ponte che servono per lavorarci)
scelte = [
  { nome = "AUTOLITE 480", era = ["DI SERIE"], testo = "…" },
  { nome = "PAXTON CENTRIFUGO", prezzo = 670, figura = 7, soffia = true, testo = "…",
    sposta = { getti = 5, anticipo = -4 }, logora = { candele = 1.5 }, cambia = ["motore.soffio = centrifugo", "motore.sovrapressione_bar = 0.41", "motore.soffio_pieno_giri = 4200", "motore.potenza_hp * 1.40"] },
]
```

- `id`, per reparto:
  - **motore**: `monoblocco`, `aspirazione`, `testate`, `camme`, `accensione`, `scarico`, `radiatore`, `olio`, `servizi`;
  - **trasmissione**: `frizione`, `disco`, `cambio`, `leva`, `columbia`, `ponte`, `differenziale`;
  - **telaio**: `gomme`, `ruote`, `freni`, `assetto`, `ammortizzatori`, `rollio`, `sterzo`;
  - **carrozzeria**: `peso`, `batteria`, `serbatoio`, `sotto`.
- Un gruppo che non sta fra questi vuole `nome` e `reparto`. Ne hanno di loro la Deuce (`longheroni`, `avantreno`), la Bel Air (`filtro`, `overdrive`, `trazione`, `muso`), la Impala (`aria`, `telaio_x`, `gonne`), la Belvedere (`pulsantiera`, `barre`), la GTO (`bobcat`, `presa`) e la Charger (`balestre`, `lunotto`, `spoiler`).
- Ogni auto ha solo i gruppi che le appartengono: il ponte Columbia è della Ford del '32, i servizi al motore sono dell'Imperial, il kit di Royal Pontiac è della GTO.
- La **prima scelta** è quella di serie: senza prezzo e senza modifiche.
- `cambia`: `campo segno valore`. Il campo è quello della [scheda](../auto/FORMATO.md), con le sue unità. `=` imposta, `*` moltiplica, `+` e `-` aggiungono e tolgono. Prima si applicano i valori impostati, poi il resto: l'ordine dei pezzi non conta.
- `vuole = { cambio = ["4 MARCE MANUALE"] }`: senza uno di quei pezzi non si monta. Se poi quel pezzo se ne va, torna di serie anche questo, e l'officina lo dice.
- `sposta = { anticipo = 2 }`: di quanto si sposta il punto giusto di una taratura, nelle sue unità.
- `logora = { frizione = 1.2 }`: quanto più in fretta si consuma un ricambio.
- `era = [...]`: come si chiamava nei salvataggi di prima.
- `ribasso = [davanti, dietro]`: millimetri di cui scende la cassa. Si vede in garage e in strada; un numero negativo la alza.
- `ruote = n`: il disegno del cerchio, fra le `[[altra_ruota]]` della [carrozzeria](../modelli/FORMATO.md).
- `soffia = true`: un compressore, che si sente. Se è un centrifugo la scheda deve saperlo, perché a bassi giri non spinge: `cambia` comincia con `"motore.soffio = centrifugo"`, `"motore.sovrapressione_bar = 0.34"` e `"motore.soffio_pieno_giri = 3000"`, il regime da cui la pressione è piena. Con la puleggia variabile dei McCulloch sono circa 3.000 giri, con quella fissa dei Paxton circa 4.000. Con `"motore.soffio = turbo"` contano anche `motore.soffio_giri` e `motore.ritardo_soffio_s`; se il turbo vuole la miscela d'acqua e metanolo, `liquidi.miscela_l` dice quanta ne porta, e si ricompra alla voce BENZINA.
- Un pezzo che cambia `trasmissione.tipo` o `trasmissione.rapporti` riporta la partenza in prima. Se il cambio nuovo si muove in seconda, come il Ford-O-Matic, si aggiunge in fondo `"trasmissione.parte_in = 2"`.
- `motore = "mopar_426"`: la scelta è un altro motore, con il suo disegno in sezione. `presa` è il disegno dell'aspirazione che ha di serie. Se accende in un altro ordine, o ha un altro numero di cilindri, `scoppi` lo dice: cambia la voce.
- `figura`: il disegno sul motore del banco prova. Anche la scelta di serie può averne uno.
  - Scarichi: 0 di serie, 1 doppio, 2 tubolare. Per le camme, 0–2 dicono quanto zoppica il minimo.
  - Aspirazioni: 0 quadricorpo, 1 due carburatori, 2 volumetrico, 3 iniezione Rochester, 4 doppio 97, 5 tre in fila, 6 cornetti, 7 Paxton, 8 collettori incrociati, 9 Hyper Pak, 10 Latham, 11 Six Pack, 12 due quadricorpi, 13 monocorpo, 14 S.Co.T., 15 tre Rochester con tre filtrini (Pontiac), 16 tre Rochester sotto un filtro ovale (Chevrolet), 17 monocorpo con il filtro nero a bagno d'olio (Chevrolet sei cilindri), 18 monocorpo Ford con il padellino, 19 Ram Air con la guarnizione di spugna (Ford 428), 20 doppio corpo con il filtro verde (Oldsmobile), 21 quadricorpo a teiera con il filtro a vassoio (Mercury 256), 22 padella dorata con il becco (Ford 312), 23 due teiere sotto un filtro basso a costole (312 codice E), 24 McCulloch con la puleggia a diametro variabile (312 codice F), 25 due Carter con i condotti corti incrociati (Max Wedge), 26 coperchio cromato con l'elemento aperto (Chevrolet SS 350), 27 padella blu con due prese a coda di pesce (Mercury 390 GT), 28 padella d'oro bassa e larga (Ford 390 Special), 29 tre Rochester, ognuno con il suo filtro tondo (Oldsmobile L69), 30 tre Holley sotto il coperchio cromato a triangolo (Corvette L71), 31 Stromberg a due bocche sotto un pentolone nero a bagno d'olio (Dodge 270), 32 doppio corpo piccolo con il filtro alto a bagno d'olio (Ford 221 del '40), 33 doppio corpo Carter con il pentolino verde a cinque strisce (Pontiac otto in linea), 34 teiera con la padella azzurra POWER PACK (Ford 272), 35 doppio corpo con la padella rossa a becco MARAUDER (Mercury 383), 36 Quadrajet nella vasca nera con la guarnizione di spugna e due prese (Ram Air Pontiac), 37 monocorpo Carter sotto un barattolo nero alto a bagno d'olio (Chevrolet 216 del '38), 38 Holley a due bocche con il filtro tondo e largo color bronzo (Ford 239 del '51), 39 teiera sotto la padella nera con il becco a destra (Mercury 312), 40 doppio corpo Carter piccolo sotto una padella nera piatta (Plymouth 318), 41 filtro aperto di carta gialla fra due piatti cromati (Ford 289 Hi-Po), 42 padella blu larga con due becchi disuguali (Ford 428)

### Tarature

Quello che si registra con le mani: gratis, quante volte si vuole.

```toml
[[taratura]]
id = "anticipo"
nome = "ANTICIPO"
unita = "°"
da = 0
a = 20                              # e `passo`, se non è 1
serie = 6                           # come esce dalla fabbrica
al_banco = true                     # si gira anche dal banco prova, guardando la curva
testo = "…"
curve = [{ campo = "motore.resa", ottimo = 9, perdita = 0.0015 }]
```

- Con i semiassi oscillanti conta anche `sospensioni_post.campanatura_gradi`: 10 mm di assetto dietro valgono circa un grado. Una compensatrice la porta verso il negativo e calma la coda quando si toglie il gas in curva.
- `curve`: il campo si moltiplica per 1 − `perdita` × (x − `ottimo`)². L'ottimo si sposta con i pezzi montati (`sposta`). Di serie il fattore vale 1, quindi una scheda di fabbrica resta la scheda di fabbrica.
- `cambia`: per le tarature senza un punto giusto, di quanto cambia un campo a ogni unità di scarto (pressione delle gomme, altezza, ripartizione della frenata).
- `posizioni = ["FORO DAVANTI", "FORO DIETRO"]`: se le posizioni sono poche e hanno un nome.
- `vuole`: come per i pezzi. Gli ammortizzatori si registrano solo se sono registrabili.

`[messa_a_punto]` dice **chi** porta tutte le tarature del motore sul loro punto, e per quanto. Un pezzo nuovo guadagna anche senza registrare niente: registrare dà il resto.

### Ricambi

Quello che si consuma guidando.

```toml
[[ricambio]]
id = "candele"
nome = "CANDELE E PUNTINE"
misura = "giri"                     # km, gomme, freni, frizione (megajoule di lavoro) o giri (minuti di motore a tutta)
prezzo = 9
durata = 42                         # nelle unità della misura
cambia = ["motore.resa * 0.94"]     # da finito; a metà strada si sente un quarto
```

`pezzo = "gomme"`: montare un pezzo nuovo di quel gruppo azzera il consumo. Un ricambio finito toglie prestazioni e non lascia mai a piedi.

### Stile

L'aspetto, fuori e dentro. Non cambia un numero della fisica, e una prova lo controlla.

```toml
[[stile]]
id = "le_mans"
nome = "STRISCE LE MANS"
icona = "livrea"
scelte = [
  { nome = "NESSUNA", testo = "…" },
  { nome = "BIANCHE", prezzo = 56, testo = "…", veste = { livrea = [236, 236, 230] } },
]
```

- `veste`: una tinta per zona. Le zone sono `tetto`, `livrea`, `fianchi`, `seconda`, `cerchi`, `borchie`, `fascia`, `vetri`, `cromature`, `sedili`; quali ci siano lo decide la carrozzeria.
- `arredo = { capote = "su" }`: alza la capote di una scoperta, in tutte le viste e dal posto di guida. La tela si ritinge con la zona `tetto`; `tela = "nera"` dice di che colore si vede da sotto (i nomi sono in `data/abitacoli/FORMATO.md`; senza, è color sabbia).
- `arredo = { tetto = "tagliato" }`: la seconda forma della carrozzeria, per chi ha `tagliata = true` nel [modello](../modelli/FORMATO.md). Dal posto di guida il parabrezza si abbassa.
- `arredo`: voci del [posto di guida](../abitacoli/FORMATO.md): volante, pomello, plancia, dadi, statuina.
- `gradi`: da che parte si guarda l'auto mentre si sceglie. 90 di fianco (predefinito), 35 di tre quarti dietro, 145 davanti.
- `ruote`: come per i pezzi. Se stile e pezzo dicono due cerchi diversi, decide lo stile.

## Le regole della scheda

Prima i valori impostati, poi fattori e aggiunte, poi tarature e consumo. Alla fine tre controlli tengono insieme il motore:

- il regime di potenza non supera il 97 % del fuorigiri: testate e camme che respirano più in alto non servono se l'albero non ci arriva;
- il picco di coppia viene prima di quello di potenza, e non è mai più basso della coppia che c'è lì;
- i regimi di cambiata di un automatico salgono insieme a quello di potenza e restano sotto il fuorigiri: chi prepara il motore regola anche il cambio.

Un campo, un pezzo, una zona o una voce d'arredo sconosciuti fermano il programma con il nome del file e della voce.

## Da dove vengono i numeri

**Gradi**: A documento di fabbrica, B rivista o libro tecnico, C stima.

| Auto | Che cosa ha una fonte | Fonti |
|---|---|---|
| Ford 1932 | potenze di 221, 239 e dei due corpi del '34; gradi delle camme; ponte Columbia (B) | [EngineLabs](https://www.enginelabs.com/), [Tilden Technologies](http://www.tildentechnologies.com/), [Ford Barn](https://www.fordbarn.com/) |
| Valiant 1961 | 170 di serie 101 CV, Hyper Pak 148 CV; albero 276-268-44°; velocità di Daytona 1960 (B) | [Slant Six Racing Manual](https://slantsix.org/) |
| Imperial 1961 | 413 da 350 CV, pesi, gomme, prezzi degli accessori (A, trascritti dal club) | [Imperial Club, 1961](https://web.imperialclub.info/Yr/1961/specs.htm); Latham: [Street Machine](https://www.streetmachine.com.au/) (B) |
| Corvette 1963 | sigle, cavalli e prezzi delle opzioni: L75, L76, L84, M20, M35, G81, J50, J65, N03, N11, P48, Z06 (B) | [Vette Finders](https://www.vettefinders.com/), [CorvSport](https://www.corvsport.com/), [Corvette Action Center](https://www.corvetteactioncenter.com/) |
| Mustang 1965 | GT350: 306 CV, Holley 715, Tri-Y, bracci spostati; Paxton, potenza e prezzo (B) | [Shelby Mustang](https://en.wikipedia.org/wiki/Shelby_Mustang), [Silodrome](https://silodrome.com/), [RM Sotheby's](https://rmsothebys.com/) |
| Daytona 1969 | 440 Magnum 375 CV, Hemi 425 CV, 503 esemplari, Dana 60 con ponte 4,10 (B) | [Dodge Charger Daytona](https://en.wikipedia.org/wiki/Dodge_Charger_Daytona), [Muscle Car Club](https://musclecarclub.com/) |
| Deuce Coupe 1932 | Olds 303, Chevrolet 283 e 327 (B, Wikipedia); potenza e prezzo delle teste Ardun, prezzo del S.Co.T. (B) | [Wikipedia](https://en.wikipedia.org/), [Undiscovered Classics](https://undiscoveredclassics.com/), [TorqTalk](https://torqtalk.com/) |
| Bel Air 1955 | potenze e regimi di 265, 283 e 327 (B) | [Over-Drive](https://over-drive-magazine.com/) |
| Impala 1958 | 348 da 250, 280 e 315 CV, 409, optional del 1958 (A e B) | Hot Rod, dicembre 1957, e Motor Life, gennaio 1958, su [Over-Drive](https://over-drive-magazine.com/document/1958-chevrolet-348-road-test-hot-rod-magazine/) e [55-57chevys](https://www.55-57chevys.com/articles/580/58sty1.html) |
| Belvedere 1958 | 350 Golden Commando, iniezione Bendix, 361, 383, 413 e 426 (B) | [Over-Drive](https://over-drive-magazine.com/2026/02/04/1958-plymouth-fact-sheet/); le altre sono accanto ai pezzi |
| GTO 1966 | 389 Tri-Power, 421 HO da 376 CV, rapporti, ponti e prezzi degli optional (B) | [Over-Drive](https://over-drive-magazine.com/2023/02/17/1966-pontiac-mid-size-cars-fact-sheet), musclecarfacts.com |
| Charger 1966 | prezzi di Sure-Grip, dischi, cerchi e vetri; rapporti dell'A-833, ponti del Dana 60, 383 (B) | [Over-Drive](https://over-drive-magazine.com/2024/07/18/1966-dodge-mid-size-cars-fact-sheet/), [Ate Up With Motor](https://ateupwithmotor.com/model-histories/dodge-charger-1966-1967/) |

**Tutto il resto è di grado C**: guadagni di potenza dei singoli pezzi, pesi, perdite delle tarature, durate dei ricambi, prezzi degli stili e di quasi tutti i pezzi. I prezzi restano vicini a quelli di `gioco/`. Le durate sono più corte del vero, perché in gioco si percorrono decine di chilometri e non migliaia.

Due convenzioni:

- **Scarico** agisce su `motore.resa`, cioè su quanta della potenza pubblicata arriva davvero al volano.
- **Guarnizioni metalliche**: il nucleo non distingue i materiali, quindi reggono più calore perché pesano di più (`massa` × 1,5).

## Che effetto fanno

Misurato dal nucleo con le stesse prove delle riviste, fra il 24 e il 31/12/2026. Settantasei auto di serie e preparate per i 402 metri, a punto:

| Auto | CV | kg | 0–100 (s) | 402 m (s) | uscita (km/h) | massima (km/h) | 97–0 (m) | curva (g) |
|---|---|---|---|---|---|---|---|---|
| Ford V8 Tudor 1932 | 59 → 305 | 1125 → 1065 | 25,4 → 5,4 | 22,31 → 13,52 | 96 → 167 | 122 → 227 | 60,4 → 59,0 | 0,60 → 0,76 |
| Plymouth Valiant 1961 | 82 → 275 | 1247 → 1143 | 17,1 → 5,7 | 19,89 → 13,53 | 108 → 168 | 150 → 205 | 51,2 → 45,0 | 0,69 → 0,85 |
| Imperial Crown 1961 | 231 → 576 | 2318 → 2006 | 10,9 → 5,2 | 17,31 → 12,66 | 132 → 190 | 197 → 275 | 50,9 → 41,9 | 0,67 → 0,85 |
| Corvette Sting Ray 1963 | 292 → 559 | 1476 → 1345 | 6,6 → 4,0 | 14,22 → 11,40 | 162 → 205 | 220 → 220 | 42,7 → 38,5 | 0,78 → 0,94 |
| Mustang Fastback 1965 | 182 → 604 | 1361 → 1196 | 8,5 → 4,4 | 16,02 → 11,56 | 144 → 211 | 202 → 320 | 50,9 → 41,8 | 0,69 → 0,88 |
| Charger Daytona 1969 | 304 → 728 | 1850 → 1758 | 7,4 → 5,0 | 14,87 → 12,04 | 158 → 212 | 208 → 326 | 45,6 → 39,1 | 0,77 → 0,98 |
| Deuce Coupe 1932, highboy | 146 → 512 | 1050 → 1005 | 8,9 → 4,5 | 16,34 → 11,97 | 132 → 203 | 173 → 275 | 50,3 → 47,3 | 0,69 → 0,89 |
| Bel Air 1955 | 146 → 530 | 1500 → 1333 | 11,6 → 4,6 | 17,55 → 11,97 | 126 → 199 | 176 → 241 | 50,0 → 39,2 | 0,68 → 0,86 |
| Impala 1958 | 172 → 575 | 1711 → 1574 | 11,3 → 5,0 | 17,65 → 12,33 | 128 → 193 | 178 → 282 | 49,6 → 41,2 | 0,67 → 0,82 |
| Belvedere 1958 | 247 → 552 | 1751 → 1550 | 8,5 → 5,1 | 16,01 → 12,62 | 140 → 193 | 196 → 290 | 53,0 → 41,4 | 0,66 → 0,86 |
| GTO 1966 | 292 → 590 | 1651 → 1538 | 7,9 → 4,4 | 15,21 → 11,80 | 153 → 201 | 194 → 292 | 48,2 → 41,1 | 0,75 → 0,86 |
| Charger Hemi 1966 | 328 → 718 | 1887 → 1613 | 7,0 → 4,3 | 14,62 → 11,56 | 161 → 210 | 230 → 283 | 48,5 → 37,3 | 0,73 → 0,93 |
| Styleline De Luxe 1949 | 84 → 467 | 1465 → 1366 | 19,6 → 5,6 | 20,84 → 13,05 | 104 → 185 | 130 → 200 | 55,1 → 50,3 | 0,65 → 0,81 |
| Oldsmobile 88 1949 | 120 → 572 | 1674 → 1458 | 13,3 → 5,2 | 18,46 → 12,70 | 117 → 190 | 156 → 278 | 55,3 → 46,3 | 0,64 → 0,82 |
| Corvette 1956 | 192 → 500 | 1352 → 1229 | 8,6 → 4,3 | 15,82 → 11,82 | 146 → 198 | 203 → 292 | 52,1 → 39,2 | 0,70 → 0,88 |
| Falcon Futura 1963 | 82 → 482 | 1160 → 1128 | 17,3 → 5,0 | 20,18 → 12,31 | 108 → 201 | 148 → 273 | 48,2 → 45,6 | 0,69 → 0,86 |
| Chevelle SS 396 1968 | 304 → 643 | 1699 → 1458 | 7,3 → 4,2 | 14,77 → 11,45 | 158 → 206 | 222 → 305 | 50,3 → 46,9 | 0,75 → 0,94 |
| Shelby GT500 1969 | 341 → 783 | 1746 → 1628 | 7,2 → 4,6 | 14,71 → 11,62 | 158 → 214 | 214 → 322 | 44,0 → 40,9 | 0,76 → 0,79 |
| Monterey 1954 | 131 → 515 | 1685 → 1653 | 12,8 → 5,7 | 18,54 → 13,05 | 117 → 185 | 166 → 250 | 57,8 → 56,3 | 0,67 → 0,83 |
| Fairlane 500 1957 | 164 → 491 | 1690 → 1484 | 11,7 → 5,2 | 17,86 → 12,79 | 126 → 184 | 183 → 276 | 57,2 → 46,8 | 0,66 → 0,86 |
| Thunderbird 1957 | 181 → 472 | 1500 → 1339 | 9,5 → 4,3 | 16,61 → 11,99 | 134 → 192 | 180 → 287 | 55,4 → 54,1 | 0,69 → 0,88 |
| Polara 500 1962 | 247 → 619 | 1565 → 1394 | 8,2 → 4,8 | 15,55 → 12,10 | 149 → 202 | 209 → 299 | 53,7 → 43,2 | 0,64 → 0,78 |
| Camaro SS 350 1967 | 215 → 646 | 1422 → 1436 | 8,7 → 4,7 | 15,91 → 11,87 | 145 → 207 | 187 → 320 | 48,6 → 47,0 | 0,74 → 0,93 |
| Cougar XR-7 GT 1967 | 221 → 497 | 1583 → 1355 | 8,3 → 4,7 | 15,80 → 12,25 | 146 → 191 | 199 → 288 | 46,6 → 41,3 | 0,74 → 0,84 |
| Ford De Luxe 1940 | 78 → 467 | 1390 → 1531 | 21,5 → 4,7 | 21,24 → 12,73 | 100 → 176 | 137 → 232 | 55,8 → 48,3 | 0,62 → 0,84 |
| Custom Royal Lancer 1955 | 148 → 663 | 1676 → 1599 | 13,8 → 5,3 | 19,25 → 12,49 | 119 → 197 | 169 → 214 | 52,0 → 44,4 | 0,67 → 0,83 |
| Thunderbird 1961 | 189 → 674 | 1896 → 1658 | 10,9 → 5,3 | 17,32 → 12,41 | 130 → 202 | 190 → 285 | 56,7 → 50,6 | 0,68 → 0,85 |
| Savoy 413 1962 | 316 → 485 | 1560 → 1442 | 6,9 → 4,0 | 14,45 → 11,82 | 164 → 191 | 205 → 255 | 50,5 → 43,5 | 0,67 → 0,90 |
| Oldsmobile 4-4-2 1966 | 292 → 571 | 1642 → 1544 | 8,1 → 4,6 | 15,34 → 12,02 | 154 → 198 | 195 → 254 | 50,4 → 44,0 | 0,74 → 0,79 |
| Corvette 427 1968 | 353 → 711 | 1554 → 1256 | 6,5 → 4,0 | 14,08 → 10,95 | 168 → 222 | 221 → 334 | 43,6 → 37,3 | 0,75 → 0,98 |
| Pontiac Silver Streak 1950 | 101 → 615 | 1612 → 1482 | 18,3 → 5,8 | 20,37 → 12,84 | 106 → 196 | 138 → 279 | 58,3 → 48,3 | 0,65 → 0,82 |
| Fairlane Victoria 1955 | 124 → 410 | 1590 → 1441 | 14,9 → 5,5 | 19,42 → 13,07 | 115 → 180 | 164 → 249 | 56,5 → 47,6 | 0,68 → 0,84 |
| Monterey 1960 | 170 → 579 | 1950 → 1704 | 12,7 → 5,4 | 18,29 → 12,63 | 122 → 194 | 178 → 278 | 55,4 → 50,1 | 0,67 → 0,88 |
| Corvette 1961 | 255 → 550 | 1397 → 1376 | 7,1 → 4,6 | 14,76 → 11,92 | 153 → 200 | 205 → 272 | 49,4 → 43,9 | 0,70 → 0,86 |
| Torino GT 1968 | 341 → 742 | 1716 → 1548 | 7,5 → 4,6 | 14,82 → 11,89 | 164 → 205 | 191 → 335 | 46,8 → 41,3 | 0,74 → 0,89 |
| Firebird 400 1969 | 306 → 604 | 1574 → 1426 | 7,8 → 5,0 | 14,93 → 12,21 | 161 → 202 | 207 → 311 | 47,5 → 43,6 | 0,77 → 0,85 |
| Chevrolet Master De Luxe 1938 | 78 → 289 | 1383 → 1222 | 20,4 → 5,6 | 21,13 → 13,41 | 103 → 167 | 123 → 216 | 56,3 → 49,0 | 0,61 → 0,84 |
| Ford Victoria 1951 | 91 → 490 | 1514 → 1513 | 18,6 → 5,4 | 20,38 → 13,03 | 106 → 184 | 144 → 250 | 57,2 → 48,9 | 0,64 → 0,88 |
| Mercury Custom 1956 | 166 → 533 | 1710 → 1621 | 11,4 → 5,7 | 17,62 → 12,97 | 127 → 188 | 178 → 267 | 51,2 → 47,1 | 0,67 → 0,81 |
| Plymouth Fury 1962 | 154 → 407 | 1545 → 1448 | 11,2 → 5,8 | 17,48 → 13,22 | 130 → 182 | 183 → 257 | 52,9 → 46,4 | 0,64 → 0,82 |
| Fairlane 500 Hi-Po 1964 | 198 → 450 | 1440 → 1369 | 8,6 → 4,8 | 15,92 → 12,46 | 141 → 188 | 198 → 263 | 51,8 → 49,2 | 0,68 → 0,90 |
| Galaxie 7-Litre 1966 | 280 → 625 | 1868 → 1639 | 8,6 → 4,9 | 15,93 → 12,41 | 144 → 194 | 188 → 266 | 51,5 → 41,4 | 0,67 → 0,81 |
| Chevrolet Master 85 1940 | 77 → 508 | 1363 → 1266 | 21,5 → 4,9 | 21,38 → 12,62 | 101 → 193 | 131 → 260 | 61,1 → 49,0 | 0,61 → 0,84 |
| Oldsmobile Super 88 1952 | 143 → 659 | 1748 → 1554 | 12,1 → 5,1 | 17,93 → 12,45 | 122 → 199 | 164 → 286 | 55,3 → 45,8 | 0,63 → 0,81 |
| Valiant V-100 1963 | 106 → 410 | 1213 → 1160 | 13,7 → 4,9 | 18,44 → 12,47 | 117 → 189 | 158 → 260 | 51,3 → 44,1 | 0,68 → 0,90 |
| Chevrolet Cabriolet 1940 | 77 → 371 | 1490 → 1369 | 23,1 → 5,0 | 21,93 → 13,27 | 99 → 175 | 122 → 233 | 59,0 → 49,6 | 0,61 → 0,84 |
| Maggiolino 1963 | 34 → 124 | 740 → 675 | 30,4 → 7,0 | 22,75 → 14,73 | 91 → 146 | 118 → 188 | 47,2 → 43,5 | 0,65 → 0,77 |
| Porsche 356B Super 1960 | 75 → 166 | 935 → 857 | 13,5 → 6,3 | 18,52 → 14,03 | 119 → 156 | 166 → 194 | 56,7 → 56,0 | 0,66 → 0,77 |
| Mini Cooper S 1965 | 73 → 181 | 698 → 600 | 12,1 → 6,0 | 18,07 → 13,69 | 121 → 173 | 158 → 220 | 49,5 → 41,8 | 0,73 → 0,93 |
| Toronado 1966 | 250 → 472 | 2114 → 1931 | 9,8 → 5,7 | 16,67 → 13,38 | 138 → 176 | 200 → 253 | 51,0 → 47,2 | 0,69 → 0,84 |
| Jetfire 1962 | 157 → 367 | 1297 → 1173 | 9,9 → 4,7 | 16,80 → 12,63 | 134 → 184 | 174 → 258 | 49,4 → 45,6 | 0,68 → 0,83 |
| Bronco Wagon 1966 | 152 → 357 | 1547 → 1405 | 11,8 → 5,6 | 18,11 → 13,32 | 117 → 162 | 163 → 222 | 57,6 → 52,8 | 0,67 → 0,83 |
| Chevrolet 3100 1953 | 86 → 337 | 1491 → 1482 | 21,2 → 6,1 | 21,25 → 13,94 | 101 → 162 | 125 → 201 | 61,4 → 52,6 | 0,62 → 0,77 |
| Giardiniera Ford 1948 | 91 → 352 | 1669 → 1485 | 21,3 → 5,6 | 21,10 → 13,54 | 100 → 163 | 138 → 206 | 52,1 → 49,2 | 0,65 → 0,89 |
| Willys Americar 1941 | 57 → 486 | 1020 → 1054 | 23,6 → 3,7 | 21,94 → 11,35 | 98 → 198 | 121 → 267 | 60,7 → 41,2 | 0,62 → 0,96 |
| Eldorado Biarritz 1959 | 227 → 562 | 2362 → 2034 | 10,1 → 5,2 | 16,78 → 12,77 | 132 → 184 | 203 → 273 | 51,3 → 43,3 | 0,68 → 0,88 |
| Jaguar E-Type 3.8 1963 | 220 → 274 | 1232 → 1055 | 7,6 → 5,0 | 15,26 → 12,74 | 154 → 178 | 217 → 241 | 44,0 → 41,1 | 0,76 → 0,96 |
| Corvair Corsa 1965 | 117 → 283 | 1162 → 1029 | 11,1 → 5,0 | 17,51 → 12,91 | 126 → 177 | 175 → 255 | 46,3 → 38,7 | 0,70 → 0,88 |
| Model A Roadster 1929 | 35 → 123 | 1041 → 943 | – → 9,1 | 26,31 → 16,40 | 81 → 128 | 96 → 159 | 69,0 → 63,7 | 0,55 → 0,65 |
| Lincoln-Zephyr 1940 | 110 → 399 | 1613 → 1511 | 16,2 → 5,9 | 19,67 → 13,58 | 112 → 168 | 145 → 225 | 56,6 → 47,5 | 0,63 → 0,87 |
| Volkswagen Tipo 2 1963 | 42 → 152 | 1140 → 1077 | 51,1 → 8,0 | 24,59 → 15,52 | 83 → 135 | 106 → 168 | 52,4 → 47,0 | 0,65 → 0,77 |
| Avanti 1963 | 234 → 445 | 1588 → 1488 | 9,0 → 6,1 | 16,06 → 13,34 | 146 → 186 | 202 → 235 | 52,6 → 47,7 | 0,68 → 0,79 |
| Meyers Manx 1966 | 34 → 196 | 582 → 629 | 27,6 → 4,7 | 21,67 → 12,86 | 96 → 170 | 114 → 211 | 44,9 → 43,3 | 0,70 → 0,84 |
| SC/Rambler 1969 | 265 → 517 | 1429 → 1311 | 7,3 → 4,3 | 14,75 → 11,74 | 159 → 203 | 181 → 279 | 45,3 → 39,6 | 0,76 → 0,95 |
| Hudson Hornet 1951 | 118 → 439 | 1699 → 1513 | 15,9 → 5,5 | 19,60 → 13,11 | 113 → 180 | 149 → 239 | 52,5 → 44,8 | 0,65 → 0,89 |
| Mercury Eight 1949 | 100 → 426 | 1586 → 1499 | 17,8 → 4,9 | 20,11 → 12,91 | 107 → 174 | 141 → 242 | 56,9 → 47,0 | 0,64 → 0,88 |
| Nash Metropolitan 1956 | 42 → 197 | 851 → 817 | 25,6 → 5,7 | 22,39 → 13,76 | 95 → 160 | 122 → 201 | 56,8 → 47,8 | 0,63 → 0,86 |
| Lincoln Continental 1961 | 182 → 588 | 2328 → 1994 | 13,2 → 5,4 | 18,59 → 12,76 | 122 → 188 | 185 → 265 | 62,3 → 56,7 | 0,68 → 0,87 |
| Shelby Cobra 427 1966 | 333 → 648 | 1147 → 1080 | 5,9 → 3,8 | 13,33 → 10,82 | 175 → 224 | 236 → 303 | 43,4 → 40,7 | 0,79 → 0,92 |
| Plymouth Road Runner 1969 | 272 → 684 | 1648 → 1494 | 8,0 → 4,8 | 15,25 → 11,88 | 153 → 206 | 195 → 288 | 52,5 → 49,6 | 0,77 → 0,96 |
| Ford T-Bucket 1923 | 91 → 524 | 862 → 863 | 12,8 → 4,3 | 18,10 → 11,83 | 119 → 198 | 149 → 272 | 50,6 → 48,4 | 0,68 → 0,87 |
| Packard Four Hundred 1955 | 171 → 510 | 2008 → 1792 | 13,8 → 5,5 | 19,07 → 13,03 | 117 → 181 | 175 → 261 | 50,3 → 41,6 | 0,68 → 0,84 |
| Bel Air 1957 a iniezione | 230 → 559 | 1552 → 1460 | 8,7 → 4,7 | 15,99 → 12,11 | 145 → 194 | 207 → 270 | 53,3 → 45,3 | 0,67 → 0,83 |
| Austin-Healey 3000 1962 | 107 → 203 | 1158 → 992 | 11,8 → 5,5 | 17,75 → 13,59 | 123 → 163 | 181 → 220 | 45,1 → 43,8 | 0,75 → 0,92 |
| Dodge A100 Pickup 1965 | 118 → 609 | 1430 → 1639 | 13,1 → 4,7 | 18,47 → 12,00 | 117 → 196 | 148 → 264 | 64,2 → 49,1 | 0,66 → 0,78 |
| GTO The Judge 1969 | 308 → 580 | 1678 → 1570 | 7,3 → 5,0 | 14,97 → 12,36 | 157 → 198 | 208 → 283 | 49,1 → 43,2 | 0,77 → 0,85 |

I pezzi sono scelti uno alla volta, finché il tempo scende: non è detto che non ci sia una combinazione più veloce. La Model A ce l'ha: con il V8 Chevrolet 327 e tutto il resto a punto arriva a 468 cavalli e a 12,20 s, ma ci si arriva solo cambiando più pezzi insieme. Conta il quarto di miglio e basta: la massima della Corvette resta quella di serie, perché per partire forte monta il ponte da 4,56.

Con i ricambi tutti consumati le prime sei auto perdono da 0,8 a 1,4 secondi sui 402 metri.

I pezzi non si sommano e basta. Mustang, a punto:

| Pezzi | 0–100 km/h (s) | 402 m (s) | uscita (km/h) |
|---|---|---|---|
| di serie, ponte 3,00 | 8,5 | 15,97 | 144 |
| ponte 3,50 | 9,1 | 16,22 | 142 |
| camme da corsa | 7,9 | 15,37 | 152 |
| camme da corsa, ponte 3,50 | 8,0 | 15,55 | 153 |
| camme da corsa, semislick | 7,1 | 14,78 | 152 |
| camme da corsa, semislick, ponte 3,50 | 6,8 | 14,66 | 154 |
| camme da corsa, semislick, ponte 3,89 | 7,1 | 14,93 | 151 |

Il ponte corto da solo peggiora i tempi, perché le gomme di serie slittano già e si cambia una volta di più. Con un motore che gira alto e gomme che tengono diventa la scelta migliore. Nessuno ha scritto questa regola: viene dalla fisica. Lo stesso vale per i puntoni alle balestre: valgono 0,05 s con le gomme di serie, che slittano, e niente con le semislick e il motore di fabbrica.

I freni della Mustang. La quinta è l'ultima di cinque frenate di fila da 160 km/h, con venti secondi di pausa:

| | 97–0 km/h | quinta da 160 km/h |
|---|---|---|
| Tamburi di serie | 50,9 m | 155 m |
| Guarnizioni metalliche | 50,9 m | 147 m |
| Dischi davanti | 46,8 m | 122 m |
| Freni GT350 | 46,4 m | 122 m |
| Freni GT350 e semislick | 40,3 m | 106 m |

**Senza effetto sul cronometro**, e il testo del pezzo lo dice: differenziale autobloccante sul dritto, passaggi secchi dell'automatico della Daytona. Quelli dell'Imperial tolgono 0,15 s sui 402 metri, perché il pezzo riduce anche gli slittamenti.
