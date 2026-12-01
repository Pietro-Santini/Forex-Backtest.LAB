# Studio ICT — Sessioni, ciclo AMD e Market Bias

Appunti originali (parole mie), letti il 1 dicembre 2026 dal post "ICT Asian Range Strategy"
(9 slide) della pagina Instagram pubblica **@ict**. Nessuna immagine salvata, nessun caption
copiato.

## 1. La sessione asiatica come fase di accumulazione

- È la sessione a **volatilità più bassa** della giornata: tipicamente forma un range stretto
  tra un massimo e un minimo (Asian session high/low), sulle coppie più scambiate in quella
  fascia oraria (EUR/USD, GBP/USD, GBP/JPY nell'esempio). Orario indicato: 17:00–01:00 EST.
- Questo range stretto è, nel linguaggio ICT, la fase di **Accumulation** del ciclo
  **AMD (Accumulation → Manipulation → Distribution)**: il prezzo "si prepara", accumula
  ordini sopra e sotto il range senza una direzione chiara.
- **Perché il massimo e il minimo asiatici contano**: sopra il massimo si accumulano stop di
  chi è short e ordini buy-stop; sotto il minimo, il simmetrico per i long. Sono quindi due
  bersagli di liquidità pronti per la sessione successiva (Londra).

## 2. Manipolazione e distribuzione (il resto del ciclo AMD)

- Quando si apre la sessione di **Londra**, il prezzo tipicamente fa uno **spazzamento
  (liquidity sweep)** di uno dei due lati del range asiatico — questa è la fase di
  **Manipulation**: un movimento che sembra direzionale ma serve solo a raccogliere liquidità,
  prima di invertire.
- Dopo lo sweep, il prezzo si muove con decisione nella direzione OPPOSTA a quella appena
  spazzata — questa è la **Distribution**, il vero movimento della giornata (il "potenziale
  massimo/minimo del giorno" nell'esempio).
- Esempio ribassista concreto dal post: il prezzo sale (manipolazione, sweep della liquidità
  del lato alto della sessione di Londra) e poi scende con decisione (distribuzione) — un
  trade short si cerca sul rientro dopo quello sweep, non durante la salita.

## 3. Come si forma il "Market Bias" (la direzione attesa della giornata)

Il post scompone il bias di mercato in tre pilastri che si combinano insieme, non uno solo:

1. **Market structure**: la struttura attuale (serie di massimi/minimi crescenti o
   decrescenti, BOS/CHoCH) — stesso concetto già usato in `analista_ict.py`.
2. **Higher-timeframe highs & lows**: dove si trovano i massimi/minimi sui timeframe superiori
   (H4, D1): il bias intraday si allinea a quello, non lo contraddice.
3. **IRL – ERL (Internal & External Range Liquidity)**: dove si trova la liquidità interna
   (FVG) ed esterna (swing/range/equal highs-lows) rispetto al prezzo attuale — il prezzo
   tende a muoversi verso la liquidità più vicina/probabile.

**Perché serve**: questo è il primo punto che lega esplicitamente SESSIONI (già presenti in
`analista_ict.py` come `session_high_low()`, Asia 01:00-06:00 UTC) al ciclo AMD e al bias
multi-timeframe. Oggi `analista_ict.py` calcola gli oggetti per ogni timeframe separatamente,
ma non ha un concetto di "bias del giorno" che unisca struttura + H4/D1 + liquidità interna/
esterna in un singolo giudizio direzionale — è un pezzo mancante distinto dal "setup
sequenziale" già annotato nell'altro file di questa cartella.

## Collegamento con l'altro file di appunti

Vedi anche `liquidity-premium-discount.md` per i 4 tipi di liquidità e la sequenza a 7 passi di
un setup Premium/Discount — il ciclo AMD qui descritto è lo stesso schema (sweep → inversione)
applicato alle SESSIONI invece che a uno swing generico: sono due letture dello stesso principio
a scale diverse (sessione del giorno vs swing di un dealing range qualsiasi).

## Da studiare ancora

Restano aperti (non letti per intero): "The Rejection Block Trading", "How to Spot an A+
Setup", "Liquidity & Inducement", "How to Avoid a Fakeout", "ICT Daily Bias" (probabilmente
approfondisce proprio il Market Bias qui solo accennato) — e cercare un post dedicato
esplicitamente all'Order Block "puro" e all'IFVG (qui solo citati come sigle, IRL/ERL).
