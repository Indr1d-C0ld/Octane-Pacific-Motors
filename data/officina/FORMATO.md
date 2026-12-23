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
    sposta = { getti = 5, anticipo = -4 }, logora = { candele = 1.5 }, cambia = ["motore.potenza_hp * 1.40"] },
]
```

- `id`, per reparto:
  - **motore**: `monoblocco`, `aspirazione`, `testate`, `camme`, `accensione`, `scarico`, `radiatore`, `olio`, `servizi`;
  - **trasmissione**: `frizione`, `disco`, `cambio`, `leva`, `columbia`, `ponte`, `differenziale`;
  - **telaio**: `gomme`, `ruote`, `freni`, `assetto`, `ammortizzatori`, `rollio`, `sterzo`;
  - **carrozzeria**: `peso`, `batteria`, `serbatoio`, `sotto`.
- Ogni auto ha solo i gruppi che le appartengono: il ponte Columbia è della Ford del '32, i servizi al motore sono dell'Imperial.
- La **prima scelta** è quella di serie: senza prezzo e senza modifiche.
- `cambia`: `campo segno valore`. Il campo è quello della [scheda](../auto/FORMATO.md), con le sue unità. `=` imposta, `*` moltiplica, `+` e `-` aggiungono e tolgono. Prima si applicano i valori impostati, poi il resto: l'ordine dei pezzi non conta.
- `vuole = { cambio = ["4 MARCE MANUALE"] }`: senza uno di quei pezzi non si monta. Se poi quel pezzo se ne va, torna di serie anche questo, e l'officina lo dice.
- `sposta = { anticipo = 2 }`: di quanto si sposta il punto giusto di una taratura, nelle sue unità.
- `logora = { frizione = 1.2 }`: quanto più in fretta si consuma un ricambio.
- `era = [...]`: come si chiamava nei salvataggi di prima.
- `ribasso = [davanti, dietro]`: millimetri di cui scende la cassa. Si vede in garage e in strada; un numero negativo la alza.
- `ruote = n`: il disegno del cerchio, fra le `[[altra_ruota]]` della [carrozzeria](../modelli/FORMATO.md).
- `soffia = true`: un compressore, che si sente.
- `motore = "mopar_426"`: la scelta è un altro motore, con il suo disegno in sezione. `presa` è il disegno dell'aspirazione che ha di serie.
- `figura`: il disegno sul motore del banco prova.
  - Scarichi: 0 di serie, 1 doppio, 2 tubolare. Per le camme, 0–2 dicono quanto zoppica il minimo.
  - Aspirazioni: 0 quadricorpo, 1 due carburatori, 2 volumetrico, 3 iniezione Rochester, 4 doppio 97, 5 tre in fila, 6 cornetti, 7 Paxton, 8 collettori incrociati, 9 Hyper Pak, 10 Latham, 11 Six Pack, 12 due quadricorpi, 13 monocorpo, 14 S.Co.T.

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

**Tutto il resto è di grado C**: guadagni di potenza dei singoli pezzi, pesi, perdite delle tarature, durate dei ricambi, prezzi degli stili e di quasi tutti i pezzi. I prezzi restano vicini a quelli di `gioco/`. Le durate sono più corte del vero, perché in gioco si percorrono decine di chilometri e non migliaia.

Due convenzioni:

- **Scarico** agisce su `motore.resa`, cioè su quanta della potenza pubblicata arriva davvero al volano.
- **Guarnizioni metalliche**: il nucleo non distingue i materiali, quindi reggono più calore perché pesano di più (`massa` × 1,5).

## Che effetto fanno

Misurato dal nucleo con le stesse prove delle riviste, il 24/12/2026. Le sei auto di serie e con tutto il più spinto che si può montare insieme, a punto:

| Auto | CV | kg | 0–100 (s) | 402 m (s) | uscita (km/h) | massima (km/h) | 97–0 (m) | curva (g) |
|---|---|---|---|---|---|---|---|---|
| Ford V8 1932 | 59 → 279 | 1125 → 1032 | 25,4 → 6,5 | 22,31 → 14,32 | 96 → 159 | 122 → 201 | 60,4 → 45,9 | 0,60 → 0,76 |
| Plymouth Valiant 1961 | 82 → 275 | 1247 → 1144 | 17,1 → 6,2 | 19,89 → 14,08 | 108 → 167 | 150 → 207 | 51,2 → 39,7 | 0,69 → 0,87 |
| Imperial Crown 1961 | 231 → 547 | 2318 → 2062 | 10,9 → 5,9 | 17,31 → 13,39 | 132 → 178 | 197 → 275 | 50,9 → 40,7 | 0,67 → 0,86 |
| Corvette Sting Ray 1963 | 292 → 557 | 1476 → 1343 | 6,6 → 4,8 | 14,22 → 12,03 | 163 → 199 | 220 → 263 | 42,7 → 36,9 | 0,78 → 0,94 |
| Mustang Fastback 1965 | 182 → 574 | 1361 → 1234 | 8,5 → 5,2 | 16,02 → 12,50 | 144 → 198 | 202 → 306 | 50,9 → 39,6 | 0,69 → 0,87 |
| Charger Daytona 1969 | 304 → 729 | 1850 → 1758 | 7,4 → 5,8 | 14,87 → 12,70 | 158 → 206 | 208 → 299 | 45,6 → 40,2 | 0,77 → 0,95 |

Con i ricambi tutti consumati si perdono da 0,8 a 1,4 secondi sui 402 metri.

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
