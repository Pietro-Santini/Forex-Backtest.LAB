# Studio ICT — La mappa della liquidità (daily/weekly/monthly/sessione/equal/candela)

Appunti originali (parole mie), letti il 1 dicembre 2026 dal post "How to Find Liquidity"
(9 slide, pubblicato 3 novembre 2026) della pagina Instagram pubblica **@ict** ("Inner Circle
Trader" — didattica, non il trader originale ICT). Nessuna immagine salvata, nessun caption
copiato.

Fonte: instagram.com/ict/p/DfQtITZElad/, letto per intero il 1 dicembre 2026.

## 1. La mappa completa della liquidità, per timeframe

Il post elenca sei livelli di liquidità, ciascuno legato a un riferimento temporale preciso:

| Tipo di liquidità | Riferimento |
|---|---|
| Daily Liquidity | Previous Day High & Low (PDH/PDL) |
| Weekly Liquidity | Previous Week High & Low |
| Monthly Liquidity | Monthly High & Low |
| Session Liquidity | Session High & Low (Asia, London, New York) |
| Equal-Level Liquidity | Equal Highs & Lows |
| Candle Liquidity | Candle High & Low (vedi punto 2) |

- **PDH (Previous Day High)** = potenziale Buy-Side Liquidity; **PDL (Previous Day Low)** =
  potenziale Sell-Side Liquidity. Il post invita ad aspettare che il prezzo interagisca con questi
  livelli prima di valutare la mossa successiva.
- **Session Liquidity**: ogni sessione (Asia, Londra, New York) stabilisce il proprio massimo e
  minimo, che diventano bersagli di liquidità per la sessione successiva — stesso principio già
  visto nel ciclo AMD (`sessioni-amd-market-bias.md`), qui esteso esplicitamente a tutte e tre le
  sessioni invece che alla sola Asia→Londra.
- **Equal Highs & Lows**: quando il prezzo forma massimi o minimi ripetuti sullo stesso livello,
  gli ordini in attesa possono accumularsi vicino — Equal Highs = Buy-Side Liquidity, Equal Lows =
  Sell-Side Liquidity (coerente con `liquidity-premium-discount.md`).

## 2. Candle Liquidity: il modello di sweep a due candele (H4)

Concetto non visto altrove nello studio finora: un micro-sweep di liquidità puo avvenire anche
tra **due sole candele consecutive**, non solo tra swing più ampi:

- Quando la candela C2 **spazza il minimo della candela C1** (supera verso il basso il minimo di
  C1) e poi **chiude di nuovo dentro il range di C1** (sopra il minimo di C1), si crea un
  potenziale setup di liquidity sweep in miniatura.
- Il post lo chiama esplicitamente "H4 Sweep Model" — suggerendo che il pattern sia osservato in
  particolare su timeframe H4, anche se la logica (sweep del minimo/massimo della candela
  precedente + rientro nel range) è generica e scalabile ad altri timeframe.

## Perché serve — confronto con `analista_ict.py`

- `analista_ict.py` ha già `prev_day_high_low()` — coerente con PDH/PDL qui descritti — e
  `session_high_low()` per le sessioni (oggi configurata di default solo per la sessione Asia,
  01:00-06:00 UTC). Questo post conferma che il modello di riferimento ICT include **tre**
  sessioni (Asia, Londra, New York), non solo l'Asia: un'estensione naturale sarebbe calcolare
  `session_high_low()` anche per le finestre di Londra e New York, non solo Asia.
- **Non esiste** oggi un rilevatore per la weekly/monthly liquidity (massimi/minimi della
  settimana o del mese precedente) — `prev_day_high_low()` copre solo il giorno.
- **Non esiste** oggi un rilevatore per la "Candle Liquidity" a due candele (il micro-sweep C1/C2
  descritto sopra): è un pattern più fine di quanto calcoli `liquidity_sweep()`, che lavora sui
  livelli equal/swing, non su coppie di candele consecutive.

## Idea per il motore ICT (non ancora implementata)

1. Generalizzare `prev_day_high_low()` in una funzione che accetti un periodo arbitrario
   (giorno/settimana/mese) per coprire anche Weekly e Monthly Liquidity.
2. Estendere `session_high_low()` per calcolare anche le finestre di Londra e New York (non solo
   Asia), così da avere i tre livelli di sessione descritti qui.
3. Un piccolo `candle_liquidity_sweep()` a due candele: per ogni coppia (C1, C2) consecutiva,
   verifica se C2.low < C1.low e C2.close > C1.low (sweep ribassista rientrato) o il simmetrico
   rialzista — da usare come filtro di conferma più fine prima di un ingresso su timeframe bassi.

## Collegamento con gli altri appunti di questo blocco

Questo post è il più "enciclopedico" sulla liquidità letto finora in questo blocco: completa la
mappa già vista in `liquidity-premium-discount.md` (swing/range/equal/IRL) aggiungendo la
dimensione **temporale** esplicita (giorno/settimana/mese/sessione) e il dettaglio più fine della
singola coppia di candele.
