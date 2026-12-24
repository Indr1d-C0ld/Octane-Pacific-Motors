# Preset dei comandi

Un file per ogni tipo di pad, `data/comandi/<id>.toml`. Il gioco lo riconosce da solo dal numero del produttore e del prodotto (`vid:pid`, in esadecimale minuscolo). Chi gioca può esportare il suo dalla schermata **COMANDI**: finisce in `~/.local/share/octane/comandi/`, con lo stesso formato. Per usare il preset di un altro basta mettere il suo file in quella cartella.

| Campo | Che cosa dice |
|---|---|
| `nome`, `breve` | come si legge a schermo; `breve` al massimo otto lettere |
| `foggia` | quale disegno mostrare: `muta`, `xbox360`, `xboxone`, `dualshock3`, `dualshock4`, `dualsense`, `switchpro`, `stadia`, `ottobitdo`, `logitech`, `numerato`, `generico`, `volante` |
| `nota` | una riga per chi lo sceglie |
| `riconosce` | elenco di `vid:pid` |
| `mappa` | facoltativa: i tasti nella lingua di SDL, solo per i pad che SDL non conosce |
| `[etichette]` | che cosa c'è scritto su ogni controllo |
| `[regole]` | come si sentono le leve; i campi che mancano prendono il valore comune |
| `[azioni]` | solo le azioni che cambiano rispetto alla disposizione di serie; fino a due controlli ciascuna |

**I controlli** si chiamano per posizione, non per la lettera stampata: `a` è il tasto in basso, `b` a destra, `x` a sinistra, `y` in alto. Poi `lb` `rb` `lt` `rt` `back` `start` `home` `ls` `rs` (le levette premute), `su` `giu` `sinistra` `destra` (la croce), `lx_meno` `lx_piu` `ly_meno` `ly_piu` `rx_meno` `rx_piu` `ry_meno` `ry_piu` (le levette mosse), `toccato` (il tappetino), `extra`, `p1`–`p4` (le palette dietro).

**Le regole**: `zona_sinistra` `zona_destra` `fondo_levette` `curva_sterzo` `sterzo_massimo` `dolcezza` `zona_grilletti` `fondo_grilletti` `curva_gas` `curva_freno` `pedali_s` `frizione_s` `vibra` `vibra_motore` `vibra_gomme` `vibra_urti`. Che cosa fa ognuna è scritto nella schermata COMANDI, pagina REGOLAZIONI.

Le zone morte e le curve sono stime (grado C), tranne le zone dell'Xbox 360, vicine a quelle che Microsoft consigliava a chi programmava. Gli identificativi vengono dal database di SDL 3.2.10, tranne quelli del Muta (dalla pagina citata nel suo file) e dei volanti (a memoria). Una prova automatica usa un Muta virtuale. Nessun preset è stato ancora provato con il pad vero.
