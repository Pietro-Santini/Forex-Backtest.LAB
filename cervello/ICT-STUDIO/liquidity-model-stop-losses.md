# Studio ICT — Liquidity Model: la liquidità come carburante del prezzo

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DevO3_tkpqy/, titolo vero "Liquidity Model" (4 slide), pubblicato il
20 ottobre 2026, letto per intero il 1 dicembre 2026.

## 1. La liquidità come zone di accumulo di ordini

Il post definisce la liquidità in modo molto diretto: sono le aree dove si concentrano grandi
volumi di ordini di acquisto e vendita, tipicamente intorno a livelli di prezzo significativi.
Queste zone "attirano" il prezzo perché contengono gli ordini che permettono al mercato di
muoversi davvero (senza controparte sufficiente, il prezzo non si muove in modo deciso).

## 2. Buy stop-loss sotto i minimi, sell stop-loss sopra i massimi

Lo schema grafico (slide 3) etichetta esplicitamente due fasce sotto una serie di minimi quasi
uguali ("Buy Stop-losses") e sopra una serie di massimi quasi uguali ("Sell Stop-losses"). È la
stessa idea delle Equal Highs/Lows già documentata in `liquidity-premium-discount.md`, ma qui il
punto enfatizzato è **chi** detiene quegli ordini: sotto i minimi ci sono gli stop di chi è long
(oltre ai buy-stop dei breakout trader), sopra i massimi gli stop di chi è short. Il post mostra
anche come, dopo che il prezzo tocca entrambe le fasce di liquidità (prima i massimi poi, con una
candela ribassista forte, sfonda sotto i minimi), il movimento finale sia proprio quello che
"consuma" l'ultima fascia di liquidità rimasta.

**Perché serve**: `analista_ict.py` ha già `equal_highs_lows()` e `liquidity_sweep()`, che
coprono esattamente questo meccanismo (tolleranza su livelli quasi uguali + sweep sotto/sopra).
Non c'è qui nulla di nuovo rispetto a quanto già confermato in `liquidity-premium-discount.md`:
questo post è una versione più sintetica (4 slide contro le descrizioni più ricche già lette) e
conferma la stessa definizione senza aggiungere dettagli operativi nuovi.

## Da studiare ancora

Nessuna novità operativa rispetto ai post già letti sulla liquidità; utile solo come conferma
incrociata della definizione.
