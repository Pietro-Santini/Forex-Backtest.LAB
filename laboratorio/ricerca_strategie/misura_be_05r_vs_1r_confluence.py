#!/usr/bin/env python3
"""Misura PUNTO 17 (6 dic 2026): break-even a 0.5R vs 1R paga di piu'?

Confronto MISURATO sullo stesso motore/segnale/dati, cambiando SOLO break_even_dopo_r.
Nessun ordine reale. Nessun ponte/app/installer.

Motore: motore_comune_backtest.py (replay M1, stop-before-target nella stessa candela).
Dati: dati/candele_M1.npz (XAUUSD, HistData M1 2022-01-02..2025-12-31 UTC).
Strategia candidata (da LISTA): Confluence C (C_base_piu_sweep_a1) + base come controllo,
XAUUSD M15/M30/H1. Modi: libero e prop_firm_prudente.

Nota: il BE e' una protezione (sposta SL a entrata). Il trade-off misurato e':
- 0.5R protegge prima ma puo' tagliare trade che ritracciano e poi vanno a TP;
- 1.0R lascia respirare ma espone piu' a ritorni in perdita.
La decisione va presa sui NUMERI, non sull'intuizione.
"""
from __future__ import annotations

import json
import math
import os
import sys
from datetime import datetime, timezone

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)

from motore_comune_backtest import ParametriUscita, aggrega_da_m1, backtest, carica_m1  # noqa: E402
from backtest_confluence_ablazione import build_signal, mesi_pos_su_tot  # noqa: E402

RISULTATI_DIR = os.path.join(QUI, "risultati")


def metrica(res):
    m = res.metriche
    trades = res.trades
    pos, tot, by_month = mesi_pos_su_tot(trades)
    expectancy = (m["pnl_netto_euro"] / m["trade_totali"]) if m["trade_totali"] > 0 else 0.0
    worst = min((float(t.get("pnl_euro") or 0.0) for t in trades), default=0.0)
    be_trades = sum(1 for t in trades if abs(float(t.get("pnl_euro") or 0.0)) <= 0.35)
    return {
        "trade": m["trade_totali"],
        "win_pct": round(m["win_rate_pct"], 2),
        "profit_factor": None if m["profit_factor"] is None else round(m["profit_factor"], 4),
        "expectancy_eur": round(expectancy, 4),
        "pnl_eur": round(m["pnl_netto_euro"], 2),
        "max_dd_pct": round(m["max_drawdown_pct"], 2),
        "dd_giorno_pct": round(m["max_dd_giornaliero_pct"], 2),
        "mesi_pos": pos,
        "mesi_tot": tot,
        "mesi_pos_su_tot": f"{pos}/{tot}",
        "challenge_fallita": m["challenge_fallita"],
        "motivo_fallimento": m["motivo_fallimento"],
        "R_medio": round(m["R_medio"], 4),
        "peggior_trade_eur": round(worst, 2),
        "trade_chiusi_be_circa": be_trades,
    }


def run():
    os.makedirs(RISULTATI_DIR, exist_ok=True)
    m1 = carica_m1()

    varianti = [
        ("A_base_trend_sessione_pullback", True, False, False),
        ("C_base_piu_sweep_a1", True, False, True),
    ]
    timeframes = ["M15", "M30", "H1"]
    modi = [
        ("libero", None, None),
        ("prop_firm_prudente", 5.0, 10.0),
    ]
    be_opzioni = [
        ("NO_BE", None),
        ("BE_0.5R", 0.5),
        ("BE_1.0R", 1.0),
    ]

    base = dict(
        rr=2.0,
        break_even_a_r=0.0,
        trailing_dopo_r=1.5,
        trailing_distanza_r=1.0,
        costo=0.20,
        one_position=True,
    )

    rows = []
    for tf in timeframes:
        minuti = {"M15": 15, "M30": 30, "H1": 60}[tf]
        barre_tf = aggrega_da_m1(m1, minuti)
        for nome_var, use_session, use_regime, use_sweep in varianti:
            prepara, segnale = build_signal(use_session, use_regime, use_sweep)
            prepara(barre_tf)
            for modo_nome, lim_g, lim_t in modi:
                for be_nome, be_dopo in be_opzioni:
                    params = ParametriUscita(
                        **base,
                        break_even_dopo_r=be_dopo,
                        limite_giornaliero_pct=lim_g,
                        limite_totale_pct=lim_t,
                    )
                    nome = f"{nome_var}__{tf}__{modo_nome}__{be_nome}"
                    res = backtest(m1, tf, segnale, params, modalita="replay", nome=nome, campiona_equity=False)
                    row = {
                        "strategia": nome_var,
                        "timeframe": tf,
                        "modo": modo_nome,
                        "be": be_nome,
                        "break_even_dopo_r": be_dopo,
                        **metrica(res),
                    }
                    rows.append(row)
                    print(f"DONE {nome} | trade={row['trade']} PF={row['profit_factor']} pnl={row['pnl_eur']} DD={row['max_dd_pct']}% win={row['win_pct']}% Rmedio={row['R_medio']} BE~={row['trade_chiusi_be_circa']}")

    confronti = []
    for tf in timeframes:
        for nome_var, _, _, _ in varianti:
            for modo_nome, _, _ in modi:
                r05 = next(r for r in rows if r["strategia"] == nome_var and r["timeframe"] == tf and r["modo"] == modo_nome and r["be"] == "BE_0.5R")
                r10 = next(r for r in rows if r["strategia"] == nome_var and r["timeframe"] == tf and r["modo"] == modo_nome and r["be"] == "BE_1.0R")
                rno = next(r for r in rows if r["strategia"] == nome_var and r["timeframe"] == tf and r["modo"] == modo_nome and r["be"] == "NO_BE")

                def delta(a, b, k):
                    va, vb = a.get(k), b.get(k)
                    if va is None or vb is None:
                        return None
                    return round(va - vb, 4)

                confronti.append({
                    "strategia": nome_var, "timeframe": tf, "modo": modo_nome,
                    "pf_05": r05["profit_factor"], "pf_10": r10["profit_factor"], "pf_no": rno["profit_factor"],
                    "pnl_05": r05["pnl_eur"], "pnl_10": r10["pnl_eur"], "pnl_no": rno["pnl_eur"],
                    "dd_05": r05["max_dd_pct"], "dd_10": r10["max_dd_pct"],
                    "win_05": r05["win_pct"], "win_10": r10["win_pct"],
                    "trade_05": r05["trade"], "trade_10": r10["trade"],
                    "Rmedio_05": r05["R_medio"], "Rmedio_10": r10["R_medio"],
                    "be_circa_05": r05["trade_chiusi_be_circa"], "be_circa_10": r10["trade_chiusi_be_circa"],
                    "delta_pf_05_meno_10": delta(r05, r10, "profit_factor"),
                    "delta_pnl_05_meno_10": delta(r05, r10, "pnl_eur"),
                    "delta_dd_05_meno_10": delta(r05, r10, "max_dd_pct"),
                    "delta_Rmedio_05_meno_10": delta(r05, r10, "R_medio"),
                    "meglio_pnl": "0.5R" if (r05["pnl_eur"] > r10["pnl_eur"]) else ("1.0R" if r10["pnl_eur"] > r05["pnl_eur"] else "pari"),
                    "meglio_pf": ("0.5R" if (r05["profit_factor"] or 0) > (r10["profit_factor"] or 0) else ("1.0R" if (r10["profit_factor"] or 0) > (r05["profit_factor"] or 0) else "pari")),
                    "meglio_dd": "0.5R" if r05["max_dd_pct"] < r10["max_dd_pct"] else ("1.0R" if r10["max_dd_pct"] < r05["max_dd_pct"] else "pari"),
                })

    wins_05_pnl = sum(1 for c in confronti if c["meglio_pnl"] == "0.5R")
    wins_10_pnl = sum(1 for c in confronti if c["meglio_pnl"] == "1.0R")
    wins_05_pf = sum(1 for c in confronti if c["meglio_pf"] == "0.5R")
    wins_10_pf = sum(1 for c in confronti if c["meglio_pf"] == "1.0R")
    wins_05_dd = sum(1 for c in confronti if c["meglio_dd"] == "0.5R")
    wins_10_dd = sum(1 for c in confronti if c["meglio_dd"] == "1.0R")
    avg_delta_pnl = round(sum((c["delta_pnl_05_meno_10"] or 0) for c in confronti) / len(confronti), 2)
    avg_delta_pf = round(sum((c["delta_pf_05_meno_10"] or 0) for c in confronti) / len(confronti), 4)

    sintesi = {
        "confronti_totali": len(confronti),
        "pnl_meglio_05R": wins_05_pnl,
        "pnl_meglio_10R": wins_10_pnl,
        "pf_meglio_05R": wins_05_pf,
        "pf_meglio_10R": wins_10_pf,
        "dd_meglio_05R": wins_05_dd,
        "dd_meglio_10R": wins_10_dd,
        "media_delta_pnl_05_meno_10_eur": avg_delta_pnl,
        "media_delta_pf_05_meno_10": avg_delta_pf,
        "nota": "delta > 0 favorisce 0.5R; delta < 0 favorisce 1.0R. Modo libero = piu potenza statistica; prop_firm = realistico.",
    }

    out = {
        "meta": {
            "titolo": "Punto 17 - Misura BE 0.5R vs 1R (Confluence C + base controllo, XAUUSD)",
            "data_misura_utc": datetime.now(timezone.utc).isoformat(),
            "dati": "dati/candele_M1.npz XAUUSD HistData M1 2022-01-02..2025-12-31 UTC",
            "motore": "motore_comune_backtest.py replay M1, stop-before-target stessa candela",
            "strategia_candidata": "C_base_piu_sweep_a1 (Confluence C) + A_base controllo",
            "timeframe": timeframes,
            "modi": [m[0] for m in modi],
            "varianti_be": [b[0] for b in be_opzioni],
            "parametri_fissi": base,
            "proxy_sessione": "UTC 07:00-16:00 (DST non gestito) - ereditato da confluence ablation",
            "limiti": "Nessun ordine reale. Nessuna modifica a default. Solo misura.",
        },
        "righe": rows,
        "confronti_05_vs_10": confronti,
        "sintesi": sintesi,
    }

    json_path = os.path.join(RISULTATI_DIR, "misura_be_05r_vs_1r_confluence.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"JSON: {json_path}")

    lines = []
    lines.append("# Punto 17 - Misura BE 0.5R vs 1R (XAUUSD Confluence)")
    lines.append("")
    lines.append("Misura REALE su storico (replay M1). **Nessun ordine reale.** Nessuna modifica al default.")
    lines.append("")
    lines.append(f"- Data misura (UTC): {out['meta']['data_misura_utc']}")
    lines.append("- Dati: XAUUSD M1 HistData 2022-01-02..2025-12-31 UTC")
    lines.append("- Strategia candidata: **Confluence C** (`C_base_piu_sweep_a1`) + A base controllo")
    lines.append("- TF: M15/M30/H1 | modi: libero, prop_firm_prudente")
    lines.append("- Parametri fissi: rr=2.0, BE a 0R, trailing dopo 1.5R distanza 1R, costo 0.20, one_position")
    lines.append("- Varianti: NO_BE / BE 0.5R / BE 1.0R (solo `break_even_dopo_r` cambia)")
    lines.append("")
    lines.append("## Tabella completa")
    lines.append("")
    lines.append("| strategia | TF | modo | BE | trade | win% | PF | expectancy EUR | PnL EUR | max DD % | DD giorno % | R medio | BE~trade | mesi+/tot |")
    lines.append("|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in rows:
        pf = "" if r["profit_factor"] is None else f"{r['profit_factor']:.4f}"
        lines.append(f"| {r['strategia']} | {r['timeframe']} | {r['modo']} | {r['be']} | {r['trade']} | {r['win_pct']} | {pf} | {r['expectancy_eur']} | {r['pnl_eur']} | {r['max_dd_pct']} | {r['dd_giorno_pct']} | {r['R_medio']} | {r['trade_chiusi_be_circa']} | {r['mesi_pos_su_tot']} |")
    lines.append("")
    lines.append("## Confronto diretto 0.5R vs 1.0R")
    lines.append("")
    lines.append("| strategia | TF | modo | PF 0.5 | PF 1.0 | PnL 0.5 | PnL 1.0 | DD 0.5% | DD 1.0% | Rm 0.5 | Rm 1.0 | dPnL (0.5-1.0) | dPF | meglio PnL | meglio PF | meglio DD |")
    lines.append("|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|")
    for c in confronti:
        pf05 = "" if c["pf_05"] is None else f"{c['pf_05']:.4f}"
        pf10 = "" if c["pf_10"] is None else f"{c['pf_10']:.4f}"
        dpf = "" if c["delta_pf_05_meno_10"] is None else f"{c['delta_pf_05_meno_10']:.4f}"
        lines.append(f"| {c['strategia']} | {c['timeframe']} | {c['modo']} | {pf05} | {pf10} | {c['pnl_05']} | {c['pnl_10']} | {c['dd_05']} | {c['dd_10']} | {c['Rmedio_05']} | {c['Rmedio_10']} | {c['delta_pnl_05_meno_10']} | {dpf} | {c['meglio_pnl']} | {c['meglio_pf']} | {c['meglio_dd']} |")
    lines.append("")
    lines.append("## Sintesi")
    lines.append("")
    for k, v in sintesi.items():
        lines.append(f"- {k}: {v}")
    lines.append("")
    lines.append("## Lettura (fatti)")
    lines.append("")
    lines.append(f"- Casi (su {sintesi['confronti_totali']}): PnL migliore 0.5R={sintesi['pnl_meglio_05R']}, 1.0R={sintesi['pnl_meglio_10R']}; PF migliore 0.5R={sintesi['pf_meglio_05R']}, 1.0R={sintesi['pf_meglio_10R']}; DD migliore 0.5R={sintesi['dd_meglio_05R']}, 1.0R={sintesi['dd_meglio_10R']}.")
    lines.append(f"- Media delta PnL (0.5R-1.0R) = {sintesi['media_delta_pnl_05_meno_10_eur']} EUR; media delta PF = {sintesi['media_delta_pf_05_meno_10']}.")
    lines.append("- Il BE a 0.5R aumenta il numero di uscite a BE (protezione anticipata) ma puo' ridurre R medio/PnL se taglia trade che recuperano; 1.0R lascia piu' respiro ma espone a ritorni.")
    lines.append("")
    lines.append("## Limiti")
    lines.append("")
    lines.append("- Solo XAUUSD 2022-2025, solo Confluence A/C, solo M15/M30/H1. Nessuna validazione live/forward.")
    lines.append("- Proxy sessione UTC fisso (DST non gestito), come ablation originale.")
    lines.append("- Costi fissi 0.20 EUR/trade; slippage non modellato oltre costo.")
    lines.append("- Il risultato NON autorizza cambio default da solo senza conferma robusta su altri asset/setup e validazione live.")

    md_path = os.path.join(RISULTATI_DIR, "misura_be_05r_vs_1r_confluence.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"MD: {md_path}")

    print("\nSINTESI:", json.dumps(sintesi, ensure_ascii=False))
    return out


if __name__ == "__main__":
    run()
