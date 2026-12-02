# Studio ICT — BPR (Balanced Price Range): definizione precisa (colma una lacuna già citata)

Appunti scritti il 2 dicembre 2026, con parole mie, dopo aver letto per intero il post Instagram
pubblico **@ict** con Claude in Chrome. **Non sono copie del caption**: sono la mia comprensione
dei concetti, riformulata per `analista_ict.py`. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte: instagram.com/ict/p/DXhCK2mkuFf/, titolo vero "ICT BPR stands as one of the most
high-probability PD arrays" (6 slide), pubblicato il 24 aprile 2026, letto per intero il 2
dicembre 2026. **Attenzione**: diversi commenti sotto il post (più utenti, incluso uno con badge
verificato) contestano che la definizione o gli esempi grafici del post siano corretti/coerenti
("This looks more like a breaker block but it is not a BPR", "Wrong information") — riporto
comunque la definizione testuale data dalle slide, segnalando la controversia.

## Definizione: BPR = sovrapposizione di un FVG rialzista e uno ribassista

"BPR è l'area dove un FVG rialzista e uno ribassista si sovrappongono, formando una zona
bilanciata. Si verifica quando un IFVG e un FVG si allineano nella stessa regione di prezzo."
Questo conferma e rende precisa la definizione di BPR già nominata di sfuggita in
`fvg-breaker-block-sell-entry.md` e `breaker-block-time-price-killzone.md` ("area dove un FVG
rialzista e uno ribassista si sovrappongono"), qui con il dettaglio aggiuntivo che il secondo
elemento è specificamente un **IFVG** (non un secondo FVG generico).

## Come identificarlo

"Localizza sia gli FVG rialzisti sia quelli ribassisti; evidenzia l'area di sovrapposizione tra
loro." Operativamente: due FVG opposti (o un FVG e un IFVG) che condividono una porzione di
prezzo comune — quella porzione condivisa è il BPR.

## Checklist di alta probabilità (5 criteri)

1. Allineamento con un livello chiave HTF.
2. Liquidity grab a quel livello.
3. Un chiaro shift di struttura di mercato.
4. Target sulla liquidità opposta.
5. SMT come conferma aggiuntiva.

**Perché serve**: questi 5 criteri sono identici nella struttura ai 5 criteri già elencati per il
Breaker Block in `breaker-block-definizione-operativa.md` (livello HTF, sweep, MSS, target,
SMT/confluenza) — conferma che BPR, Breaker Block e Order Block condividono lo stesso schema di
validazione "alta probabilità", applicato a oggetti grafici diversi (sovrapposizione di FVG per
il BPR, OB fallito per il Breaker).

## Perché serve per il motore

`analista_ict.py` ha `fvg_detector()` e presumibilmente `ifvg_detector()` (citato in
`entry-models-fvg-ifvg-ob-breaker.md`), ma non ha un rilevatore che cerchi la **sovrapposizione
di prezzo** tra un FVG e un IFVG (o due FVG opposti) per marcare un BPR — oggi i due oggetti
vengono rilevati indipendentemente, nessun codice verifica se condividono una fascia di prezzo
comune.

## Idea per il prossimo passo sul motore ICT (non ancora implementata)

Scrivere `bpr_detector()`: dati gli FVG e IFVG già rilevati, verificare se un FVG rialzista e uno
ribassista (o un FVG e un IFVG) si sovrappongono nella stessa fascia di prezzo, e marcare
l'intersezione come BPR — poi applicare la stessa checklist a 5 criteri già proposta per il
Breaker Block per classificarlo come alta probabilità. Dato il disaccordo nei commenti sulla
definizione corretta, verificare con un post ICT più autorevole (non di questa pagina) prima di
fidarsi ciecamente di questa specifica.
