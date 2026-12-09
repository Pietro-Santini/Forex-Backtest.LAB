#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P0-5 (OC): congela una baseline WR/PF dai backtest storici con metadati.
Sola lettura dei JSON di risultati esistenti, scrive BASELINE_P0_5.json e .md.
Uso: python laboratorio/ricerca_strategie/congela_baseline_p0_5.py
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

ROOT = Path(__file__).resolve().parent
RIS = ROOT / "risultati"
SRC = RIS / "backtest_multi_tf_libero_prop_prudente.json"
OUT_JSON = RIS / "BASELINE_P0_5.json"
OUT_MD = RIS / "BASELINE_P0_5.md"


def main() -> None:
    src = json.loads(SRC.read_text(encoding="utf-8"))
    righe: List[Dict[str, Any]] = src.get("righe", [])

    # Scegli una baseline "rappresentativa": concetto baseline_price_action, modo libero, timeframe M15
    scelto = None
    for r in righe:
        if r.get("concetto") == "baseline_price_action" and r.get("modo") == "libero" and r.get("timeframe") == "M15":
            scelto = r
            break
    if scelto is None and righe:
        scelto = righe[0]

    ora = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%SZ")
    payload = {
        "congelato_utc": ora,
        "scopo": "P0-5 baseline WR/PF congelata (prima iterazione). Serve confronto prima/dopo regole candidate.",
        "definizioni": {
            "wr_pct": "win_rate_pct dal backtest (vinti = pnl_euro > 0 / trade totali * 100, come in motore_comune_backtest)",
            "pf": "profit_factor = somma vinti / |somma persi|; None se nessuna perdita (come in motore_comune_backtest)",
            "campione": "numero trade (campo trade)",
        },
        "sorgente": {
            "file": str(SRC.relative_to(ROOT.parent.parent)),
            "generato_utc_sorgente": src.get("generato_utc"),
            "nota_sorgente": src.get("nota"),
        },
        "baseline_scelta": scelto,
        "nota_onesta": "Questa è una baseline di backtest storico (non live). Campione grande ma su dati ponte storici; non sostituisce walk-forward OOS completo. P0-5 richiede estensione con fold OOS espliciti.",
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md = [
        "# Baseline P0-5 (congelata)",
        "",
        f"- Congelata UTC: **{ora}**",
        f"- Sorgente: `{SRC.relative_to(ROOT.parent.parent)}` (generato sorgente: {src.get('generato_utc')})",
        "",
        "## Definizioni",
        "",
        "- **WR%**: `win_rate_pct` (vinti = pnl>0 su trade totali).",
        "- **PF**: somma vinti / |somma persi| (None se nessuna perdita).",
        "",
        "## Baseline scelta",
        "",
        "```json",
        json.dumps(scelto, ensure_ascii=False, indent=2),
        "```",
        "",
        "## Nota onesta",
        "",
        "- Baseline da backtest storico (non live).",
        "- Per P0-5 serve anche un **walk-forward OOS esplicito** con regole candidate e campione >= 100 per fold/test; questo file è il punto di partenza congelato.",
        "",
    ]
    OUT_MD.write_text("\n".join(md), encoding="utf-8")
    print("Wrote:", OUT_JSON)
    print("Wrote:", OUT_MD)


if __name__ == "__main__":
    main()
