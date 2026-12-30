# OCTANE · Lo stile

Indicazione dell'utente (22 e 23/12/2026): sprite in **pixel art VGA a 256 colori**, a 960 × 540, ispirati a Street Rod II e agli altri giochi fra la fine degli anni Ottanta e i primi Novanta. La profondità delle auto si ottiene con tanti disegni della stessa auto, uno per angolazione.

Il punto di partenza è l'ambiente della versione Python in `gioco/`: stesso tramonto, stesse palme, stessa strada a strisce, stesse fasce di strumenti, con quattro volte i pixel.

Gli originali DOS si studiano e si ridisegnano. Nessuna loro immagine, scritta o musica entra nel repo.

![La Mustang vista da dietro sulla Litoranea](img/simulatore.png)

## 1. Come si forma un quadro

Mentre si gioca non si disegna nessun poligono. Dal fondo verso chi guarda:

1. **Fondale** dipinto, largo un giro intero: scorre con la direzione, a pixel interi.
2. **Mare** a righe, con trattini che scorrono e la scia del sole.
3. **Strada a strisce**, una riga di schermo alla volta: due tinte alternate ogni 6 metri, righe bianche, doppia gialla, rappezzi. Curve e dossi nascono dallo spostamento delle righe.
4. **Sprite**, dal più lontano al più vicino: rocce, palme, lampioni, cartelli, cartelloni, distributore, motel, auto. Un dosso taglia quello che ci sta dietro.
5. **Fasce degli strumenti**, oppure il posto di guida dipinto.

## 2. Le auto

![Le sessantaquattro auto alla stessa scala](img/simulatore_auto.png)

![La stessa auto da più angolazioni](img/simulatore_vedute.png)

- **84 angolazioni**: ogni 2,5° da dietro, dove l'occhio nota di più lo scatto, ogni 5° sul resto del giro.
- **11 misure**, da 133 a 4 pixel per metro. Un'auto lontana è ridisegnata piccola, non rimpicciolita.
- **2 altezze d'occhio**: dalla strada e da dietro l'auto. In tutto 1.428 vedute per auto.
- Ogni veduta è **a strati**: cassa, ombra, gomme, e per ogni disegno di cerchio i soli pixel suoi, fermo e in corsa. La cassa si muove sulle ruote di pixel interi, quindi si vedono rollio, beccheggio e molle.
- **Vernici**: si cambia colore scambiando gli indici della tavolozza, come nel 1991. Allo stesso modo si accendono i freni.
- **Vesti**: tetto, livrea, fianchi, vetri, cerchi, borchie, fascia delle gomme e sedili hanno ciascuno una rampa sua nel foglio. In officina si ritingono senza un disegno in più.

I fogli stanno in `data/sprite/`: PNG a 256 colori con accanto un elenco di testo (`.fgl`) che dice dove sta ogni disegno. Si aprono e si ritoccano con Aseprite, GIMP o Krita. Quelli delle auto sono in un formato più stretto, `.fgs`: `fogli.py --apri` li riporta a PNG e `--chiudi` li richiude ([come si fa](../data/sprite/FORMATO.md)). Due indici sono riservati: 0 è trasparente, 1 è ombra.

Per rifarli:

```bash
python3 tools/stile/fogli.py ford_mustang_fastback_1965
```

```bash
python3 tools/stile/paesaggio.py
```

`fogli.py` parte dalle fotografie che `engine/app/officina.cpp` scatta alla maquette dell'auto (`data/modelli/`), le riduce a pixel e le ripulisce. **Rifare un foglio cancella i ritocchi a mano.**

## 3. Il tratto

1. **Campiture, non sfumature.** Una superficie ha una tinta piena.
2. **Scacchiera** solo sul confine fra due campiture.
3. **Contorno scuro** attorno a ogni auto, della stessa famiglia di colore, con un filo di luce sulle lamiere che guardano il cielo.
4. **Nessun pixel orfano**: un punto solo, diverso da tutti i vicini, si toglie.
5. **Cromo** a bande nette. **Vetri** scuri con tre graffi bianchi.
6. **Niente trasparenze, bagliori, sfocature.** L'ombra è uno scambio di indici.
7. **Targhe** scritte a mano, un pixel alla volta, leggibili da vicino.

## 4. La tavolozza

Sedici rampe da sedici toni: sistema, asfalto, neutro, terra, paglia, verde, cipresso, mare, cielo, nuvole, cromo, vetro, tre vernici, luci. La scena è `tramonto`, con i colori di `gioco/arte.py`: ombre prugna, luci corallo e oro. La genera `tools/stile/palette.py`.

`vernice A` è l'auto del giocatore, `vernice B` quella del rivale. La seconda tinta e le vesti usano i colori fissi: si sceglie una scala intera di sedici toni, vicina alla tinta voluta e che cambi rampa il meno possibile. Cercare il colore più vicino un tono alla volta dà fasce crema che virano al verde e al grigio.

## 5. Le viste

| Vista | Come si guarda |
|---|---|
| Inseguimento | Da dietro, come sulla costa di `gioco/`. È la predefinita |
| Abitacolo | Dal posto di guida, omaggio a Street Rod. Ogni auto ha il suo |
| Fianco | Di profilo, come nelle gare degli originali. Da soli si guarda verso il mare; con un rivale verso il monte, così non copre l'auto di chi gioca |

Si cambiano con il tasto V.

![I sessantaquattro posti di guida](img/simulatore_abitacoli.png)

Il posto di guida ha un file per auto in `data/abitacoli/` ([formato](../data/abitacoli/FORMATO.md)). Lancette, leva, volante e dadi leggono la simulazione. Lo specchietto mostra davvero chi sta dietro. In una scoperta a capote giù sopra il parabrezza c'è il cielo; a capote su si vede la tela dal basso, con le centine. Valiant, Imperial, Bel Air, Impala, Belvedere, Styleline, Oldsmobile, Falcon, le due Monterey, le due Fairlane, Polara, De Luxe, Lancer, Thunderbird del '61, Savoy, Silver Streak, Chevrolet del '38, Victoria del '51, Mercury del '56, Fury, Galaxie, le due Chevrolet del '40, Super 88 e Valiant V-100 non avevano il contagiri, e nel gioco non ce l'hanno: si cambia a orecchio. La Fairlane del '64 ha il Rotunda del banco accessori Ford, avvitato sopra la plancia. Fanno eccezione l'amperometro, che segue i giri, e l'orologio, fermo.

## 6. Il garage

![Il piazzale](img/garage.png)

Tre stanze, con la composizione di `gioco/`: il piazzale al tramonto, l'officina, il banco prova. Fascia alta di 36 righe con nome, giorno e cassa; scena di 364; quadro di 140.

- **Le scene** (`tools/stile/officina.py`) sono dipinte da un programma, un pezzo di arredo alla volta. Le luci sono gradini di tinta con la scacchiera sul confine, non sfumature.
- **L'auto** è lo stesso foglio della strada, alla misura più grande: 133 pixel per metro sul piazzale, 94 in officina. È sempre la vista presa da 1,15 metri, la stessa altezza d'occhio con cui sono dipinti i pavimenti: così le ruote toccano terra e l'auto girata resta dentro la stanza. Se di tre quarti la ruota più vicina uscirebbe dalla scena, l'auto arretra di quel poco. Cassa e ruote sono strati separati, quindi l'assetto scende davvero e sul ponte le ruote pendono.
- **Le pozze** hanno una maschera (`piazzale_acqua.png`): il riflesso è l'auto capovolta, scurita e mossa di uno o due pixel.
- **I motori in sezione** (`tools/stile/officina_pezzi.py`) sono 48 disegni per due giri dell'albero. Alesaggio, corsa e biella sono quelli veri alla stessa scala; basamento, teste e condotti sono a occhio.
- **La prossima auto** aspetta alla ringhiera, a poco più di un terzo della misura. Dietro Daytona e Imperial non si vedrebbe, quindi non c'è.
- **Icone** di 48 pixel, 76 in tutto: una per ogni genere di pezzo, registro, ricambio e stile.
- **Mentre si sceglie uno stile l'auto si gira** dove quello stile si vede: dietro per le pinne e le strisce, davanti per il cofano. Per interni, volante e pomello ci si siede al posto di guida.

![Le icone dell'officina](img/icone_officina.png)

![Il motore a valvole laterali della Tudor del 1932, preparato](img/garage_banco_1932.png)

## 7. La pista

![La partenza vista da dietro](img/pista.png)

La Pacific Dragstrip ha lo stesso tramonto della Litoranea, con la città al posto del mare. La dipinge `tools/stile/pista.py`.

- **Il pubblico** è fatto di persone, una per una, con pelle, capelli e maglia propri. Ogni tribuna ha due disegni e li alterna per conto suo, più in fretta quando la gara è tirata.
- **L'albero** è uno sprite spento. Le lampade accese si aggiungono sopra, con un alone a scacchiera. Di fianco se ne vede una copia grande in un riquadro.
- **Di fianco si guarda sempre dalla parte di chi gioca**: la sua auto sta davanti, il rivale dietro.
- **Il fumo delle gomme** è di tre toni pieni con il bordo a scacchiera. Nasce solo dove il nucleo dice che la gomma slitta, e si dirada lasciando cadere pixel, non con la trasparenza.

## 8. Il Passo

![In salita, dentro un tornante](img/passo.png)

Qui la strada torna su sé stessa: da una traversa si vedono quella di sotto e quella di sopra. Le strisce orizzontali della Litoranea non bastano.

- **Il terreno è una griglia di quote** di un metro, dipinta colonna per colonna da vicino a lontano. Ogni pixel sa su quale metro di terra cade, e da lì prende asfalto, righe, ghiaia, sottobosco o roccia dalle tessiture. Niente poligoni. Lo schermo è diviso in strisce e ogni filo ne dipinge una per intero, dal terreno alle auto.
- **Alberi, rocce, gente e auto restano sprite**, dal più lontano al più vicino. Per ogni colonna si sa da quale riga il terreno li copre: così un'auto sparisce dietro la curva e ricompare.
- **Tre luci e quattro distanze.** Chi guarda il sole si scalda, chi è in ombra va verso il blu, chi è lontano prende il viola dell'aria. Sono tabelle di indici, non trasparenze.
- **Due fondali** larghi un giro intero: il cielo con il sole a valle e la luna a monte, e la valle dall'orizzonte in giù, con la città, il lago e il drive-in acceso.
- **Di fianco** si vede la valle quando si passa sul ciglio e la parete con il bosco quando si passa sotto il monte.
- **Due pezzi di roccia uguali non stanno mai vicini.** Alberi, frenate, rappezzi e crepe nascono dal codice della strada: tornando sulla stessa si ritrova tutto al suo posto, in salita come in discesa.
- Li dipingono `tools/stile/passo.py` (sprite) e `tools/stile/passo_sfondo.py` (fondali e tessiture).

## 9. La Collina

![La salita fra i pozzi, prima del via](img/collina_salita.png)

- **L'ora blu.** Il sole è già sotto: tutto è freddo e viola, e da destra arriva un filo arancio che accende solo gli orli. La luce calda la fanno lampade, falò e fiaccole.
- **La sorpresa è costruita.** In salita si vedono solo asfalto e cielo; la città è dipinta sotto l'orizzonte e compare tutta insieme oltre il dosso.
- **Il terreno si dipinge come quello del Passo**, con lo stesso codice.
- **In volo l'ombra resta a terra.** Lo sprite si stacca, le ruote pendono, il muso resta alto. Di fianco la strada si incurva davvero sotto l'auto.
- **I pozzi sono di una compagnia inventata**, come tutte le insegne. Le pompe si muovono in otto disegni, le cifre del tabellone le scrive il gioco.
- Li dipingono `tools/stile/collina.py` e `tools/stile/collina_sfondo.py`.

## 10. L'Acquedotto

![Un varco nel canale, con l'ombra delle arcate per terra](img/acquedotto_varco.png)

- **Una luce sola.** Il sole è basso, davanti a destra: accende un fianco dei pilastri e lascia l'altro nel viola. Le arcate si allungano a terra e la strada entra ed esce dalla loro ombra.
- **La pietra ha uno spessore.** L'acquedotto non è una fila di figure: per ogni pixel si cerca dove lo sguardo incontra il muro, così sotto un arco se ne vede il fondo.
- **Quattro materie per terra**: asfalto, cemento a lastre, acqua, sponda inclinata. Dove gocciola la pietra è verde di muschio.
- **In fondo c'è la città** nel tramonto, con i capannoni e la rete sul ciglio.
- Li dipingono `tools/stile/acquedotto.py` e `tools/stile/acquedotto_sfondo.py`.

## 11. Il Passo Alto

![Il valico di notte, con il rifugio acceso](img/passoalto.png)

- **Tutto è disegnato di giorno e tinto dalla luce che ha addosso.** Quattro livelli: la luna, l'orlo del fascio, il fascio, la piena luce. Sono tabelle di indici, come le tre luci del Passo.
- **I fari sono veri.** Partono dalle due auto, puntano dove puntano loro, anche in salita, e rischiarano terra, ripari, alberi, cartelli e gente. Lampade e falò stanno fermi e si calcolano una volta per tutte.
- **I colori accesi vogliono luce.** Alla luna tutto va verso il blu e perde colore; giallo delle frecce e arancio delle paline tornano solo nel fascio. Finestre, brace e fanali restano sempre accesi.
- **Il ghiaccio si riconosce dal riflesso**: scuro sotto la luna, chiaro e lucido quando i fari lo prendono.
- **Dentro si vede quello che è illuminato**: i quadranti e la strada. Volante e plancia sono sagome.
- **Dal ciglio si vede la valle** con le luci della città, sotto uno strato di nuvole.
- Li dipingono `tools/stile/passoalto.py` e `tools/stile/passoalto_sfondo.py`.

## 12. I volti

![I sessantacinque rivali, dal più lento al più veloce](img/piloti.png)

![La schermata della sfida](img/pista_sfida.png)

Busti di 168 × 164 pixel, sessantacinque piloti e dodici venditori con cinque espressioni ciascuno: serio, ride, storto, occhi chiusi, parla. Li dipinge `tools/stile/ritratti.py` per campiture, con il sole basso da destra. Dietro ognuno c'è il suo posto: la lavanderia di William, l'hangar di Frank, la lavagna di Andy, l'aula di Miss Okafor. Le facce sono inventate: quelle degli originali non entrano nel repo.

## 13. I libretti

![I due documenti sul tavolo](img/pista_libretto.png)

In California il certificato di proprietà era rosa: da lì «pink slip». I due fogli usano la rampa `VERNICE_C`, libera nel garage perché le seconde tinte passano ai colori fissi. La foto è lo sprite dell'auto. La firma nasce dal nome del pilota, sempre uguale; quella di chi gioca manca, perché tocca a lui.

## 14. Il taccuino e gli obiettivi

![Le pagine del taccuino](img/taccuino.png)

Quattro pagine di carta a righe e a quadretti, scritte a penna blu e matita rossa, e una bacheca scura per gli obiettivi. Le icone (`tools/stile/traguardi.py`) dicono due cose con la cornice. La forma è l'argomento: scudo stradale per la strada, arcata di pietra per l'Acquedotto, cristallo di neve per il Passo Alto, pneumatico per la pista, moneta per i soldi, dado per l'officina e così via. Il metallo è il valore: bronzo, argento, oro e platino secondo il valore; la ruota dentata per le imprese. Finché non si raggiungono restano in penombra.

Gli elenchi dei rivali stanno in due mezze colonne da ventisette righe. Da 55 rivali in su continuano sul foglio dopo, e in fondo a destra c'è scritto da dove a dove si sta leggendo.

![Le icone degli obiettivi](img/obiettivi.png)

## 15. La schermata dei comandi

- **Il pad è un oggetto**, disegnato come i pezzi dell'officina: tredici fogge, una per famiglia, con la plastica che prende luce e la zigrinatura delle impugnature. Non è un'icona.
- **Si muove con quello vero.** Levette, grilletti e tasti sono pezzi separati del foglio: le levette si spostano, i grilletti affondano quanto li si preme, un tasto premuto si accende.
- **I tasti si chiamano come sul pad che si ha in mano.** A, croce o B sono lo stesso posto con tre disegni: `data/sprite/comandi/glifi.png`. Le righe di aiuto di tutto il gioco cambiano da tastiera a pad appena si tocca l'uno o l'altra.
- **Nessun logo.** Le fogge ricordano i modelli veri, i marchi non si copiano.
- Fogli rifatti da `tools/stile/pad.py`.

## 16. Da correggere

- Forme delle carrozzerie, disposizione degli strumenti e tinte sono a occhio o a memoria: grado C.
- Esistono solo il tramonto e, sulla Collina, l'ora blu.
- Sul Passo la luce sulla roccia arriva sempre da destra, anche quando il sole è dall'altra parte.
