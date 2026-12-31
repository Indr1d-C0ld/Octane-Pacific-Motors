# Visione · OCTANE, simulatore

Decisione dell'utente del 22/12/2026: OCTANE diventa un simulatore in C++20 e SDL3. La grafica è nostalgica ma dettagliata, sotto batte una simulazione vera. La versione Python (`gioco/`, 0.1.0) resta giocabile e fa da riferimento per le regole.

Sigle: **[L]** letto nel codice o nei dati, **[P]** proposta da confermare giocando.

## 1. I vincoli

| Voce | Scelta |
|---|---|
| Linguaggio | C++20 + SDL3, nessun motore di terzi |
| Tela | 960 × 540, 16:9; a 1920 × 1080 ogni pixel è un quadrato di 2 × 2 |
| Colori | 256, tavolozza indicizzata, un banco che cambia con la scena |
| Stile | sprite in pixel art VGA, ispirati a Street Rod II, con l'ambiente di `gioco/` ([regole](02_STILE.md)) |
| Passo | fisso, 1/240 s con 4 sottopassi, deterministico: stessi comandi, stessa corsa |

## 2. Le cinque regole

1. **Ogni auto è un'auto sola.** Massa, curva di coppia, rapporti, gomme, molle, freni e forma vengono dalla sua scheda. Due auto con gli stessi numeri sono un errore.
2. **Si vede quello che succede.** Il disegno legge lo stato fisico: il muso che affonda, la ruota che pattina, la molla che lavora, il rollio. Nessuna animazione finta sopra una fisica diversa.
3. **Realistico, non frustrante.** Gli aiuti agiscono su volante, pedali e leva, mai sulla fisica. Giocatore e rivali guidano con le stesse leggi.
4. **Ogni numero ha una fonte.** Grado A, documento o prova d'epoca; B, fonte secondaria; C, stima dichiarata. Il collaudo rifà le prove delle riviste e mostra lo scarto.
5. **Niente va perso.** Tutto quello che oggi si può fare in OCTANE deve avere un posto nel simulatore: l'elenco è in [01_LUOGHI_E_ATTIVITA.md](01_LUOGHI_E_ATTIVITA.md).

## 3. Che cosa cambia rispetto a oggi

| | OCTANE 0.1.0 [L] | Simulatore |
|---|---|---|
| Tela | 480 × 270 | 960 × 540 |
| Le 48 auto dei due giochi originali | coppia e massa sorteggiate in una fascia comune; dal modello dipende solo il cambio | una scheda ciascuna, con fonti |
| Raggio ruota, resistenza, forma della curva | uguali per tutte | propri |
| Imbardata | solo disegnata | vera, con quattro ruote indipendenti |
| Freni | un numero | tamburi e dischi che si scaldano |
| Avversari | formula propria | la stessa auto e la stessa fisica del giocatore |
| Strada | strisce di pixel | mondo in tre dimensioni disegnato via software |

## 4. L'architettura

- `engine/nucleo/`: la simulazione. Non conosce SDL né la grafica.
- `engine/grafica/`: tela, tavolozza, disegno in tre dimensioni, modelli, paesaggio, caratteri. Legge lo stato del nucleo e non lo modifica.
- `engine/piattaforma/`: finestra, ingressi, audio con SDL3.
- `engine/app/`: scene e regole del gioco.
- `data/auto/`: una scheda per auto. `data/modelli/`: una carrozzeria per auto. `data/officina/`: pezzi, tarature, ricambi e stile di ognuna. `data/piloti.toml`: i rivali. `data/obiettivi.toml`: gli obiettivi.
- `tools/stile/`: gli strumenti che generano tavolozze, caratteri e fogli di sprite.

## 5. La grafica

**È pixel art a sprite, VGA a 256 colori**, nello stile di Street Rod II e con l'ambiente della versione Python in `gioco/`. Le regole complete sono in [02_STILE.md](02_STILE.md).

**A schermo non ci sono poligoni.** Fondale che scorre, mare a righe, strada a strisce, sprite dal più lontano al più vicino. Ogni auto ha 1.428 vedute: 84 angolazioni, più misure, due altezze d'occhio.

**Garage, officina e banco prova** sono schermate di pixel art con la stessa mano, partite da quelle di `gioco/`. Locali e ritratti seguiranno la stessa strada.

**Gli sprite nascono da una maquette.** L'officina la fotografa da ogni angolazione e un programma riduce le fotografie a pixel e le ripulisce. I fogli si possono ritoccare a mano.

**La carrozzeria nasce da linee.** Un'auto è descritta dalle linee che un progettista riconosce: sottoporta, spigolo della fiancata, cintura, gronda, colmo del tetto. Bastano poche decine di punti per auto. Passo, carreggiate, ingombri e ruote devono coincidere con la scheda tecnica, e una prova automatica lo controlla. L'andamento delle linee fra una misura e l'altra è per ora ricavato a occhio dalle proporzioni: grado C, da correggere quando ci sono disegni quotati.

## 6. Le tappe [P]

1. **La strada**: nucleo fisico, prime sei auto, Litoranea, guida libera con aiuti. *Fatta il 23/12/2026, a sprite e non in tre dimensioni.*
2. **La pista**: Drag, partenza, avversari con la stessa fisica, cronologico, suono del motore calcolato dagli scoppi. *Fatta il 23/12/2026: rivali (oggi settantasette) con posta in dollari o libretto, albero a cinque gialle, prova da soli con il cronometro, suono di motore, gomme, vento e folla. Mancano la temperatura della pista e la Grudge Night.*
3. **L'officina**: garage, motore e telaio da smontare, banco prova; ogni pezzo cambia la scheda. *Fatta il 24/12/2026, oggi per settantasei auto: 19–22 gruppi di pezzi ciascuna, tarature, ricambi che si consumano, stile visibile dentro e fuori, banco prova, taccuino con statistiche, registro e telemetria, 1.665 obiettivi. Mancano la diagnosi a orecchio, i kit, lo smontaggio pezzo per pezzo e la regolazione dell'assetto angolo per angolo.*
4. **La costa**: Collina (*fatta il 25/12/2026*), Passo (*fatto il 24/12/2026*), Acquedotto (*fatto il 25/12/2026*), Passo Alto (*fatto il 25/12/2026, di notte: le altre strade per ora sono solo al tramonto*), traffico, pattuglia, stazione di servizio, meteo.
5. **La vita**: Club, raduni a piedi, legami, scuderie, Grudge Night, stagione, usato, aste, passaporto. *L'usato c'è dal 24/12/2026: annunci, visita, difetti nascosti, trattativa e vendita. Mancano le aste e il passaporto da sfogliare.*
6. **Il parco intero**: 120 modelli, i 48 di Street Rod I e II e gli altri, a ondate di sei. *Progettato il 24/12/2026 in [03_PARCO_AUTO.md](03_PARCO_AUTO.md): per ogni auto motore, prove, usato, difetti, officina, stile, rivale e impresa. Le prime quattro ondate sono in gioco dallo stesso giorno, la quinta dal giorno dopo, la sesta, la settima e l'ottava dal 26/12/2026, la nona e la decima dal 30/12/2026, l'undicesima e la dodicesima dal 31/12/2026: settantasei auto su 120, e i 48 di Street Rod I e II ci sono tutti.*

Tre lavori attraversano le tappe, chiesti il 23/12/2026. Vengono subito dopo l'officina.

- **I comandi**: *fatti il 24/12/2026.* Schermata COMANDI con prova dal vivo, rimappa di ogni azione, zona morta, curva e fondo corsa di levette e grilletti, vibrazione, taratura in due passi. Quattordici profili pronti in [`data/comandi`](../data/comandi/LEGGIMI.md): Trust GXT 542 Muta, Xbox 360 e One, PlayStation 3, 4 e 5, Switch Pro, 8BitDo, Logitech, Stadia, Steam Deck, ShanWan, volante e generico. Ogni profilo si copia, si cambia, si esporta. Il profilo del Muta va confermato con quello vero collegato.
- **L'editor di missioni e scenari**: luogo, ora, auto e pezzi ammessi, rivali, percorso, obiettivi, premi, condizioni di vittoria e di sconfitta, testi e scene. Ogni creazione si prova subito, si salva, si esporta in un file solo e si importa.
- **Le mod**: *fatte il 27/12/2026; la guida è in [`data/guida_mod.md`](../data/guida_mod.md), gli esempi in [`mod`](../mod). Le missioni si aggiungeranno con l'editor.* Cartelle con gli stessi file di dati del gioco (auto, officine, stili, rivali, obiettivi, luoghi, missioni, sprite, profili), un cartellino che dice nome, autore, versione e che cosa serve, un elenco in gioco per accenderle, spegnerle e ordinarle. Una mod porta dati e non programmi, così applicare quella di un altro non mette a rischio il computer. Una mod sbagliata si spegne da sola e dice dove sta l'errore.

Il 27/12/2026 si sono aggiunte le **impostazioni** (video, audio, comandi, gioco, interfaccia), la **velocità di gioco** dal 30 al 200 % e l'immagine che riempie la finestra.

Ogni tappa si gioca e si confronta con la versione Python prima di passare alla successiva.
