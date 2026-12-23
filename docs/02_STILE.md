# OCTANE · Lo stile

Indicazione dell'utente del 22/12/2026: non una grafica moderna, ma un **tributo a Street Rod (1989) e Street Rod II (1991)**, con i mezzi di oggi: C++20 e SDL3, 960 × 540, 16:9, 256 colori, pixel art molto dettagliata e curata.

Gli originali si studiano e si ridisegnano. Nessuna loro immagine, scritta o musica entra nel repo.

![Il posto di guida della Mustang, con la Daytona di fianco](img/simulatore.png)

## 1. Che cosa prendiamo dagli originali

| Negli originali | Nel simulatore |
|---|---|
| Si guida dall'abitacolo: parabrezza cromato, finestrino, specchietto, plancia, volante | Vista predefinita. Ogni auto ha il suo posto di guida |
| Lo sfidante corre nella corsia di fianco e si vede dal finestrino | Un'auto rivale con la stessa fisica del giocatore |
| Cartelloni a bordo strada: drive-in, garage, benzina, confine di contea | Quattro cartelloni, disegni nostri |
| Colori pieni, contorni neri, scacchiera al posto delle sfumature | Il tratto descritto al punto 2 |
| Cromature a bande nette, vetri neri con graffi bianchi | Uguale |
| Riga grigia in fondo con i dati in rosso | Riga grigia con strada, rivale e velocità, in arancio |
| Garage, giornale, locali notturni a schermo pieno, fumetti bianchi, foglietti gialli | Da fare, con le stesse regole |

## 2. Il tratto

1. **Campiture, non sfumature.** Una superficie ha una tinta piena. Il disegno usa solo un tono sì e uno no della rampa.
2. **Scacchiera fra due campiture.** Un pixel su quattro, poi uno sì e uno no, poi tre su quattro. Nessun altro retino.
3. **Inchiostro.** Un filo nero attorno a ogni oggetto vicino e dove due materie si toccano: strada e terra, erba e roccia.
4. **Vernice.** Colore pieno, una fascia grigia sulla spalla che riflette il cielo, il fondo che scende nel nero.
5. **Cromo.** Bande nette: bianco, grigio, nero, grigio. La luce viene dall'alto a sinistra.
6. **Vetri.** Neri, con tre graffi bianchi.
7. **Niente trasparenze, bagliori, sfocature o ombre morbide.** La foschia si vede solo sulle quinte lontane, a scalini.

## 3. La tavolozza

Sedici rampe da sedici toni: sistema, asfalto, neutro, terra, paglia, verde, cipresso, mare, cielo, nuvole, cromo, vetro, tre vernici, luci. La scena `giorno` parte dai colori delle schede EGA e aggiunge i passaggi intermedi. La genera `tools/stile/palette.py`.

`vernice A` è l'auto del giocatore, `vernice B` quella del rivale, `vernice C` la seconda tinta.

## 4. Il posto di guida

![Tre abitacoli diversi e la vista da dietro](img/simulatore_abitacoli.png)

- Un file per auto in `data/abitacoli/`, con lo stesso nome della scheda. Formato in [FORMATO.md](../data/abitacoli/FORMATO.md).
- Tutto quello che si muove legge la simulazione: tachimetro, contagiri con il fuorigiri di quel motore, leva sulla marcia inserita, volante che gira con il rapporto di sterzo di quell'auto, cofano che affonda in frenata.
- Lo specchietto è una seconda vista vera del mondo.
- I dadi appesi oscillano con l'accelerazione laterale.
- Benzina, acqua e pressione dell'olio sono quelle calcolate dal motore. Se la benzina finisce o l'acqua bolle, lo dice la riga in basso.
- Fanno eccezione l'amperometro, che per ora segue i giri, e l'orologio, fermo.

## 5. Che cosa resta moderno

Il tributo riguarda l'occhio. Sotto restano un mondo in tre dimensioni disegnato pixel per pixel, una strada vera di 4,7 km e la fisica a 240 passi al secondo. Le viste esterne ci sono ancora, con il tasto V.

## 6. Da correggere

- Forme delle carrozzerie, disposizione degli strumenti e tinte sono a occhio o a memoria: grado C.
- Gli occhi di chi guida sono spostati di 7–12 cm rispetto al vero, per far vedere il cofano.
- Esiste solo il giorno. La notte nera con le stelle, tipica dei locali degli originali, arriva con i locali.
