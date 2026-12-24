# L'usato

Un file per auto, `data/usato/<id>.toml`, con lo stesso `id` della scheda tecnica. Dice quanto vale quel modello nel 1969, chi lo vende, che cosa gli si rompe e quali stranezze invece sono normali.

La regola del gioco: durante la visita si leggono **segni**, non diagnosi. Alcuni sono difetti, altri no, e nessuna icona dice quali. Chi conosce il modello compra bene.

```toml
versione = 1
fascia = [150, 700]                 # dollari del 1969, di serie: da scassata a perfetta
rarita = 1                          # da 1, ogni settimana, a 5, una volta in una stagione
km = [90000, 190000]                # quanta strada può avere fatto

[[difetto]]
id = "bronzine"
nome = "BRONZINE DI BIELLA"
zona = "prova"
segno = "Dopo una tirata, in rilascio, un battito sordo che va a tempo con i giri."
testo = "Il 216 lubrifica le bielle a cucchiaio: chi lo tira le consuma. Si rifanno a mano, una per una."
costo = 80
cambia = ["motore.potenza_hp * 0.93", "motore.massimo_giri * 0.92"]

[[normale]]
zona = "cofano"
segno = "La lancetta dell'olio si ferma a quindici libbre e non sale più."
testo = "È la pressione giusta per un 216. Se ne segna trenta, guarda il manometro, non il motore."

[[annuncio]]
chi = "vedova"
testo = "CHEVROLET '49, due porte. Era di mio marito. Sempre in garage, solo la domenica. Prezzo onesto."
stato = [0.55, 0.85]
storia = "Un proprietario solo. Lui la lavava il sabato, lei l'ha messa in vendita un lunedì."
```

## `[[difetto]]`: da sei a otto

- `zona`: dove si scopre. `fuori`, `cofano`, `sotto`, `dentro`, `prova` (accendere, ascoltare e fare due isolati). I difetti di un'auto coprono almeno quattro zone.
- `segno`: quello che si vede, si sente o si tocca. **Mai la diagnosi, mai la parola del `nome`**. Una frase, al massimo 118 caratteri.
- `testo`: la spiegazione, quando il difetto è venuto fuori. Una o due frasi, al massimo 130 caratteri.
- `nome`: in maiuscolo, al massimo 24 caratteri.
- `costo`: dollari per ripararlo in officina.
- `cambia`: come pesa sulla scheda finché non lo si ripara, con la grammatica dei [ricambi](../officina/FORMATO.md): solo `*`, `+` e `-`. Può mancare se il guaio è della carrozzeria o del portafoglio, ma almeno quattro difetti devono sentirsi guidando.
- `attrezzo`: se a occhio nudo non si vede. `torcia`, `calamita` (stucco sotto la vernice) o `compressimetro`. Al massimo due difetti per auto.

## `[[normale]]`: da sei a otto

Una stranezza vera di quel modello, che a chi non lo conosce sembra un guasto. Stesse zone e stesse misure; `testo` spiega perché va bene così. **Ogni zona ha almeno una stranezza**: se no, dove ci sono solo difetti, si indovina.

Il segno di un difetto e quello di una stranezza devono essere scritti con lo stesso tono: dal testo non si deve capire quale dei due è.

## `[[annuncio]]`: da quattro a sei

- `chi`: chi vende, fra quelli di `data/venditori.toml`: `vedova`, `piazzista`, `aviere`, `contadino`, `studente`, `meccanico`, `demolitore`, `padre`, `concessionaria`, `smanettone`, `dottore`, `maestra`. Mai due annunci della stessa auto con lo stesso venditore.
- `testo`: l'annuncio com'è stampato, al massimo 150 caratteri. Asciutto e a modo suo: chi vende dice quello che gli conviene.
- `stato = [da, a]`: quanto è messa bene, da 0 (scassata) a 1 (perfetta).
- `storia`: quello che c'è scritto nel passaporto dell'auto, al massimo 130 caratteri.
- `colore`, `pezzi`, `stile`: facoltativi, con i nomi del catalogo di quell'auto. Un annuncio con i `pezzi` è un'auto già elaborata.
- `prezzo`: facoltativo, per un esemplare speciale. Le auto di Street Rod I e II ne hanno uno al prezzo dell'annuncio DOS, con i pezzi che lo spiegano. **Il testo è nostro, mai quello del gioco DOS.**

## `comuni.toml`

Difetti e stranezze che possono capitare a qualunque auto usata, con le stesse voci: il contachilometri tornato indietro, le gomme rigenerate, la marmitta tappata con la pasta.

I prezzi sono di grado B e C, come nel [progetto del parco](../parco/LEGGIMI.md). Difetti e stranezze vengono da manuali, prove e conoscenza generale del modello: grado C, salvo dove il file dice altro.
