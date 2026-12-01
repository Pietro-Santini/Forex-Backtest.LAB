# Studio ICT — AMDX Model (le 4 fasi di una sessione)

Appunti originali (parole mie), letti il 1 dicembre 2026 dal post "The AMDX Model" (8 slide,
pubblicato 11 novembre 2026) della pagina Instagram pubblica **@ict** ("Inner Circle Trader" —
didattica, non il trader originale ICT). Nessuna immagine salvata, nessun caption copiato.

Fonte: instagram.com/ict/p/Dfml64VEogi/, letto per intero il 1 dicembre 2026.

## 1. Le quattro fasi (AMDX, non solo AMD)

Il post estende il classico ciclo AMD (Accumulation-Manipulation-Distribution, già annotato in
`sessioni-amd-market-bias.md`) aggiungendo una quarta fase esplicita:

- **Q1 — Accumulation**: il prezzo si consolida dentro un range definito, costruendo potenziale
  liquidità sopra i massimi e sotto i minimi del range ("Q1 builds the range").
- **Q2 — Manipulation**: il prezzo esce dal range di accumulazione spazzando la liquidità appena
  costruita; può sembrare un breakout vero ma è una trappola ("Q2 runs it, that's a trap") —
  rafforza la stessa idea già vista nel ciclo AMD: la manipolazione può anche proseguire nella
  direzione del breakout invece di invertire sempre, quindi da sola non è conferma.
- **Q3 — Distribution**: dopo lo sweep, il prezzo si allontana con decisione dalla zona di
  manipolazione; un displacement forte e un Market Structure Shift aiutano a confermare il trend
  che si sta sviluppando ("Q3 expands away").
- **Q4 — Expansion**: il prezzo prosegue nella direzione stabilita, potenzialmente puntando alla
  liquidità opposta; displacement forte, continuazione strutturale e FVG aiutano a identificare
  lo slancio sostenuto ("Q4 further expansion").

**Perché serve**: `analista_ict.py` ha già `liquidity_sweep()`, `displacement_detector()`,
`bos_detector()`/`choch_detector()` e `fvg_detector()` — i mattoni delle 4 fasi esistono tutti,
ma nessun codice etichetta esplicitamente in quale "quarto" (Q1-Q4) si trova il prezzo in un dato
momento. È lo stesso tipo di lacuna già annotata in `sessioni-amd-market-bias.md` per il bias
giornaliero: qui la granularità è più fine (4 fasi anziché 3) e non legata necessariamente a una
sessione di mercato specifica, ma a qualunque ciclo locale accumulo→sweep→trend→espansione.

## Collegamento con gli altri appunti

Questo è lo stesso principio sweep→inversione/continuazione già descritto nel ciclo AMD
(`sessioni-amd-market-bias.md`) e nella sequenza a 7 passi Premium/Discount
(`liquidity-premium-discount.md`), ma qui ICT lo scompone in **4** fasi invece di 3, separando
esplicitamente "Distribution" (il movimento che conferma la direzione) da "Expansion" (la
prosecuzione successiva verso la liquidità opposta) — distinzione che negli altri due post non
era così esplicita.

## Idea per il motore ICT (non ancora implementata)

Un rilevatore di fase (`fase_amdx()`) che, dato un range di accumulazione individuato (es. tramite
`premium_discount_detector()` o uno `swing_points()` recente), classifichi ogni barra successiva
come Q1/Q2/Q3/Q4 in base a: dentro il range (Q1) → sweep di uno dei due lati (Q2) → displacement +
MSS nella direzione opposta allo sweep (Q3) → prosecuzione oltre il primo impulso (Q4). Si
incastrerebbe con l'idea di `setup_sequenziale()` già annotata in `liquidity-premium-discount.md`.
