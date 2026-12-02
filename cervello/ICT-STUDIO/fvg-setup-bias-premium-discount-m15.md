# Studio ICT — Setup FVG completo: Bias → Premium/Discount → Timeframe inferiore

Appunti scritti il 2 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DdEKNqREZ9F/, titolo vero "How to Trade FVG Fair Value Gap Like a
Pro" (7 slide), pubblicato il 9 settembre 2026, letto per intero il 2 dicembre 2026.

## Un setup a 3 passi che unisce elementi già noti in una sequenza esplicita

1. **Step 1 — Establish Your Market Bias**: definire il bias (rialzista/ribassista) usando l'ICT
   Daily Bias (già coperto in post precedenti).
2. **Step 2 — Map Premium & Discount Zones**: se il bias è rialzista, cercare FVG dentro la zona
   Discount; se ribassista, dentro la zona Premium. Per un setup long, si aspetta che il prezzo
   ritracci nell'FVG in Discount e poi dia conferma rialzista.
3. **Step 3 — Drop to the Lower Timeframe**: una volta confermato, scendere su un timeframe più
   piccolo per l'esecuzione precisa, cercando il proprio "modello di ingresso preferito" tra:
   MSS, CISD (sinonimo di MSS/CHoCH, già visto in `timeframe-alignment-tabella-coppie.md`),
   LTF FVG, o **QE** (termine non spiegato per esteso nel post, probabile abbreviazione di un
   concetto ICT da verificare — non confermato cosa significhi in questo contesto).

Nell'esempio concreto: dal timeframe M15 si scende a M1, si usa l'FVG su M1 come setup di
ingresso, con target 1:2R e stop sotto lo swing point del M1.

**Perché serve**: questo post non introduce rilevatori nuovi — è una combinazione esplicita di
elementi già tutti coperti (Daily Bias, premium/discount, FVG, multi-timeframe drop-down), utile
soprattutto come **sequenza operativa di riferimento** completa (bias → zona → FVG → conferma →
timeframe inferiore → ingresso) che il motore potrebbe replicare incrociando le funzioni già
esistenti in questo ordine preciso, più che come nuova lacuna da colmare.

## Nota di incertezza

La sigla "QE" citata tra i modelli di ingresso nello Step 3 non viene definita per esteso nel
post: potrebbe riferirsi a un concetto ICT (es. "Quasimodo Entry" o altro) che non è ancora stato
incontrato in nessun altro post letto finora nello studio. Da verificare se compare in un post
futuro con la definizione completa, prima di ipotizzare cosa significhi.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Nessuna funzione nuova da scrivere: valutare se codificare questa sequenza a 3 passi come
`setup_fvg_completo()` che incroci, nell'ordine indicato, `swing_points()`/daily bias →
`premium_discount_detector()` → `fvg_detector()` sul timeframe principale → uno dei modelli di
conferma già noti (MSS/CHoCH/FVG) sul timeframe inferiore — più come documentazione di flusso che
come nuovo rilevatore.
