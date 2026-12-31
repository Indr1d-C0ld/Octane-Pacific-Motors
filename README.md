![Il piazzale di Pacific Motors al tramonto, con la Mustang del 1965 fra le pozze](docs/img/garage.png)

# OCTANE · Pacific Motors

**Settantasei auto dal 1923 al 1969, settanta americane e sei europee, un'officina per ognuna, cinque strade e settantasette rivali che vogliono i tuoi soldi e il tuo libretto.**

[![Licenza GPL-3.0](https://img.shields.io/badge/licenza-GPL--3.0-c0392b)](LICENSE)
[![Ultima versione](https://img.shields.io/github/v/release/Indr1d-C0ld/Octane-Pacific-Motors?include_prereleases&label=versione&color=e67e22)](https://github.com/Indr1d-C0ld/Octane-Pacific-Motors/releases)
![C++20](https://img.shields.io/badge/C%2B%2B-20-2c3e90)
![SDL3](https://img.shields.io/badge/SDL-3-2c3e90)
![960 × 540, 256 colori](https://img.shields.io/badge/pixel%20art-960%C3%97540%20%C2%B7%20256%20colori-8e44ad)
![Windows e Debian](https://img.shields.io/badge/sistemi-Windows%20%C2%B7%20Debian-16a085)

OCTANE è un simulatore di auto d'epoca ambientato sulla costa americana degli anni Sessanta. Si comincia con una Mustang, una vecchia Ford e 950 dollari: si gareggia, si smonta, si tratta sull'usato, si torna a casa con l'auto di un altro. È un tributo indipendente a *Street Rod* e *Street Rod II*: a schermo c'è pixel art a sprite, come nei giochi VGA fra gli anni Ottanta e Novanta; sotto c'è una simulazione vera, tarata sulle prove su strada delle riviste d'epoca quando esistono.

Funziona senza rete e **non ha bisogno dei file dei giochi originali**. I testi del gioco sono in italiano.

[Scaricare](#scaricare) · [Primo giro](#primo-giro) · [Il gioco](#il-gioco) · [Impostazioni](#le-impostazioni) · [Mod](#le-mod) · [Il parco auto](#il-parco-auto) · [Compilare](#compilare) · [La versione in Python](#la-prima-versione-in-python) · [Licenza](#licenza-e-crediti)

> **In English** · OCTANE is a simulator of classic cars on the American coast, 1923–1969, drawn in 256-colour VGA-style pixel art and written in C++20 with SDL3. It has 76 cars, including every car in *Street Rod* I and II, each with its own parts catalogue, interior and used-car quirks, plus 77 rivals and five places to race. It is an independent tribute to *Street Rod* and needs no original game files. The game text is in Italian; an example mod turns menus, settings and instruments into English. Settings, game speed and a full mod system are built in. Windows and Debian builds are on the [releases page](https://github.com/Indr1d-C0ld/Octane-Pacific-Motors/releases).

| | |
|---|---|
| Auto | 76, ognuna con scheda tecnica, abitacolo, difetti da usata e stile suoi; altre 44 in progetto. Tutte quelle di Street Rod I e II ci sono |
| Officina | 1.630 gruppi di pezzi, 5.997 varianti, 4.193 scelte di stile |
| Dove si corre | Pacific Dragstrip, il Passo, la Collina, l'Acquedotto, il Passo Alto di notte; guida libera sulla Litoranea |
| Rivali | 77, con ritratto, carattere, auto e classifica diversa per ogni strada |
| Obiettivi | 1.665, ognuno con la sua icona |
| Registri | statistiche, diario, scheda di ogni auto, telemetria a confronto |
| Comandi | tastiera e pad, tutti da cambiare, con 14 profili pronti |
| Impostazioni | video, audio, comandi, gioco, interfaccia: ogni voce spiegata, vale subito; velocità dal 30 al 200 % |
| Mod | si accendono, si ordinano, si creano e si esportano dal gioco; cinque d'esempio e una guida |
| Grafica | 960 × 540, 256 colori, sprite in 1.428 vedute per auto |

## Scaricare

I pacchetti sono nella pagina delle [**versioni**](https://github.com/Indr1d-C0ld/Octane-Pacific-Motors/releases), con le impronte SHA-256.

| Sistema | File | Come si installa |
|---|---|---|
| Windows 10 (dal 1903) e 11, 64 bit | `Octane-Pacific-Motors-0.10.0-windows-x86_64.zip` | si estrae tutta la cartella e si apre `octane.exe` |
| Debian 13 e derivate, 64 bit | `octane-pacific-motors_0.10.0_amd64.deb` | con il comando qui sotto |

```bash
sudo apt install ./octane-pacific-motors_0.10.0_amd64.deb
```

Su Debian il gioco compare fra le applicazioni e si apre anche con `octane-pacific-motors`. Su Windows il programma non è firmato, quindi al primo avvio può comparire l'avviso di SmartScreen.

La partita si salva da sola: in `%APPDATA%\octane` su Windows, in `~/.local/share/octane` su Linux.

**È un'anteprima.** La versione Windows è compilata da Linux e provata con Wine, non ancora su un Windows vero. Suono, pad e fluidità su uno schermo vero sono da verificare: le [segnalazioni](https://github.com/Indr1d-C0ld/Octane-Pacific-Motors/issues) aiutano. Mancano ancora il traffico, l'editor di missioni e il meteo; di notte si guida solo sul Passo Alto. Le ammaccature si pagano ma non si vedono.

## Primo giro

1. Nel **garage** le frecce scelgono, **Invio** conferma, **Esc** torna indietro. In basso ci sono le attività.
2. Vai in **STRADA**: frecce o WASD per guidare, **V** per cambiare vista, **F1** per gli aiuti. È il modo più tranquillo di conoscere la Mustang.
3. Entra in **PISTA** e sfida Dick, fra i più lenti. Tieni il gas, aspetta il verde. Chi parte prima ha perso.
4. Con la borsa vai in **OFFICINA**: la lavagna misura ogni pezzo prima che tu lo compri. Al **BANCO** si regolano anticipo, getti e valvole, gratis.
5. Il lunedì e il giovedì apri il **GIORNALE**: c'è sempre un'auto che sembra un affare.

## Il gioco

Si gioca dal **garage**. Da lì si va in [**pista**](#la-pista) sul quarto di miglio, sul [**Passo**](#il-passo) con i suoi tornanti, sulla [**Collina**](#la-collina) con il suo dosso, all'[**Acquedotto**](#lacquedotto) con i suoi varchi, sul [**Passo Alto**](#il-passo-alto) fra la neve e il ghiaccio, oppure in **guida libera** sulla Litoranea. I settantasette rivali corrono in tutti e cinque i posti. Le auto sono settantasei, tutte da guidare e da vincere, e ogni cosa si fa con la tastiera o con il [**pad**](#i-comandi).

![La Mustang Fastback 1965 sulla Litoranea al tramonto, con la Charger Daytona nella corsia di fianco](docs/img/simulatore.png)

### Il garage

Si parte con una Mustang del 1965, una Ford Tudor del 1932 e 950 dollari. Le altre auto si vincono in pista o si comprano [usate](#lusato). Dal piazzale si gira attorno all'auto, si entra in officina, si va al banco prova, in pista, sul Passo, sulla Collina, all'Acquedotto o sul Passo Alto, si esce sulla Litoranea da soli o con chi passa quel giorno, o si lavora una giornata per 50 dollari.

![L'officina: la Mustang sul ponte, le icone dei pezzi e la lavagna con i tempi prima e dopo](docs/img/garage_officina.png)

![La Cabriolet del 1940 di tre quarti in officina, mentre si prova la capote Carson](docs/img/garage_officina_capote.png)

![La Mercury Eight del 1949 come è uscita di fabbrica e con il tetto tagliato: in piazzale e dal posto di guida, dove il parabrezza diventa una feritoia](docs/img/tetto_tagliato.png)

![Le quattro capote della T-Bucket viste dal posto di guida: olona naturale, nera, bianca e rossa](docs/img/capote_colorate.png)

- **Settantasei officine diverse, non un catalogo solo.** Ogni auto ha i suoi 19–22 gruppi di pezzi, con nomi, prezzi e difetti suoi: la Hyper Pak della Valiant, i condotti incrociati dell'Imperial, l'iniezione della Corvette, il Paxton della Mustang, l'Hemi della Daytona, le teste Ardun della Ford, l'overdrive della Bel Air, le sospensioni ad aria della Impala, la pulsantiera della Belvedere, il kit Royal Bobcat della GTO, la testa Wayne a dodici luci della Styleline, il compressore Italmeccanica della Oldsmobile, le orecchie di elefante della Corvette del '56, i mozzi a cinque dadi che servono alla Falcon per avere un V8, le gobbe da aprire della Chevelle, le barre sulle torri della Shelby, gli Stromberg in fila della Monterey, il cofano a rovescio della Fairlane, il compressore di fabbrica della Thunderbird, la pulsantiera e la Ram Induction della Polara, le balestre a una foglia da domare della Camaro, i fari a depressione della Cougar, le balestre da carico della De Luxe del 1940, il PowerFlite da indurire della Lancer, i carburatori codice M della Thunderbird del '61, i collettori corti incrociati della Savoy, le prese d'aria nel paraurti della 4-4-2, gli scarichi laterali della Corvette del '68, i V8 che Wally monta agli altri e che entrano anche nella Silver Streak, il quattro marce da mettere al posto del Fordomatic della Victoria, il Super Marauder della Monterey del '60, il distributore Rochester della Corvette del '61, i 427 da superovale della Torino, le teste Ram Air della Firebird, il GMC 270 da camion e le ginocchia Dubonnet da rifare della Chevrolet del '38, il compressore GMC sul muso della Victoria del '51, il kit M-260 della Mercury del '56, i due quadricorpi incrociati della Fury, le torri da tagliare per far entrare il 427 nella Fairlane del '64, le trombe Hilborn della Galaxie, i perni fuso da rifare della Master 85, i secondari del quadricorpo da regolare e i cuscini d'aria nelle molle della Super 88, la traversa a K da rinforzare della Valiant V-100, il telaio da chiudere a X della Cabriolet, il compressore da trebbiatrice del pick-up, il legno da tenere verniciato e avvitato della giardiniera, l'arretramento del motore e il muso in un pezzo solo della Willys, le molle ad aria da rifare o da buttare della Biarritz, i tre Weber della E-Type, gli stadi della Corvair, la testa Riley a quattro luci della Model A, i due corpi su Edmunds per il V12 della Zephyr, i semiassi dell'auto al posto dei riduttori nel Tipo 2, i pezzi della R3 per l'Avanti, il sei cilindri Corvair dietro ai sedili della Manx, il cross-ram a due Holley della SC/Rambler, il kit Twin H e il blocco 7-X della Hornet, il tetto da tagliare della Mercury del '49, i due SU della Magnette per la Metropolitan, i tre doppi corpi della Continental, gli scarichi laterali della Cobra, i tre Holley della Road Runner, il barile da quattro galloni della T-Bucket, il livellatore elettrico della Packard, la pompa e gli ugelli della Bel Air a iniezione, l'overdrive e la piastra sotto la coppa della Healey, la zavorra dell'A100 (anche un pianoforte), l'alettone regolabile della Judge. In tutto 1.630 gruppi e 5.997 varianti: [formato, fonti e misure](data/officina/FORMATO.md).
- **Ogni pezzo cambia la scheda tecnica**, e il nucleo simula l'auto che ne esce.
- **Si regola con le mani.** Anticipo, getti, candele, valvole, convergenza, pressioni e altro ancora: gratis, quante volte si vuole. Il punto giusto si sposta con i pezzi montati, e al banco si legge quanta potenza si lascia per strada. Chi non ha tempo paga uno specialista.
- **Si consuma.** Olio, candele, filtro, frizione, gomme, freni e boccole hanno una durata; un pezzo stanco toglie qualcosa ma non lascia mai a piedi.
- **La lavagna misura prima di comprare.** Il nucleo rifà in sottofondo scatto, quarto di miglio, velocità massima, frenate e curva, con e senza il pezzo. Le combinazioni contano: su una Mustang di serie il ponte corto peggiora i tempi, con camme spinte e gomme morbide li migliora.
- **Le scorte restano.** Un pezzo pagato si smonta e si rimonta gratis.
- **Benzina, chilometri e danni passano dalla strada al garage** e viceversa. L'assetto ribassato si vede anche mentre si guida.
- **Si veste.** Vernici d'epoca, strisce, fiamme, tetto in vinile, capote, cerchi, fianchi delle gomme, vetri, interni, volante, pomello, dadi e statuina: 4.193 scelte, che si vedono in garage, in pista, su strada e dal posto di guida. Con la capote alzata si guida sotto la tela scelta, nera, bianca, blu o rossa che sia. Alla Mercury del 1949 il carrozziere taglia il tetto: nove centimetri in meno, gonne, fari alla francese e i denti di una DeSoto, cioè un'altra auto, disegnata per intero. Non cambiano di un centesimo il cronometro.
- **Il banco prova** mostra il motore in sezione, disegnato sulle misure vere di alesaggio, corsa e biella: il sei cilindri inclinato della Valiant, il 221 a valvole laterali, il 289, il 327 a iniezione, il 413, il 440 e il 426 Hemi sono motori diversi. Ci sono anche il 265 della Bel Air, il 348 con le camere nel blocco della Impala, il 350 della Belvedere, il 389 della GTO, il sei in linea 216 della Styleline, il Rocket 303 della Oldsmobile, il sei 170 della Falcon, il 396 della Chevelle, il 428 della Shelby, i due Ford a Y di Monterey e Thunderbird, 256 e 312, con le luci d'aspirazione una sopra l'altra, il piccolo Hemi 270 della Dodge, il 400 della 4-4-2 con i tre carburatori, l'otto in linea 268 della Pontiac, il 383 della Mercury con le camere nel blocco, il 318 a camere polisferiche della Fury, il sei GMC 270 che entra nella Chevrolet del '38 e il sei inclinato da 225 della Valiant V-100. Ci sono poi il quattro cilindri 201 della Model A, il V12 della Lincoln, il 289 Studebaker e il 390 AMC; il sei 308 a valvole laterali della Hudson e il piccolo Austin 1500. Gli ultimi arrivati sono il 352 della Packard, il sei 2912 della Healey e il 273 della Dodge. Qualcuna può cambiare razza: sotto il cofano della Deuce entrano un Oldsmobile, un Cadillac e tre Chevrolet, la Styleline prende un V8 e la Falcon il 289. Cambiano il disegno, il peso e anche la voce. Aspirazione e scarico sono quelli montati.

![Il banco prova: la Daytona con il 426 Hemi, le curve di coppia e potenza e i registri da girare](docs/img/garage_banco.png)

![Il sei cilindri della Valiant, inclinato di trenta gradi, con i condotti lunghi della Hyper Pak](docs/img/garage_banco_slant.png)

![Il 348 della Impala: la testata è piatta e la camera di scoppio sta nel cilindro](docs/img/garage_banco_348.png)

![Sei interni rifatti in officina: radica, vinile bianco, cuoio, legno e rosso](docs/img/officina_interni.png)

#### L'usato

![La pagina degli annunci del Pacific Herald, con il ritratto di chi vende](docs/img/usato_giornale.png)

Il lunedì e il giovedì il *Pacific Herald* porta annunci nuovi. Ogni auto in vendita è un esemplare suo: chilometri, colore, pezzi già montati, consumo, ammaccature e da zero a quattro difetti che l'annuncio non dice.

![La visita: la Deuce Coupe davanti al fienile di Elmer, il taccuino con i segni da annotare](docs/img/usato_visita.png)

- **Si va a vederla.** Si gira attorno, si apre il cofano, si guarda sotto, ci si siede dentro, la si mette in moto. Il taccuino elenca quello che si nota, difetti e stranezze normali mescolati: sta a chi compra capire quali sono i guai.
- **Dodici venditori**, ognuno con il suo posto, il suo carattere e le sue battute: la vedova che ammette tutto, il piazzista che nega volentieri, il demolitore, la maestra, il ragazzo che ha truccato l'auto in garage.
- **Si tratta.** Un difetto messo sul tavolo abbassa il prezzo, uno inventato fa perdere la pazienza. Si può dare un'auto in cambio.
- **Torcia, calamita e compressimetro**, dal ferramenta, mostrano segni che a occhio nudo non si vedono. Per dieci dollari viene a guardare Dora.
- **I difetti non trovati restano** nella scheda tecnica e saltano fuori guidando. In officina si riparano uno per uno, e la lavagna dice quanto si guadagna.
- **Si vende**, con un annuncio al prezzo che si vuole o subito al lotto. I difetti si possono dire o tacere: chi li scopre dopo, torna.

Difetti, segni e annunci sono scritti modello per modello in [`data/usato`](data/usato/FORMATO.md).

![La trattativa per una Styleline: il segno messo sul tavolo era normale, e Noah lo sa](docs/img/usato_trattativa.png)

#### Il taccuino

![Il taccuino: statistiche, scheda dell'auto, registro e telemetria](docs/img/taccuino.png)

Tutto quello che si fa resta scritto, dal primo metro:

- **Statistiche** della partita e di ogni auto: chilometri, primati, sgommate, cambiate, soldi, auto comprate e vendute. Ogni strada ha l'elenco dei rivali battuti, nome per nome; quando non ci stanno tutti, si volta il foglio.
- **La scheda dell'auto**: pezzi montati, tarature, consumo, che cosa ha fatto e quanto è costata.
- **Il registro**: giorno per giorno, gare, lavori e spese.
- **La telemetria** delle ultime uscite: velocità, giri, pedali, accelerazioni, temperature. La gara si confronta con la migliore della stessa auto; una corsa sul Passo, sulla Collina, all'Acquedotto o sul Passo Alto con la migliore sulla stessa strada e nello stesso verso, metro per metro. Le tracce sono file `.csv` nella cartella della partita.
- **1.665 obiettivi**: trecentoquarantasette serie in bronzo, argento, oro e platino, più duecentosettantasette imprese, alcune segrete. Ognuno ha la sua icona e un avviso quando lo si raggiunge. Si aggiungono in [`data/obiettivi.toml`](data/obiettivi.toml).

![Le icone dei traguardi](docs/img/obiettivi.png)

La partita si salva da sola in `partita.toml`, nella [cartella dei salvataggi](#scaricare): un file di testo leggibile. Accanto restano le copie degli ultimi tre avvii: se il salvataggio si rovina il gioco lo mette da parte, riprende dalla copia più nuova e lo dice. Se il disco è pieno o la cartella non si scrive si continua a giocare, un avviso lo ricorda e il gioco riprova da solo. Per ricominciare da capo basta spostare `partita.toml`. Le partite cominciate prima del libretto si leggono ancora e tengono le loro tre auto.

| Nel garage | Effetto |
|---|---|
| Destra e sinistra | scelgono l'attività o il pezzo |
| Su e giù | cambiano auto o variante |
| Invio, Esc | entra, monta o paga; torna indietro |
| Q, E | girano l'auto sul piazzale |
| F10 | i comandi, da ogni schermata |
| Mouse | un clic su pulsanti, icone, frecce e prezzo |

### La pista

![La partenza alla Pacific Dragstrip: la Mustang e la Daytona sotto l'albero verde](docs/img/pista.png)

Alla Pacific Dragstrip si sfidano settantasette rivali sul quarto di miglio, oppure si corre da soli contro il cronometro. Ogni gara prende un giorno.

![La schermata della sfida: le due auto a confronto, il ritratto di Rusty con la sua T-Bucket gialla, la posta; sotto i nomi, una tacca per ognuno dei settantasette rivali](docs/img/pista_sfida.png)

![I settantasette rivali, dal più lento al più veloce](docs/img/piloti.png)

- **I rivali hanno la stessa fisica di chi gioca.** Nel file [`data/piloti.toml`](data/piloti.toml) ci sono solo l'auto, i pezzi montati e la mano: quanto tardano a partire, a quanti giri, quanto sanno dosare il gas.
- **Nessun aiuto nascosto.** Chi insegue non riceve potenza e chi è in testa non rallenta.
- **Si vince con la testa e con la chiave inglese.** Conta chi arriva primo, non chi fa il tempo migliore: una buona partenza batte un'auto poco più veloce. Chi parte prima del verde ha perso.
- **La borsa** la mette l'organizzazione: piena alla prima vittoria, un quarto dalla seconda. Chi perde prende 10 dollari di presenza.
- **La posta** si sceglie: fino a 100 dollari, oppure il libretto. Un rivale che si vede battuto dai numeri punta meno, o non punta.
- **Lo scontrino** ha reazione, cinque parziali, velocità all'ottavo e al quarto di miglio. Il record resta scritto sull'auto.

| Rivale | Auto | Quarto di miglio | Borsa |
|---|---|---|---|
| Greta | Volkswagen Maggiolino 1963, con la testa spianata e i quattro tubi | 21,2 s a 98 km/h | $35 |
| Pippa | Nash Metropolitan 1500 1956, con i due SU della Magnette e i doppi comandi | 20,9 s a 104 km/h | $38 |
| Marigold | Volkswagen Tipo 2 1963, con il 1600 della Squareback e i fiori dietro | 20,7 s a 99 km/h | $40 |
| Clem | Ford Model A Roadster 1929, con il blocco B e due Stromberg | 20,4 s a 103 km/h | $40 |
| Dick | Styleline 1949, con due carburatori e coda bassa | 20,1 s a 109 km/h | $40 |
| Maggie | Chevrolet 3100 Pickup 1953, con il 235 Loadmaster e due sacchi di sabbia | 19,9 s a 110 km/h | $45 |
| Milo | Plymouth Valiant V-200 1961 | 19,6 s a 110 km/h | $50 |
| Rico | Mercury Eight 1949, con il tetto tagliato e due carburatori su Edelbrock | 19,5 s a 111 km/h | $50 |
| Hank | Chevrolet Master 85 1940, con due Zenith e il campionario a bordo | 19,4 s a 112 km/h | $51 |
| Wally | Pontiac Silver Streak 1950, con il 268 a punto | 19,2 s a 114 km/h | $52 |
| Vivian | Lincoln-Zephyr 1940, con il 292 del dopoguerra | 19,0 s a 116 km/h | $53 |
| Sunny | Ford Super De Luxe Station Wagon 1948, con il 255 Mercury e il legno incollato | 19,0 s a 113 km/h | $54 |
| Ralph | Monterey 1954, pancia a terra | 18,9 s a 119 km/h | $55 |
| Barbara | Ford Victoria 1951, con due Stromberg e la sovramarcia | 18,6 s a 120 km/h | $55 |
| Sterling | Lincoln Continental 1961, nera, con le tendine di seta | 18,5 s a 123 km/h | $55 |
| Tom | Custom Royal Lancer 1955, con il Power Pack | 18,4 s a 126 km/h | $55 |
| Frisco | Meyers Manx 1966, con il 1600 a doppi condotti | 18,3 s a 115 km/h | $56 |
| Ernie | Chevrolet Master De Luxe 1938, con il 235 del '54 | 18,2 s a 122 km/h | $57 |
| Boone | Hudson Hornet 1951, con il Twin H e le gomme da terra | 18,0 s a 123 km/h | $58 |
| Robert | Falcon Futura 1963, con il sei della Fairlane | 17,9 s a 121 km/h | $60 |
| John | Oldsmobile 88 1949, ritoccata | 17,9 s a 121 km/h | $65 |
| Preston | Packard Four Hundred 1955, con il 374 e i due quadricorpi della Caribbean | 17,8 s a 126 km/h | $66 |
| Steve | Mercury Custom 1956, tenuta a libretto | 17,7 s a 126 km/h | $67 |
| Otto | Porsche 356B Super 1960, con il motore del Super 90 | 17,6 s a 125 km/h | $68 |
| Eddie | Fairlane 500 1957, con il cambio registrato | 17,5 s a 130 km/h | $70 |
| Amos | Bronco Wagon 1966, con il quadricorpo e il ponte corto | 17,4 s a 124 km/h | $70 |
| Betty | Monterey 1960, con il doppio scarico | 17,3 s a 133 km/h | $71 |
| Otis | Oldsmobile Super 88 1952, con le quattro bocche registrate | 17,2 s a 129 km/h | $72 |
| Jeb | De Luxe 1940, con il V8 Cadillac da ambulanza | 17,1 s a 133 km/h | $73 |
| Tiny | Dodge A100 Pickup 1965, con il 318 e un pianoforte per zavorra | 17,1 s a 127 km/h | $74 |
| Mitch | Fury 1962, con il doppio scarico e le gomme della Sport Fury | 17,0 s a 133 km/h | $74 |
| Dottie | Mini Cooper S 1965, da rally | 16,9 s a 130 km/h | $75 |
| Dora | Ford V8 Tudor 1932, preparata | 16,8 s a 134 km/h | $75 |
| Sol | Cadillac Eldorado Biarritz 1959, con i soffietti nuovi | 16,7 s a 132 km/h | $78 |
| Butch | Bel Air 1955, preparata | 16,6 s a 132 km/h | $80 |
| Nora | Austin-Healey 3000 1962, da rally | 16,6 s a 132 km/h | $82 |
| Spike | Valiant V-100 1963, con la Hyper Pak sul sei da 225 | 16,5 s a 136 km/h | $85 |
| Eugene | Corvair Corsa 1965, con i pezzi di Fitch | 16,4 s a 136 km/h | $88 |
| Biff | Impala 1958, con tre carburatori | 16,4 s a 141 km/h | $90 |
| Fergus | Jetfire 1962, con la molla dura e due galloni di miscela | 16,2 s a 141 km/h | $95 |
| Juan | Thunderbird 1961, con tre Holley | 16,1 s a 142 km/h | $95 |
| Rusty | Ford T-Bucket 1923, con il 255 Mercury e tre Stromberg | 16,0 s a 144 km/h | $97 |
| Erica | Fairlane Victoria 1955, con il quattro marce | 15,9 s a 139 km/h | $98 |
| Luna | Mustang Fastback 1965, ponte corto e collettore Cobra | 15,8 s a 147 km/h | $100 |
| Madge | Toronado 1966, con il 455 W-34 | 15,7 s a 145 km/h | $112 |
| Frank | Belvedere 1958, preparata | 15,6 s a 151 km/h | $115 |
| George | Chevrolet Cabriolet 1940, con un V8 283 di cui non parla | 15,4 s a 141 km/h | $117 |
| Bill | Thunderbird 1957, con il kit da 285 cavalli | 15,4 s a 145 km/h | $120 |
| Phil | Galaxie 7-Litre 1966, con i pezzi da polizia | 15,3 s a 152 km/h | $125 |
| Axel | Imperial Crown 1961, preparata | 15,2 s a 152 km/h | $130 |
| Claudette | Studebaker Avanti 1963, con i pezzi della R3 | 15,1 s a 155 km/h | $135 |
| Andy | GTO 1966, con il kit Royal Bobcat | 15,0 s a 161 km/h | $140 |
| Johnny | Cougar XR-7 1967, con tre doppi corpi | 14,9 s a 156 km/h | $145 |
| Ron | Fairlane 500 1964, con i tre carburatori Cobra | 14,8 s a 155 km/h | $147 |
| Nigel | Jaguar E-Type 3.8 1963, con le Koni e i silenziatori dritti | 14,7 s a 160 km/h | $148 |
| Clyde | Corvette 1956, con quattro marce e pacchetto da corsa | 14,6 s a 153 km/h | $150 |
| Mike | Deuce Coupe 1932, con il V8 Chevrolet | 14,5 s a 154 km/h | $155 |
| Lawrence | Camaro SS 1967, tutta su misura | 14,5 s a 158 km/h | $158 |
| Mae | AMC SC/Rambler 1969, con le Polyglas e tutta l'eredità | 14,4 s a 162 km/h | $159 |
| Phyllis | Oldsmobile 4-4-2 1966, con il pacchetto W-30 | 14,3 s a 164 km/h | $159 |
| Deke | Bel Air 1957 a iniezione, con il quattro marce | 14,2 s a 162 km/h | $159 |
| Chip | Corvette 1961 a iniezione, con le Blue Streak | 14,1 s a 159 km/h | $159 |
| Chris | Chevelle SS 396 1968, preparata | 14,0 s a 164 km/h | $160 |
| Wendell | Firebird 400 1969, senza un graffio | 13,9 s a 172 km/h | $165 |
| Earl | Road Runner 1969, con le Hooker e le slick M&H | 13,9 s a 167 km/h | $168 |
| Nina | Corvette Sting Ray 1963, con il motore del '64 | 13,8 s a 167 km/h | $170 |
| Sam | Torino GT 1968, 428 Cobra Jet | 13,7 s a 174 km/h | $190 |
| Rex | Charger Daytona 1969, preparata | 13,6 s a 182 km/h | $220 |
| Clay | Pontiac GTO The Judge 1969, con il Ram Air IV | 13,6 s a 171 km/h | $225 |
| Charlie | Polara 500 1962, con il 413 dei Ramchargers | 13,5 s a 183 km/h | $230 |
| Patty | Corvette 427 1968, con gli scarichi laterali | 13,4 s a 176 km/h | $235 |
| Jill | Shelby GT500 1969, preparata | 13,3 s a 177 km/h | $240 |
| William | Charger 1966 con la 426 Hemi, preparata | 13,3 s a 176 km/h | $280 |
| Sarge | Savoy 413 1962, in assetto Super Stock | 13,2 s a 174 km/h | $300 |
| Tex | Shelby Cobra 427 1966, con le Halibrand | 13,2 s a 178 km/h | $305 |
| Stubby | Willys Americar 1941, gasser con il Red Ram e il 4-71 | 13,1 s a 175 km/h | $310 |
| Vega | Charger Daytona 1969, con l'Hemi | 13,0 s a 186 km/h | $320 |

Clay e Charlie accettano solo chi ne ha già battuti due, Patty e Jill tre, William quattro, Sarge, Tex e Stubby cinque, Vega sei; chi ha già perso con te la rivincita non la nega. Con le auto di serie, guidate dal Turismo:

| Auto | In pista | Al banco prova |
|---|---|---|
| Ford Model A Roadster 1929 | 25,8 s | 26,3 s |
| Volkswagen Tipo 2 1963 | 24,2 s | 24,6 s |
| Volkswagen Maggiolino 1963 | 22,2 s | 22,7 s |
| Ford V8 Tudor 1932 | 21,9 s | 22,3 s |
| Nash Metropolitan 1500 1956 | 21,9 s | 22,4 s |
| Chevrolet Special De Luxe Cabriolet 1940 | 21,6 s | 21,9 s |
| Willys Americar 1941 | 21,5 s | 21,9 s |
| Chevrolet 3100 Pickup 1953 | 21,1 s | 21,2 s |
| Chevrolet Master 85 1940 | 21,0 s | 21,4 s |
| Meyers Manx 1966 | 21,0 s | 21,7 s |
| De Luxe 1940 | 20,9 s | 21,2 s |
| Chevrolet Master De Luxe 1938 | 20,9 s | 21,1 s |
| Giardiniera Ford Super De Luxe 1948 | 20,8 s | 21,1 s |
| Styleline 1949 | 20,5 s | 20,8 s |
| Pontiac Silver Streak 1950 | 20,1 s | 20,4 s |
| Ford Victoria 1951 | 20,1 s | 20,4 s |
| Mercury Eight Sport Coupe 1949 | 19,9 s | 20,1 s |
| Falcon Futura 1963 | 19,8 s | 20,2 s |
| Plymouth Valiant V-200 1961 | 19,6 s | 19,9 s |
| Lincoln-Zephyr 1940 | 19,4 s | 19,7 s |
| Hudson Hornet Club Coupe 1951 | 19,4 s | 19,6 s |
| Custom Royal Lancer 1955, automatica a due marce | 19,1 s | 19,4 s |
| Fairlane Victoria 1955, automatica | 19,1 s | 19,4 s |
| Packard Four Hundred 1955, automatica a due marce | 18,8 s | 19,1 s |
| Lincoln Continental Sedan 1961, automatica | 18,4 s | 18,6 s |
| Dodge A100 Pickup 1965, automatico | 18,4 s | 18,6 s |
| Monterey 1954, con la sovramarcia | 18,3 s | 18,5 s |
| Oldsmobile 88 1949, automatica a quattro marce | 18,3 s | 18,5 s |
| Porsche 356B Super 1960 | 18,3 s | 18,5 s |
| Plymouth Valiant V-100 1963 | 18,2 s | 18,5 s |
| Monterey 1960, automatica | 18,1 s | 18,3 s |
| Ford Bronco Wagon 1966 | 17,9 s | 18,1 s |
| Oldsmobile Super 88 1952, automatica a quattro marce | 17,8 s | 17,9 s |
| Mini Cooper S 1965 | 17,7 s | 18,1 s |
| Ford T-Bucket 1923 | 17,7 s | 18,1 s |
| Fairlane 500 1957, automatica | 17,6 s | 17,9 s |
| Austin-Healey 3000 1962 | 17,4 s | 17,7 s |
| Impala 1958, automatica a due marce | 17,4 s | 17,7 s |
| Bel Air 1955 | 17,4 s | 17,6 s |
| Mercury Custom 1956, automatica | 17,4 s | 17,6 s |
| Imperial Crown 1961 | 17,2 s | 17,3 s |
| Fury 1962, automatica | 17,2 s | 17,5 s |
| Thunderbird 1961, automatica | 17,1 s | 17,3 s |
| Corvair Corsa 1965 | 17,1 s | 17,5 s |
| Cadillac Eldorado Biarritz 1959, automatica | 16,6 s | 16,8 s |
| Oldsmobile Jetfire 1962 | 16,6 s | 16,8 s |
| Oldsmobile Toronado 1966, automatica | 16,5 s | 16,7 s |
| Thunderbird 1957 | 16,4 s | 16,6 s |
| Deuce Coupe 1932 | 16,0 s | 16,3 s |
| Belvedere 1958 | 16,0 s | 16,0 s |
| Galaxie 7-Litre 1966, automatica | 16,0 s | 15,9 s |
| Mustang Fastback 1965 | 15,9 s | 16,0 s |
| Studebaker Avanti R2 1963 | 15,9 s | 16,1 s |
| Bel Air 1957 a iniezione | 15,7 s | 16,0 s |
| Camaro SS 350 1967 | 15,7 s | 15,9 s |
| Polara 500 1962 | 15,7 s | 15,6 s |
| Cougar XR-7 GT 1967 | 15,7 s | 15,8 s |
| Fairlane 500 Hi-Po 1964 | 15,7 s | 15,9 s |
| Corvette 1956 | 15,5 s | 15,8 s |
| Oldsmobile 4-4-2 1966 | 15,3 s | 15,3 s |
| Plymouth Road Runner 1969 | 15,2 s | 15,3 s |
| Jaguar E-Type 3.8 1963 | 15,1 s | 15,3 s |
| GTO 1966 | 15,1 s | 15,2 s |
| Charger Daytona 1969 | 15,0 s | 14,9 s |
| Torino GT 1968, automatica | 15,0 s | 14,8 s |
| GTO The Judge 1969 | 14,9 s | 15,0 s |
| Firebird 400 1969 | 14,9 s | 14,9 s |
| Corvette 1961 a iniezione | 14,8 s | 14,8 s |
| Shelby GT500 1969 | 14,7 s | 14,7 s |
| Chevelle SS 396 1968 | 14,7 s | 14,8 s |
| Charger 426 Hemi 1966 | 14,7 s | 14,6 s |
| AMC SC/Rambler 1969 | 14,7 s | 14,8 s |
| Savoy 413 1962, automatica | 14,6 s | 14,4 s |
| Corvette Sting Ray 1963 | 14,0 s | 14,2 s |
| Corvette 427 1968 | 14,0 s | 14,1 s |
| Shelby Cobra 427 1966 | 13,3 s | 13,3 s |

#### La gara per il libretto

![I due libretti rosa sul tavolo: la Ford di chi gioca e la Valiant di Milo, che ha già firmato](docs/img/pista_libretto.png)

Le altre auto si vincono. Dopo i 100 dollari, l'ultima posta è il libretto: chi arriva primo torna a casa con tutte e due.

- **Chi ci sta.** Un rivale si gioca l'auto solo con chi lo ha già battuto, e solo se la sfida è alla pari: contro un'auto molto più forte della sua rifiuta.
- **Che cosa serve.** Almeno un'altra auto in rimessa. L'ultima non si mette in palio.
- **La firma.** Il documento va firmato a parte, e la penna parte da «non firmo». Fino all'albero si può tornare indietro; dalla prima gialla in poi ritirarsi è perdere.
- **Che cosa passa di mano.** L'auto com'è, con i pezzi montati, le scorte e i segni della gara.
- **Dopo.** Chi perde la sua auto corre con una riserva più lenta, che non mette in palio. Chi vince la tua la usa contro di te, con i tuoi pezzi: la rivincita non la nega mai.

![La gara vista di fianco, con il pubblico in tribuna](docs/img/pista_fianco.png)

![Lo scontrino della prima gara vinta contro Milo, con l'Oldsmobile 88: 18,13 secondi contro 19,32](docs/img/pista_scontrino.png)

| In pista | Effetto |
|---|---|
| Su o W | gas: prima del verde si tengono i giri |
| Spazio o Invio | lascia la frizione. In Turismo, con il gas premuto, parte da sola 0,22 s dopo il verde: a mano si può fare meglio |
| Q, E | marcia sotto, marcia sopra |
| V | cambia vista |
| F1 | aiuti, solo prima dell'albero |
| Spazio, dopo il traguardo | salta la frenata |
| Esc | pausa; da lì ci si ritira |

### Il Passo

![In salita sul Passo: il tornante, la parete di roccia, la strada che torna più in alto](docs/img/passo.png)

Milletrecentocinquanta metri di montagna con novanta metri di dislivello, da fare in salita o in discesa. **La strada cambia ogni giorno**: tre, quattro o cinque tornanti, traverse dal due al dodici per cento e da tre a sei barili, sorteggiati da un codice fra 000 e 999. Lo stesso codice dà sempre la stessa strada, quindi un tempo si può tornare a batterlo.

![La stanza del Passo: la carta della strada di oggi, i tempi di riferimento, chi si sfida](docs/img/passo_sfida.png)

- **Contro il tempo o contro qualcuno.** Da soli si corre contro il tempo della Stradale, una Polara di serie che rifà la strada nello stesso giorno. Gli stessi settantasette rivali della pista qui sono un'altra classifica: ognuno ha il suo coraggio in curva, le sue frasi di montagna e una colletta al posto della borsa. Si può aggiungere una posta fino a 100 dollari.
- **Il via lo danno le braccia.** Quando si abbassano si parte. Chi parte prima paga due secondi.
- **I rivali guidano davvero**, con la stessa fisica: scelgono la linea, frenano prima dei tornanti, schivano i barili, si mettono in coda se la strada è occupata.
- **I barili sono oggetti**, non trappole. Quelli rossi sono vuoti e rotolano via; quelli azzurri sono pieni d'acqua, 175 chili, e accartocciano il muso.
- **Guardrail e parapetti fermano l'auto**, ma non ci sono dappertutto: fra un guardrail e l'altro resta qualche varco, e in un tornante su tre circa manca un pezzo di muretto, segnato dai paletti bianchi e rossi. Il punto dove il muretto ricomincia è pietra piantata in terra: preso di punta, la corsa finisce lì. Chi arriva lungo in un varco scende fra gli alberi, aspetta il carro attrezzi, riparte da fermo e porta la lamiera segnata.
- **Il foglio dei tempi** mette a confronto intertempi, punta, media e velocità dentro il tornante migliore. Tempi, record per strada e per auto restano nel [taccuino](#il-taccuino), con 72 obiettivi solo per il Passo.

![Il foglio dei tempi dopo la corsa contro Milo](docs/img/passo_tempi.png)

![Il Passo dal posto di guida, in discesa: la curva da prendere, la GTO davanti, la strada già fatta nello specchietto](docs/img/passo_abitacolo.png)

![Il Passo di fianco: la valle al tramonto oltre il guardrail](docs/img/passo_fianco.png)

Il terreno è una griglia di quote dipinta colonna per colonna, come negli elicotteri del 1992: da una traversa si vedono i tornanti di sotto e quelli di sopra, e alberi, gente e auto spariscono dietro la roccia quando devono.

| Sul Passo | Effetto |
|---|---|
| Su o W | gas: prima del via si tengono i giri. In Turismo l'auto parte da sola 0,22 s dopo il via |
| Spazio | sulla linea lascia la frizione; in corsa è il freno a mano; dopo l'arrivo salta la frenata |
| R | chiama il carro attrezzi: costa tempo |
| V, F1, F2 | vista, aiuti, strumenti |
| Esc | pausa; da lì ci si ritira |

### La Collina

![Il volo sul dosso, di fianco: la Shelby con le quattro ruote per aria davanti alla gente e alla luna](docs/img/collina_volo.png)

Mezzo miglio fra i pozzi di petrolio, un'ora dopo il tramonto. Si sale verso il cielo per cinquecento metri, la strada finisce, e dall'altra parte c'è la città accesa.

![Oltre il dosso: la discesa, la curva a destra, la città e il porto](docs/img/collina.png)

- **Il dosso è vero.** Non c'è una regola che punisce chi va forte: la strada scende più in fretta di quanto l'auto riesca a cadere. Sotto i 110 km/h le molle si allungano e basta. A 125 una Mustang vola per sedici metri, a 150 per trentotto, a mezzo metro da terra. Con il gas a tavoletta le più forti passano i settanta.
- **La ricaduta si paga.** In volo sterzo e freni non servono a niente. Poi il peso torna tutto insieme, anche dieci volte tanto, e novantacinque metri dopo il dosso comincia una curva a destra in discesa. Una botta troppo forte storce le ruote davanti.
- **Ogni auto vola a modo suo.** Contano molle, corsa, peso davanti e dietro: la Tudor del '32 a 125 all'ora è ancora per terra.
- **Settantasette rivali, un'altra classifica.** Ognuno ha il suo coraggio sul dosso: c'è chi alza il piede e chi no. Anche le frasi sono altre.
- **Da soli** si corre contro il caposquadra dei pozzi, che torna a casa con la Belvedere del '58.
- **Il tabellone** oltre la cima segna a quanto si è passati. Il foglio dei tempi mette a confronto velocità sul dosso, metri di volo e ricaduta.
- **Pagina sua nel [taccuino](#il-taccuino)** e 64 obiettivi: volare per cinquantacinque metri, non staccarsi mai, far decollare l'Imperial.

![La stanza della Collina: il profilo della strada, i tempi previsti, Nina e la sua Corvette](docs/img/collina_sfida.png)

![Il foglio dei tempi: velocità sul dosso, volo e ricaduta](docs/img/collina_tempi.png)

![Il dosso visto dal posto di guida](docs/img/collina_abitacolo.png)

I comandi sono quelli del Passo. Il via lo dà una lanterna che si abbassa. Dal piazzale ci si arriva con FUORI.

### L'Acquedotto

![Sotto le arcate al tramonto: la strada piega nel letto di cemento e passa fra due pilastri](docs/img/acquedotto.png)

Milleottocento metri nel letto asciutto di un canale, con il sole basso davanti. L'acquedotto corre dritto, la strada no: ci passa sotto quattro volte, fra pilastri di pietra veri, che non si spostano.

![Il varco: il portale con il limite di oggi, le lampade, il casotto del guardiano](docs/img/acquedotto_varco.png)

- **Due varchi con il limite.** A 600 e a 1.200 metri si passa sotto un portale che misura la velocità. Il limite cambia ogni giorno, fra 80 e 110 km/h, e un cartello lo annuncia 165 metri prima. Chi lo supera paga tre secondi, più uno ogni dieci km/h di troppo.
- **L'acqua sotto le arcate.** Qualcuna gocciola, e non sempre la stessa. Sul bagnato le gomme tengono un terzo di meno, proprio dove la strada gira.
- **Il cemento non è asfalto.** Chi allarga oltre la riga bianca trova meno presa, poi i sassi, poi la sponda.
- **Cinque barili**, in posti diversi ogni giorno.
- **Settantasette rivali, un'altra classifica.** Con le loro auto ci mettono da 59 a 81 secondi. Ai varchi alzano tutti il piede: la differenza la fanno la staccata, l'acqua e quello che c'è in mezzo.
- **Da soli** si corre contro il guardiano, che fa il giro tutte le sere con l'Impala del '58 e i limiti li rispetta al chilometro, perché li scrive lui.
- **Pagina sua nel [taccuino](#il-taccuino)** e 66 obiettivi: passare un varco a due decimi dal limite, vincere pagando la multa, traversare l'acqua a 115 all'ora.

![La stanza dell'Acquedotto: la pianta con le arcate, i varchi e l'acqua di oggi, Nina e la sua Corvette](docs/img/acquedotto_sfida.png)

![Il foglio dei tempi: la velocità ai due varchi e nell'acqua](docs/img/acquedotto_tempi.png)

![L'arcata vista dal posto di guida](docs/img/acquedotto_abitacolo.png)

I comandi sono quelli del Passo. Si parte quando chi dà il via abbassa le braccia. Dal piazzale ci si arriva con FUORI.

### Il Passo Alto

![In cima al Passo Alto, verso ovest: il rifugio acceso, le frecce della curva e la Mustang con i fari sulla neve](docs/img/passoalto.png)

Millecinquecentocinquanta metri in cresta, a 2.798 metri sul mare, **di notte** e quattro gradi sotto zero. Si sale al valico e si scende dall'altra parte, verso est o verso ovest. La strada è sempre la stessa: ogni notte cambiano il ghiaccio, i barili e quanta gomma si può consumare.

![La partenza: la GTO e la Oldsmobile di John fra i falò e la gente](docs/img/passoalto_partenza.png)

- **Si vede quello che illuminano i fari.** Il resto lo fanno la luna, i falò e le finestre del rifugio. I cartelli si accendono quando il fascio li prende, e anche i fari dell'altro servono.
- **Le gomme si contano.** All'arrivo un gommista misura il battistrada. Il limite di stanotte sta fra il 6 e il 10 per cento: chi lo passa paga tre secondi, più due ogni punto di troppo. Il consumo nasce da quanto le gomme strisciano davvero, quindi derapate e pattinate costano care. Un pannello lo mostra mentre si corre.
- **Ogni urto costa due secondi**: ripari, roccia e barili. Contro l'altra auto no.
- **Il ghiaccio è a lastre**, da due a quattro, e di fianco a ognuna resta un pezzo di strada asciutta. Chi le vede in tempo passa.
- **L'aria è sottile.** Un motore aspirato perde quasi un quarto della potenza; un compressore ne recupera un po', un turbo quasi tutta.
- **Settantasette rivali, un'altra classifica.** Con le loro auto ci mettono da 66 a 91 secondi, pagano le stesse penali e risparmiano le gomme quando il limite è vicino.
- **Da soli** si corre contro il corriere, che porta la posta oltre il valico tutte le notti con l'Oldsmobile 88 del '49.
- **Pagina sua nel [taccuino](#il-taccuino)** e 68 obiettivi: arrivare in fondo con il 2,2 per cento di gomme, pattinare a 90 all'ora, vincere su Esperto senza un urto.

![La stanza del Passo Alto: la carta della cresta, il limite delle gomme, John e la sua Oldsmobile 88](docs/img/passoalto_sfida.png)

![Il foglio dei tempi: gomme consumate, urti e velocità sul ghiaccio](docs/img/passoalto_tempi.png)

![Il valico dal posto di guida: i quadranti accesi, il rifugio, la strada che gira](docs/img/passoalto_abitacolo.png)

![Di fianco, sotto la luna: la Mustang insegue la Sting Ray di Nina](docs/img/passoalto_fianco.png)

![Il piazzale: il bottone FUORI con le quattro strade](docs/img/acquedotto_piazzale.png)

I comandi sono quelli del Passo. Q ed E, nella stanza, scelgono il verso. Dal piazzale ci si arriva con FUORI.

### I comandi

![La schermata COMANDI con il Trust GXT 542 Muta: ogni tasto con la sua funzione, le leve che si muovono dal vivo](docs/img/comandi.png)

Si collega un pad e si gioca. Il gioco lo riconosce, carica il suo profilo e cambia le scritte di tutte le schermate con i simboli di quel pad. Si può staccare e riattaccare quando si vuole: in strada il gioco va in pausa da solo.

- **Quattordici profili pronti**: Trust GXT 542 Muta, Xbox 360, Xbox One e Series, PlayStation 3, 4 e 5, Switch Pro, 8BitDo, Logitech F310 e F710, Stadia, Steam Deck, ShanWan e cloni, volante, generico. Il formato è in [data/comandi](data/comandi/LEGGIMI.md).
- **Ogni azione si sposta**, fino a due tasti per una, sul pad e sulla tastiera. Se un tasto serve già altrove il gioco scambia i due, e non lascia mai un'azione necessaria senza tasto.
- **Le leve si regolano**: zona morta, fondo corsa, curva dello sterzo e dei pedali, dolcezza. Un disegno mostra la curva mentre si muove la leva vera.
- **La taratura** in due passi misura centro, tremolio e corsa di quel pad, anche se è consumato.
- **La vibrazione** racconta l'auto: il motore al minimo, la gomma che scivola, la marcia che entra, l'urto. Ognuna ha la sua forza.
- **Un pad o un volante mai visto** si insegna una volta sola, premendo quello che la schermata chiede.
- **Un profilo si esporta** in un file di testo da passare a un altro.

| Con il pad, di serie | In strada e in pista | Nei menu |
|---|---|---|
| Grilletti | gas e freno | |
| Levetta sinistra | sterzo | scelta |
| Dorsali | marcia su e giù | gira l'auto, cambia reparto |
| Tasto in basso | freno a mano; in pista, partenza | conferma |
| Tasto a destra | | indietro |
| Tasto a sinistra, tasto in alto | frizione, vista | |
| Croce | aiuti, soccorso, strumenti, guida da sola | scelta |
| Start, Back | pausa, comandi | |

![Le azioni e i loro tasti](docs/img/comandi_azioni.png)

![Le regolazioni, con la curva dello sterzo che si vede mentre cambia](docs/img/comandi_regolazioni.png)

![La pausa sulla Litoranea, con i simboli di un pad PlayStation](docs/img/comandi_pausa.png)

I profili sono preparati sui dati tecnici. Una prova automatica attraversa tutto il gioco con un Muta virtuale, ma **nessun profilo è ancora stato provato con il pad vero in mano**. Le zone morte sono una partenza prudente, la taratura le corregge.

### Le impostazioni

![La pagina VIDEO delle impostazioni: schermo, fluidità e colori, con la spiegazione della voce scelta](docs/img/impostazioni.png)

Si aprono con **F9** dal garage e dalla pausa, o dal bottone OPZIONI. Ogni voce ha la sua spiegazione, vale subito, si salva da sola e si riporta com'era: lei, la sua pagina o tutto.

- **Video**: schermo intero, quale schermo, misura della finestra; immagine in proporzione, stirata o a multipli interi; pixel puliti, netti o morbidi; righe del monitor; sincronia e limite dei quadri; fumo; luminosità, contrasto, saturazione, gamma; colori per chi li confonde.
- **Audio**: un volume per ogni famiglia di suoni (motore, aspirazione, gomme, vento, urti, l'altra auto, pubblico, mare, campanello), con un assaggio quando si cambia.
- **Comandi**: le tre schermate dei [comandi](#i-comandi), la vibrazione, la pausa quando il pad si stacca.
- **Gioco**: velocità, vista e aiuti con cui si parte, un livello di aiuti fatto su misura, le pause, le mod.
- **Interfaccia**: ogni parte degli strumenti di strada, chilometri o miglia, righe dei tasti, puntatore, cartellini degli obiettivi.

L'immagine riempie la finestra a qualunque misura, anche tirandola per un angolo.

![La pagina GIOCO, con la velocità dal 30 al 200 per cento](docs/img/impostazioni_gioco.png)

La **velocità di gioco** va dal 30 al 200 %. Cambia solo quanto tempo si ha per pensare: la fisica fa gli stessi passi e la stessa corsa finisce con lo stesso tempo. Al rallentatore soldi, vittorie e chilometri valgono; tempi e primati si segnano a parte.

### Le mod

![LE MIE MOD: l'elenco da accendere e ordinare, e la scheda di June del drive-in con quello che cambia](docs/img/mod.png)

I dati del gioco stanno in file leggibili, e una mod ne cambia quanti ne vuole: auto, pezzi, usato, rivali, obiettivi, strade, regole dei soldi, tavolozza, disegni, caratteri, parole. Dentro ci sono solo dati, mai programmi.

- **Dal gioco** si accendono, si spengono, si mettono in ordine, si creano, si copiano, si esportano in un file solo e si importano, anche lasciando cadere il pacchetto sulla finestra.
- **I dati si consultano** nella pagina DATI DEL GIOCO. Premendo destra su un numero nasce una mod che lo cambia.
- **Basta scrivere le voci diverse**: `massa_kg = "- 40"`, `borsa = "* 1.2"`. Il resto rimane quello del gioco.
- **Ogni mod viene provata prima di entrare.** Se qualcosa non va resta ferma, e la sua scheda dice quale file, quale voce e che cosa ci voleva. Se il gioco si chiude mentre ne prova una, la volta dopo riparte con quella spenta. Se due mod toccano la stessa cosa, dice quale delle due vince.
- **La partita non si perde**: auto e pezzi di una mod spenta aspettano in deposito. I tempi fatti con auto o strade cambiate si segnano a parte.

![La pagina DATI DEL GIOCO, aperta sulla scheda tecnica della Mustang](docs/img/mod_dati.png)

Cinque esempi arrivano spenti con il gioco, in [mod](mod):

| Mod | Che cosa mostra |
|---|---|
| Tempi duri | il ritocco più piccolo: le regole dei soldi |
| June del drive-in | una rivale nuova con ritratto, frasi, auto e un obiettivo |
| Fastback leggera | un'auto nuova che parte da una che c'è, con la sua officina e i suoi annunci |
| Diapositiva 1969 | un'altra tavolozza per tutto il gioco |
| English | menu, impostazioni, strumenti e garage in inglese; dialoghi e pezzi restano in italiano |

![June, la rivale di una mod d'esempio, al Pacific Dragstrip](docs/img/mod_june.png)

![La Litoranea con la tavolozza della mod Diapositiva 1969](docs/img/mod_diapositiva.png)

La guida completa si legge nel gioco e in [guida_mod.md](data/guida_mod.md).

### Il parco auto

Il progetto prevede **120 modelli dal 1923 al 1969**: le settantasei che si guidano già e altre 44. Le 48 schede di Street Rod I e II, con i loro piloti e i prezzi degli annunci, sono tutte in gioco, e poi hot rod, lead sled, gasser, familiari, furgoni, ammiraglie, europee, muscle e pony car.

Per ognuna sono scritti motore e prove su strada, pezzi e trapianti che esistevano davvero, ricambi e tarature, colori e personalizzazioni, prezzo da usata nel 1969, difetti da scoprire prima di comprarla, un rivale con la sua sfida e un'impresa. In tutto oltre mille pezzi di officina e quattrocento difetti.

Il quadro è in [03_PARCO_AUTO.md](docs/03_PARCO_AUTO.md), le schede complete in [docs/schede](docs/schede), i dati in [data/parco](data/parco/LEGGIMI.md). Le auto arrivano a ondate di sei, ognuna completa in tutto. Le prime dodici sono in gioco. La prima: Deuce Coupe 1932, Bel Air 1955, Impala 1958, Belvedere 1958, GTO 1966 e Charger 1966. La seconda: Chevrolet Styleline e Oldsmobile 88 del 1949, Corvette 1956, Falcon Futura 1963, Chevelle SS 396 1968 e Shelby GT500 1969. La terza, cruiser e pony car: Mercury Monterey 1954, Ford Fairlane 500 e Ford Thunderbird 1957, Dodge Polara 500 1962, Chevrolet Camaro SS 350 e Mercury Cougar XR-7 1967. La quarta, dai due estremi del catalogo: Ford De Luxe 1940, Dodge Custom Royal Lancer 1955, Ford Thunderbird 1961, Plymouth Savoy 413 Max Wedge 1962, Oldsmobile 4-4-2 1966 e Chevrolet Corvette 427 1968. La quinta: Pontiac Chieftain Silver Streak 1950, con l'otto in linea, Ford Fairlane Victoria 1955, Mercury Monterey 1960, Chevrolet Corvette a iniezione 1961, Ford Torino GT 428 Cobra Jet 1968 e Pontiac Firebird 400 Ram Air 1969. La sesta: Chevrolet Master De Luxe 1938 con le ruote anteriori indipendenti, Ford Custom De Luxe Victoria 1951, Mercury Custom 1956, Plymouth Fury 1962, Ford Fairlane 500 1964 con il 289 da 271 cavalli e Ford Galaxie 500 7-Litre 1966. La settima chiude i conti con i due giochi e ne porta quattro: Chevrolet Master 85 Business Coupe 1940, Oldsmobile Super 88 Club Coupe 1952, Plymouth Valiant V-100 1963 e Chevrolet Special De Luxe Cabriolet 1940, la prima scoperta. La capote si alza e si abbassa in officina, fra le voci di stile: a capote giù si vedono i sedili e chi guida, e dal volante il cielo sta anche sopra la testa. L'ottava esce dall'elenco dei due giochi e porta le meccaniche che mancavano: Volkswagen Maggiolino 1963 e Porsche 356B Super 1960, con il motore dietro raffreddato ad aria, Austin Mini Cooper S 1965 e Oldsmobile Toronado 1966, che tirano con le ruote davanti, Oldsmobile F-85 Jetfire 1962, turbo e con una miscela da tenere rabboccata, e Ford Bronco Wagon 1966, con quattro ruote motrici e ridotte. La nona va a cercare le carrozzerie che nel parco non c'erano: il pick-up Chevrolet 3100 del 1953 con il cassone di assi, la giardiniera di legno Ford Super De Luxe del 1948, la Willys Americar del 1941 da gasser, la Cadillac Eldorado Biarritz del 1959 con le pinne e le sospensioni ad aria, la Jaguar E-Type 3.8 del 1963 e la Chevrolet Corvair Corsa del 1965, sei cilindri contrapposti dietro e turbo. La decima mette insieme sei auto che non somigliano a nessuna: la Ford Model A Roadster del 1929, la Lincoln-Zephyr V-12 del 1940, il Volkswagen Tipo 2 a ventitré finestrini e la Studebaker Avanti R2 del 1963, la Meyers Manx del 1966 e la AMC Hurst SC/Rambler del 1969. L'undicesima va dagli ovali di terra ai cantieri navali: la Hudson Hornet del 1951, bassa sulle ruote, la Mercury Eight del 1949, che si può far tagliare dal carrozziere, la piccola Nash Metropolitan 1500 del 1956, la Lincoln Continental del 1961 con le porte che si aprono al contrario, la Shelby Cobra 427 stradale del 1966 e la Plymouth Road Runner del 1969. La dodicesima comincia dalla più vecchia di tutte, la Ford T-Bucket: una vasca del 1923 su un telaio accorciato, con il motore scoperto. Con lei la Packard Four Hundred del 1955 a barre di torsione, la Chevrolet Bel Air a iniezione del 1957, la Austin-Healey 3000 del 1962, il Dodge A100 Pickup del 1965, che ha il motore fra i sedili, e la Pontiac GTO The Judge del 1969.

![Le sei auto della prima ondata sul piazzale al tramonto](docs/img/prima_ondata.png)

![Le sei auto della seconda ondata: Styleline, Oldsmobile 88, Corvette del '56, Falcon, Chevelle SS e Shelby GT500](docs/img/seconda_ondata.png)

![Le sei auto della terza ondata: Monterey, Fairlane 500, Thunderbird, Polara 500, Camaro SS e Cougar](docs/img/terza_ondata.png)

![Le sei auto della quarta ondata: De Luxe del 1940, Custom Royal Lancer, Thunderbird del '61, Savoy, 4-4-2 e Corvette del '68](docs/img/quarta_ondata.png)

![Le sei auto della quinta ondata: Silver Streak, Victoria, Monterey del '60, Corvette del '61, Torino GT e Firebird](docs/img/quinta_ondata.png)

![Le sei auto della sesta ondata: Chevrolet del '38, Victoria del '51, Mercury del '56, Fury, Fairlane del '64 e Galaxie](docs/img/sesta_ondata.png)

![Le quattro auto della settima ondata: Master 85, Super 88, Valiant V-100 e la Cabriolet a capote giù](docs/img/settima_ondata.png)

![Le sei auto dell'ottava ondata: Maggiolino, Porsche 356, Mini Cooper S, Toronado, Jetfire e Bronco](docs/img/ottava_ondata.png)

![Le sei auto della nona ondata: pick-up 3100, giardiniera Ford, Willys Americar, Eldorado Biarritz, E-Type e Corvair Corsa](docs/img/nona_ondata.png)

![Le sei auto della decima ondata: Model A, Lincoln-Zephyr, Volkswagen Tipo 2, Avanti, Meyers Manx e SC/Rambler](docs/img/decima_ondata.png)

![Le sei auto dell'undicesima ondata: Hudson Hornet, Mercury Eight, Nash Metropolitan, Lincoln Continental, Shelby Cobra 427 e Plymouth Road Runner](docs/img/undicesima_ondata.png)

![Le sei auto della dodicesima ondata: Ford T-Bucket, Packard Four Hundred, Chevrolet Bel Air a iniezione, Austin-Healey 3000, Dodge A100 e Pontiac GTO The Judge](docs/img/dodicesima_ondata.png)

**Le altre 44 sono un progetto e non si guidano ancora**: i loro numeri, di grado B e C, vanno riverificati una per una.

### Il suono

Non ci sono registrazioni: il suono si calcola mentre si gioca, dal regime e dal carico che escono dal nucleo.

- **Ogni scoppio parte dal suo cilindro**, nell'ordine d'accensione di quel motore e nel tubo della sua bancata. Il borbottio dei V8 viene da lì: due scoppi di fila finiscono ogni tanto dallo stesso lato.
- **I pezzi si sentono.** Lo scarico aperto è più forte e più secco, le camme spinte fanno zoppicare il minimo, il compressore fischia, il turbo sibila quando prende giri e la ventola dei motori ad aria copre lo scarico.
- **Gomme, vento, folla, mare e urti** seguono quello che succede. L'auto rivale si sente dalla sua parte e cambia tono quando passa.
- Dall'abitacolo lo scarico arriva più cupo. **M** toglie e rimette il suono, ovunque.

Il timbro è verificato con misure e non ancora a orecchio. Per ascoltarlo senza giocare:

```bash
engine/build/app/octane --wav gara.wav --pista --auto ford_mustang_fastback_1965 --rivale dodge_charger_daytona_1969
```

### Il nucleo

- quattro ruote indipendenti con gomme che cedono al carico e slittano, motore, frizione, convertitore, differenziale, sospensioni e freni che si scaldano;
- frizione e convertitore risolti insieme alle ruote a ogni passo: anche con il motore più grosso e il ponte più corto dell'officina un'automatica sale di marcia, senza impuntarsi in prima;
- una scheda per auto in [`data/auto/`](data/auto/FORMATO.md), con la fonte di ogni valore e il suo grado: documento d'epoca, fonte secondaria o stima;
- meccaniche diverse, ognuna sotto la sua auto. La Model A ha quattro cilindri, 35 cavalli netti e freni a tiranti; la Zephyr dodici cilindri a valvole laterali; il Tipo 2 un riduttore in ogni mozzo; la Manx pesa 582 chili, due terzi sulle ruote dietro. Mini e Toronado tirano con le ruote davanti. Il Maggiolino e la Porsche 356 hanno il motore dietro, ad aria, e i semiassi oscillanti: a metà curva il gas non si toglie di colpo. Anche la Corvair ha il motore dietro, ma con i bracci del 1965, e un turbo senza valvola che spinge tardi. La Willys di serie ha quattro cilindri a valvole laterali e 57 cavalli netti; preparata ne passa i cinquecento. Sulla Bronco le quattro ruote motrici si inseriscono con **T** e le ridotte con **Y**, quasi da fermi. Il turbo della Jetfire arriva in ritardo e beve acqua e metanolo: finita la miscela non spinge più, e la si ricompra in officina. Il giunto idraulico è sotto la Oldsmobile del 1949, con le quattro marce della Hydra-Matic, e il compressore centrifugo è fra i pezzi di ventitré officine: spinge con il quadrato dei giri, quindi in basso quasi non si sente. Il Ford-O-Matic parte in seconda e scala in prima solo a tavoletta, come quello vero;
- serbatoio, temperatura dell'acqua e dell'olio, pressione dell'olio: la Tudor del 1932 bolle se la si tira a lungo d'estate, e a secco il motore si spegne;
- aiuti alla guida che agiscono su volante, pedali e leva, mai sulla fisica: in Turismo il volante riprende l'auto quando la coda parte, scalando il pilota fa la doppietta, e con i semiassi oscillanti controsterza prima;
- barili che cadono, rotolano e rimbalzano contro il guardrail, ognuno con il suo peso;
- urti fra auto e contro guardrail, scarpate e muri: la lamiera si accartoccia, il guardrail si piega e può aprirsi, un colpo vicino alla ruota la storce e l'auto tira. I danni restano finché non la si ripara, e il nucleo sa rimetterli su un'auto ricaricata;
- un collaudo che rifà le prove su strada delle riviste e scrive lo scarto.

Le schede tecniche complete sono settantasei: Ford T-Bucket 1923, Ford Model A Roadster 1929, Ford V8 Tudor e Deuce Coupe 1932, Chevrolet Master De Luxe 1938, Chevrolet Master 85, Chevrolet Special De Luxe Cabriolet, Ford De Luxe e Lincoln-Zephyr V-12 1940, Willys Americar 1941, Ford Super De Luxe Station Wagon 1948, Chevrolet Styleline, Oldsmobile 88 e Mercury Eight 1949, Pontiac Silver Streak 1950, Ford Victoria e Hudson Hornet 1951, Oldsmobile Super 88 1952, Chevrolet 3100 Pickup 1953, Mercury Monterey 1954, Chevrolet Bel Air, Ford Fairlane Victoria, Dodge Custom Royal Lancer e Packard Four Hundred 1955, Chevrolet Corvette, Mercury Custom e Nash Metropolitan 1500 1956, Ford Fairlane 500, Thunderbird e Chevrolet Bel Air a iniezione 1957, Chevrolet Impala e Plymouth Belvedere 1958, Cadillac Eldorado Biarritz 1959, Mercury Monterey e Porsche 356B Super 1960, Plymouth Valiant V-200, Chrysler Imperial, Ford Thunderbird, Lincoln Continental e Chevrolet Corvette a iniezione 1961, Dodge Polara 500, Plymouth Fury, Plymouth Savoy 413, Oldsmobile F-85 Jetfire e Austin-Healey 3000 Mark II 1962, Ford Falcon Futura, Plymouth Valiant V-100, Volkswagen Maggiolino e Tipo 2 Deluxe, Studebaker Avanti R2, Jaguar E-Type 3.8 Coupé e Chevrolet Corvette Sting Ray 1963, Ford Fairlane 500 Hi-Po 1964, Ford Mustang Fastback, Austin Mini Cooper S, Chevrolet Corvair Corsa e Dodge A100 Pickup 1965, Pontiac GTO, Oldsmobile 4-4-2, Oldsmobile Toronado, Ford Bronco Wagon, Ford Galaxie 500 7-Litre, Meyers Manx, Shelby Cobra 427 e Dodge Charger 426 Hemi 1966, Chevrolet Camaro SS 350 e Mercury Cougar XR-7 GT 1967, Chevrolet Chevelle SS 396, Corvette 427 e Ford Torino GT 1968, Pontiac Firebird 400, Shelby GT500, AMC Hurst SC/Rambler, Plymouth Road Runner, Pontiac GTO The Judge e Dodge Charger Daytona 1969. Risultati, tarature e punti che non tornano sono in [FORMATO.md](data/auto/FORMATO.md).

### La grafica

La grafica è pixel art a sprite, VGA a 256 colori, ispirata a Street Rod II. L'ambiente è quello della versione Python, portato a 960 × 540. Le regole sono in [02_STILE.md](docs/02_STILE.md):

- **niente poligoni a schermo**: fondale che scorre, mare a righe, strada a strisce e sprite dal più lontano al più vicino;
- **1.428 vedute per auto**: 84 angolazioni, più misure e due altezze d'occhio. L'auto gira, si allontana e si inclina cambiando disegno;
- **vernici, strisce, cerchi, vetri e luci dei freni** scambiando gli indici della tavolozza. Un rosso o un blu pieno nei colori fissi non c'è: se lo chiede la livrea, prende la rampa di vernice libera;
- fogli in PNG a 256 colori, da ritoccare con Aseprite o GIMP; quelli delle auto stanno in un formato nostro che pesa meno di un terzo ed è identico al pixel: [formato](data/sprite/FORMATO.md);
- tre viste: da dietro, dall'abitacolo e di fianco. Ogni auto ha il suo posto di guida in [`data/abitacoli/`](data/abitacoli/FORMATO.md), con lo specchietto che mostra davvero chi sta dietro;
- un'auto rivale nella corsia di fianco, con la stessa fisica del giocatore. Sulla Litoranea accompagna e non sa scansarsi; in pista, sul Passo, sulla Collina, all'Acquedotto e sul Passo Alto corre per vincere;
- settantasei auto pronte, le stesse che hanno una scheda tecnica. Gli sprite nascono da maquette in [`data/modelli/`](data/modelli/FORMATO.md), confrontate con la scheda tecnica da una prova automatica;
- assetto, ruote, sterzo e strumenti leggono lo stato fisico. Il disegno non lo modifica mai;
- dopo un urto un messaggio ne dice velocità, picco in g e centimetri di lamiera. Ammaccature e piega del guardrail non si vedono ancora.

![Le settantasei auto alla stessa scala, dalla Ford del 1923 alla Daytona del 1969](docs/img/simulatore_auto.png)

![La stessa auto vista da tante angolazioni](docs/img/simulatore_vedute.png)

![I settantasei posti di guida: dal pannello tornito della Ford al nastro e ai pulsanti dell'Imperial](docs/img/simulatore_abitacoli.png)

## Compilare

Progetto e tappe sono in [00_VISIONE.md](docs/00_VISIONE.md), il censimento di luoghi e attività in [01_LUOGHI_E_ATTIVITA.md](docs/01_LUOGHI_E_ATTIVITA.md).

Servono CMake 3.25, Ninja e un compilatore C++20. Per il programma con la finestra serve anche SDL3 3.2; se manca si compila tutto il resto:

```bash
engine/costruisci.sh
```

```bash
engine/build/collaudo
```

```bash
engine/build/app/octane
```

Si apre il garage. Per andare subito in strada con un'auto di serie, senza partita:

```bash
engine/build/app/octane --strada --auto dodge_charger_daytona_1969 --rivale ford_mustang_fastback_1965
```

Con `--rivale nessuno` si guida da soli. Con `--vista abitacolo` o `--vista fianco` si parte da un'altra vista. Con `--luogo passo_208_su` o `passo_208_giu` si va sul Passo, con il codice che si vuole; con `--luogo collina` sulla Collina, con `--luogo acquedotto_208` all'Acquedotto, con `--luogo passoalto_208_est` o `passoalto_208_ovest` sul Passo Alto.

| In strada | Effetto |
|---|---|
| Frecce o WASD | gas, freno e sterzo |
| Q, E | marcia sotto, marcia sopra |
| Spazio, Maiusc | freno a mano, frizione |
| T, Y | sulla Bronco: quattro ruote motrici e ridotte, che entrano solo quasi da fermi |
| V | cambia vista: da dietro, abitacolo, di fianco |
| G | guida automatica |
| R | rimette l'auto in corsia con le ruote dritte e almeno dieci litri di benzina; le ammaccature si pagano in officina |
| Esc | pausa; da lì si torna al garage |
| F1 | aiuti: Turismo, Sportivo, Esperto |
| F2, F9, F10, F11, M | strumenti, impostazioni, comandi, schermo intero, suono |

Questi sono i tasti di serie: dalla schermata [COMANDI](#i-comandi) si cambiano tutti, e ogni riga di aiuto del gioco si aggiorna da sola.

Con `--senza-mod` si parte senza mod e con `--mod june,english` solo con quelle; `--frasi file.txt` scrive tutte le frasi che passano a schermo, per chi traduce.

Il disegno usa solo il processore. Su uno Xeon E5-2696 v2 da 12 core, occupato anche da altri lavori, un quadro richiede sulla Litoranea in media 3 ms da dietro, 2 ms di fianco e 7 ms dall'abitacolo; sul Passo, dove il terreno si dipinge pixel per pixel, da 7 a 14 ms da dietro, 9 ms di fianco e da 17 a 21 ms dall'abitacolo; da 3 a 7 ms in pista, 2 ms nel garage. Con la macchina così carica qualche quadro arriva a 40 ms. Misure prese senza finestra: su uno schermo vero la fluidità è ancora da provare.

### I pacchetti

Gli script in [`tools/rilascio`](tools/rilascio) rifanno i due pacchetti da una macchina Debian, senza sudo. Quello per Debian:

```bash
cmake -S engine -B build_deb -G Ninja -DOCTANE_DATI=/usr/share/games/octane-pacific-motors/data -DCMAKE_SKIP_RPATH=ON
```

```bash
cmake --build build_deb --target octane && tools/rilascio/pacchetto_debian.sh build_deb rilascio
```

Per Windows servono [llvm-mingw](https://github.com/mstorsjo/llvm-mingw) e la [SDL3](https://github.com/libsdl-org/SDL/releases) per MinGW, indicati come spiega [windows.cmake](tools/rilascio/windows.cmake); poi `pacchetto_windows.sh` fa lo zip e controlla che non manchi nessuna libreria.

## La prima versione in Python

![Una Mustang Mach 1 sul lungomare al tramonto, nella versione in Python](docs/img/octane.png)

OCTANE è nato in Python e pygame, a 480 × 270. Quella versione è in [`gioco/`](gioco) ed è ancora giocabile: 60 modelli, 44 rivali e due Club, **Sunset** e **Starlite**, con la stagione, i raduni, le aste e il meteo che il simulatore non ha ancora. Non è nei pacchetti da scaricare.

> **Servono i giochi originali** · Per avviarla occorrono quattro file delle edizioni DOS di Street Rod. Il repository contiene il codice, gli effetti sonori e un importatore locale. I dischi, gli eseguibili, gli sprite estratti e le colonne sonore DOS restano fuori da Git.

Il manuale completo è in [MANUALE.md](docs/MANUALE.md).

### Installazione

Il percorso verificato è Linux con Python 3.13, pygame 2.6.1 e NumPy 2.2.4. Il progetto richiede Python 3.11 o successivo. Esegui i comandi da una cartella in cui puoi scrivere.

```bash
git clone https://github.com/Indr1d-C0ld/Octane-Pacific-Motors.git
cd Octane-Pacific-Motors
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

Prepara due cartelle separate a partire dalle tue copie dei giochi. Se possiedi immagini disco, estrai prima i file. L’importatore legge le cartelle, senza eseguire i programmi DOS.

| Prima cartella · Street Rod | Seconda cartella · Street Rod II |
|---|---|
| `HOT_DATA` | `SR2_DATA` |
| `LIB2` | `LIB2` |

Sostituisci i due percorsi di esempio. L’ordine conta, le maiuscole dei nomi dei file sono indifferenti.

```bash
python3 importa.py "/percorso/StreetRod" "/percorso/StreetRod2"
./Avvia.sh
```

In alternativa avvia `python3 gioco/pacific.py`. Alle sessioni successive basta riattivare l’ambiente virtuale e avviare il gioco.

**Se l’importazione si ferma** verifica di aver indicato le directory che contengono direttamente i file. [importa.py](importa.py) confronta le impronte SHA-256 prima di creare cinque archivi grafici in `gioco/`. Una revisione DOS diversa può avere un formato incompatibile. Per segnalare una variante indica nome, dimensione e impronta dei file, senza allegare gli archivi.

### Primo giro in Python

1. Premi **L** per esplorare il catalogo. Scegli un modello e premi **Invio** per una prova libera sul Passo. Puoi prendere confidenza con lo sterzo senza intaccare il budget di stagione.
2. Torna al garage con **Esc**. Premi **3** e scegli la gara di accelerazione. Aspetta il via, poi tieni premuto **Spazio**. Una falsa partenza blocca la vettura per un secondo.
3. Prova **F3** prima di comprare un pezzo. Confronta la vettura attuale con la configurazione proposta, poi osserva come cambiano accelerazione e velocità.
4. Premi **R** dal garage per entrare nel Club. Premi ancora **R** per passeggiare fra le auto. Parla con un pilota, visita la sua scuderia o tratta il prezzo di un esemplare in vendita.

![La Litoranea vista da dietro la Mustang, fra il faro e il mare](docs/img/costa.png)

### Una stagione tra due Club

Sul **Drag** la partenza e i rapporti decidono i 402 metri. Sulla **Collina** la frenata prima del dosso cambia l’esito degli 805 metri. Il **Passo** combina curve, ostacoli e aderenza variabile su 1.350 metri. La **Grudge Night** aggiunge qualifiche e partenze sfalsate. Prima di mettere in palio il libretto controlla di avere una vettura di riserva.

Per visitare l’altro Club apri la mappa con **C**. Puoi raggiungerlo direttamente oppure scegliere **G** e guidare lungo la Litoranea, il Passo Alto o l’Acquedotto. Premi **T** nella scelta dell’itinerario per alternare traffico attivo e strada libera. Le pattuglie effettuano controlli fissi. Gli inviti incontrati sulla costa possono portare a una gara con premio aggiuntivo.

#### Il piazzale cambia insieme alla stagione

![Raduno allo Starlite durante la pioggia, con piloti, auto e riflessi sull’asfalto](docs/img/raduno.png)

Ogni tre giorni cambia il programma dei raduni. La reputazione appartiene al Club, il rapporto personale resta legato al pilota. Una stretta di mano può aprire l’accesso a un ricambio scontato. Una provocazione può portare a una rivincita su un’altra pista.

Le scuderie acquistano vetture alle aste, le restaurano, gareggiano e le rivendono. Segui una matricola dalla sezione **F1** fino a **Usato Club**. Se acquisti quella vettura, troverai nel suo passaporto i lavori e le gare precedenti. I piloti a figura intera condividono tratti e accessori con i ritratti. Per il giocatore sono disponibili quattro stili e sei tinte.

#### Dal banco alla strada

| Prova delle sospensioni | Sosta a Pacific Service |
|---|---|
| ![Misura del rollio sul banco sospensioni](docs/img/assetto.png) | ![Mustang sul ponte di servizio con preventivo di riparazione](docs/img/officina.png) |

- **Motore e trasmissione** · Configura aspirazione, camme, scarico, frizione, ponte e rapporti. Le scorte seguono l’auto. Puoi smontare un motore e conservarlo per una preparazione successiva.
- **Assetto e ruote** · Confronta molle e smorzamento, regola pressioni e mescole, controlla il consumo delle singole gomme. Il banco simula dosso, pavé e curva con frenata.
- **Usura** · Una geometria piegata cambia la traiettoria. Una perdita al radiatore riduce il margine termico. Il preventivo permette di riparare solo il gruppo interessato.
- **Recupero** · Ispeziona un lotto, completa le parti mancanti oppure smonta i componenti utilizzabili. Un prezzo basso può nascondere un ripristino costoso.

Quando compare la piazzola durante un trasferimento, rallenta a **35 km/h o meno** e premi **P**. Puoi camminare fino alla pompa o al ponte, scegliere l’intervento, pagare e ripartire dallo stesso tratto di strada.

### Comandi essenziali

| Contesto | Tastiera | Gamepad Xbox / compatibile |
|---|---|---|
| Menu | Frecce, Invio, Esc | Croce o stick, A, B |
| Guida | Spazio, B, frecce orizzontali | RT, LT, stick sinistro |
| Marce manuali | Su e giù | RB e LB |
| Pausa | Esc | Start |
| Azioni contestuali | Tasti indicati nella schermata | Back / Select |
| Piazzale | Frecce, Tab, Invio | Stick, X, A |
| Vestiti e tinta | V, X | LB, Y |
| Entrata in sosta | P | X quando appare il segnale |

**F2** apre la configurazione del controller. Il gioco supporta il layout Xbox 360 e la mappatura dei joystick generici. Per un Trust GXT 542 Muta controlla assi e zona morta nella schermata di taratura. I test automatizzati usano dispositivi SDL virtuali.

| Scorciatoia | Funzione | Scorciatoia | Funzione |
|---|---|---|---|
| F1 | Scuderie, usato e legami | F7 | Traguardi |
| F3 | Confronto prestazioni | F8 | Vetrina delle Leggende |
| F4 | Angoli di sterzata e danni | F9 | Passaporto e perizia |
| F5 / F6 | Musica e ascolto interno | F10 | Aste e recupero |
| G | Rimessa | F11 | Schermo intero |

Il [manuale di gioco](docs/MANUALE.md) descrive i comandi delle singole schermate, le condizioni di sblocco, la preparazione e le regole della stagione.

### Suono e musica

I 33 effetti in [effetti.dat](gioco/effetti.dat) comprendono motori, avviamenti, fondo stradale, pioggia, urti e rumori meccanici. **F6** cambia la prospettiva sonora. **M** attiva o disattiva tutto l’audio.

Il gioco funziona senza musica. Per usare brani personali in formato Ogg Vorbis copiali in `gioco/suoni/`. La modalità AUTO usa le seguenti assegnazioni.

| File facoltativo | Contesto |
|---|---|
| `MSRBEG.ogg` | Avvio |
| `MSR2.ogg` | Officina |
| `MSR21.ogg` | Mercato |
| `MSR24.ogg` | Club |
| `MSR20.ogg` | Vittoria |

La sottocartella `gioco/suoni/mt32/` ha precedenza a parità di nome. **F5** scorre i brani disponibili. Le registrazioni, le ROM e le sequenze musicali DOS non sono distribuite.

### Salvataggi

La stagione viene salvata in `gioco/stagione.json`, i profili dei dispositivi in `gioco/controller.json`. Per fare un backup chiudi il gioco e copia entrambi i file. Per iniziare una nuova stagione rinomina solo `stagione.json`. Questi file restano esclusi dal controllo di versione.

### Sviluppo e test in Python

La simulazione usa passi di 1/120 di secondo. La scena è composta su una superficie indicizzata a 8 bit. Le viste posteriori sono ricostruzioni per famiglia e gli urti usano un modello semplificato. Prestazioni e prezzi sono valori di gioco.

| Area | Punti di ingresso nel codice |
|---|---|
| Ciclo di gioco e comandi | [pacific.py](gioco/pacific.py) · [comandi.py](gioco/comandi.py) · [gamepad.py](gioco/gamepad.py) |
| Meccanica | [motore.py](gioco/motore.py) · [dinamica.py](gioco/dinamica.py) · [usura.py](gioco/usura.py) |
| Sprite e prospettiva | [livrea.py](gioco/livrea.py) · [muscle.py](gioco/muscle.py) · [figure.py](gioco/figure.py) · [prospettiva.py](gioco/prospettiva.py) |
| Stagione | [scuderie.py](gioco/scuderie.py) · [legami.py](gioco/legami.py) · [recupero.py](gioco/recupero.py) |
| Trasferimenti | [viaggio.py](gioco/viaggio.py) · [circolazione.py](gioco/circolazione.py) · [sosta.py](gioco/sosta.py) |

Dopo l’importazione, per una verifica mirata esegui i test dalla radice.

```bash
python3 gioco/verifica_presenze.py
python3 gioco/verifica_raduno.py
python3 gioco/verifica_legami.py
python3 gioco/verifica_audio.py
```

Per eseguire le 28 suite e il controllo di avvio in una copia temporanea usa `python3 pacchetto.py`. Al termine viene creato `Octane-Linux.zip` per uso locale. **Contiene anche le risorse importate e l’eventuale musica locale** ed è escluso da Git. FFmpeg serve per le registrazioni facoltative.

Per segnalare un problema indica sistema, versioni di Python e pygame, schermata, sequenza di comandi e comportamento osservato. Per i problemi di guida sono utili anche modello, percorso, meteo e tipo di controller.

## Licenza e crediti

Il codice originale di OCTANE è pubblicato sotto **GNU General Public License versione 3** (`GPL-3.0-only`). Il testo integrale è in [LICENSE](LICENSE).

Il simulatore usa [SDL3](https://www.libsdl.org) (licenza zlib) e [toml++](https://github.com/marzer/tomlplusplus) (MIT); le prove usano [doctest](https://github.com/doctest/doctest) (MIT). Lo zip per Windows contiene i testi delle licenze, compresi quelli delle librerie di LLVM e mingw-w64.

Gli effetti sonori della versione in Python conservano le rispettive licenze CC0, CC BY 3.0 e CC BY 4.0. Il [registro delle fonti](gioco/suoni/FONTI.md) riporta autori, collegamenti e lavorazioni. I dati grafici ricostruiti dalle copie locali dei due giochi, i marchi e la musica di terzi non rientrano nella licenza del codice. Marche e modelli di auto sono citati per descriverli: OCTANE non ha rapporti con i loro proprietari, né con gli autori di *Street Rod*.

Le immagini di questa pagina sono state composte con il motore di OCTANE usando i modelli aggiuntivi e le scene del progetto.
