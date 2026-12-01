# Studio ICT — Bearish CRT: le cinque zone di reazione

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** ("Inner Circle Trader" — didattica, non il trader originale ICT) con Claude in
Chrome. **Non sono copie del caption**: sono la mia comprensione dei concetti, riformulata per
`analista_ict.py`. Nessuna immagine della pagina è stata salvata qui o altrove nel repository.

Fonte: instagram.com/ict/p/DewhRHoEkWa/, titolo vero "ICT Bearish CRT" (4 slide), pubblicato il
21 ottobre 2026, letto per intero il 1 dicembre 2026.

## 1. Le cinque zone (PD Array) usate in un framework ribassista

Il post elenca cinque zone di reazione — tutte già familiari al progetto, ma qui presentate come
un set coerente da usare insieme in un contesto bearish:

- **Fair Value Gap (FVG)**: squilibrio creato da un displacement ribassista forte, che il prezzo
  può rivisitare.
- **Inversion FVG (IFVG)**: un FVG fallito che si trasforma in una potenziale zona di resistenza
  (il concetto di "inversione" di ruolo, non solo di direzione).
- **Order Block (OB)**: l'ultima candela rialzista prima di un movimento ribassista aggressivo.
- **Rejection Block (RJB)**: zona basata sullo stoppino (wick) che evidenzia un forte rifiuto di
  prezzo — diverso dall'OB perché la zona è definita dall'ombra della candela, non dal corpo.
- **Breaker Block (BRK)**: una zona di supporto fallita che, quando il prezzo ci ritorna, può
  diventare resistenza (è l'equivalente ribassista del Breaker già noto al progetto).

Lo schema grafico (slide 3) mostra tutti e cinque i pattern fianco a fianco su mini-grafici a
candele, confermando che sono varianti collegate ma distinte dello stesso principio: una zona
lasciata da uno squilibrio o da un rifiuto di prezzo, che il mercato tende a rispettare quando ci
torna.

**Perché serve**: `analista_ict.py` ha già `fvg_detector()`, `ifvg_detector()` e
`order_block_detector()` — i primi tre concetti sono coperti. **Rejection Block e Breaker Block
(versione "supporto fallito → resistenza") non hanno un rilevatore dedicato**: oggi il motore non
distingue una zona definita dal corpo della candela (OB) da una definita dallo stoppino (RJB), né
modella esplicitamente l'inversione di ruolo supporto→resistenza come pattern a sé (il
`order_block_detector` attuale non flagga un OB "rotto" come Breaker).

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Valutare un `rejection_block_detector()` basato sulla lunghezza relativa dello stoppino rispetto
al corpo, e un `breaker_block_detector()` che prende gli Order Block già rilevati e verifica se
sono stati violati e poi ri-testati nella direzione opposta (simmetrico a IFVG ma per gli OB).

## Da studiare ancora

Il post è molto schematico (poco testo, grafici di sintesi): utile come "indice visivo" dei PD
Array, ma non spiega la sequenza d'uso (quella è trattata meglio in altri post, vedi
`liquidity-premium-discount.md`).
