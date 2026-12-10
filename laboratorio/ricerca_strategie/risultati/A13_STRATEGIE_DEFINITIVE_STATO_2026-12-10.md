# A13 — Strategie definitive/candidate (stato consolidato) — 10 dicembre 2026

**Blocco A, A13. Stato: IN_CORSO (1 candidata reale, altre da validare).**

Fonti: `REGOLE_STRATEGIE_CANDIDATE_v1.md`, `SETUP_DEDICATI_PER_ASSET_TF(.md/.json)`, `SETUP_DEDICATI_PER_ASSET_TF_ESTESO(.md/.json)`, `APPRENDIMENTO_STRATEGIE.json`, backtest correlati.

## Conteggio reale
- **1 promossa/candidata**: Confluence C = base + sweep A1.
- **9 scartate/non promuovere** in REGOLE v1 (mean reversion BB/RSI, BB+ADX, SMA trend canonico, A1 solo, MACD/RSI_EMA M5/M15, blend, regime ATR 0.6-1.8, RSI+EMA M30, filone ICT completo non ancora codificato/testato).
- 15 setup candidati griglia SETUP_DEDICATI + 9 ESTESO = setup esplorativi (non strategie definitive).
- 10 chiavi APPRENDIMENTO_STRATEGIE live: tutte sotto soglia (max 18 trade), 12 disallineate; nessun parametro generato.

## Scheda completa?
- **Confluence C**: quasi completa (contesto M15 primario M30/H1 conferma no M5; sessione NY 13-21 UTC; bias EMA50/200; ingresso pullback EMA20 +/-0.2*ATR14 + candela ripresa + sweep A1; stop swing ultimi 5 barre +0.3*ATR; RR2, BE 1R->0R, trailing 1.5R dist 1R; rischio 0.5%; limiti noti DST/proxy/costi). Manca tesi scritta formale e walk-forward multi-split.
- Altre: no scheda completa.

## Numeri (fuori campione / N)
- **Confluence C XAUUSD (HistData 4y)**: OOS positivo dichiarato train PF 1.298 / test PF 1.100 (split 2022-2023/2024-2025). N test non scritto esplicitamente; N totali M15 1482 (N>=100 ampio). M30 N 657 PF 1.408; H1 N 404 PF 1.222.
- **Manca**: OOS walk-forward multi-split; N test esplicito; OOS N>=100 multi-asset robusto; OOS N>=100 per altre strategie.

## Proposta 3-5 (candidate da validare, NON definitive salvo #1)
1. **Confluence C — XAUUSD M15 NY 13-21 UTC** (priorità 1, unica vera candidata: OOS+, N grande, DD contenuto).
2. **Confluence C — XAUUSD M30** (priorità 2, conferma/slower TF, N>=100).
3. **Confluence C — XAUUSD H1** (priorità 3, conferma cluster; usare come parte cluster).
4. **Breakout Donchian 55 SL2 ATR RR3 — XAUUSD M15** (solo sorvegliata speciale: ponte 2026 N=54 PF 1.52 DD 1.88% ma NON ROBUSTO/corto; serve lungo+OOS).
5. **Pullback trend EMA20/50 RSI14 SL1.5-2 RR2-3 — XAUUSD M30/H1** (baseline/control, sovrapposta a C; manca scheda+OOS propria).

## Verdetto
- Definitive reali oggi = **1** (Confluence C su XAUUSD, meglio cluster M15/M30/H1). 
- Promozione altre solo dopo scheda completa + OOS/walk-forward N>=100.