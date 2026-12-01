# Studio ICT — Judas Swing

Appunti scritti il 1 dicembre 2026, con parole mie, dopo aver letto per intero il post della
pagina Instagram pubblica **@ict** ("Inner Circle Trader" — didattica, non il trader originale
ICT) con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione del concetto,
riformulata per essere usata da `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DfFHnVKEryP/, post "Master the ICT Judas Swing" (8 slide, pubblicato
29 ottobre, letto per intero il 1 dicembre 2026).

## 1. Cos'è il Judas Swing

Il nome viene dal "tradimento": il primo movimento dopo l'apertura della sessione inganna chi lo
segue, perché va nella direzione sbagliata rispetto al vero movimento che seguirà.

- **Judas Swing rialzista**: all'apertura (sessione asiatica/apertura di Londra) il prezzo scende
  prima, spazzando la liquidità sotto il minimo della giornata (Low of the Day), per poi
  invertire e salire davvero.
- **Judas Swing ribassista**: simmetrico — il prezzo sale prima, spazzando la liquidità sopra il
  massimo della giornata (High of the Day), poi inverte e scende davvero.
- In entrambi i casi la sequenza grafica è la stessa: un primo movimento (il "tradimento") seguito
  da un movimento a V/zig-zag nella direzione opposta, che è quello vero.

**Perché serve**: è lo stesso schema concettuale già visto nel ciclo AMD
(`sessioni-amd-market-bias.md`) e nel modello Premium/Discount (`liquidity-premium-discount.md`):
un primo movimento che spazza liquidità, seguito dall'inversione vera. `analista_ict.py` ha già
`liquidity_sweep()` e `session_high_low()` — il Judas Swing è un caso specifico applicato
esplicitamente al massimo/minimo della sessione asiatica e alla finestra oraria di apertura
Londra/New York, non ancora isolato come pattern a sé.

## 2. La finestra oraria e la sequenza operativa (entrambe le direzioni)

- **Finestra di trading**: dalle 00:00 alle 05:00 ora di New York (quindi a cavallo tra sessione
  asiatica e apertura di Londra).
- **Setup rialzista**: il prezzo consolida → spazza la sell-side liquidity (sotto il minimo del
  giorno) → forma il minimo della giornata → inverte al rialzo.
- **Setup ribassista**: il prezzo consolida → spazza la buy-side liquidity (sopra il massimo del
  giorno) → forma il massimo della giornata → inverte al ribasso.
- **La chiave pratica** (sottolineata due volte nel post, una per direzione): **non inseguire il
  primo movimento**. Bisogna aspettare che il prezzo riveli la sua vera direzione dopo lo sweep,
  non entrare quando parte il movimento "Judas".

**Perché serve**: conferma via fonte indipendente la regola già scritta in
`liquidity-premium-discount.md` ("serve lo sweep, non si entra solo perché...") — qui applicata
specificamente alla finestra oraria di apertura e al massimo/minimo di giornata invece che a uno
swing high/low qualunque. Rinforza che un futuro `setup_sequenziale()` dovrebbe poter ricevere in
input anche una finestra oraria (es. 00:00–05:00 NY) oltre ai livelli di prezzo, per riconoscere
pattern "ora-dipendenti" come questo.
