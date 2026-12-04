# Studio ICT — Killzones: finestre orarie ad alta probabilità

Appunti scritti il 4 dicembre 2026, con parole mie, dopo aver letto i post Instagram pubblici
**@ict** (ID `DWjPEOgEsMu`, 31 marzo 2026, "ICT Killzones"; ID `DV_L7sNiofI`, 17 marzo 2026,
"ICT Kill Zones") tramite fetch testuale. **Non sono copie di caption o immagini**: sintesi
operativa del concetto. Le slide con gli orari/grafici non erano leggibili dal fetch testuale.

## Fonte
- ID: `DWjPEOgEsMu` — Data: 31 marzo 2026 — Titolo: "ICT Killzones"
- ID: `DV_L7sNiofI` — Data: 17 marzo 2026 — Titolo: "ICT Kill Zones" (stesso tema, post distinto)
- URL: https://www.instagram.com/p/DWjPEOgEsMu/ , https://www.instagram.com/p/DV_L7sNiofI/

## Concetto
Le "killzones" sono finestre temporali in cui il mercato tende a mostrare più volatilità e
movimenti direzionali più puliti, perché in quelle ore si concentra la liquidità (aperture/overlap
di sessioni). L'idea operativa: invece di cercare setup tutto il giorno, concentrare l'analisi
nelle finestre dove sweep e displacement hanno più probabilità di essere significativi.

## Regole operative
1. Definire in anticipo le finestre orarie (timezone coerente, es. New York time come da prassi ICT).
2. Fuori killzone: solo marcatura di livelli/liquidità; evitare ingressi impulsivi.
3. Dentro killzone: cercare la sequenza liquidità presa → displacement/FVG o shift → ingresso sul POI.
4. Allineare la killzone con il bias di timeframe superiore (daily/H4) per filtrare i trade.

## Invalidazione / quando non usare
- Giorni a bassa liquidità (festività/chiusure parziali) o news ad alto impatto che distorcono la finestra.
- Se non c'è presa di liquidità né displacement nella finestra, nessun trade (la finestra non è un segnale).
- Timezone errata = killzone errata (errore operativo comune).

## Timeframe / sessione
- Concetto intraday. Esecuzione tipica su M1/M5/M15; contesto su H1/H4.
- Le killzones classiche ICT (da confermare sulle slide non leggibili) includono finestre di Londra e New York; il post non espone gli orari nel testo estratto.

## Cosa misurare
- Distribuzione dei rendimenti/volatilità per finestra oraria (quali ore producono i move migliori).
- Hit-rate dei setup presi dentro vs fuori killzone.
- Slippage/spread per finestra (costo reale).

## Collegamento moduli esistenti
- `london-open-model-killzone.md` (killzone Londra specifica).
- `silver-bullet-finestre-orarie.md` (finestre orarie Silver Bullet).
- `sessioni-amd-market-bias.md` / `asian-range-strategy.md` (contesto sessione).
- `analista_ict.py`: utile una funzione di filtro orario riusabile (time-window mask) prima di `liquidity_sweep()`/`fvg_detector()`.

## Limiti
- I due post danno il concetto ma il fetch testuale non espone gli orari esatti delle finestre.
- Orari da verificare su fonte primaria/slide prima di codificarli come costanti.
- Evitare di trattare la killzone come segnale autonomo: è un filtro temporale, non un setup.
