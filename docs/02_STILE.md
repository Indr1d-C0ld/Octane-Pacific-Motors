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

![La stessa auto da più angolazioni](img/simulatore_vedute.png)

- **84 angolazioni**: ogni 2,5° da dietro, dove l'occhio nota di più lo scatto, ogni 5° sul resto del giro.
- **11 misure**, da 133 a 4 pixel per metro. Un'auto lontana è ridisegnata piccola, non rimpicciolita.
- **2 altezze d'occhio**: dalla strada e da dietro l'auto. In tutto 1.428 vedute per auto.
- Ogni veduta ha **tre strati**: cassa, ruote ferme, ruote in corsa. La cassa si muove sulle ruote di pixel interi, quindi si vedono rollio, beccheggio e molle.
- **Vernici**: si cambia colore scambiando gli indici della tavolozza, come nel 1991. Allo stesso modo si accendono i freni.

I fogli stanno in `data/sprite/`: PNG a 256 colori con accanto un elenco di testo (`.fgl`) che dice dove sta ogni disegno. Si aprono e si ritoccano con Aseprite, GIMP o Krita. Due indici sono riservati: 0 è trasparente, 1 è ombra.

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

`vernice A` è l'auto del giocatore, `vernice B` quella del rivale. La seconda tinta prende il colore fisso più vicino.

## 5. Le viste

| Vista | Come si guarda |
|---|---|
| Inseguimento | Da dietro, come sulla costa di `gioco/`. È la predefinita |
| Abitacolo | Dal posto di guida, omaggio a Street Rod. Ogni auto ha il suo |
| Fianco | Di profilo, come nelle gare degli originali. Da soli si guarda verso il mare; con un rivale verso il monte, così non copre l'auto di chi gioca |

Si cambiano con il tasto V.

![I tre posti di guida e la vista di fianco](img/simulatore_abitacoli.png)

Il posto di guida ha un file per auto in `data/abitacoli/` ([formato](../data/abitacoli/FORMATO.md)). Lancette, leva, volante e dadi leggono la simulazione. Lo specchietto mostra davvero chi sta dietro. Fanno eccezione l'amperometro, che segue i giri, e l'orologio, fermo.

## 6. Da correggere

- Forme delle carrozzerie, disposizione degli strumenti e tinte sono a occhio o a memoria: grado C.
- I fogli pesano circa 3,5 MB per auto. Con sessanta auto servirà ridurli, per esempio specchiando le vedute simmetriche.
- Esiste solo il tramonto.
