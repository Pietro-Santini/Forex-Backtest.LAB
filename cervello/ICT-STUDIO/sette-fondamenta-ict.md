# Studio ICT — Le 7 fondamenta del trading ICT

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DejpOYMklll/, titolo vero "The 7 Foundations of ICT Trading"
(9 slide), pubblicato il 16 ottobre 2026, letto per intero il 1 dicembre 2026. È un post
riassuntivo: ciascuna delle 7 fondamenta è già nota al progetto da post precedenti, ma qui
compare un chiarimento terminologico nuovo (punto 6) che vale la pena registrare a parte.

## 1. Imbalance

Quando un lato del mercato prende il controllo, il prezzo si muove rapidamente creando uno
squilibrio (le zone FVG nello schema, impilate una sopra l'altra man mano che il prezzo sale).

**Perché serve**: coperto da `fvg_detector()` — nessuna novità.

## 2. Liquidity

Aree dove si concentrano grandi quantità di ordini pendenti (stop loss e ordini di breakout).
Lo schema mostra la fascia di stop loss tra un minimo (bullish reversal) e il prezzo che poi la
consuma proseguendo nella direzione del trend (bearish continuation) prima di un'ulteriore
discesa marcata "SELL".

**Perché serve**: coperto da `liquidity_sweep()` ed `equal_highs_lows()` — nessuna novità.

## 3. Market Direction

Il bias direzionale si legge dalla sequenza di massimi/minimi: Higher High + Higher Low = bias
rialzista, Lower High + Lower Low = bias ribassista.

**Perché serve**: `analista_ict.py` ha `swing_points()`, `bos_detector()` e `choch_detector()`
che lavorano su questa stessa logica di sequenza — confermato corretto, nessuna novità.

## 4. Breaker Block

Qui il post dà una "formula facile" esplicita, utile per tradurla in codice: **Order Block fallito
+ Break of Structure + Retest = Breaker Block**. In pratica: un Order Block che viene violato da
una rottura di struttura, e che il prezzo poi ritesta nella nuova direzione, diventa un Breaker
(la zona cambia ruolo: da supporto a resistenza o viceversa).

**Perché serve**: questa è la stessa lacuna già segnalata in `bearish-crt-cinque-zone-reazione.md`
— `analista_ict.py` non ha un `breaker_block_detector()`. Questa formula a tre condizioni (OB
fallito + BOS + retest) è utile come specifica diretta per implementarlo, combinando
`order_block_detector()` e `bos_detector()` già esistenti.

## 5. Order Block

Zona di attività istituzionale: l'ultima candela opposta prima di un movimento aggressivo
(displacement) che causa un Break of Structure.

**Perché serve**: coperto da `order_block_detector()` — nessuna novità, ma conferma che la
definizione corretta lega esplicitamente l'OB al BOS successivo (coerente con la "catena"
sweep→MSS→OB già descritta in `liquidity-premium-discount.md`).

## 6. Change of Character (CHoCH) — chiarimento terminologico importante

Il post distingue esplicitamente due concetti che nel progetto rischiano di essere confusi:
- **CHoCH**: il primo segnale che il carattere del mercato potrebbe star cambiando (una rottura
  contro il trend in corso, ma non ancora una conferma forte).
- **MSS (Market Structure Shift)**: uno spostamento strutturale più forte, tipicamente confermato
  da un displacement — una conferma più solida rispetto al CHoCH.

In altre parole: CHoCH è il primo indizio, MSS è la conferma con "potenza" dietro (displacement).

**Perché serve**: `analista_ict.py` ha sia `choch_detector()` sia `choch_detector_simple()`, ma
**non ha un concetto distinto di MSS** separato dal CHoCH — oggi il displacement viene rilevato a
parte con `displacement_detector()` ma non è collegato esplicitamente al CHoCH per promuoverlo a
"MSS confermato". Questa distinzione (CHoCH debole vs MSS forte-con-displacement) potrebbe essere
la chiave per distinguere nel codice un cambio di struttura "da tenere d'occhio" da uno "da usare
per un ingresso vero".

## 7. Break of Structure (BOS)

Quando il prezzo rompe un livello strutturale chiave nella direzione del trend in corso, segnala
che il trend potrebbe continuare (rottura di continuazione, non di inversione).

**Perché serve**: coperto da `bos_detector()` — nessuna novità, ma utile conferma che BOS è
per definizione "a favore trend" mentre CHoCH/MSS sono "contro trend": `analista_ict.py` chiama
`bos_detector()` prima di `choch_detector()` nella pipeline, coerente con questa distinzione.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

1. Scrivere `breaker_block_detector()` usando la formula OB fallito + BOS + retest (vedi punto 4).
2. Valutare se promuovere un CHoCH a "MSS" quando è accompagnato da un displacement rilevato da
   `displacement_detector()` nello stesso punto — oggi i due rilevatori non vengono incrociati
   esplicitamente per fare questa distinzione.
