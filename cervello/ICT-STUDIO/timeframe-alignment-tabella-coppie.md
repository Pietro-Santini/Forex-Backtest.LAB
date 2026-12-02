# Studio ICT — Timeframe Alignment: la tabella precisa delle coppie HTF/LTF

Appunti scritti il 2 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DeMeE0Skh2A/, titolo vero "Time Frame Alignment" (10 slide),
pubblicato il 7 ottobre 2026, letto per intero il 2 dicembre 2026.

## Il principio generale (già noto, confermato)

"L'allineamento rimuove il rumore e aiuta a identificare opportunità più pulite con un miglior
rapporto rischio/rendimento. Ma funziona solo se si usano i timeframe giusti insieme." Conferma
il principio multi-timeframe già coperto da `power-of-timeframe-flow.md`.

## Elemento nuovo e specifico: la tabella esatta delle coppie HTF → LTF

Questo post, a differenza di `power-of-timeframe-flow.md` (che descriveva Daily→4H→1H→15M come
unica catena a 4 livelli), dà una **tabella di coppie dirette** da usare, ciascuna indipendente:

| Higher Time Frame | Lower Time Frame |
|---|---|
| Monthly | Daily |
| Weekly | 4 Hour |
| Daily | 1 Hour |
| 4 Hour | 15 minute |
| 1 Hour | 5 minute |
| 15 minute | 1 minute |
| 5 minute | 1 minute |

Il punto esplicito: "un allineamento scorretto può distorcere la lettura del mercato e far
sembrare valido un setup debole" — cioè non basta guardare "un timeframe alto e uno basso a
caso", serve rispettare queste coppie precise (rapporto di circa 4-6x tra i due, non un rapporto
qualunque).

**Perché serve**: `analista_ict.py` ha `confluenze()` per incrociare più timeframe, ma — a
differenza di quanto risulta da questo post — non è chiaro se rispetti questa tabella di
accoppiamento specifica invece di confrontare timeframe scelti liberamente. Questo post fornisce
la specifica esatta (quali coppie sono "corrette" secondo la metodologia ICT) da usare come
riferimento se si vuole rendere `confluenze()` conforme a questa logica.

## Applicazione pratica: HTF per il setup, LTF per la conferma, target = HTF DOL

Regola operativa: "Se il prezzo raggiunge un livello chiave Monthly, cerca conferma sul Daily. Se
il prezzo raggiunge un livello chiave 4H, affina il setup e cerca conferma su M15." Il target
finale di ogni trade, qualunque sia la coppia usata, è sempre il **Draw on Liquidity del
timeframe superiore (HTF DOL)** — cioè l'obiettivo del trade si definisce guardando la liquidità
sul timeframe alto, non su quello di esecuzione.

Nell'esempio 1 (Monthly→Daily): un FVG sul Monthly (HTF Key Level) coincide con un FVG sul Daily;
il CISD (Change in State of Delivery, altro nome già visto per il cambio struttura) sul Daily
conferma, e il target finale è il Monthly Low già segnato come HTF DOL — la stessa logica
top-down già nota, qui con terminologia "DOL" e "CISD" che compaiono esplicitamente per la prima
volta nello studio ICT (CISD è sinonimo di MSS/CHoCH già coperti, DOL è sinonimo di target di
liquidità già noto da `liquidity-premium-discount.md`).

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Codificare la tabella delle coppie HTF/LTF corrette (Monthly-Daily, Weekly-4H, Daily-1H, 4H-15M,
1H-5M, 15M-1M) come costante di riferimento in `confluenze()`, in modo che il motore verifichi
l'allineamento solo tra coppie di timeframe effettivamente compatibili secondo questa
metodologia, invece di permettere confronti tra coppie arbitrarie.
