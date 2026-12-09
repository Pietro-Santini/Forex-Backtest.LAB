# Baseline broker congelata (MetaQuotes) — 2026-12-09

- Congelato (UTC): 2026-12-09 09:58:25Z
- Sorgente: `GET /history_deals` broker ponte (immutabile per conto) — conto `10013846026 MetaQuotes-Demo`
- Grezzo salvato accanto: `laboratorio/ricerca_strategie/risultati/STORICO_BROKER_METAQUOTES_RAW_2026-12-09.json`
- Finestra: 2026-11-27T05:00:35Z -> 2026-12-09T06:44:59Z

## Numeri (N dichiarato)

- N posizioni chiuse: **816**
- W/L/BE (profitto>0 / <0 / =0): **303 / 497 / 16** (N=816)
- WR A = WIN/(WIN+LOSS+BE): **37.1324%** (N=816)
- WR B = WIN/(WIN+LOSS): **37.875%** (N=800)
- PF = gross_pos/gross_neg: **0.634607** (gross_pos=9271.43, gross_neg=14609.72, N=816)
- PnL netto somma profit: **-5338.29** (N=816)

## Breakdown

- Per symbol: XAUUSD=529, XAGUSD=150, USDJPY=61, GBPUSD=48, EURUSD=28
- Per reason: SL=574, TP=175, EA=52, MANUAL=8, PONTE=6, prova invio ordini 2.2.178, chiusura subito dopo=1
- Per side: BUY=415, SELL=401

## Limiti / uso

- Baseline solo MetaQuotes-Demo 10013846026; NON mescolare con FTMO.
- N=816 ma resta un conto demo/singolo conto: usare come baseline congelata di questo conto, non come prova universale.
- MFE/MAE, motivo strategia, timeframe decisione non sono in history_deals: richiedono join con decisioni app (A1 tabella).
- Nessun WR/PF dichiarato "migliorato" senza confronto sulla stessa sorgente congelata e stesso conto.

## Perché questa è la baseline

- I numeri precedenti (39,1% / 35,44% / 36,36% / 32,26%) venivano da istantanee/sorgenti diverse (ML_POST_TRADE rigenerato o misura manuale precedente): cambiano col tempo. Lo storico broker per conto è immutabile e rieseguibile salvando il grezzo.
