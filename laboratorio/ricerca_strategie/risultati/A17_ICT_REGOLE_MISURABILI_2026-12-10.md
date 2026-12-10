# A17 — Regole ICT candidate misurabili (OOS) — 10 dicembre 2026

**Blocco A, A17. Stato: PARZIALE (regole estratte e mappate; NON misurate fuori campione).**
Fonte: `cervello/ICT-STUDIO/INDICE-COMPLETO-GRIGLIA.md`, `REGOLE-OPERATIVE-ESTRATTE.md`, `INDICE-CONCETTI-PER-ANALISTA.md`, codice `analista_ict.py`, `mfe_mae_m1.py`, `concetti_ict/*`.

## Baseline comune
- **Rottura semplice**: ingresso al primo BOS/rottura livello (analista_ict `bos_detector`), SL oltre swing opposto, senza filtro sweep/displacement/zona/bias.
- **Vince OOS**: expectancy_R e/o PF migliori del baseline a parità costi, DD non peggiore; riportare N, WR, profilo MFE/MAE. Campione minimo dichiarato prima.

## Regole candidate

| Regola | Condizione misurabile | Invalidazione | Vince su rottura semplice se | Dato esiste già |
|---|---|---|---|---|
| A1+A2 Sweep prima del BOS | BOS/CHoCH valido solo se `liquidity_sweep` precedente entro finestra (default 60) coerente | Nessuno sweep => A2 bloccato | A1 batte BOS grezzo su expectancy_R/PF e meno fakeout (MAE precoce) | Sì: `analista_ict.py` + `concetti_ict/filtro_a1_a2_sweep.py` + MFE/MAE |
| A3 Classificazione sweep (wick/body-run/turtle soup/candle H/L) | Wick=oltre+close inside; body_run=close oltre; turtle soup=sweep+reversal rapida | body_run non è sweep | Solo wick/turtle soup batte "rottura=ingresso" | Parziale: sweep wick in `analista_ict.py`; manca classificatore 4 tipi unico |
| MSS score 0-4 | sweep + close oltre swing + displacement/FVG entro 5 barre + vicino livello HTF => valido se score>=3 | score<3 | BOS score>=3 batte score<3 e BOS grezzo | Sì: `concetti_ict/mss_quality.py` + dati core |
| Displacement conferma | range>=1.8*mediana(50) e corpo>50% range dopo sweep/BOS | nessun displacement entro N barre | BOS+sweep+displacement batte senza displacement | Sì: `analista_ict.py` displacement_detector |
| OB Mean Threshold 50% | retest OB rispettato se non attraversa 50% (long low>=50%) | violazione 50% | retest rispettato batte tocco OB qualunque | Sì: `order_block_detector` + `concetti_ict/ob_mean_threshold.py` |
| FVG IOFED25/CE50/FULL100 | misura tocco/fill/reazione a livelli FVG | fill oltre livello scelto senza reazione | entrata CE/IOFED con reazione batte tocco qualunque | Sì: `fvg_detector` + `concetti_ict/fvg_fill_levels.py` |
| IFVG | FVG fallito poi riconquistato (close oltre bordo opposto poi rientro) | no riconquista / perde di nuovo | riconquista riduce falsi breakout vs breakout fallimento | Sì: `ifvg_detector` in `analista_ict.py` |
| Body close rejection vs body break | rejection fakeout se wick oltre ma close dentro; body break se close oltre+tolleranza | break invalida fakeout | filtrare breakout su PDH/PDL/session/equal migliora PF | Sì: `concetti_ict/body_close_rejection.py` + livelli core |
| Premium/Discount | long solo discount, short solo premium (range 200, eq 50%) | contro-zona scartato | filtro zona migliora expectancy/MAE | Sì: `premium_discount_detector` |
| Daily Bias PDH/PDL | score -3..+3 da BOS/CHoCH + PDH/PDL + premium/discount; >=2 long, <=-2 short | neutro/conflitto => no trade | setup allineati a bias battono prendere tutto | Sì: `concetti_ict/daily_bias_pdh_pdl.py` |
| Silver Bullet | setup solo in finestre SB NY + sweep/liquidità+FVG/displacement | fuori finestra o senza sweep/FVG | batte stesso segnale a qualunque ora | Sì: `silver_bullet.py`, `killzone.py` (attenzione fuso) |
| Judas Swing 00:00-05:00 NY | sweep range iniziale poi inversione in finestra NY | no sweep/inversione | batte breakout range sessione | Parziale: `judas_swing.py` (discrepanza finestra/fuso aperta) |
| SMT divergence (confluence) | asset correlati: uno fa nuovo high/low, altro no (allineati per tempo) | no divergenza/stale | con SMT batte senza SMT (più selettivo) | Sì: `smt_divergence.py`; serve disponibilità secondo asset |

## Cautela
- Discrepanze aperte: Judas finestra/fuso; tabella timeframe doppia (non risolvere a intuito).
- "Dato esiste già" != validato; serve OOS con N dichiarato e baseline rottura semplice.
- MFE/MAE disponibile per valutare qualità percorso (`mfe_mae_m1.py`), copertura da dichiarare.