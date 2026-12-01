# Studio ICT — Mitigation Block (distinzione da Order Block e Breaker Block)

Appunti originali (parole mie), letti il 1 dicembre 2026 dal post "The Mitigation Block" (7 slide,
pubblicato 6 novembre 2026) della pagina Instagram pubblica **@ict** ("Inner Circle Trader" —
didattica, non il trader originale ICT). Nessuna immagine salvata, nessun caption copiato.

Fonte: instagram.com/ict/p/DfYbmXSEgFy/, letto per intero il 1 dicembre 2026.

## 1. Cos'è un Mitigation Block e come si distingue dal Breaker Block

- Un **Mitigation Block (MB)** si forma quando un Order Block **fallisce nel sostenere la
  direzione di mercato esistente**: il prezzo tenta di proseguire ma **non riesce a stabilire un
  nuovo massimo più alto (Higher High) o un nuovo minimo più basso (Lower Low)**, rompe la
  struttura precedente e crea una potenziale zona di inversione.
- **Punto chiave di distinzione (non esplicitato altrove nello studio finora)**: sia il Mitigation
  Block sia il Breaker Block nascono da un Order Block che "fallisce", ma la differenza sta in
  **cosa succede subito dopo quel fallimento**:
  - **Breaker Block** (visto nel post "Top 4 ICT Entry Models", vedi
    `entry-models-fvg-ifvg-ob-breaker.md`): il prezzo prosegue e **rompe la struttura con un nuovo
    massimo/minimo**, poi torna a testare l'OB fallito col ruolo invertito.
  - **Mitigation Block**: il prezzo **NON riesce a fare un nuovo massimo/minimo** prima di
    invertire — il fallimento è più "debole" o prematuro, il movimento si esaurisce prima di
    confermare la rottura strutturale completa.
  - Due commenti di follower al post chiedono esplicitamente «Is breaker block same as
    mitigation?» e «What's the difference between Breaker block and Mitigation block?» — senza
    risposta visibile di ICT nei commenti, ma la distinzione sopra è quella data dal testo delle
    slide stesse.

## 2. Mitigation Block rialzista e ribassista

- **Bullish Mitigation Block**: il prezzo tenta di scendere ma **non riesce a rompere il minimo
  precedente**; segue un'inversione rialzista che rompe attraverso il Bearish Order Block
  precedente, stabilendo una potenziale zona di supporto. Sequenza: Higher Low → Bullish Shift →
  Mitigation Block.
- **Bearish Mitigation Block**: simmetrico — il prezzo tenta di salire ma **non riesce a rompere
  il massimo precedente**; segue un'inversione ribassista che rompe attraverso il Bullish Order
  Block precedente, stabilendo una potenziale zona di resistenza. Sequenza: Lower High → Bearish
  Shift → Mitigation Block.

## Perché serve — confronto con `analista_ict.py`

`analista_ict.py` non ha oggi né un concetto di Mitigation Block né di Breaker Block: ha solo
`order_block_detector()` che produce l'OB "grezzo" senza seguirne il destino successivo (se viene
mitigato, se fallisce, se dà origine a un nuovo oggetto). La distinzione Mitigation/Breaker vista
qui è utile proprio perché chiarisce che **non tutti gli OB falliti sono uguali**: serve sapere se
dopo il fallimento la struttura ha fatto un nuovo massimo/minimo (→ Breaker) oppure no (→
Mitigation) — un dettaglio che cambia la natura della zona risultante e che nessun rilevatore
attuale calcola.

## Idea per il motore ICT (non ancora implementata)

Un `mitigation_block_detector()` che, dato un Order Block già individuato da
`order_block_detector()`, verifichi se il prezzo successivo ha rotto o no un nuovo massimo/minimo
strutturale (confrontando con `swing_points()`/`bos_detector()`) prima di invertire: se SÌ →
candidato Breaker Block (vedi idea gemella in `entry-models-fvg-ifvg-ob-breaker.md`); se NO →
candidato Mitigation Block. I due rilevatori condividerebbero la stessa logica di partenza
(OB fallito) ma si differenzierebbero solo su questo controllo.
