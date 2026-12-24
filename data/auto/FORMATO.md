# Schede delle auto

Un file per auto, `data/auto/<id>.toml`, con `id` nella forma `marca_modello_anno`. Tutto quello che distingue un'auto dalle altre sta qui: nel codice non ci sono eccezioni per modello. Il lettore è `engine/nucleo/src/scheda.cpp`: rifiuta campi sconosciuti, mancanti o fuori limite e dice file, sezione e campo.

## Regole

1. **Ogni valore ha una fonte e un grado.** In `[fonti]` ogni sezione ha una riga che comincia con `A`, `B` o `C`:
   - `A`: documento o prova dell'epoca, letti direttamente;
   - `B`: fonte secondaria, oppure un dato d'epoca citato da altri;
   - `C`: stima, dato a memoria o valore tarato. Va scritto quale dei tre.

   Un campo con una fonte diversa dal resto della sezione ha la sua riga: `"telaio.massa_kg" = "B …"`.
2. **Le prove non si aggiustano.** `[prove]` riporta quello che le riviste misurarono. Se le fonti non concordano si scrive l'intervallo `[minimo, massimo]`.
3. **Una taratura si dichiara, e la prova usata per tarare non conta come verifica.** L'unico campo da tarare è `resa`, e solo sulla velocità d'uscita del quarto di miglio.
4. **Le regole comuni restano comuni.** Se manca il dato si usa il valore della tabella qui sotto, non uno scelto perché il tempo torni.

## Campi

| Sezione | Campi |
|---|---|
| `[auto]` | `nome`, `marca`, `allestimento`, `anno`, `indice` (posto nel catalogo dei 60) |
| `[motore]` | `sigla`, `cilindrata_cc`, `cilindri`, `compressione`, `potenza_hp`, `potenza_giri`, `coppia_lbft`, `coppia_giri` (lordi, come pubblicati), `resa` (dal lordo al volano con gli accessori), `inerzia_kgm2`, `minimo_giri`, `massimo_giri`; se qualcosa soffia nel motore: `soffio` (`turbo`, `centrifugo`), `sovrapressione_bar` a tutto gas e, solo per il turbo, `soffio_giri` (sotto non spinge) e `ritardo_soffio_s` |
| `[trasmissione]` | `tipo` (`manuale`, `automatico`), `rapporti`, `retromarcia`, `ponte`, `rendimento`, `tempo_cambiata_s`; manuale: `frizione_nm`; automatico: `stallo_giri`, `moltiplicazione`, `cambiate_giri` (facoltativo, a tutto gas); `trazione` (`posteriore` se manca, `anteriore`, `integrale`), con l'integrale anche `ridotte` (rapporto del riduttore, 1 se non c'è); `autobloccante`, `precarico_nm`, `rampa` (facoltativi) |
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
- **Compressore centrifugo.** Legato ai giri dalla cinghia: nessun ritardo, e pressione che va con il loro quadrato.
- **Giunto idraulico** (Hydra-Matic): è un automatico con `moltiplicazione = 1`.
- **Raffreddamento ad aria.** `stato().liquidi.acqua` diventa la temperatura delle teste. L'aria la fa la ventola, quindi contano i giri più della velocità, e anche l'olio si raffredda lì.

Sono stime (grado C): forma del ritardo del turbo, miscela consumata (un litro ogni dieci di benzina, quando spinge), effetto della campanatura sulle gomme, scambi di calore ad aria.

Le prove usano otto auto campione in `engine/test/campioni/`. **Non sono schede del gioco**: hanno i dati tecnici del piano del parco e il resto stimato, e servono a controllare la fisica prima che arrivino le auto vere.

| Campione | Che cosa prova | 0–60 (s) | epoca | uscita (mph) | epoca | massima (mph) | epoca |
|---|---|---|---|---|---|---|---|
| Volkswagen Beetle 1963 | motore dietro, semiassi oscillanti, aria | 27,7 | – | 57 | – | 74 | 72 |
| Mini Cooper S 1965 | trazione anteriore | 10,6 | 9,8 | 77 | – | 101 | 100 |
| Oldsmobile Toronado 1966 | trazione anteriore, automatico | 7,5 | 7,5–9,1 | 93 | 93 | 130 | – |
| Ford Bronco 1966 | integrale e ridotte | 10,1 | – | 75 | – | 103 | – |
| Oldsmobile Jetfire 1962 | turbo con miscela | 9,0 | 9,0 | 86 | – | 109 | 110 |
| Chevrolet Corvair Corsa 1965 | turbo, motore dietro, aria | 10,2 | 10,2–10,9 | 79 | 79 (tarata) | 109 | 114 |
| Studebaker Avanti R2 1963 | compressore centrifugo | 8,6 | 7,3 | 93 | 88 | 106 | – |
| Oldsmobile 88 1949 | giunto idraulico, quattro marce | 12,9 | 12,0–13,0 | 72 | – | 95 | 97 |

Non tornano l'Avanti (0–60 più lento del 18% e uscita più veloce del 6%: sbagliano in due sensi, e la sola potenza non basta a spiegarlo) e i quarti di miglio di Toronado, Corvair e 88, che la simulazione fa più svelti del 4–6%.

## Valori comuni quando manca il dato (grado C)

| Campo | Anni Trenta | Anni Sessanta |
|---|---|---|
| `resa` | 0,90 | 0,80; 0,65 su un'auto di lusso piena di accessori (ricavata dall'Imperial) |
| `aderenza` / `quota_laterale` | 0,70 / 0,88 | tele incrociate 0,85 / 0,87; sportive 0,92 / 0,88; cinturate serie 70 0,95 / 0,87 |
| `rotolamento` | 0,014 | 0,0125 |
| area frontale | 0,70 × larghezza × altezza | 0,81 × larghezza × altezza |
| `ripartizione_ant` dei freni | 0,50 | 0,60 |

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

Aggiornato al 24/12/2026, dodici schede.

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

Tempi parziali, in secondi da fermo:

| miglia/h | 30 | 40 | 50 | 60 | 70 | 80 | 90 | 100 |
|---|---|---|---|---|---|---|---|---|
| Corvette, *Motor Sport* 1964 | 2,5 | 3,5 | 4,6 | 6,0 | 7,9 | 9,7 | 12,2 | 14,3 |
| Corvette, simulazione | 2,8 | 3,7 | 4,7 | 5,8 | 7,7 | 9,4 | 11,8 | 14,3 |
| Imperial, *Car Life* 1961 | 4,0 | 5,6 | 7,5 | 10,0 | 12,5 | 16,6 | 22,7 | 35,0 |
| Imperial, simulazione | 4,2 | 5,8 | 7,5 | 10,3 | 13,4 | 17,0 | 22,6 | 29,8 |

Gli intervalli della Mustang e della Daytona comprendono prove di auto sorelle (Mustang da 210 e 271 CV, Charger R/T), perché non ho trovato una prova completa dell'auto esatta.

**Tarati:** la `resa` dell'Imperial e quella del Charger 1966 sulla velocità d'uscita di *Car Life*, quella dell'Impala sull'uscita di una Impala 1961 con lo stesso motore, il Cx della Ford sulla velocità massima. Per queste voci lo scarto non è una verifica.

**Non torna, e resta scritto:**
- **Ford 1932, 0–60.** *The Motor* dà 16,8 s, letto in un riassunto; la simulazione ne impiega molti di più. Con 65 CV e circa 1.275 kg in prova quel tempo non sembra possibile, e una roadster provata da *V-8 Times*, più leggera, impiegava 23 s da 10 a 60 miglia/h. Serve la prova originale.
- **Charger 1966, velocità massima.** Esce più alta del 7% di quella pubblicata.
- **Mustang, velocità massima.** La fonte dà 110 miglia/h senza dire chi le misurò.
- **Tenuta in curva e sottosterzo.** Nessuna misura d'epoca trovata: i valori nascono dalle regole comuni sulle gomme.
- **Molle, smorzatori, baricentro e freni** sono in gran parte stime. Le eccezioni sono la Corvette (*Motor Sport*, 1964) e in parte la Mustang (*Car Life*, 1965).
