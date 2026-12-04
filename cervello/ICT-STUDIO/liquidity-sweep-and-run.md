# Studio ICT — Liquidity Sweep and Run

Appunti scritti il 4 dicembre 2026, con parole mie, dopo aver letto il post Instagram pubblico
**@ict** (ID `DWBwz12klzt`, 18 marzo 2026, titolo "ICT Liquidity Sweep and Run!") tramite fetch
testuale. **Non sono copie di caption o immagini**. Le slide non erano leggibili dal fetch testuale;
nota basata su titolo/caption e coerenza con il modello di liquidità già studiato.

## Fonte
- ID: `DWBwz12klzt`
- Data: 18 marzo 2026
- Titolo: "ICT Liquidity Sweep and Run!"
- URL: https://www.instagram.com/p/DWBwz12klzt/

## Concetto
"Sweep and run" descrive il caso in cui il prezzo prende la liquidità su un lato (sweep) e poi
continua con decisione nella direzione del movimento (run), invece di invertire subito. È il caso
opposto al "sweep e reversal": qui la presa di liquidità alimenta la continuazione.

## Regole operative
1. Identifica il pool di liquidità (equal highs/lows, old high/low, stop ovvi).
2. Osserva lo sweep: rottura del livello con presa stop.
3. Distingui continuazione vs reversal:
   - **Run/continuazione**: dopo lo sweep il prezzo chiude e si mantiene oltre il livello, con displacement nella stessa direzione dello sweep.
   - **Reversal (non questo caso)**: dopo lo sweep il prezzo rientra rapidamente e sposta in direzione opposta.
4. Ingresso in continuazione: su retest/FVG nella direzione del run, non contro lo sweep.
5. Invalida se il prezzo rientra dentro il range pre-sweep.

## Invalidazione
- Rientro rapido sotto/sopra il livello spazzato (diventa potenziale reversal/Turtle Soup).
- Mancanza di chiusure oltre il livello (solo stoppino = sweep senza run).
- Sweep contro bias HTF senza struttura di continuazione.

## Timeframe / sessione
- Non specificati nel testo estratto. Applicabile multi-TF; conferma su M5/M15 dopo sweep su H1/H4.
- Più frequente in finestre ad alta liquidità.

## Cosa misurare
- % di sweep che continuano (run) vs che invertono (reversal), per sessione e per tipo di livello.
- Distanza media del run dopo sweep (in ATR).
- Filtro: chiusura corpo oltre livello vs solo wick.

## Collegamento moduli esistenti
- `liquidity-traps-e-daily-bias.md` (distinzione trappola/reversal).
- `fakeout-candle-body-close.md` (chiusura corpo come filtro).
- `fake-reversals-liquidity-trap-conferme.md` (lato opposto: quando NON è run).
- `mappa-liquidita-pdh-pdl-sessioni.md` / `tipi-liquidita-trendline.md` (dove stanno i pool).
- `analista_ict.py`: classificatore post-sweep (continuation vs reversal) basato su close+displacement.

## Limiti
- Slide non leggibili; il post potrebbe contenere esempi specifici non estratti.
- Concetto semplice ma facilmente confuso col reversal: richiede regola di conferma (close/displacement) misurabile.
- Da non usare come segnale isolato.
