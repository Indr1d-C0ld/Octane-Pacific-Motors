# Il catalogo dell'officina

Un file per auto, `data/officina/<id>.toml`, con lo stesso `id` della scheda tecnica. Dice quali pezzi si possono montare e **quali numeri della scheda cambiano**. Il nucleo simula l'auto che ne esce: non ci sono bonus fuori dalla fisica.

## Come è scritto

```toml
motore = "ford_289"                 # il disegno in sezione: data/sprite/officina/motore_<nome>, da tools/stile/officina_pezzi.py
scoppi = "DSDDSDSS"                 # la bancata di ogni scoppio, nell'ordine d'accensione: D destra, S sinistra

[[pezzo]]
id = "scarico"
nome = "SCARICO"                    # facoltativo: per scrivere un altro nome a schermo
scelte = [
  { nome = "SINGOLO DI SERIE", testo = "…" },
  { nome = "COLLETTORI TUBOLARI", prezzo = 190, testo = "…", figura = 2, cambia = ["motore.resa * 1.09", "telaio.massa_kg - 14"] },
]
```

- `id`: `aspirazione`, `testate`, `camme`, `scarico`, `radiatore`, `frizione`, `cambio`, `ponte`, `differenziale`, `gomme`, `freni`, `assetto`, `peso`.
- La **prima scelta** è quella di serie: senza prezzo e senza modifiche.
- `scoppi`: decide il timbro del motore. Un V8 americano borbotta perché due scoppi di fila finiscono ogni tanto nella stessa bancata.
- `figura`: quale disegno va sul motore del banco prova (0, 1 o 2), per aspirazione e scarico. L'aspirazione ha anche il 3, l'iniezione Rochester della Corvette. Un sei cilindri in linea ha un solo scarico.
- `ribasso = [davanti, dietro]`: millimetri di cui scende la cassa. Si vede nel garage e in strada.
- `cambia`: `campo segno valore`. Il campo è quello della [scheda](../auto/FORMATO.md), con le sue unità. `=` imposta, `*` moltiplica, `+` e `-` aggiungono e tolgono. Prima si applicano i valori impostati, poi il resto: l'ordine dei pezzi non conta.

I regimi di cambiata fissati nella scheda di un automatico salgono insieme al regime di potenza: chi prepara il motore regola anche il cambio.

Un campo sconosciuto ferma il programma con il nome del file e del pezzo.

## Da dove vengono i numeri

**Quasi tutto è di grado C.** Rapporti di cambi e ponti, compressioni e sigle sono a memoria. Guadagni di potenza, pesi e prezzi sono stime, con i prezzi vicini a quelli di `gioco/`. Vanno confrontati con cataloghi d'epoca.

Due convenzioni:

- **Scarico** agisce su `motore.resa`, cioè su quanta della potenza pubblicata arriva davvero al volano.
- **Guarnizioni metalliche**: il nucleo non distingue i materiali, quindi reggono più calore perché pesano di più (`massa` × 1,5).

## Che effetto fanno

Misurato dal nucleo con le stesse prove delle riviste, il 23/12/2026. Mustang Fastback 1965:

| Pezzi | 0–100 km/h (s) | 402 m (s) | uscita (km/h) |
|---|---|---|---|
| di serie, ponte 3,00 | 8,5 | 16,0 | 144 |
| ponte 3,50 | 9,2 | 16,3 | 142 |
| camme da corsa | 8,0 | 15,4 | 151 |
| camme da corsa, ponte 3,50 | 8,1 | 15,6 | 152 |
| camme da corsa, semislick | 7,2 | 14,9 | 152 |
| camme da corsa, semislick, ponte 3,50 | 6,9 | 14,7 | 153 |
| camme da corsa, semislick, ponte 3,89 | 7,1 | 14,9 | 150 |

Il ponte corto da solo peggiora i tempi, perché le gomme di serie slittano già e si cambia una volta di più. Con un motore che gira alto e gomme che tengono diventa la scelta migliore. Nessuno ha scritto questa regola: viene dalla fisica.

Cinque frenate di fila da 160 km/h, con venti secondi di pausa. Spazio della quinta:

| | Tamburi di serie | Guarnizioni metalliche | Dischi davanti |
|---|---|---|---|
| Mustang | 155 m | 147 m | 122 m |
| Daytona | 148 m | 134 m | 113 m |

**Senza effetto sul cronometro**, e il testo del pezzo lo dice: differenziale autobloccante sul dritto, passaggi secchi dell'automatico della Daytona. Quelli dell'Imperial tolgono 0,15 s sui 402 metri, perché il pezzo riduce anche gli slittamenti.
