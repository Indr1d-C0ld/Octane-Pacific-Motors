![OCTANE · Pacific Motors, una Mustang Mach 1 sul lungomare al tramonto](docs/img/octane.png)

# OCTANE · Pacific Motors

**Costruisci la tua auto, corri per il libretto e ritrova al raduno di domani la rivale che hai battuto oggi.**

OCTANE è un gioco di corse, meccanica e collezionismo ambientato sulla costa americana degli anni Sessanta. Si parte con una Ford Mustang Fastback del 1965 e 950 dollari. Si può inseguire il titolo, comprare un rottame all’asta o passare una serata a mettere a punto una trasmissione per guadagnare un decimo sui 402 metri.

Il progetto riunisce in un’unica stagione i Club **Sunset** e **Starlite**. È una reinterpretazione indipendente di *Street Rod* e *Street Rod II*, scritta in Python e pygame. Funziona offline, con tastiera o gamepad.

> **Prima di clonare** · Per avviare il gioco servono quattro file delle edizioni DOS supportate. Il repository contiene il codice, gli effetti sonori e un importatore locale. I dischi, gli eseguibili, gli sprite estratti e le colonne sonore DOS rimangono fuori da Git.

[Installazione](#installazione) · [Primo giro](#primo-giro) · [Manuale completo](docs/MANUALE.md) · [Sviluppo](#sviluppo-e-test) · [Licenza](#licenza-e-crediti)

| | |
|---|---|
| Parco auto | 60 modelli, 48 profili importati e 12 disegnati per OCTANE |
| Piloti | 44 rivali, due Club e sei luoghi di ritrovo |
| Collezione | Da 4 a 60 posti, scorte per vettura e passaporto del telaio |
| Progressione | 132 traguardi, trofei, aste, qualificazioni e sfide con posta |
| Motore grafico | 480 × 270, palette indicizzata a 256 colori, ingrandimento a pixel interi quando possibile |
| Simulazione | Aggiornamento a 120 Hz, audio stereo a 44,1 kHz, 33 effetti campionati |

## Installazione

Il percorso verificato è Linux con Python 3.13, pygame 2.6.1 e NumPy 2.2.4. Il progetto richiede Python 3.11 o successivo. Esegui i comandi da una cartella in cui puoi scrivere.

```bash
git clone https://github.com/Indr1d-C0ld/OCTANE.git
cd OCTANE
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

## Primo giro

1. Premi **L** per esplorare il catalogo. Scegli un modello e premi **Invio** per una prova libera sul Passo. Puoi prendere confidenza con lo sterzo senza intaccare il budget di stagione.
2. Torna al garage con **Esc**. Premi **3** e scegli la gara di accelerazione. Aspetta il via, poi tieni premuto **Spazio**. Una falsa partenza blocca la vettura per un secondo.
3. Prova **F3** prima di comprare un pezzo. Confronta la vettura attuale con la configurazione proposta, poi osserva come cambiano accelerazione e velocità.
4. Premi **R** dal garage per entrare nel Club. Premi ancora **R** per passeggiare fra le auto. Parla con un pilota, visita la sua scuderia o tratta il prezzo di un esemplare in vendita.

![La Litoranea vista da dietro la Mustang, fra il faro e il mare](docs/img/costa.png)

## Una stagione tra due Club

Sul **Drag** la partenza e i rapporti decidono i 402 metri. Sulla **Collina** la frenata prima del dosso cambia l’esito degli 805 metri. Il **Passo** combina curve, ostacoli e aderenza variabile su 1.350 metri. La **Grudge Night** aggiunge qualifiche e partenze sfalsate. Prima di mettere in palio il libretto controlla di avere una vettura di riserva.

Per visitare l’altro Club apri la mappa con **C**. Puoi raggiungerlo direttamente oppure scegliere **G** e guidare lungo la Litoranea, il Passo Alto o l’Acquedotto. Premi **T** nella scelta dell’itinerario per alternare traffico attivo e strada libera. Le pattuglie effettuano controlli fissi. Gli inviti incontrati sulla costa possono portare a una gara con premio aggiuntivo.

### Il piazzale cambia insieme alla stagione

![Raduno allo Starlite durante la pioggia, con piloti, auto e riflessi sull’asfalto](docs/img/raduno.png)

Ogni tre giorni cambia il programma dei raduni. La reputazione appartiene al Club, il rapporto personale resta legato al pilota. Una stretta di mano può aprire l’accesso a un ricambio scontato. Una provocazione può portare a una rivincita su un’altra pista.

Le scuderie acquistano vetture alle aste, le restaurano, gareggiano e le rivendono. Segui una matricola dalla sezione **F1** fino a **Usato Club**. Se acquisti quella vettura, troverai nel suo passaporto i lavori e le gare precedenti. I piloti a figura intera condividono tratti e accessori con i ritratti. Per il giocatore sono disponibili quattro stili e sei tinte.

### Dal banco alla strada

| Prova delle sospensioni | Sosta a Pacific Service |
|---|---|
| ![Misura del rollio sul banco sospensioni](docs/img/assetto.png) | ![Mustang sul ponte di servizio con preventivo di riparazione](docs/img/officina.png) |

- **Motore e trasmissione** · Configura aspirazione, camme, scarico, frizione, ponte e rapporti. Le scorte seguono l’auto. Puoi smontare un motore e conservarlo per una preparazione successiva.
- **Assetto e ruote** · Confronta molle e smorzamento, regola pressioni e mescole, controlla il consumo delle singole gomme. Il banco simula dosso, pavé e curva con frenata.
- **Usura** · Una geometria piegata cambia la traiettoria. Una perdita al radiatore riduce il margine termico. Il preventivo permette di riparare solo il gruppo interessato.
- **Recupero** · Ispeziona un lotto, completa le parti mancanti oppure smonta i componenti utilizzabili. Un prezzo basso può nascondere un ripristino costoso.

Quando compare la piazzola durante un trasferimento, rallenta a **35 km/h o meno** e premi **P**. Puoi camminare fino alla pompa o al ponte, scegliere l’intervento, pagare e ripartire dallo stesso tratto di strada.

## Comandi essenziali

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

## Suono e musica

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

## Salvataggi

La stagione viene salvata in `gioco/stagione.json`, i profili dei dispositivi in `gioco/controller.json`. Per fare un backup chiudi il gioco e copia entrambi i file. Per iniziare una nuova stagione rinomina solo `stagione.json`. Questi file restano esclusi dal controllo di versione.

## Il simulatore in lavorazione

OCTANE sta diventando un simulatore in C++20 e SDL3, a 960 × 540 e 256 colori. La versione Python resta quella con il gioco completo. Del simulatore esistono il **nucleo di simulazione** e una prima **guida libera** sulla Litoranea, senza gare, traffico né suono. Guardrail, scarpata e l'auto rivale si toccano davvero.

![La Mustang Fastback 1965 sulla Litoranea al tramonto, con la Charger Daytona nella corsia di fianco](docs/img/simulatore.png)

Il nucleo:

- quattro ruote indipendenti con gomme che cedono al carico e slittano, motore, frizione, convertitore, differenziale, sospensioni e freni che si scaldano;
- una scheda per auto in [`data/auto/`](data/auto/FORMATO.md), con la fonte di ogni valore e il suo grado: documento d'epoca, fonte secondaria o stima;
- serbatoio, temperatura dell'acqua e dell'olio, pressione dell'olio: la Ford del 1932 bolle se la si tira a lungo d'estate, e a secco il motore si spegne;
- aiuti alla guida che agiscono su volante, pedali e leva, mai sulla fisica;
- urti fra auto e contro guardrail, scarpate e muri: la lamiera si accartoccia, il guardrail si piega e può aprirsi, un colpo vicino alla ruota la storce e l'auto tira. I danni restano finché non la si ripara, e il nucleo sa rimetterli su un'auto ricaricata;
- un collaudo che rifà le prove su strada delle riviste e scrive lo scarto.

Le schede sono sei su sessanta: Ford V8 Tudor 1932, Plymouth Valiant V-200 1961, Chrysler Imperial 1961, Chevrolet Corvette Sting Ray 1963, Ford Mustang Fastback 1965 e Dodge Charger Daytona 1969. Risultati, tarature e punti che non tornano sono in [FORMATO.md](data/auto/FORMATO.md).

La grafica è pixel art a sprite, VGA a 256 colori, ispirata a Street Rod II. L'ambiente è quello della versione Python, portato a 960 × 540. Le regole sono in [02_STILE.md](docs/02_STILE.md):

- **niente poligoni a schermo**: fondale che scorre, mare a righe, strada a strisce e sprite dal più lontano al più vicino;
- **1.428 vedute per auto**: 84 angolazioni, più misure e due altezze d'occhio. L'auto gira, si allontana e si inclina cambiando disegno;
- **vernici e luci dei freni** scambiando gli indici della tavolozza;
- fogli in PNG a 256 colori, da ritoccare con Aseprite o GIMP: [formato](data/sprite/FORMATO.md);
- tre viste: da dietro, dall'abitacolo e di fianco. Ogni auto ha il suo posto di guida in [`data/abitacoli/`](data/abitacoli/FORMATO.md), con lo specchietto che mostra davvero chi sta dietro;
- un'auto rivale nella corsia di fianco, con la stessa fisica del giocatore. Per ora accompagna e non sa scansarsi: non c'è ancora una gara;
- tre auto pronte: Mustang Fastback 1965, Charger Daytona 1969 e Ford V8 Tudor 1932. Gli sprite nascono da maquette in [`data/modelli/`](data/modelli/FORMATO.md), confrontate con la scheda tecnica da una prova automatica;
- assetto, ruote, sterzo e strumenti leggono lo stato fisico. Il disegno non lo modifica mai;
- dopo un urto un messaggio ne dice velocità, picco in g e centimetri di lamiera. Ammaccature e piega del guardrail non si vedono ancora.

![La stessa auto vista da tante angolazioni](docs/img/simulatore_vedute.png)

![I tre posti di guida e la vista di fianco](docs/img/simulatore_abitacoli.png)

Progetto e tappe sono in [00_VISIONE.md](docs/00_VISIONE.md), il censimento di luoghi e attività in [01_LUOGHI_E_ATTIVITA.md](docs/01_LUOGHI_E_ATTIVITA.md).

Servono CMake 3.25, Ninja e un compilatore C++20. Per il programma con la finestra serve anche SDL3 3.2; se manca si compila tutto il resto:

```bash
engine/costruisci.sh
```

```bash
engine/build/collaudo
```

```bash
engine/build/app/octane --auto dodge_charger_daytona_1969 --rivale ford_mustang_fastback_1965
```

Con `--rivale nessuno` si guida da soli. Con `--vista abitacolo` o `--vista fianco` si parte da un'altra vista.

| Tasto | Effetto |
|---|---|
| Frecce o WASD | gas, freno e sterzo |
| Q, E | marcia sotto, marcia sopra |
| Spazio, Maiusc | freno a mano, frizione |
| V | cambia vista: da dietro, abitacolo, di fianco |
| G | guida automatica |
| R | rimette l'auto in corsia, riparata e con almeno dieci litri di benzina |
| F1 | aiuti: Turismo, Sportivo, Esperto |
| F2, F11, P | strumenti, schermo intero, pausa |

Il disegno usa solo il processore. Su uno Xeon E5-2696 v2 da 12 core, occupato anche da altri lavori, un quadro richiede in media 6 ms da dietro, 5 ms di fianco e 15 ms dall'abitacolo; con la macchina così carica qualche quadro arriva a 40 ms. Misure prese senza finestra: su uno schermo vero la fluidità è ancora da provare.

## Sviluppo e test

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

Gli effetti sonori conservano le rispettive licenze CC0, CC BY 3.0 e CC BY 4.0. Il [registro delle fonti](gioco/suoni/FONTI.md) riporta autori, collegamenti e lavorazioni. I dati grafici ricostruiti dalle copie locali dei due giochi, i marchi e la musica di terzi non rientrano nella licenza del codice.

Le immagini di questa pagina sono state composte con il motore di OCTANE usando i modelli aggiuntivi e le scene del progetto.
