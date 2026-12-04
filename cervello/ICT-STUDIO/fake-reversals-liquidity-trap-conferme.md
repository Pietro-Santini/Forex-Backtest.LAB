# Studio ICT — Falsi reversal: trappola di liquidità, struttura debole e mancanza di displacement

Appunti scritti il 4 dicembre 2026, con parole mie, dopo aver letto il post Instagram pubblico
**@ict** (ID `DWoYrqjEtR-`, 2 aprile 2026, titolo "ICT Spot fake reversals") tramite fetch testuale.
**Non sono copie del caption né delle immagini**: è una riformulazione operativa del concetto
espresso nel post. Le slide/immagini non erano leggibili dal fetch testuale, quindi il contenuto
deriva dal titolo/caption e va trattato come parziale.

## Fonte
- ID: `DWoYrqjEtR-`
- Data: 2 aprile 2026
- Titolo: "ICT Spot fake reversals"
- URL: https://www.instagram.com/p/DWoYrqjEtR-/

## Concetto
Un'inversione apparente va trattata con sospetto quando nasce da una presa di liquidità ma non
mostra le prove strutturali di un vero cambio di direzione. Il post distingue il "reversal vero"
dal "reversal-trappola" usando tre controlli: contesto di liquidità, qualità dello shift di
struttura e presenza/assenza di displacement reale.

## Regole operative (checklist)
1. **Trappola di liquidità**: il movimento che sembra inversione parte da una spazzata di stop
   (sopra un massimo o sotto un minimo evidente). Senza questo contesto, il segnale è più fragile.
2. **Shift di struttura debole**: se la rottura che dovrebbe confermare l'inversione è poco netta,
   lenta o torna subito dentro il range precedente, lo shift è sospetto.
3. **Displacement assente**: un reversal credibile dovrebbe mostrare spostamento deciso (candele
   direzionali, gap/FVG o rottura con distanza). Se il prezzo "gira" ma non si allontana con
   energia, è più probabile una finta.
4. **Conferma minima**: trattare il setup come valido solo quando sweep + shift + displacement sono
   coerenti nella stessa direzione.

## Invalidazione
- Dopo lo sweep il prezzo non produce displacement nella direzione attesa.
- La rottura di struttura viene riassorbita rapidamente (ritorno oltre il punto di rottura).
- Lo "shift" avviene in mezzo a rumore/range senza presa di liquidità chiara.

## Timeframe / sessione
- Non specificati nel testo disponibile. Per coerenza con il resto del materiale ICT, applicare
  su TF di contesto (H1/H4/Daily) e conferma su TF di esecuzione (M5/M15), e preferire finestre
  di liquidità (Londra/NY) dove i falsi breakout sono più frequenti.

## Cosa misurare (per backtest/analista)
- % di setup "sweep + shift" che falliscono quando manca displacement (FVG o range impulsivo).
- Ampiezza del displacement (in ATR o tick) come soglia minima.
- Tempo di riassorbimento: quante candele impiega il prezzo a rientrare nel range dopo lo shift.
- Tasso di fakeout per sessione (Asia/Londra/NY) e per tipo di liquidità (equal highs/lows, swing).

## Collegamento moduli esistenti
- `liquidity-traps-e-daily-bias.md` (trappole di liquidità e bias).
- `fakeout-candle-body-close.md` (fakeout/chiusura corpo).
- `mss-valido-quattro-criteri.md` (criteri di validità MSS/shift).
- `order-block-choch-entry-model.md` / `modelli-multi-timeframe-cisd-reversal-entry.md` (sweep → shift → ingresso).
- Possibile integrazione in `analista_ict.py`: filtro "displacement_required" dopo `liquidity_sweep()` + shift.

## Limiti
- Nota basata su caption/titolo; le slide originali non sono state analizzate (contenuto visivo).
- Nessuna soglia numerica (dimensione displacement, numero candele) fornita nel testo disponibile.
- Non è una regola stand-alone: va combinata con contesto HTF e gestione rischio.
