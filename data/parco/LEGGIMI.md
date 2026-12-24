# Il parco auto progettato

Un file per epoca, una voce `[[auto]]` per modello. È materiale di progetto: il gioco non lo legge. Le auto che si guidano già hanno la loro scheda in `data/auto/`, e fa fede quella. Da ogni voce nascono la scheda tecnica (`data/auto/`), la carrozzeria (`data/modelli/`), l'officina (`data/officina/`), un rivale (`data/piloti.toml`) e un'impresa (`data/obiettivi.toml`). Il disegno d'insieme è in [docs/03_PARCO_AUTO.md](../../docs/03_PARCO_AUTO.md), le stesse voci impaginate sono in [docs/schede](../../docs/schede).

Dopo una modifica:

```bash
python3 tools/stile/parco.py
```

controlla tutto e riscrive le pagine. Con `--controlla` si ferma al controllo.

| Tabella | Che cosa contiene |
|---|---|
| `[[auto]]` | `id`, `nome`, `anno`, `allestimento` (uno solo e preciso), `classe`, `carattere`; `dos` se viene da Street Rod I o II, con pilota e prezzo dell'annuncio |
| `[auto.motore]` | famiglia, schema, cilindrata in cc, potenza e coppia **lorde** come pubblicate allora, alimentazione |
| `[auto.trasmissione]` | tipo, rapporti, ponte, trazione |
| `[auto.misure]` | in libbre e pollici, com'erano scritte; gomme, freni, sospensioni |
| `[auto.prove]` | solo se c'è una prova d'epoca di quell'allestimento o di uno molto vicino, e chi l'ha fatta |
| `[auto.mercato]` | prezzo da nuova, usato nel 1969 da scassata a perfetta, rarità da 1 (ovunque) a 5 (una ogni tanto), dove si trova |
| `[auto.officina]` | motori e trapianti, pezzi, ricambi che si consumano, tarature: tutto esistito entro il 1969 e adatto a quell'auto |
| `[auto.stile]` | colori di listino, personalizzazioni, interni |
| `[[auto.difetti]]` | che cosa si rompe su quel modello, da che cosa se ne accorge chi guarda, quanto costa |
| `[auto.rivale]` | chi guida quell'auto, che sfida propone, come parla. Nessuna persona reale |
| `[auto.impresa]` | l'obiettivo legato a quel modello |
| `[auto.fonti]` | grado dei dati tecnici, collegamenti, dubbi |

**Gradi.** A: documento o prova d'epoca letti direttamente. B: fonte secondaria. C: stima o memoria. Un numero che non si è trovato manca: non c'è uno zero al suo posto.
