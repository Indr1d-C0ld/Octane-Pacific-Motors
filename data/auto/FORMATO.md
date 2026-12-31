# Schede delle auto

Un file per auto, `data/auto/<id>.toml`, con `id` nella forma `marca_modello_anno`. Tutto quello che distingue un'auto dalle altre sta qui: nel codice non ci sono eccezioni per modello. Il lettore è `engine/nucleo/src/scheda.cpp`: rifiuta campi sconosciuti, mancanti o fuori limite e dice file, sezione e campo.

## Regole

1. **Ogni valore ha una fonte e un grado.** In `[fonti]` ogni sezione ha una riga che comincia con `A`, `B` o `C`:
   - `A`: documento o prova dell'epoca, letti direttamente;
   - `B`: fonte secondaria, oppure un dato d'epoca citato da altri;
   - `C`: stima, dato a memoria o valore tarato. Va scritto quale dei tre.

   Un campo con una fonte diversa dal resto della sezione ha la sua riga: `"telaio.massa_kg" = "B …"`.
2. **Le prove non si aggiustano.** `[prove]` riporta quello che le riviste misurarono. Se le fonti non concordano si scrive l'intervallo `[minimo, massimo]`.
3. **Una taratura si dichiara, e la prova usata per tarare non conta come verifica.** Il campo da tarare è `resa`, e solo sulla velocità d'uscita del quarto di miglio. Se serve altro si scrive qui sotto, fra i tarati, con il motivo.
4. **I numeri di una prova devono stare insieme.** 0–60, quarto e uscita di riviste diverse non si mescolano: una prova rifiuta le schede che per farli chiederebbero più di un quarto di miglio. Se le riviste sono più d'una, l'intervallo va scritto su tutti e tre.
5. **Le regole comuni restano comuni.** Se manca il dato si usa il valore della tabella qui sotto, non uno scelto perché il tempo torni.

## Campi

| Sezione | Campi |
|---|---|
| `[auto]` | `nome`, `marca`, `allestimento`, `anno`, `indice` (posto nel catalogo, diverso per ogni auto) |
| `[motore]` | `sigla`, `cilindrata_cc`, `cilindri`, `compressione`, `potenza_hp`, `potenza_giri`, `coppia_lbft`, `coppia_giri` (lordi, come pubblicati), `resa` (dal lordo al volano con gli accessori), `inerzia_kgm2`, `minimo_giri`, `massimo_giri`; se qualcosa soffia nel motore: `soffio` (`turbo`, `centrifugo`), `sovrapressione_bar` a tutto gas e, solo per il turbo, `soffio_giri` (sotto non spinge) e `ritardo_soffio_s`; solo per il centrifugo, facoltativo, `soffio_pieno_giri` (da lì il regolatore tiene ferma la pressione; se manca, al regime di potenza) |
| `[trasmissione]` | `tipo` (`manuale`, `automatico`), `rapporti`, `retromarcia`, `ponte`, `rendimento`, `tempo_cambiata_s`; manuale: `frizione_nm`; automatico: `stallo_giri`, `moltiplicazione`, `cambiate_giri` (facoltativo, a tutto gas), `parte_in` (facoltativo: 2 se a gas parziale si muove in seconda); `trazione` (`posteriore` se manca, `anteriore`, `integrale`), con l'integrale anche `ridotte` (rapporto del riduttore, 1 se non c'è); `autobloccante`, `precarico_nm`, `rampa` (facoltativi) |
| `[telaio]` | `massa_kg` in ordine di marcia, `carico_prova_kg` (facoltativo, 150), `ripartizione_ant`, `passo_mm`, `carreggiata_ant_mm`, `carreggiata_post_mm`, `baricentro_mm`, `lunghezza_mm`, `larghezza_mm`, `altezza_mm`, `sbalzo_ant_mm` (facoltativo, dall'asse anteriore alla punta del muso; se manca, il 43% di quanto l'auto sporge dal passo), `inerzia_imbardata_kgm2` (facoltativo, se manca si stima) |
| `[sospensioni_ant]`, `[sospensioni_post]` | `schema` (`rigido`, `indipendente`, dietro anche `oscillante`), `molla_n_mm` **alla ruota**, `barra_n_mm`, `compressione_ns_m`, `estensione_ns_m`, `corsa_mm`, `centro_rollio_mm`, `antiaffondamento`, `sterzata_rollio`, `cedevolezza_gradi_kn`; con `oscillante`: `semiasse_mm` dal giunto alla ruota e `campanatura_gradi` (facoltativo, positiva se la ruota è aperta in alto), ma niente `centro_rollio_mm`, che segue dalla geometria |
| `[gomme]` | `misura`, `tipo`, `raggio_mm` sotto carico, `carico_nominale_n`, `aderenza`, `quota_laterale`, `coda`, `deriva_picco_gradi`, `scorrimento_picco`, `sensibilita_carico`, `rotolamento`, `rigidezza_n_mm`, `massa_ruota_kg` |
| `[freni]` | `ant`, `post` (`tamburo`, `tamburo_servo`, `disco`), `decelerazione_g` a pedale pieno e freni freddi, `ripartizione_ant`, `massa_ant_kg`, `massa_post_kg` |
| `[aerodinamica]` | `cx`, `area_m2`, `portanza_ant`, `portanza_post` (positiva se alleggerisce) |
| `[sterzo]` | `rapporto`, `angolo_massimo_gradi` |
| `[liquidi]` (facoltativa) | `serbatoio_l`, `acqua_l` (0 = raffreddamento ad aria), `miscela_l` (acqua e metanolo del turbo, 0 se non la vuole), `termostato_c` (0 se non c'è), `ebollizione_c` con il suo tappo, `calore_acqua` (quota del calore della benzina), `radiatore` (1 = a piena potenza e 60 miglia/h tiene l'acqua 75 °C sopra l'aria), `olio_minimo_bar` al minimo a caldo, `olio_valvola_bar` |
| `[prove]` | `da_0_a_60_s`, `quarto_miglio_s`, `quarto_miglio_mph`, `massima_mph`, `frenata_60_piedi`, e i tempi parziali di una prova sola: `tempi_mph`, `tempi_s` |

La curva di coppia non si scrive: passa per la coppia massima (dove la pendenza è zero) e per la potenza massima (dove la pendenza vale −coppia/regime), che la fissano nel tratto che conta.

La rigidezza a rollio di un asse, in N·m/rad, è `(molla/2 + barra) · carreggiata²`, con `molla` e `barra` in N/m. Per ricavare `barra` da una rigidezza pubblicata in libbre-piede per grado: moltiplicare per 77,68 e invertire la formula.

Con il fuorigiri oltre 1,25 volte il regime di potenza la discesa della curva si distende: prima, nel mezzo, il motore superava la potenza dichiarata. Oltre 1,45 volte la coppia crolla comunque.

## Meccaniche diverse

Potenza e coppia pubblicate comprendono già turbo o compressore: la scheda dice soltanto quando arriva la spinta.

- **Trazione anteriore.** Tira chi sterza: a gas aperto in curva la traiettoria si allarga, a gas chiuso rientra. Dietro niente albero che torce la cassa e niente balestre che reggono la coda in partenza.
- **Integrale inseribile.** Due comandi, `integrale` e `ridotte`. Senza differenziale centrale i due assi girano uguali per forza. Le ridotte entrano ed escono solo sotto 1,5 m/s e portano con sé le quattro ruote motrici. Le prove su strada si fanno con due ruote motrici.
- **Semiassi oscillanti.** In curva la ruota esterna spinge la cassa verso l'alto lungo il suo semiasse; la cassa sale, le ruote si coricano dalla parte sbagliata e la coda perde presa. Si sente soprattutto chiudendo il gas.
- **Turbo.** La pressione segue i gas di scarico con un ritardo, più lungo ai bassi giri. Se il motore vuole la miscela e questa finisce, resta con 0,07 bar. Si riempie con `Veicolo::rabbocca(litri)`.
- **Compressore centrifugo.** Legato ai giri dalla cinghia: nessun ritardo, e pressione che va con il loro quadrato. I McCulloch degli anni Cinquanta avevano un regolatore: il VS57 arrivava a 10 giri per ogni giro del motore, restava sotto i 30.000 e non passava le 5 libbre (0,34 bar), quindi la pressione è piena già verso i 3.000 giri. Si scrive con `soffio_pieno_giri`. Il VR57 delle Ford del 1957 regolava il rapporto nel riduttore a sfere invece che nella puleggia; la sua pressione non l'ho trovata.
- **Partenza in seconda** (Ford-O-Matic a tre rapporti, 1951–57). Con `parte_in = 2` la prima entra solo con il pedale oltre il 90%, e alzando il piede si torna in seconda. Le prove su strada sono a gas a fondo e non cambiano.
- **Giunto idraulico** (Hydra-Matic): è un automatico con `moltiplicazione = 1`.
- **Raffreddamento ad aria.** `stato().liquidi.acqua` diventa la temperatura delle teste. L'aria la fa la ventola, quindi contano i giri più della velocità, e anche l'olio si raffredda lì.

Sono stime (grado C): forma del ritardo del turbo, miscela consumata (un litro ogni dieci di benzina, quando spinge), effetto della campanatura sulle gomme, scambi di calore ad aria.

Le prove usano le auto del gioco. Quando serve controllare una meccanica nuova prima che arrivi l'auto vera, se ne mette una campione in `engine/test/campioni/`, con i dati del piano e il resto stimato: non è una scheda del gioco. Quando arriva quella vera il campione si toglie e le prove passano da sole a lei. È successo a tutte e otto: Maggiolino, 356, Mini, Toronado, Jetfire, Bronco, Corvair e, ultima, l'Avanti. Oggi la cartella non c'è.

Il quarto di miglio della Corvair, con la scheda vera e i rapporti del 1965, resta più svelto del 3%: il campione ne sbagliava fra il 4 e il 6.

**Toronado.** I numeri che si leggono dappertutto, 7,5 s, 16,4 s e 93 miglia/h, non stanno insieme: ci vorrebbero almeno 405 metri di pista, e un quarto di miglio ne misura 402. *Car and Driver* 11/1965, *Car Life* 2/1966 e *Motor Trend* 12/1965, lette in originale, danno da 8,6 a 9,5 s e da 82 a 88 miglia/h all'uscita. Con i pesi e le molle veri, una sola `resa` di 0,64 centra l'uscita di *Car and Driver* e quella di *Car Life*. Il 17,8 s di *Car Life* sul quarto non va d'accordo con i suoi stessi tempi parziali, che danno circa 16,5.

**356.** La prova è di *Sports Cars Illustrated* 10/1958, su una 356A con lo stesso motore e lo stesso ponte. Potenza e coppia vanno prese dalla stessa norma: 75 CV e 86 libbre-piede sono DIN, 88 cavalli SAE. Se si mescolano, gli 88 cavalli a 5.000 giri chiedono 92 libbre-piede, più della coppia massima. O si scrivono tutte e due DIN, con la `resa` vicina a 1 perché il DIN si misura già con ventola e marmitta, o si riporta al lordo anche la coppia.

## Valori comuni quando manca il dato (grado C)

| Campo | Anni Trenta | Fine anni Quaranta | Anni Sessanta |
|---|---|---|---|
| `resa` | 0,90 | dai cavalli netti pubblicati (0,92 sulla Styleline; per la 88 vedi i tarati) | 0,80; 0,65 su un'auto di lusso piena di accessori (ricavata dall'Imperial) |
| `aderenza` / `quota_laterale` | 0,70 / 0,88 | 0,80 / 0,87 | tele incrociate 0,85 / 0,87; sportive 0,92 / 0,88; cinturate serie 70 0,95 / 0,87 |
| `rotolamento` | 0,014 | 0,013 | 0,0125 |
| area frontale | 0,70 × larghezza × altezza | da 0,765 a 0,78 × larghezza × altezza | 0,81 × larghezza × altezza |
| `ripartizione_ant` dei freni | 0,50 | 0,55 | 0,60 |

Il raggio delle tele incrociate da 15 pollici, quando manca, si prende dalle misure che ci sono: 6.70-15 circa 341 mm (749–753 giri per miglio), 7.10-15 347, 8.20-15 365. Per una 7.60-15, in mezzo, ne vengono circa 354: è il raggio della Pontiac del 1950. La Oldsmobile 88 tiene il suo, 345, su cui è tarata; con 354 i tempi non cambiano e la massima sale di mezzo miglio orario.

## Urti

Contro guardrail, scarpate e muri la sagoma dell'auto è un rettangolo con gli angoli smussati, ricavato da `lunghezza_mm`, `larghezza_mm` e `sbalzo_ant_mm`. La rigidezza della lamiera non si scrive nella scheda: segue dalla massa, in modo che contro un muro a 30 miglia/h ogni muso si accorci di circa mezzo metro (grado C). Fra un'auto e l'altra cambiano quindi massa, sagoma, inerzia e gomme, non la qualità della scocca.

| Prova, in folle e senza sterzare | Ford 1932, 1125 kg | Mustang, 1361 kg | Imperial, 2318 kg |
|---|---|---|---|
| Muro a 48 km/h: ammaccatura | 0,42 m | 0,42 m | 0,42 m |
| Guardrail a 97 km/h e 25°: piega, velocità dopo un secondo | 0,56 m, 68 km/h | 0,65 m, 66 km/h | 0,88 m, 67 km/h |
| Guardrail a 80 km/h e 6°: velocità dopo un secondo | 73 km/h | 74 km/h | 74 km/h |
| Scarpata a 80 km/h e 12°: velocità dopo un secondo | 59 km/h | 59 km/h | 62 km/h |

La rigidezza del guardrail è tarata sulla piega di circa 3 piedi indicata da una nota della FHWA del 18/5/1989 per una berlina di 4.500 libbre a 60 miglia/h: riguarda pali d'acciaio e l'ho letta solo nel riassunto di una ricerca, quindi è da ricontrollare (grado C). Attriti, terra della scarpata e piega oltre cui il guardrail si apre (1,35 m) sono stime (grado C).

Fra due auto (`nucleo/scontro.hpp`) si schiacciano entrambe le carrozzerie, in proporzione a quanto sono cedevoli, e la spinta è uguale e contraria. In folle, un secondo dopo il contatto:

| Prova | Prima auto | Seconda auto |
|---|---|---|
| Frontale a 40 km/h ciascuna, Imperial contro Ford 1932 | continua a 10 km/h, muso −0,27 m, 17 g | respinta a 17 km/h, muso −0,52 m, 34 g |
| Tamponamento a 50 km/h, Mustang su Mustang ferma | 22 km/h, muso −0,19 m | 27 km/h, coda −0,22 m |
| Colpo sul fianco a 50 km/h, 1,2 m davanti al baricentro, Mustang su Mustang ferma | 23 km/h, muso −0,16 m | 18 km/h, fianco −0,24 m, gira su sé stessa |
| Sportellata a 90 km/h e 4°, Imperial contro Mustang | 89 km/h, nessun segno | 88 km/h, nessun segno |

L'attrito fra le lamiere (0,45) e la rigidezza di fianchi e coda sono stime (grado C).

## Liquidi

Benzina, acqua e olio servono agli strumenti e non cambiano le prestazioni. Fa eccezione il serbatoio vuoto, che spegne il motore. Valori calcolati a regime:

| Auto | In viaggio a 88 km/h, 20 °C: acqua, olio, pressione, consumo | A tutto gas e 97 km/h per mezz'ora, 35 °C: acqua, olio |
|---|---|---|
| Ford V8 1932 | 66 °C, 67 °C, 2,1 bar, 11,0 l/h | **bolle a 100 °C**, 101 °C |
| Valiant 1961 | 84 °C, 80 °C, 3,9 bar, 9,6 l/h | 102 °C, 105 °C |
| Imperial 1961 | 83 °C, 83 °C, 4,3 bar, 15,9 l/h | 103 °C, 128 °C |
| Corvette 1963 | 82 °C, 84 °C, 3,8 bar, 17,1 l/h | 104 °C, 140 °C |
| Mustang 1965 | 83 °C, 81 °C, 3,7 bar, 13,2 l/h | 103 °C, 119 °C |
| Daytona 1969 | 83 °C, 86 °C, 4,3 bar, 21,7 l/h | 103 °C, 130 °C |

Hanno una fonte i serbatoi (tranne quello dell'Imperial, a memoria), l'acqua di Ford 1932 e Corvette e la pressione dell'olio della Mustang. Radiatori, termostati, scambi di calore e il resto sono stime (grado C). Il consumo al minimo, fra 0,6 e 1,8 l/h, è probabilmente basso.

## Controllo

```bash
engine/costruisci.sh
```

```bash
engine/build/collaudo
```

Il primo comando compila e lancia le prove; il secondo rifà le prove su strada di ogni scheda e scrive lo scarto dalle riviste. `collaudo <id>` aggiunge potenza netta e frenate ripetute.

## Che cosa torna e che cosa no

Aggiornato al 31/12/2026, settantasei schede.

| Auto | 0–60 (s) | epoca | quarto di miglio (s) | epoca | uscita (mph) | epoca | massima (mph) | epoca |
|---|---|---|---|---|---|---|---|---|
| Ford V8 Tudor 1932 | 23,3 | 16,8 | 22,3 | – | 59 | – | 76 | 76–80 |
| Plymouth Valiant V-200 1961 | 15,9 | 13,9–18,0 | 19,9 | – | 67 | – | 93 | 98 |
| Chrysler Imperial 1961 | 10,3 | 10,0 | 17,3 | 17,0 | 82 | 81 | 123 | 120 |
| Chevrolet Corvette Sting Ray 1963 | 5,8 | 5,8–6,0 | 14,2 | 14,0–14,9 | 101 | 95–98 | 137 | 130–142 |
| Ford Mustang Fastback 1965 | 8,1 | 7,5–9,0 | 16,0 | 15,7–17,0 | 89 | 80–89 | 126 | 110 |
| Dodge Charger Daytona 1969 | 7,0 | 6,0–7,2 | 14,9 | 13,9–14,5 | 98 | 95–101 | 129 | – |
| Ford Deuce Coupe 1932, highboy | 8,4 | – | 16,3 | – | 82 | – | 107 | – |
| Chevrolet Bel Air 1955 | 10,1 | 9,7 | 17,6 | 17,2–17,4 | 79 | – | 110 | 105 |
| Chevrolet Impala 1958 | 10,6 | 9,1–10,1 | 17,7 | – | 80 | – | 111 | – |
| Plymouth Belvedere 1958 | 8,0 | 7,7 | 16,0 | 16,1 | 87 | 87 | 122 | 114–121 |
| Pontiac GTO 1966 | 7,1 | 6,8 | 15,2 | 15,5 | 95 | 93 | 121 | – |
| Dodge Charger 426 Hemi 1966 | 6,6 | 6,4 | 14,6 | 14,2 | 100 | 96 | 143 | 134 |
| Chevrolet Styleline De Luxe 1949 | 18,2 | – | 20,8 | – | 65 | – | 81 | – |
| Oldsmobile 88 1949 | 12,4 | 12,0–13,0 | 18,5 | 18,0–19,9 | 73 | 70 | 97 | 97 |
| Chevrolet Corvette 1956 | 7,6 | 7,3–7,5 | 15,8 | 15,8–15,9 | 91 | 88–91 | 126 | 120–129 |
| Ford Falcon Futura 1963 | 16,0 | 16,1–17,5 | 20,2 | – | 67 | 65 | 92 | 85 |
| Chevrolet Chevelle SS 396 1968 | 6,4 | 6,6 | 14,8 | 14,8 | 98 | 99 | 138 | 120 |
| Shelby GT500 1969 | 6,9 | 5,5–6,9 | 14,7 | 13,9–14,6 | 98 | 100–103 | 133 | 115–130 |
| Mercury Monterey Special Custom Coupe 1954 | 12,0 | – | 18,5 | – | 73 | – | 103 | – |
| Dodge Polara 500 1962 | 7,8 | 7,7–8,1 | 15,6 | 15,4–16,5 | 92 | 91 | 130 | – |
| Ford Fairlane 500 Club Victoria 1957 | 11,1 | 11,1 | 17,9 | – | 79 | – | 114 | – |
| Ford Thunderbird 1957 | 9,0 | – | 16,6 | – | 83 | – | 112 | – |
| Chevrolet Camaro SS 350 Sport Coupe 1967 | 8,3 | 7,8–8,0 | 15,9 | 15,4–16,1 | 90 | 87–90 | 116 | 120 |
| Mercury Cougar XR-7 GT 1967 | 7,9 | 7,7–8,1 | 15,8 | 15,4–16,0 | 91 | 89–91 | 124 | 115–123 |
| Ford De Luxe Tudor Sedan 1940 | 19,9 | – | 21,2 | – | 62 | – | 85 | – |
| Dodge Custom Royal Lancer 1955 | 13,3 | 13,8–16,2 | 19,4 | – | 74 | – | 105 | 102–105 |
| Ford Thunderbird 1961 | 10,2 | 9,7–10,8 | 17,3 | 17,6–18,2 | 81 | 78 | 118 | 118 |
| Plymouth Savoy 413 1962 | 6,6 | 5,8 | 14,4 | 14,4 | 102 | 101 | 127 | – |
| Oldsmobile 4-4-2 Holiday Coupe L69 1966 | 7,3 | 6,3–7,2 | 15,3 | 14,8–15,2 | 96 | 97 | 121 | 121 |
| Chevrolet Corvette Coupe 1968 | 6,3 | 5,7–6,5 | 14,1 | 13,4–14,1 | 104 | 102–110 | 137 | 142 |
| Pontiac Chieftain Silver Streak Eight Sedan Coupe 1950 | 17,1 | – | 20,4 | – | 66 | – | 86 | – |
| Ford Fairlane Victoria 1955 | 14,1 | – | 19,4 | – | 72 | – | 102 | – |
| Mercury Monterey 1960 | 11,9 | – | 18,3 | – | 76 | – | 111 | – |
| Chevrolet Corvette 1961 | 6,8 | 6,6 | 14,8 | 14,2 | 95 | 98 | 127 | 128 |
| Ford Torino GT Fastback 1968 | 7,2 | – | 14,8 | 14,2 | 102 | 99 | 119 | – |
| Pontiac Firebird 400 Ram Air III 1969 | 7,0 | 5,5–7,6 | 14,9 | 14,2–15,4 | 100 | 93–102 | 129 | – |
| Chevrolet Master De Luxe Town Sedan 1938 | 18,9 | – | 21,1 | – | 64 | – | 76 | – |
| Ford Custom De Luxe Victoria 1951 | 17,3 | – | 20,4 | – | 66 | – | 89 | – |
| Mercury Custom Two-Door Sedan 1956 | 10,7 | – | 17,6 | – | 79 | – | 111 | – |
| Plymouth Fury 1962 | 10,5 | – | 17,5 | – | 81 | – | 114 | – |
| Ford Fairlane 500 Sports Coupe 1964 | 8,2 | – | 15,9 | – | 88 | – | 123 | – |
| Ford Galaxie 500 7-Litre Hardtop 1966 | 8,2 | 8,0 | 15,9 | 16,4 | 90 | 89 | 117 | 116 |
| Chevrolet Master 85 Business Coupe 1940 | 20,0 | – | 21,4 | – | 63 | – | 82 | – |
| Chevrolet Special De Luxe Cabriolet 1940 | 21,4 | – | 21,9 | – | 61 | – | 76 | – |
| Oldsmobile Super 88 Club Coupe 1952 | 11,3 | – | 17,9 | – | 76 | – | 102 | – |
| Plymouth Valiant V-100 1963 | 12,7 | 13,0–15,9 | 18,5 | – | 73 | – | 98 | 93–98 |
| Volkswagen Maggiolino 1200 1963 | 27,3 | 27,5–29,5 | 22,7 | 22,9–23,3 | 57 | 57 | 74 | 72 |
| Porsche 356B Super 1600 Coupé 1960 | 12,7 | 12,7 | 18,5 | 18,8 | 74 | 73 | 103 | 105 |
| Mini Cooper S 1275 1965 | 11,4 | 9,8–11,2 | 18,1 | 18,0–18,3 | 75 | – | 98 | 96–100 |
| Oldsmobile Toronado Deluxe 1966 | 9,3 | 8,6–9,5 | 16,7 | 16,7 | 86 | 88 | 124 | 125–135 |
| Oldsmobile F-85 Jetfire 1962 | 9,4 | 9,1–9,8 | 16,8 | 17,0–17,1 | 83 | 80–83 | 108 | 103–107 |
| Ford Bronco Wagon 1966, 289 | 10,9 | – | 18,1 | – | 73 | – | 101 | – |
| Chevrolet 3100 Pickup 1953 | 19,7 | – | 21,2 | – | 63 | – | 77 | – |
| Ford Super De Luxe Station Wagon 1948 | 19,7 | – | 21,1 | – | 63 | – | 86 | – |
| Willys Americar Coupé 1941 | 21,8 | – | 21,9 | – | 61 | – | 75 | – |
| Cadillac Eldorado Biarritz 1959 | 9,4 | – | 16,8 | – | 82 | – | 126 | – |
| Jaguar E-Type 3.8 Coupé 1963 | 7,4 | 6,4–7,4 | 15,3 | 14,6–15,2 | 95 | 94–95 | 135 | 149–150 |
| Chevrolet Corvair Corsa 1965 | 10,5 | 10,9 | 17,5 | 18,1 | 79 | 79 | 109 | 114 |
| Ford Model A Roadster 1929 | non ci arriva | non ci arriva | 26,3 | 27,6–27,9 | 50 | 50–53 | 60 | 58–65 |
| Lincoln-Zephyr V-12 Coupe 1940 | 15,2 | – | 19,7 | – | 70 | – | 90 | – |
| Volkswagen Tipo 2 Deluxe 1963 | 42,9 | – | 24,6 | – | 52 | – | 66 | 65 |
| Studebaker Avanti R2 1963 | 8,0 | 6,3–7,9 | 16,0 | 16,0–16,2 | 90 | 88–93 | 126 | 118–135 |
| Meyers Manx 1966 | 22,4 | – | 21,7 | – | 60 | – | 71 | – |
| AMC Hurst SC/Rambler 1969 | 7,0 | 6,3 | 14,7 | 14,2–14,7 | 99 | 96–101 | 112 | 108 |
| Hudson Hornet Club Coupe 1951 | 14,9 | – | 19,6 | – | 70 | – | 93 | 97 |
| Mercury Eight Sport Coupe 1949 | 16,6 | – | 20,1 | – | 67 | – | 87 | – |
| Nash Metropolitan 1500 1956 | 23,5 | – | 22,4 | – | 59 | – | 76 | – |
| Lincoln Continental Sedan 1961 | 12,4 | 12,4 | 18,6 | – | 76 | 75,5 | 115 | – |
| Shelby Cobra 427 stradale 1966 | 5,2 | 4,5–5,3 | 13,3 | 12,8–13,8 | 109 | 106–109 | 147 | – |
| Plymouth Road Runner 1969 | 7,2 | 7,1 | 15,2 | 15,0 | 95 | 96 | 121 | 114 |
| Ford T-Bucket 1923, 239 del 1948 | 12,0 | – | 18,1 | – | 74 | – | 93 | – |
| Packard Four Hundred 1955 | 12,7 | – | 19,1 | – | 73 | – | 109 | – |
| Chevrolet Bel Air 1957 a iniezione | 7,6 | – | 16,0 | – | 90 | – | 129 | – |
| Austin-Healey 3000 Mark II 1962 | 11,1 | 10,9–11,5 | 17,7 | – | 77 | – | 113 | 112–113 |
| Dodge A100 Pickup 1965 | 12,4 | – | 18,6 | – | 72 | – | 92 | – |
| Pontiac GTO The Judge 1969 | 7,0 | 6,2–7,2 | 15,0 | 14,4–14,9 | 98 | 98–100 | 129 | 124 |

Tempi parziali, in secondi da fermo:

| miglia/h | 30 | 40 | 50 | 60 | 70 | 80 | 90 | 100 |
|---|---|---|---|---|---|---|---|---|
| Corvette, *Motor Sport* 1964 | 2,5 | 3,5 | 4,6 | 6,0 | 7,9 | 9,7 | 12,2 | 14,3 |
| Corvette, simulazione | 2,8 | 3,7 | 4,7 | 5,8 | 7,7 | 9,4 | 11,8 | 14,3 |
| Imperial, *Car Life* 1961 | 4,0 | 5,6 | 7,5 | 10,0 | 12,5 | 16,6 | 22,7 | 35,0 |
| Imperial, simulazione | 4,2 | 5,8 | 7,5 | 10,3 | 13,4 | 17,0 | 22,6 | 29,8 |
| Corvette 1956, *Road & Track* 7/1956 | 2,7 | 3,9 | 5,3 | 7,3 | 9,8 | 12,4 | 16,0 | 20,7 |
| Corvette 1956, simulazione | 3,4 | 4,5 | 5,8 | 7,6 | 10,4 | 12,9 | 16,0 | 21,3 |
| Corvette 1961, *Road & Track* 1/1961 | 3,1 | 4,2 | 5,1 | 6,6 | 7,5 | 9,6 | – | 14,5 |
| Corvette 1961, simulazione | 3,0 | 4,0 | 5,0 | 6,8 | 8,3 | 10,8 | – | 16,8 |
| Camaro, *Car and Driver* 11/1966 | 2,8 | 4,1 | 5,9 | 7,8 | 10,4 | 13,3 | 17,6 | 23,0 |
| Camaro, simulazione | 3,3 | 4,4 | 6,2 | 8,3 | 10,2 | 13,4 | 16,3 | 20,0 |
| Cougar GT automatica, *Car Life* 7/1967 | 3,3 | 4,5 | 5,8 | 7,7 | 9,8 | 12,7 | 16,3 | 21,2 |
| Cougar GT automatica, simulazione a parte | 3,5 | 4,7 | 6,0 | 7,9 | 10,1 | 12,7 | 16,3 | 20,8 |
| Galaxie 7-Litre, *Car Life* 1/1966 | 3,3 | 4,7 | 6,2 | 8,0 | 10,2 | 13,3 | 16,8 | 21,4 |
| Galaxie 7-Litre, simulazione | 3,6 | 4,8 | 6,5 | 8,2 | 10,2 | 12,9 | 16,6 | 21,2 |
| Savoy 318 a tre marce, *Car Life* 11/1961 | 3,6 | 5,1 | 7,7 | 10,5 | 14,1 | 18,5 | – | 29,0 |
| Savoy 318 a tre marce, simulazione a parte | 3,5 | 4,9 | 7,7 | 10,1 | 13,0 | 18,3 | – | 31,6 |
| Porsche 356A Super, *Sports Cars Illustrated* 10/1958 | 4,1 | 6,0 | 8,6 | 12,7 | 17,3 | 24,3 | 32,3 | – |
| Porsche 356B Super, simulazione | 4,0 | 6,1 | 8,6 | 12,7 | 16,9 | 24,3 | 34,5 | – |
| Toronado, *Car Life* 2/1966 | 3,2 | 4,9 | 6,8 | 8,9 | 11,5 | 14,5 | 19,0 | 26,0 |
| Toronado, simulazione | 3,9 | 5,3 | 6,8 | 9,3 | 11,9 | 15,0 | 19,4 | 25,4 |
| SC/Rambler, *Car Life* 5/1969 | 2,4 | 3,2 | 4,6 | 6,3 | 7,8 | 9,6 | 11,4 | 14,1 |
| SC/Rambler, simulazione | 2,9 | 3,9 | 5,4 | 7,0 | 8,5 | 10,8 | 12,9 | 15,6 |
| Avanti R2, 0–60 e parziali pubblicati | – | – | – | 7,9 | 10,3 | 12,8 | 15,4 | 18,9 |
| Avanti R2, simulazione | – | – | – | 8,0 | 10,4 | 12,7 | 16,3 | 19,6 |
| Road Runner, *Car and Driver* 1/1968 | 2,2 | 3,3 | 5,1 | 7,1 | 8,8 | 10,8 | 13,6 | 16,0 |
| Road Runner, simulazione | 3,1 | 4,2 | 5,8 | 7,2 | 9,3 | 11,2 | 14,3 | 17,2 |

Gli intervalli della Mustang e della Daytona comprendono prove di auto sorelle (Mustang da 210 e 271 CV, Charger R/T), perché non ho trovato una prova completa dell'auto esatta. Quelli della E-Type sono di riviste americane del 1961, lette in una raccolta; la massima non torna, perché le auto prestate alla stampa avevano gomme da corsa e condotti rifiniti. Della Corvair c'è *Motor Trend* 1/1965, da fonti secondarie, e la sua `resa`, 0,64, è tarata su quella velocità d'uscita. Per il pick-up, la giardiniera, la Willys e l'Eldorado non si è trovata una prova. Quelli della Shelby sono di due sorelle con lo stesso 428: la Mach 1 automatica, più leggera e con il ponte corto, e la GT500 KR 1968 a quattro marce. Quelli della Falcon vengono da due 170 diverse. Quelli della Firebird sono di due sorelle automatiche del 1968 che non vanno d'accordo. Per la Styleline non c'è nessuna prova d'epoca, solo stime in rete, scritte nella scheda; peso, motore, cambio e sterzo vengono invece dai fogli di fabbrica. Non hanno una prova d'epoca neanche la Pontiac del 1950, la Fairlane del 1955, la Mercury del 1960, la Mercury Custom del 1956, la Fury e la Fairlane del 1964: le schede citano le parenti più vicine. Della Master De Luxe del 1938, della Ford Victoria del 1951 e delle due Chevrolet del 1940 non si è trovata neanche una parente provata da una rivista; le due del 1940 hanno però il fascicolo di fabbrica, da cui vengono potenza netta, pesi, molle, freni e quote. Anche la Super 88 del 1952 è senza prova: i 12,2 e 19,9 s che si trovano in rete sono gli stessi attribuiti alla 1951 da 135 cavalli. Della V-100 con il 225 non c'è una prova completa: l'intervallo dello 0–60 va da un tempo di Tom McCahill sulla 1962, citato da altri, a quello ricavato da *Motor Trend* 3/1964 per differenza dalla V8.

**Tarati:** la `resa` dell'Imperial e quella del Charger 1966 sulla velocità d'uscita di *Car Life*, quella dell'Impala sull'uscita di una Impala 1961 con lo stesso motore, il Cx della Ford sulla velocità massima, la `resa` della Corvette 1956 sull'uscita delle due riviste, quella della Camaro sull'uscita di *Motor Trend* 5/1967, quella della Cougar sull'uscita di tre sorelle con lo stesso 390 (una tre marce e due automatiche), quella della Savoy sull'uscita delle due corse di *Motor Trend* 8/1962, quella della Thunderbird 1957, 0,66, su una sorella automatica da 245 CV (e la Fairlane del 1957 prende la stessa, perché ha lo stesso 312; quella del 1955 ha un 272 della stessa famiglia e prende 0,67), quella della Thunderbird 1961, 0,62, sulla decappottabile di *Car Life* 7/1961, quella della Firebird, 0,90, sull'uscita della 400 HO automatica di *Car and Driver* 3/1968, quella della Mercury 1960, 0,60, sull'uscita della Montclair con il 430 di *Motor Trend* (ci vorrebbe 0,56, ma 0,60 è il minimo accettato), quella della Fairlane del 1964, 0,72, sull'uscita di tre sorelle con il 289 (195 CV a quattro marce, 200 CV automatica e la Mustang K, il cui motore in officina prende la stessa resa), quella della Fury, 0,66, scelta fra le prove di una Savoy con lo stesso 318 (vedi sotto), quella della V-100, 0,72, sullo 0–60 perché non c'è una velocità d'uscita (vedi sotto), i freni del Monterey sui 190 piedi di *Car Life*, `resa` e `rendimento` della Oldsmobile 88, insieme, sullo 0–60 e sulla massima. Il questionario di fabbrica darebbe una `resa` di 0,955 (129 cavalli con gli accessori su 135) e il cambio renderebbe 0,85; si usano 0,88 e 0,92, che alle ruote danno quasi lo stesso, perché altrimenti gli scarichi d'officina non cambierebbero niente. Il limite di giri della Chevelle (6.800) è una stima che decide se le 60 miglia/h si raggiungono in prima: con 6.500 lo 0–60 passa da 6,4 a 7,0 s, quindi neanche il suo 0–60 conta. Per tutte queste voci lo scarto non è una verifica.

**Eccezione alla potenza pubblicata.** `potenza_hp` è quella lorda dichiarata dalla casa, tranne che per la Shelby GT500 e la Torino GT, che hanno lo stesso 428 Cobra Jet: la Ford dichiarava 335 cavalli, notoriamente pochi, e le schede usano i 410 stimati da Roger Huntington e da Bill Barr, con `resa` 0,82 (grado B). Sulla Shelby, con 335 e una `resa` di 0,90, i tempi sono quasi gli stessi.

**Cx dalla resistenza totale.** Quando la rivista dà le libbre di resistenza a 60 miglia/h si toglie il rotolamento comune e il resto diventa Cx: il numero comprende quindi anche gli attriti della trasmissione, ed è più alto di quello di una galleria del vento. Sulla Galaxie sono 204 libbre e viene 0,67. Con quello la `resa` resta la comune, 0,80, e i tempi di *Car Life* tornano senza tarare niente; con un Cx stimato di 0,50 bisognava scendere a 0,76 e la massima usciva più alta del 4%.

**Non torna, e resta scritto:**
- **Ford 1932, 0–60.** *The Motor* dà 16,8 s, letto in un riassunto; la simulazione ne impiega molti di più. Con 65 CV e circa 1.275 kg in prova quel tempo non sembra possibile, e una roadster provata da *V-8 Times*, più leggera, impiegava 23 s da 10 a 60 miglia/h. Serve la prova originale.
- **Plymouth Savoy 1962 con il 413, 0–60.** *Motor Trend* 8/1962 dà 5,8 s; la simulazione ne impiega 6,6. Tutto il resto della stessa prova torna: il quarto di miglio di serie (14,4 s a 101 miglia/h), quello con le Bucron e gli scarichi aperti (13,44 s a 109,76) entro l'1,2%, e la frenata da 60 entro il 4%. I tempi della rivista sono coerenti fra loro, ma chiedono alle gomme di serie, su strada pubblica, una presa di circa 1,05, più di quella della Shelby del 1969, e con quella il quarto scende del 3% in tutte e due le corse. Si usa 0,95 (grado C), con `quota_laterale` 0,78 perché la tenuta in curva resti quella di prima. Poco meno di metà dello scarto è del pilota: con il gas regolato alla perfezione la stessa auto arriva a 60 in 6,3 s. Nelle prove ha un limite suo, `scarto_0_60()`, il 16% invece del 5%.
- **Oldsmobile 4-4-2, tempi parziali.** Sulla stessa auto, L69 a quattro marce con il ponte 3,55, *Motor Trend* 6/1966 dà 7,2 s da 0 a 60 e *Car Life* 8/1966 ne dà 6,3. La simulazione, con 7,3, sta con la prima; i parziali sono della seconda, e fra 30 e 90 miglia/h la simulazione resta indietro da 0,8 a 1,6 s. Nelle prove la distanza fra le due riviste, 0,9 s, si aggiunge alla tolleranza (`fra_riviste()`).
- **SC/Rambler, 0–60 e tempi parziali.** La simulazione impiega 7,0 s contro i 6,3 delle due riviste di maggio 1969: il ritardo nasce tutto entro le 40 miglia/h, e per toglierlo servirebbe un'aderenza di 1,2, falsa per le Polyglas. I parziali sono di *Car Life*, che esce dal quarto a 100,8 miglia/h in 14,2 s; *Car and Driver* a 96,3 in 14,7, su pista umida. La simulazione sta in mezzo: 98,8. Nelle prove la distanza fra le due si aggiunge alla tolleranza (`fra_riviste()`), come per la 4-4-2. La `resa`, 0,83, è tarata sulla media delle uscite.
- **Avanti, frenata.** 173 piedi da 60 miglia/h contro i 124,5 di *Motor Trend* 8/1963: con l'aderenza comune del 1963, 0,85, non ci si arriva nemmeno a ruote bloccate. Il quarto a 97 miglia/h di *Car and Driver* 1/1963 è escluso: non va d'accordo con il grafico della stessa prova.
- **Model A.** Esce dal quarto alla velocità giusta, ma ci mette un secondo e mezzo di meno; a 45 miglia/h arriva invece un secondo dopo. Nessuna `resa` accorda le due cose: 0,85 sta in mezzo. Le prove sono di due roadster del 1930 e del 1931. L'olio, che nel motore vero va per sbattimento, sullo strumento è una pressione bassissima, 0,3–1,0 bar.
- **Tipo 2, il 1200.** Nessuna prova d'epoca del 1500. Simulato a parte con il motore da 40 cavalli, massima e uscita tornano con *Car Life* 9/1961, il quarto è più lento del 6%. Il Cx, 0,53, è tarato sulla velocità dichiarata dalla casa.
- **Manx.** Nessuna prova con il 1200. Con un motore Porsche e le gomme da corsa, come l'auto di *Car and Driver* 4/1967, impiega 9,8 s contro 9,1 e fa il quarto in quattro decimi di più.
- **Corvette 1961, da 60 a 80 miglia/h.** Lo scarto è della rivista. *Road & Track* 1/1961 dà 6,6 s a 60 e 7,5 a 70 (cifre ricontrollate sulla scansione): 0,9 s per dieci miglia/h, cioè 0,51 g. Sulla stessa pagina la Tapley, in seconda, non passa mai 580 libbre per tonnellata, 0,29 g, e a quel ritmo di secondi ce ne vogliono almeno 1,57. In cavalli, l'intervallo ne chiederebbe il 99% dei lordi solo per la massa e l'aria; nelle altre schede non si passa il 68%. Le tre letture della Tapley confermano invece la `resa` comune, 0,80: la simulazione tira il 12% in più in seconda, l'1% in più in terza, l'8% in meno in quarta. Nelle prove i 0,67 s mancanti si aggiungono ai tempi della rivista da 70 in su (`secondi_persi()`), poi vale la tolleranza di tutti. Resta un ritardo vero a 100 miglia/h, 16,8 s contro 14,5, di cui quei 0,67 s spiegano solo una parte.
- **Firebird, primi metri.** Contro la 400 HO automatica di *Car and Driver* 3/1968 la simulazione impiega 7,0 s invece di 5,5 da 0 a 60. Il ritardo nasce tutto entro le 40 miglia/h (4,2 s contro 2,7, che alle gomme di serie chiede una presa di circa 1,25); da 40 a 100 le due auto vanno uguali, 11,2 s contro 11,4. Lo 0–60 sta nell'intervallo solo perché *Motor Trend* 1/1968 ne misurò 7,6.
- **Torino, quarto di miglio.** Esce più forte della prova di *Car and Driver* (102 miglia/h contro 98,9) ma ci mette sei decimi di più: anche qui il tempo si perde nei primi metri.
- **Fury, da 80 a 100 miglia/h.** La Savoy 318 di *Car Life* 11/1961 non va d'accordo con sé stessa: agli stessi giri chiede 124 cavalli da 60 a 70, in seconda, e 156 da 80 a 100, in terza. La velocità d'uscita da sola vorrebbe una `resa` di 0,62, le letture della Tapley più di 0,70. Con 0,66 il quarto torna (17,3 s contro 17,2) e l'uscita è più alta del 2%, ma a 100 miglia/h la simulazione arriva in 31,6 s contro 29,0. Un 318 del 1971, di un'altra serie ma con gli stessi 230 cavalli lordi, ne dichiarava 155 netti: 0,67.
- **Mercury 1956, massima e frenata.** La `resa` di 0,76 non è tarata: provata sulla Montclair da 225 CV di *Motor Trend* 3/1956 dà la stessa uscita (78,1 miglia/h contro 78,0) e 11,15 s da 0 a 60 contro 11,0. È più alta di quella delle Ford del 1957 con il 312, 0,66, ma la potenza netta è la stessa, circa 163 cavalli: nel 1957 erano più generosi i 245 dichiarati. La massima invece esce più alta del 9% (111,9 contro 102,6), e da 60 a fermo servono 168 piedi contro 150. La ripartizione dei freni, 62/38, è quella di fabbrica: il pilota della simulazione si ferma prima di bloccare le ruote dietro, e bloccandole ne servirebbero comunque 163.
- **Super 88, `resa`.** 0,88 è quella della 88 del 1949, non una taratura sua. Simulata a parte la 98 del 1954 di *Motor Life* 6/1954 (185 CV, ponte 3,23, 4.600 libbre in prova), la massima torna con 0,88 (105,0 miglia/h contro 105,2) e lo 0–60 con 0,80 (12,0 s come la rivista; con 0,88 sono 11,1). Il valore usato è quindi il bordo alto: con 0,80 la Super 88 farebbe 12,2 s da 0 a 60 e 18,4 sul quarto.
- **V-100, `resa` e frenata.** Le riviste non concordano sul 225. La Lancer a tre marce di *Hot Rod* 1/1961 (12,2 s da 0 a 60, quarto in 18,0 s a 77,6) chiede fra 0,76 e 0,80; la Lancer familiare automatica di *Motor Life* 2/1961 (15,9 s, 19,8 s a 67) meno di 0,64, con un peso stimato; McCahill circa 0,72. Si usa 0,72. Il 225 che si monta in officina sulla Valiant del 1961 resta invece a 0,80, perché è la stessa auto di *Hot Rod*: simulata esce a 77,7. Da 60 a fermo servono 168 piedi contro i 156,5 della V8 di *Motor Trend* con gli stessi freni: la ripartizione, 60/40, è quella di fabbrica, e il pilota della simulazione si ferma prima di bloccare le ruote dietro.
- **Chevrolet 1940, frenata.** 200 piedi la coupé e 193 la cabriolet, senza prove con cui confrontarli. La casa dichiara il 52,5% della frenata davanti: con così tanto dietro il limite è la presa delle ruote posteriori, che il pilota non blocca.
- **Mustang con il 289 K.** Montato in officina, a 0,72 e con il ponte 3,89 torna entro il 9% sui tempi di *Car Life* (0–60 in 8,0 s contro 8,3, 0–100 in 20,6 contro 22,5), ma esce dal quarto a 91 miglia/h contro 85. L'auto della rivista aveva la frizione difettosa.
- **Corvette 1968, tempi parziali.** Sono di una sorella scoperta con il ponte 3,55 invece di 3,70: a 50 miglia/h la nostra è mezzo secondo più svelta, a 30 è pari e a 90 due decimi più lenta.
- **Charger 1966, velocità massima.** Esce più alta del 7% di quella pubblicata.
- **Judge.** Nessuna prova letta ha insieme Ram Air III, cambio M20 e ponte 3,55: l'intervallo viene da tre GTO del 1969 (*Hot Rod* 12/1968, *Motor Trend* 1/1969, *Car Life* 3/1969). Rifatte a parte con la stessa `resa`, 0,83, la Ram Air IV impiega 6,8 s contro 6,2 da 0 a 60, quella con il ponte 3,90 14,9 s contro 14,41 sul quarto. I 124 di massima sembrano calcolati: con il 3,55 cadono sui 5.800 giri.
- **Bel Air a iniezione.** Nessuna prova d'epoca. Con la stessa `resa` della Corvette 1961, 0,80, si sono simulate due sorelle: la quattro porte da 270 cavalli di *Motor Trend* 1/1957 (17,3 s contro 17,5, uscita più alta del 10%) e la Corvette da 283 di *Sports Cars Illustrated* 6/1957 (14,9 s contro 14,2, uscita più alta del 4%, massima dell'8%).
- **Packard, A100 e T-Bucket.** Nessuna prova d'epoca con la fonte. La Clipper Custom da 245 cavalli di *Motor Life* 7/1955, simulata a parte, torna entro il 5% su 0–60, quarto e massima. Dell'A100 V8 i 174 cavalli vengono da un volantino descritto da un venditore; della T-Bucket il peso viene dalle pesate dei proprietari e la coppia del 239 non ha una fonte.
- **Healey.** `resa` 0,80, comune e non tarata. *The Motor* 26/7/1961 è letto su Wikipedia. L'overdrive, 0,822, agisce solo in quarta; quella vera lo aveva anche in terza, e si rimette in officina.
- **Road Runner, i primi metri e lo 0–60.** È la più lenta di tutte a 30 miglia/h: nove decimi dopo la rivista, che la provò nella versione del 1968. Le gomme F70 la fermano, poi recupera. Il recupero dipende però dal fuorigiri, stimato a 5.700: cambiando a 5.400, come la rivista, le 60 arrivano in 7,7 s. La massima pubblicata, 114, è quella vista sullo strumento durante la prova. I 14,35 s a 101,58 attribuiti a *Motor Trend* non si ritrovano e chiederebbero al volano tutti i cavalli lordi.
- **Cobra 427.** La scheda è di una delle ultime stradali, 410 cavalli e un quadricorpo. I 4,3 s e i 12,2 a 118 miglia/h che si leggono dappertutto sono di una versione da corsa. Le due prove della stradale vengono da una raccolta senza numero di pagina (grado C), come il peso.
- **Continental.** `resa` 0,60, il minimo ammesso, è tarata sulla velocità d'uscita della berlina del 1962 (*Motor Trend* 5/1962). Il quarto in 19,7 s della stessa prova è escluso: con i suoi parziali l'auto avrebbe percorso 417 metri. La frenata, 204 piedi da 60 miglia/h, è tarata sui 205 della rivista.
- **Hornet.** La massima è il 5% sotto le 97 miglia/h pubblicate senza cambio e ponte; con l'Hydra-Matic e il ponte 3,58 si arriva a 96. La `resa`, 0,80, viene dalla sorella del 1954 (*Motor Life* 3/1954), simulata a parte: quarto entro il 2,3%, massima entro lo 0,2%. Il baricentro a 535 mm è stimato.
- **Mercury 1949 e Metropolitan 1500.** Nessuna prova d'epoca con la fonte. La Mercury usa la `resa` della Ford Victoria 1951, stesso blocco, e le sta davanti di tre decimi.
- **I primi metri.** Quasi tutte le auto arrivano a 30 miglia/h da tre a sette decimi dopo le riviste; la più lontana è la Corvette 1956, che fino a 80 resta indietro fra tre e sei decimi. Le cause sono due, e diverse da un'auto all'altra. La Corvette ha il gas tutto aperto e non arriva al limite delle gomme: le manca coppia, perché `resa` toglie la stessa quota a ogni regime. Charger 1966, Camaro e Polara invece sono ferme al limite delle gomme. Provate tutte e due le correzioni su ventidue auto, e nessuna adottata: togliere meno coppia ai bassi regimi avvicina Corvette e Impala ma allontana Imperial e Falcon, e lo scarto medio su 0–60, quarto e uscita peggiora; l'8% di aderenza in più avvicina la Charger ma porta la Chevelle il 10% sotto il suo 0–60. Partono tardi anche la Lancer 1955 (quasi sei decimi a 30 miglia/h, ma a 60 è mezzo secondo avanti) e la Thunderbird 1961 (sei decimi a 50, contro una decappottabile più pesante). La Toronado, che con la trazione davanti in partenza scarica proprio le ruote che spingono, arriva a 30 miglia/h in 3,9 s contro i 3,2 di *Car Life* e i 3,4 di *Motor Trend*, e a 50 ha già recuperato. Nelle prove queste auto hanno una tolleranza dichiarata, `partenza_lenta()`.
- **Camaro, oltre le 80 miglia/h.** Va più forte della prova di *Car and Driver*: 100 miglia/h in 20,0 s contro 23,0. Quell'auto pesava in prova 134 libbre più della nostra.
- **Cougar, velocità massima.** Della quattro marce con il 390 non c'è una prova d'epoca. Simulata a parte com'era la GT automatica di *Car Life* 7/1967 (3.920 libbre in prova, ponte 3,25, cambiate a 4.900 e 4.700 giri), torna da ferma a 100 miglia/h entro quattro decimi, ma tocca le 122 contro le 115 della rivista, che corrispondono al regime di potenza.
- **Thunderbird, sorella automatica.** Da 0 a 60 la simulazione impiega 10,0 s contro gli 11,2 di *Sports Cars Illustrated*, mentre il quarto torna. L'uscita vera è incerta: 80 miglia/h nella tabella della rivista, circa 73 nel suo grafico.
- **Monterey.** Nessuna prova d'epoca con la sovramarcia. La berlina automatica di *Car Life* torna sullo 0–60 (12,8 s contro 13,2), ma a 30 miglia/h la simulazione arriva un secondo prima.
- **Chevelle, velocità massima.** Esce più alta del 15%. Con il ponte 3,55 le 120 miglia/h di *Car Life* cadono sui 5.600 giri, il regime di potenza: sembrano calcolate, non misurate.
- **Falcon, velocità massima.** Esce più alta dell'8% di quella di una cabriolet 170 con cambio non detto. Anche una Falcon 144 Fordomatic del 1960, simulata per confronto, è più svelta di quella vera (0–60 in 18,0 s contro 25,1), mentre la stessa auto con il cambio a mano torna entro il 6%: il Fordomatic vero perdeva più del mio.
- **Mustang, velocità massima.** La fonte dà 110 miglia/h senza dire chi le misurò.
- **Bronco 289.** Nessuna prova d'epoca del V8: i cavalli netti sono quelli dell'opuscolo Ford. Il sei cilindri, simulato a parte, è più svelto delle riviste (dall'8 al 14% sullo 0–60), quindi probabilmente lo è anche questa.
- **Freni del Maggiolino.** Con la forza comune dei tamburi si ferma in 155 piedi da 60 miglia/h, meno dei 186 della 356, che ha la sua misura. È poco credibile: manca una prova d'epoca del Maggiolino.
- **Frenare in curva senza aiuti.** Su una curva di 60 metri al 92% della tenuta, a volante fermo, un quarto di pedale manda in testacoda tredici delle prime cinquantadue auto. La ripartizione dei freni conta poco: la ruota interna dietro è già scarica, si blocca e la coda parte. Al 75% della tenuta nessuna supera i 45 gradi, ma la Bronco, alta e corta, ci va vicino; la 356 arriva a 32, il Maggiolino a 21, tutte le altre stanno sotto gli 8. Conta anche la marcia: in seconda, vicino alla linea rossa, basta chiudere il gas perché la 356 scarti di 18 gradi; in terza sono 1,5. Con gli aiuti, frenando a fondo da 60 miglia/h in una curva leggera, tutte restano sotto gli 11,5 gradi. Misure d'epoca per confrontarle non ne abbiamo.
- **Tenuta in curva e sottosterzo.** Nessuna misura d'epoca trovata: i valori nascono dalle regole comuni sulle gomme.
- **Molle, smorzatori, baricentro e freni** sono in gran parte stime. Le eccezioni sono la Corvette (*Motor Sport*, 1964), in parte la Mustang (*Car Life*, 1965) e, per molle e ripartizione dei freni, le due Chevrolet del 1940 (fascicolo di fabbrica).
