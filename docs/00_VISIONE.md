# Visione · OCTANE, simulatore

Decisione dell'utente del 22/12/2026: OCTANE diventa un simulatore in C++20 e SDL3. La grafica è nostalgica ma dettagliata, sotto batte una simulazione vera. La versione Python (`gioco/`, 0.1.0) resta giocabile e fa da riferimento per le regole.

Sigle: **[L]** letto nel codice o nei dati, **[P]** proposta da confermare giocando.

## 1. I vincoli

| Voce | Scelta |
|---|---|
| Linguaggio | C++20 + SDL3, nessun motore di terzi |
| Tela | 960 × 540, 16:9; a 1920 × 1080 ogni pixel è un quadrato di 2 × 2 |
| Colori | 256, tavolozza indicizzata, un banco che cambia con la scena |
| Stile | tributo a Street Rod I e II: pixel art dettagliata e curata, disegnata dal programma e da noi ([regole](02_STILE.md)) |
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
- `data/auto/`: una scheda per auto. `data/modelli/`: una carrozzeria per auto.
- `tools/stile/`: gli strumenti che generano tavolozze e caratteri.

## 5. La grafica

**È un tributo a Street Rod e Street Rod II**, non una grafica moderna: campiture piatte, contorni neri, scacchiera, cromature a bande, guida dall'abitacolo. Le regole complete sono in [02_STILE.md](02_STILE.md).

**Il mondo e le auto in movimento** sono modelli disegnati dal programma, pixel per pixel, dentro la tavolozza. Ogni materiale ha una rampa di 16 toni e ne usa pochi alla volta. Le linee di cofano, porte, modanature e griglie sono definite in metri sulla carrozzeria, quindi restano nitide a ogni distanza.

**Garage, motori, pezzi, locali e ritratti** saranno schermate di pixel art con la stessa mano.

**La carrozzeria nasce da linee.** Un'auto è descritta dalle linee che un progettista riconosce: sottoporta, spigolo della fiancata, cintura, gronda, colmo del tetto. Bastano poche decine di punti per auto. Passo, carreggiate, ingombri e ruote devono coincidere con la scheda tecnica, e una prova automatica lo controlla. L'andamento delle linee fra una misura e l'altra è per ora ricavato a occhio dalle proporzioni: grado C, da correggere quando ci sono disegni quotati.

## 6. Le tappe [P]

1. **La strada**: nucleo fisico, prime sei auto, Litoranea in tre dimensioni, guida libera con aiuti.
2. **La pista**: Drag, partenza, avversari con la stessa fisica, cronologico, suono del motore calcolato dagli scoppi.
3. **L'officina**: garage, motore e telaio da smontare, banco prova; ogni pezzo cambia la scheda.
4. **La costa**: Collina, Passo, Passo Alto, Acquedotto, traffico, pattuglia, stazione di servizio, meteo, notte.
5. **La vita**: Club, raduni a piedi, legami, scuderie, Grudge Night, stagione, usato, aste, passaporto.
6. **Le sessanta**: schede e carrozzerie complete, trofei e leggende.

Ogni tappa si gioca e si confronta con la versione Python prima di passare alla successiva.
