# Studio ICT — Modello H1 High Sweep (Candle Range Theory) con finestra oraria precisa

Appunti scritti il 2 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository. Nota: i commenti sotto il post attribuiscono questo modello a
"ttrades" (altro educatore) come "Fractal Model" / "Candle Range Theory" — lo riporto comunque
perché è quello pubblicato dalla pagina @ict oggetto di studio.

Fonte: instagram.com/ict/p/DeLLv0kkuQI/, titolo vero "The Only Strategy You Need for 2026"
(6 slide), pubblicato il 7 ottobre 2026, letto per intero il 2 dicembre 2026.

## 1. Il modello a 3 passi, interamente sulla candela H1 (oraria)

A differenza di altri post già coperti (multi-timeframe D→4H→1H→15M), questo modello lavora
quasi interamente su due soli piani: la candela **oraria (H1)** come riferimento di struttura, e
il **minuto (M1)** come esecuzione.

1. **Step 1 — Wait for the H1 High Sweep**: si aspetta che il massimo della candela oraria
   precedente ("Previous H1") venga superato dalla candela oraria corrente ("Current H1") — uno
   sweep di liquidità, ma riferito specificamente al massimo/minimo della singola candela H1
   immediatamente precedente, non a uno swing strutturale più ampio.
2. **Step 2 — Know the Right Timeframe & Timing**: si opera solo in una finestra oraria precisa
   (vedi punto 2). Se la candela H1 precedente è chiusa rialzista (bullish), si aspetta che il
   prezzo continui a salire e spazzi il suo massimo, poi si aspetta un'inversione verso il basso:
   questo è il segnale per scendere sul timeframe M1 per la conferma.
3. **Step 3 — Wait for Confirmation & Execute**: sul grafico M1, si applica il modello
   **Accumulation → Manipulation → FVG → Entry** (vedi punto 3).

## 2. Elemento nuovo: finestra oraria di trading precisa

Il post specifica una fascia oraria esatta in cui applicare il modello: **03:05 AM – 09:11 AM
(GMT-4)**. È la prima volta nello studio ICT che compare una finestra temporale con minuti
specifici (non solo "sessione di Londra/New York" genericamente, ma un intervallo preciso al
minuto).

**Perché serve**: `analista_ict.py` non ha oggi un filtro di "finestra oraria operativa precisa
al minuto" — le sessioni sono probabilmente gestite a livello più grossolano (es. sessione
Londra/NY). Questo è un dato puntuale da verificare con i dati storici del broker MT5 prima di
codificarlo come regola, perché un orario così specifico potrebbe essere peculiare al metodo
citato nei commenti (ttrades) più che a un principio ICT generale.

## 3. Elemento nuovo: sequenza M1 "Accumulation → Manipulation → FVG → Entry"

Sul timeframe M1, prima che la nuova candela H1 si apra, si cerca:

1. **Accumulation**: una fase di consolidamento/lateralizzazione sul minuto.
2. **Manipulation**: se la candela H1 precedente era bullish, ci si aspetta una manipolazione
   verso l'alto (falso movimento) seguita da un'inversione verso il basso che crea un Fair Value
   Gap ribassista.
3. **FVG**: quando il prezzo ritorna a toccare quell'FVG sul M1, quella zona diventa la zona di
   ingresso short.
4. **Entry**: ingresso nella zona dell'FVG M1.

**Perché serve**: questa sequenza a 4 fasi (Accumulation-Manipulation-FVG-Entry, nota altrove
come schema "AMD" già visto in `amdx-model-quattro-fasi.md` e `amd-crt-tre-fasi.md`) è
concettualmente già nota al progetto, ma qui è applicata specificamente al rapporto H1→M1 con
un innesco preciso (sweep del massimo/minimo della candela H1 precedente) invece che a swing
strutturali più ampi. Nessun rilevatore nuovo necessario, ma la combinazione "sweep della singola
candela H1 precedente + AMD su M1" non è ancora stata codificata come modello a sé.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Valutare, solo dopo aver verificato su dati storici reali se la finestra "03:05-09:11 GMT-4" ha
senso per il mercato analizzato dal progetto (probabilmente legata a sessioni specifiche
dell'autore originale, non necessariamente valida per tutti gli strumenti), una funzione
`h1_high_low_sweep(serie_m1, serie_h1)` che verifichi lo sweep del massimo/minimo della candela
H1 immediatamente precedente (non di uno swing strutturale) e poi applichi la sequenza AMD già
nota sul timeframe M1 per la conferma — distinto dai modelli AMD multi-timeframe più ampi già
documentati.
