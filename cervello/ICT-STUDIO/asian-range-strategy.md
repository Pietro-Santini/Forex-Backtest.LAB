# Asian Range Strategy (sessione asiatica come range di riferimento)

Fonte: post @ict del 20 nov 2026 ("ICT Asian Range Strategy"), carosello di 11 slide.

## Il concetto

La sessione asiatica (circa 23:00–07:00 ora italiana, "5:00 PM - 1:00 AM EST" nel post) è
tipicamente la sessione con meno volatilità della giornata. In questo lasso di tempo il prezzo
oscilla dentro un intervallo relativamente stretto, formando un massimo e un minimo ben definiti
("Asian session high" e "Asian session low"). Questo intervallo NON è casuale: diventa la mappa
di liquidità su cui si muoveranno le sessioni successive (Londra, poi New York).

Tre coppie vengono indicate come quelle su cui il pattern si vede meglio: EUR/USD, GBP/USD,
GBP/JPY (coppie europee, che "dormono" di notte asiatica e si "svegliano" con l'apertura di
Londra).

## Perché il massimo/minimo asiatico conta

Sopra il massimo della sessione asiatica si accumulano gli stop-loss di chi è corto e i
buy-stop di chi punta al breakout rialzista (liquidità "retail" lato alto). Sotto il minimo
asiatico si accumulano gli stop-loss dei lunghi e i sell-stop ribassisti (liquidità lato basso).
Sono quindi due calamite di ordini in attesa, non semplici livelli tecnici.

## Lo schema operativo (liquidity sweep)

1. Si traccia il range asiatico (massimo e minimo della sessione).
2. All'apertura della sessione di Londra il prezzo tipicamente spara oltre uno dei due estremi
   del range asiatico per raccogliere quella liquidità (sweep) — una falsa rottura.
3. Dopo lo sweep, il prezzo inverte e si muove nella direzione opposta: se ha spazzato il
   massimo asiatico, il potenziale massimo della giornata si forma lì e il prezzo scende; se ha
   spazzato il minimo asiatico, il potenziale minimo della giornata si forma lì e il prezzo sale.
   Questo è lo stesso meccanismo del Judas Swing / liquidity sweep già descritto in altri file di
   questa cartella, qui applicato specificamente al range asiatico come riferimento.

## Allineamento con il market bias (regola delle 4 combinazioni)

Il post aggiunge una tabella con 4 casi a seconda di cosa succede dopo lo sweep, rispetto al
bias di mercato (determinato da market structure, massimi/minimi di timeframe superiore, e
liquidità interna/esterna del range — IRL/ERL):
- Sweep del massimo asiatico + bias ribassista già presente = segnale valido per operare short.
- Sweep del minimo asiatico + bias rialzista già presente = segnale valido per operare long.
- Sweep del massimo asiatico ma bias di fondo rialzista = segnale da scartare (non coerente).
- Sweep del minimo asiatico ma bias di fondo ribassista = segnale da scartare (non coerente).

In pratica: il sweep del range asiatico è il "grilletto" per l'ingresso, ma va sempre
confermato dal bias di mercato di timeframe superiore — un sweep da solo, contro bias, non è un
trade valido.

## Come si riconosce sul grafico

- Identificare la sessione asiatica e segnare massimo e minimo.
- Aspettare l'apertura di Londra (o la sessione successiva) e osservare se il prezzo rompe uno
  dei due estremi con una candela che poi chiude di nuovo dentro il range (rifiuto, sweep) invece
  di proseguire.
- Verificare che la direzione dell'inversione sia coerente con il bias di mercato più ampio
  prima di considerare l'ingresso.

## Collegamenti con altri appunti già presenti

Il meccanismo di "sweep + inversione" è lo stesso descritto in `judas-swing.md` e nei file sulla
liquidità (`liquidity-model-stop-losses.md`, `liquidity-traps-e-daily-bias.md`); qui l'elemento
nuovo è l'uso specifico del range della sessione asiatica come riferimento di liquidità per il
trigger, con le coppie valutarie consigliate e la tabella delle 4 combinazioni bias/sweep.
