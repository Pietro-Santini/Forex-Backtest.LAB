# Studio ICT — Power of Time Frame: il flusso Daily → 4H → 1H → 15M

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DefyCP-kgkj/, titolo vero "ICT Power of Time Frame" (13 slide),
pubblicato il 15 ottobre 2026, letto per intero il 1 dicembre 2026.

## 1. L'idea centrale: ogni timeframe ha un compito preciso, non intercambiabile

Il post presenta una catena top-down a quattro piani, ciascuno con un ruolo fisso:

- **Daily → Direction**: definisce il bias (key levels + direzione).
- **4H → Structure**: identifica il liquidity sweep sulla candela 4H precedente.
- **1H → Setup**: trova l'Order Block che si forma dopo lo sweep di liquidità del 4H.
- **15M → Execution**: aspetta un MSS (Market Structure Shift) sul 15 minuti dentro il setup 1H
  valido, e lì scatta l'ingresso.

La regola esplicita: "No Daily Bias = No Trade. No 4H Zone = No Trade. No 15M Confirmation = No
Trade." — e soprattutto: "If Timeframes Conflict, Stay Out. If Timeframes Align, Strike."
Questo è un filtro di **allineamento multi-timeframe obbligatorio**, non un'opzione: se anche un
solo piano della catena non conferma, niente trade.

## 2. Daily → Direction: il pattern di oggi decide la direzione di domani

Il bias si legge dal pattern formato dalla candela daily appena chiusa: se le prime due candele
(delle tre mostrate) sono "Bullish Bias" o "Bullish Reversal", si fa trading solo long il giorno
dopo; lo stesso al ribasso con "Bearish Bias"/"Bearish Reversal". Il terzo pattern di ogni gruppo
("Consolidation — No clear bias") è un segnale esplicito di **astensione**: se il pattern daily
non è chiaro, non c'è bias affidabile e quindi niente operazioni quel giorno.

**Perché serve**: `analista_ict.py` non ha oggi una funzione che classifichi il pattern della
candela daily in queste 3 categorie (bias/reversal/consolidation) per decidere se "c'è bias" o
no — i rilevatori attuali (`swing_points()`, `bos_detector()`) lavorano sulla sequenza di
massimi/minimi, non sulla singola candela daily come filtro di go/no-go.

## 3. 4H → Structure: il liquidity sweep che conferma il bias Daily

Se il bias daily è rialzista, si cerca sul 4H uno sweep dei minimi della candela 4H precedente
(bullish pattern); se ribassista, uno sweep dei massimi (bearish pattern). È lo stesso principio
sweep-prima-del-movimento già documentato in altri post (`liquidity-premium-discount.md`), qui
applicato specificamente come secondo filtro della catena (il 4H deve confermare la direzione
decisa dal Daily, non contraddirla).

## 4. 1H → Setup: l'Order Block che si forma dopo lo sweep 4H

Dopo lo sweep di liquidità sul 4H, si cerca sull'1H un Order Block (bullish o bearish) tra i
pattern "ad alta probabilità" mostrati nello schema — stessa definizione di OB già nota al
progetto, qui è il **terzo filtro**: l'OB sull'1H deve comparire dopo, e coerentemente con, lo
sweep 4H già confermato.

## 5. 15M → Execution: MSS + Premium/Discount + Sweep/Displacement + R:R minimo

La slide finale elenca le condizioni di ingresso vero e proprio, tutte da verificare insieme:

1. Aspettare un MSS sul 15M dentro il setup 1H valido.
2. Identificare le zone Premium/Discount.
3. Comprare solo da Discount in mercato rialzista, vendere solo da Premium in mercato ribassista.
4. Aspettare che il prezzo torni nella propria zona (discount/premium).
5. Aspettare Sweep + Displacement prima di entrare.
6. Rischio minimo 1:2 o 1:3.
7. Concentrarsi su pochi strumenti (lista citata: XAUUSD, GBPUSD, AUDUSD, BTCUSD, USDCAD).

**Perché serve**: questa è la sequenza sweep → MSS/displacement → ingresso già nota al progetto
(`liquidity-premium-discount.md`), con due aggiunte specifiche non ancora presenti nel motore:
(a) il **filtro di allineamento a 4 piani obbligatorio** (Daily+4H+1H+15M devono concordare, non
basta un singolo timeframe) — oggi `confluenze()` incrocia timeframe ma non impone un "stop se
anche uno dei 4 piani non conferma"; (b) il **rapporto rischio/rendimento minimo (1:2/1:3)** come
condizione esplicita di validità del setup, non solo come regola di money management a parte.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Valutare una funzione `allineamento_timeframe(daily, h4, h1, m15)` che restituisca un verdetto
booleano "tutti e 4 i piani concordano" prima di validare un setup — incrociando i risultati già
calcolati da `swing_points()` (bias daily), `liquidity_sweep()` (4H), `order_block_detector()`
(1H) e `choch_detector()`/`displacement_detector()` (15M), invece di trattarli come controlli
indipendenti.

## Nota di collegamento

Il post instagram.com/ict/p/DbGM4SHinML/ ("The Power of Timeframe", pubblicato il 22 luglio
2026, letto il 2 dicembre 2026) è lo stesso post originale (stesso schema Day→4H→1H→15M, stessa
tabella di contenuti, stessi 4 step) ripubblicato con data diversa — nessun elemento nuovo da
aggiungere.
