# Come si fa una mod

Una mod è una cartella di file di testo e di disegni che cambia OCTANE senza toccarne i file. Si accende e si spegne dal gioco, e spenta non lascia traccia. Dentro ci sono solo dati: nessun programma, quindi nessun rischio per il computer.

## Cominciare in un minuto

- Nel gioco: IMPOSTAZIONI (F9), GIOCO, MOD, poi la pagina DATI DEL GIOCO.
- Apri la cartella auto, scegli un'auto, scendi fino a potenza_hp e premi destra. Il gioco crea «La mia mod», l'accende e ci scrive dentro il numero nuovo.
- Torna al garage: la mod viene provata ed entra nel gioco. Se vuoi tornare indietro, spegnila.

Tutto quello che c'è in DATI DEL GIOCO si può guardare, cambiare e copiare. I file che si chiamano FORMATO.md spiegano voce per voce che cosa vuol dire ogni numero.

## Dove stanno

- Le tue: la cartella mod accanto alla partita. Su Linux è .local/share/octane/mod nella cartella personale, su Windows è AppData/Roaming/octane/mod. APRI LA CARTELLA DELLE MOD ci porta.
- Quelle che arrivano con il gioco: la cartella mod accanto a data. Non si modificano: se ne fa una copia, e si cambia la copia.

## Com'è fatta

Il nome della cartella è il nome vero della mod: solo lettere minuscole, cifre, trattini e trattini bassi. Dentro:

```
la-mia-mod/
  cartellino.toml     come si chiama, chi l'ha fatta, che cosa le serve
  ritocchi/           file TOML con le sole voci che cambiano
  dati/               file interi, che prendono il posto di quelli del gioco o si aggiungono
  testi.toml          le parole a schermo
```

Serve solo il cartellino; il resto c'è se serve. Dentro ritocchi e dati i file hanno lo stesso percorso che hanno nel gioco: data/auto/ford_falcon_1963.toml si ritocca in ritocchi/auto/ford_falcon_1963.toml.

## Il cartellino

```
nome = "Tempi duri"
autore = "Chi l'ha fatta"
versione = "1.0"
descrizione = "Che cosa cambia, in una o due frasi."
richiede = []            # mod che devono essere accese prima di questa
esclude = []             # mod con cui non può stare

[eredita]                # solo per aggiungere un'auto
mia_auto = "ford_mustang_fastback_1965"
```

## I ritocchi

Si scrivono solo le voci diverse. Le altre restano quelle del gioco, anche quando il gioco si aggiorna: per questo conviene un ritocco ogni volta che si può.

```
[motore]
potenza_hp = 240         # un valore nuovo
coppia_lbft = "* 1.05"   # un conto sul valore che c'era: * + -

[telaio]
massa_kg = "- 40"
```

Con un conto, due mod che toccano lo stesso numero si sommano invece di coprirsi.

Negli elenchi (piloti, obiettivi, pezzi, varianti, difetti) una voce si riconosce dal suo id, o dal nome se non ha un id. Se c'è già si cambia; se non c'è si aggiunge.

```
[[pilota]]
id = "greta"
borsa = 60               # cambia solo la borsa di Greta

[[pilota]]
id = "dick"
_togli = true            # Dick non corre più
```

Gli ordini cominciano con un trattino basso:

- _togli = true toglie quella voce, o quella tabella.
- _svuota = true, come prima voce di un elenco o dentro una tabella, butta quello che c'era e riparte da vuoto.
- _dopo = "luna" mette una voce nuova subito dopo quella; senza, va in fondo.

Gli elenchi senza id né nome, come gli annunci dell'usato, si allungano e basta: per rifarli da capo si mette _svuota.

## I file interi

Un file in dati prende il posto di quello del gioco con lo stesso percorso. Se nel gioco non c'è, si aggiunge. Serve per i disegni, la tavolozza, i caratteri, e per i TOML da rifare da cima a fondo.

## Che cosa si può cambiare

- regole.toml: i soldi. Cassa iniziale, paghe, borse, prezzi dell'officina, benzina, auto di partenza.
- auto/: motore, cambio, telaio, sospensioni, gomme, freni, aria. È la fisica vera: il gioco non bara.
- officina/: pezzi, prezzi, tarature, ricambi, stile, per ogni auto.
- modelli/: colori e misure. Forma e disegni stanno in sprite/auto: cambiare le quote non rifà i disegni.
- abitacoli/: il cruscotto e gli strumenti.
- usato/: difetti, annunci, prezzi e rarità di ogni auto; comuni.toml vale per tutte.
- venditori.toml: chi vende l'usato, e come tratta.
- piloti.toml: i rivali, le loro auto, le loro frasi, la loro mano.
- obiettivi.toml: gli obiettivi. Senza un'icona loro prendono quella con il punto di domanda.
- luoghi/: curve, pendenze e misure delle strade.
- comandi/: i preset dei pad.
- palette/tramonto.pal: i 256 colori, tre byte l'uno. La prima riga di sedici è quella dei menu.
- caratteri/ e sprite/: caratteri e disegni.

## Un'auto nuova

Un'auto è fatta di cinque file di testo e di una cartella di disegni. Con [eredita] la nuova li prende tutti da una che c'è, e poi si cambia quello che si vuole in ritocchi, con il nome nuovo:

```
ritocchi/auto/mia_auto.toml        i numeri
ritocchi/modelli/mia_auto.toml     nome e colori
ritocchi/officina/mia_auto.toml    pezzi e prezzi
ritocchi/usato/mia_auto.toml       quanto costa e quanto è rara
dati/sprite/auto/mia_auto/         i disegni, se li vuoi rifare
```

Un'auto con il suo file in usato compare da sola fra gli annunci del giornale. Per averla subito in garage si mette in regole.toml, in rimessa, e si comincia una partita nuova.

## I disegni

- PNG a 8 bit con tavolozza. Conta il numero del colore, non il colore: si parte da palette/tramonto.pal e si usano i suoi 256.
- Il colore zero è trasparente negli sprite.
- Accanto a molti PNG c'è un file .fgl: una riga per ogni disegno, con nome, misura, x, y, larghezza, altezza e punto d'appoggio.
- Per aggiungere disegni a un foglio senza rifarlo: stesso nome, un più e un nome tuo. sprite/piloti+june.png e sprite/piloti+june.fgl aggiungono June ai ritratti. A parità di nome vincono i tuoi, e si può rifare anche un solo fotogramma di un'animazione.
- Un ritratto è largo 168 e alto 164. Servono sei disegni: nome_serio, nome_ride, nome_storto, nome_chiusi, nome_parla e nome_fondo, alto 166. Senza, al suo posto c'è l'iniziale.
- Un fondale deve avere la stessa misura di quello che sostituisce.

## Le parole

testi.toml cambia quello che si legge a schermo: a sinistra la frase com'è nel gioco, maiuscole comprese, a destra la tua. Un cancelletto sta per un numero, e i numeri restano nello stesso ordine.

```
[frasi]
"GIORNO #" = "DAY #"
"OFFICINA" = "SHOP"
```

Quello che manca resta com'è. Per avere l'elenco delle frasi che passano si lancia il gioco da un terminale con --frasi elenco.txt, si gira per le schermate, e alla fine si apre il file. Le scritte disegnate dentro le immagini si cambiano con i disegni.

## L'ordine e gli scontri

Le mod si mettono una sull'altra nell'ordine dell'elenco. Se due cambiano la stessa cosa vince quella più in basso, e nella sua scheda c'è scritto che cosa copre e di chi. PRIMA e DOPO NELL'ORDINE la spostano.

## Quando qualcosa non va

Tornando al garage ogni mod accesa viene provata: si leggono i file, si montano i pezzi, si guida l'auto, si percorre la strada. Se una prova va male, quella mod resta ferma e la sua scheda dice quale file, quale voce e che cosa ci voleva. Le altre funzionano lo stesso.

- Se il gioco si chiude male mentre prova una mod, la volta dopo riparte con quella spenta e dice quale. Se si chiude male più tardi, con le mod già accese, le spegne tutte.
- Dal terminale, --senza-mod parte senza aprire nemmeno la cartella delle mod, e --mod nome1,nome2 parte solo con quelle. Le scelte fatte nel gioco non cambiano.
- La prima volta che si accende una mod la partita viene copiata in partita.prima_delle_mod.toml.

## I limiti

Servono a non lasciare che un numero sbagliato fermi il gioco. Sono larghi: nessun file del gioco ci arriva vicino.

- Un cartellino pesa al massimo 64 KB, un altro file TOML 2 MB, un PNG 64 milioni di pixel. Le parentesi una dentro l'altra sono al massimo trentadue.
- Nelle strade, negli abitacoli e nelle carrozzerie un numero non può superare venti volte il più grande che c'è nel gioco per la stessa voce.
- I pezzi di un'auto, montati e tarati in ogni modo, devono lasciare un'auto possibile: massa, potenza, rapporti, molle e freni hanno un minimo e un massimo. Se uno esce, la scheda della mod dice quale pezzo, quale numero e fin dove si può andare.
- trasmissione.autobloccante vuole si o no, trasmissione.tipo vuole manuale o automatico, trasmissione.rapporti vuole da uno a otto numeri.
- Il ritaglio di un disegno deve stare dentro il suo foglio.
- Una strada è lunga al massimo trenta chilometri e pende al massimo del 40 per cento.
- Un obiettivo vuole una soglia maggiore di zero. Per contare i modelli si scrive conta = "modelli:km:100": quante auto hanno fatto almeno cento chilometri.
- La cartella di una mod non può chiamarsi unione, cestino, pacchetti o in_corso, e nemmeno con uno dei nomi che Windows tiene per sé (con, nul, com1).

## Mod e partita

- Le auto, i pezzi e la vernice comprati da una mod restano tuoi. Se la spegni vanno in deposito, e tornano quando la riaccendi.
- Con un'auto o una strada cambiate da una mod i tempi e i primati si segnano a parte: quelli veri non si toccano.

## Passarla a un amico

- ESPORTA IN UN PACCHETTO scrive un file .octanemod nella cartella mod/pacchetti. È uno zip: si apre con qualunque programma.
- Per riceverne una: lascia cadere il pacchetto sulla finestra del gioco, oppure mettilo nella cartella delle mod e scegli IMPORTA.
- Una mod importata arriva spenta. Se c'era già, la vecchia va nella cartella mod/cestino.
- Nei pacchetti stanno solo .toml, .md, .txt, .png, .fgl, .fgs, .fnt e .pal.

## Gli esempi

Arrivano con il gioco, spenti. FANNE UNA COPIA DA CAMBIARE è il modo più svelto per imparare.

- Tempi duri: il ritocco più piccolo, dieci righe sui soldi.
- June del drive-in: una rivale nuova, con frasi, ritratto e un obiettivo suo.
- Fastback leggera: un'auto nuova partendo da una che c'è.
- Diapositiva 1969: tutto il gioco con un'altra tavolozza.
- English: menu, strumenti e garage in inglese.
