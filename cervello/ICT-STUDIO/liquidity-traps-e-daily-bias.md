# Studio ICT — Liquidity Traps e Daily Bias

Appunti originali (parole mie), letti il 1 dicembre 2026 dalla pagina Instagram pubblica **@ict**
("Inner Circle Trader" — didattica, non il trader originale) con Claude in Chrome. Non sono copie
dei caption: sono la mia comprensione dei concetti. Nessuna immagine della pagina è stata salvata
qui o altrove nel repository.

Fonte 1: post "ICT Liquidity Traps" (post DgaUrkekm-O, 11 slide), letto per intero il 1 dicembre
2026.

Fonte 2: post "ICT Daily Bias" (post DgXhkcwEidH, 7 slide), letto per intero il 1 dicembre 2026.

## 1. "Liquidity Traps": la stessa sequenza a 7 passi, raccontata al contrario (ribassista)

Questo post ripete — con un esempio ribassista completo, candela per candela — esattamente la
sequenza già annotata in `liquidity-premium-discount.md` (sweep → MSS → Order Block → retest →
ingresso), ma qui applicata a uno swing high invece che a uno swing low:

1. **Dove si accumula la liquidità**: sopra massimi/minimi riconoscibili (swing high/low) si
   accumulano cluster di stop e ordini pendenti — gli stessi punti diventano riferimenti di
   liquidità per il resto del setup.
2. **Identifica lo spazzamento (liquidity sweep)**: il prezzo sale sopra un massimo significativo,
   attivando i buy-stop e gli stop-loss oltre quel livello. Questo crea solo il "contesto
   iniziale" per un'eventuale inversione — non è ancora un segnale.
3. **Riconosci il falso breakout**: dopo lo sweep, il prezzo NON riesce a mantenersi sopra il
   massimo appena rotto — il rifiuto può intrappolare chi ha comprato il breakout e farne
   scattare gli stop.
4. **Conferma il cambio di struttura (MSS)**: dopo sweep e rifiuto, serve un displacement
   ribassista deciso che rompa chiaramente il minimo strutturale precedente — questo è il Market
   Structure Shift, conferma aggiuntiva dell'inversione.
5. **Aspetta il retest dell'Order Block**: dopo l'MSS, si individua l'Order Block ribassista
   (ultima candela rialzista prima del displacement) e si aspetta che il prezzo ci ritracci
   dentro come possibile zona di resistenza.
6. **Pianifica ingresso, rischio e target**: solo al retest dell'OB, con conferma ribassista,
   si valutano entry/stop/size/target — mai prima.
7. **Il "Liquidity Trap" in azione**: il prezzo rifiuta l'OB, riprende la discesa e raggiunge il
   target — dimostrazione visiva che sweep + conferma strutturale + ingresso al ritracciamento
   funzionano insieme come un unico meccanismo, non tre eventi scollegati.

**Perché serve**: conferma — con un secondo esempio indipendente, ribassista anziché rialzista —
la stessa sequenza causale già annotata in `liquidity-premium-discount.md` (sweep → MSS → OB →
retest → ingresso). Rafforza l'idea che il pezzo mancante in `analista_ict.py` è un
`setup_sequenziale()` che verifichi l'ordine temporale corretto fra `liquidity_sweep()`,
`bos`/`choch` e `order_block_detector()`, non nuovi rilevatori.

Nota terminologica nuova rispetto ai file precedenti: il post usa esplicitamente "**false
breakout**" come nome per il rifiuto dopo lo sweep (prima annotato solo come "rifiuto" generico).
Non introduce una regola numerica diversa da quelle già implementate.

## 2. "ICT Daily Bias": tre scenari per stimare la direzione del giorno dalla candela precedente

Il secondo post propone un modello più piccolo e specifico — usare **la candela daily
precedente** come base per anticipare il bias della giornata corrente, scomposto in tre scenari:

- **Scenario 1 — Continuazione rialzista**: se la candela daily precedente ha chiuso SOPRA il
  massimo del giorno-prima-di-quello (cioè due chiusure consecutive crescenti), si anticipa
  continuazione rialzista nella giornata corrente.
- **Scenario 2 — Inversione ribassista**: se la candela daily precedente ha spazzato (wick sopra)
  il massimo del giorno precedente ma NON è riuscita a chiudere sopra di esso, è un segnale di
  rifiuto — bias ribassista, con il minimo della candela precedente come bersaglio di liquidità
  probabile.
- **Scenario 3 — Ribilanciamento di un FVG**: se uno swing rialzista o ribassista ha lasciato un
  Fair Value Gap, il prezzo può ritracciare dentro quel gap; osservare la reazione dentro il FVG
  indica se la direzione esistente continuerà o si invertirà.

**Perché serve**: è il primo post che propone esplicitamente una regola operativa per il "bias
del giorno" basata SOLO sulla relazione fra due candele daily consecutive (chiusura vs
massimo/minimo del giorno prima) — un ingrediente distinto da quello già annotato in
`sessioni-amd-market-bias.md` (che usa struttura + HTF + liquidità interna/esterna). Oggi
`analista_ict.py` non ha una funzione dedicata a confrontare le ultime due candele D1 in questo
modo: i tre scenari qui descritti (continuazione, inversione, ribilanciamento FVG) sono un
secondo metodo per stimare il bias, applicabile anche quando mancano i dati per il metodo più
complesso dell'altro file. Scenario 3 è lo stesso principio già coperto da `fvg_detector()` /
`ifvg_detector()`, applicato però specificamente al timeframe D1 come filtro di bias, non come
oggetto di ingresso.

## Collegamento con gli altri file di appunti

- Vedi `liquidity-premium-discount.md` per la prima versione (rialzista) della sequenza a 7 passi
  sweep → MSS → OB → ingresso: "Liquidity Traps" qui sopra ne è la controparte ribassista,
  nessuna regola nuova.
- Vedi `sessioni-amd-market-bias.md` per il modello di bias basato su struttura + HTF +
  liquidità interna/esterna: lo scenario "Daily Bias" qui sopra è un metodo alternativo/
  complementare, basato solo sul confronto fra due chiusure daily consecutive.

## Da studiare ancora (prossima sessione)

Dalla griglia @ict, i titoli "Liquidity + Imbalance" (DVJIbJuEs1x), "Liquidity Mastery"
(DVYkCedklYH), "How to Avoid a Fakeout" (DgKpnUmkiUX), "The Rejection Block Trading"
(DgIET9MEvwA), "How to Spot an A+ Setup" (DgFh1U1koNv), "Asian Range Strategy" (post sessioni),
"Liquidity & Inducement" (Df558EZkhx5), "Liquidity Just Got Swept" (Df3VIPvEuaH), "Premium /
Discount + Liquidity Sweep Setup", "Rejection Wick Entry" (Df0wQEaEiY5), "CRTs + Key Levels"
(DfyLfe7kmOY) sono **già coperti** nei file di appunti precedenti o nei dodici post vecchi
(`ICT_STUDIO_1..4.md`) — verificato controllando l'identificativo del post, non solo il titolo.
Restano aperti, non ancora letti da questa sessione: "Order Block (OB)", "Change of Character
(CHoCH)", "The AMDX Model" (in lavorazione da un altro agente in parallelo durante questa
sessione), "The Inversion FVG Model" come post dedicato (qui visto solo nel riassunto di "Top 4
ICT Entry Models"), e tutti i post più in basso nella griglia non ancora scorsi.
