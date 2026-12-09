#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
P0-1 (OC): misura esiti per causa e contesto, con report + CSV + lista trade "pochi pip".
Sola lettura dei dati in laboratorio/ricerca_strategie/risultati/.
Uso: python laboratorio/ricerca_strategie/analisi_esiti_contesto.py
"""

from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parent
RISULTATI = ROOT / "risultati"
P_ML = RISULTATI / "ML_POST_TRADE.json"
P_OUT_MD = RISULTATI / "REPORT_P0_1_ESITI_CONTESTO.md"
P_OUT_CSV = RISULTATI / "P0_1_ESITI_CHIUSI_CONTESTO.csv"
P_OUT_POCHI = RISULTATI / "P0_1_TRADE_POCHI_PIP.md"

PIP_SIZE_BY_ASSET = {
    "EURUSD": 0.0001,
    "GBPUSD": 0.0001,
    "USDJPY": 0.01,
    "XAUUSD": 0.01,
    "XAGUSD": 0.01,
    "US30": 0.01,
    "US500": 0.01,
}


def load_json(p: Path) -> Any:
    with p.open("r", encoding="utf-8") as f:
        return json.load(f)


def is_num(x: Any) -> bool:
    return isinstance(x, (int, float)) and not (isinstance(x, float) and (x != x))


def parse_utc(s: Any) -> Optional[datetime]:
    if not isinstance(s, str):
        return None
    ss = s.strip()
    if not ss or ss == "dato non disponibile":
        return None
    try:
        if ss.endswith("Z"):
            ss = ss[:-1] + "+00:00"
        dt = datetime.fromisoformat(ss)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        return None


def pip_size_for(asset: str) -> Optional[float]:
    return PIP_SIZE_BY_ASSET.get(asset)


def dist_pips(entry: Any, sl: Any, asset: str) -> Optional[float]:
    if not is_num(entry) or not is_num(sl):
        return None
    ps = pip_size_for(asset)
    if not ps or ps <= 0:
        return None
    return abs(float(entry) - float(sl)) / ps


def dist_pips_tp(entry: Any, tp: Any, asset: str) -> Optional[float]:
    if not is_num(entry) or not is_num(tp):
        return None
    ps = pip_size_for(asset)
    if not ps or ps <= 0:
        return None
    return abs(float(tp) - float(entry)) / ps


def rr_nominale(entry: Any, sl: Any, tp: Any) -> Optional[float]:
    if not (is_num(entry) and is_num(sl) and is_num(tp)):
        return None
    risk = abs(float(entry) - float(sl))
    reward = abs(float(tp) - float(entry))
    if risk <= 0:
        return None
    return reward / risk


def r_realizzato(p: Dict[str, Any]) -> Optional[float]:
    for key in ("r_multiple", "rr_realizzato", "r"):
        v = p.get(key)
        if is_num(v):
            return float(v)
    return None


def fascia_sessione_roma(apertura_utc: Optional[datetime]) -> str:
    if not apertura_utc:
        return "N/D"
    # Ora Roma: approssimazione semplice CET/CEST non necessaria qui? Usiamo UTC offset +1/+2 non noto.
    # Meglio: segnare in UTC e aggiungere nota; ma la regola dice "sessione" come nei dati ML (Tokyo/Londra/NY)
    # e "orario Roma" come riferimento operativo. Qui riportiamo l'ora UTC di apertura per chiarezza.
    h = apertura_utc.hour
    if 0 <= h < 8:
        return "fascia_UTC_00-08 (corrisponde a Tokyo nei dati ML, ma conferma con sessione ML)"
    if 8 <= h < 13:
        return "fascia_UTC_08-13"
    if 13 <= h < 17:
        return "fascia_UTC_13-17 (sovrapposizione Londra-NY nei dati ML)"
    if 17 <= h < 22:
        return "fascia_UTC_17-22"
    return "fascia_UTC_22-24"


def main() -> None:
    ml = load_json(P_ML)
    pos_all = list(ml.get("posizioni", []))
    chiusi = [p for p in pos_all if p.get("stato") == "CHIUSA"]

    # Build CSV rows
    righe_csv = []
    pochi_pip: List[Dict[str, Any]] = []

    for p in chiusi:
        asset = p.get("asset") or "N/D"
        direzione = p.get("direzione") or "N/D"
        sessione_ml = p.get("sessione") or "N/D"
        apertura_utc = parse_utc(p.get("apertura_utc") or p.get("orario_apertura_utc") or p.get("orario"))
        chiusura_utc = parse_utc(p.get("chiusura_utc"))
        entry = p.get("entry")
        sl = p.get("sl")
        tp = p.get("tp")
        prezzo_chiusura = p.get("prezzo_chiusura")
        sl_pip = dist_pips(entry, sl, asset) if asset != "N/D" else None
        tp_pip = dist_pips_tp(entry, tp, asset) if asset != "N/D" else None
        rrn = rr_nominale(entry, sl, tp)
        rr = r_realizzato(p)
        esito = p.get("esito") or "N/D"
        pnl = p.get("pnl_eur")
        motivo = p.get("motivo_chiusura") or p.get("motivo_chiusura_normalizzato") or "N/D"
        durata = p.get("durata_minuti")
        tecnica = p.get("tecnica") or (p.get("strategia") or {}).get("nome_formazione") if isinstance(p.get("strategia"), dict) else p.get("strategia")
        if not tecnica:
            tecnica = "N/D"

        # P0-1 campi "se presenti": TF no, MFE/MAE no, news no, profilo no
        tf = "non disponibile (ricavare da ponte MT5, Q1.4)"
        mfe = "non disponibile"
        mae = "non disponibile"
        news_flag = "non disponibile"
        profilo = "non disponibile"

        riga = {
            "ticket": p.get("ticket"),
            "asset": asset,
            "direzione": direzione,
            "sessione_ml": sessione_ml,
            "fascia_apertura_utc": fascia_sessione_roma(apertura_utc),
            "apertura_utc": apertura_utc.isoformat() if apertura_utc else "",
            "chiusura_utc": chiusura_utc.isoformat() if chiusura_utc else "",
            "tf": tf,
            "tecnica": tecnica,
            "entry": entry if is_num(entry) else "",
            "sl": sl if is_num(sl) else "",
            "tp": tp if is_num(tp) else "",
            "prezzo_chiusura": prezzo_chiusura if is_num(prezzo_chiusura) else "",
            "sl_pip": f"{sl_pip:.2f}" if sl_pip is not None else "",
            "tp_pip": f"{tp_pip:.2f}" if tp_pip is not None else "",
            "rr_nominale": f"{rrn:.3f}" if rrn is not None else "",
            "r_realizzato": f"{rr:.4f}" if rr is not None else "",
            "esito": esito,
            "pnl_eur": f"{float(pnl):.2f}" if is_num(pnl) else "",
            "motivo_chiusura": motivo,
            "durata_minuti": f"{float(durata):.2f}" if is_num(durata) else "",
            "profilo": profilo,
            "news_flag": news_flag,
            "mfe": mfe,
            "mae": mae,
        }
        righe_csv.append(riga)

        # "pochi pip": definizione attuale A2 = SL < 20 pip (soglia minima pratica)
        if sl_pip is not None and sl_pip < 20.0:
            pochi_pip.append(
                {
                    "ticket": p.get("ticket"),
                    "asset": asset,
                    "sessione_ml": sessione_ml,
                    "apertura_utc": riga["apertura_utc"],
                    "sl_pip": sl_pip,
                    "tp_pip": tp_pip,
                    "esito": esito,
                    "pnl_eur": pnl if is_num(pnl) else None,
                    "motivo_chiusura": motivo,
                }
            )

    # Scrivi CSV
    if righe_csv:
        with P_OUT_CSV.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(righe_csv[0].keys()))
            w.writeheader()
            w.writerows(righe_csv)

    # Report markdown
    n = len(chiusi)
    n_pochi = len(pochi_pip)
    lines = [
        "# P0-1 — Report esiti per causa e contesto (misura)",
        "",
        f"- Generato: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%SZ')}",
        "- Script: `laboratorio/ricerca_strategie/analisi_esiti_contesto.py`",
        f"- Sorgente: `ML_POST_TRADE.json` (posizioni CHIUSA: **{n}**)",
        "",
        "## Campo per campo (cosa c'è e cosa no)",
        "",
        "| Campo richiesto P0-1 | Stato nei dati ML | Note |",
        "|---|---|---|",
        "| asset | presente | — |",
        "| TF | **non disponibile** | Q1.4: ricavare da ponte MT5 (fonte affidabile). Non inferire. |",
        "| sessione | presente | campo `sessione` (es. Tokyo/Londra/NY/overlap). |",
        "| RR (nominale e realizzato) | parziale | nominale da entry/sl/tp; realizzato da `r_multiple/rr_realizzato/r` se presenti. |",
        "| distanza entry-SL/TP in pip e in ATR | pip: presente/calcolabile | ATR: **non disponibile** nei record ML. |",
        "| motivo chiusura | presente | `motivo_chiusura` + `motivo_chiusura_normalizzato`. |",
        "| durata | presente | `durata_minuti` (numerico quando disponibile). |",
        "| MFE/MAE | **non disponibile** | nessun campo trovato in ML_POST_TRADE. |",
        "| news flag | **non disponibile** | nessun campo trovato in ML_POST_TRADE. |",
        "| profilo (libero/prop) | **non disponibile** | non tracciato nei record ML attuali. |",
        "",
        "## Output prodotti",
        "",
        f"- CSV: `{P_OUT_CSV.name}` ({n} righe, chiusi).",
        f"- Lista trade “pochi pip”: `{P_OUT_POCHI.name}` (definizione: `sl_pip < 20.0`, soglia A2 attuale).",
        "",
        "## Sintesi “pochi pip” (SL < 20 pip, regola A2 attuale)",
        "",
        f"- **{n_pochi}** trade su **{n}** chiusi hanno SL calcolabile < 20.0 pip.",
        "",
    ]
    if pochi_pip:
        # top 15 per pnl peggiori
        pochi_sorted = sorted(pochi_pip, key=lambda x: (x["pnl_eur"] if is_num(x["pnl_eur"]) else 0.0))
        lines.append("| ticket | asset | sessione | sl_pip | tp_pip | esito | pnl_eur | motivo |")
        lines.append("|---|---|---|---:|---:|---|---:|---|")
        for r in pochi_sorted[:30]:
            slp = f"{r['sl_pip']:.2f}" if r["sl_pip"] is not None else "n/d"
            tpp = f"{r['tp_pip']:.2f}" if r["tp_pip"] is not None and is_num(r["tp_pip"]) else "n/d"
            pnlv = f"{r['pnl_eur']:.2f}" if is_num(r["pnl_eur"]) else "n/d"
            lines.append(f"| {r['ticket']} | {r['asset']} | {r['sessione_ml']} | {slp} | {tpp} | {r['esito']} | {pnlv} | {str(r['motivo_chiusura'])[:60]} |")
        if len(pochi_sorted) > 30:
            lines.append(f"| … | … | … | … | … | … | … | altri {len(pochi_sorted)-30} |")
    else:
        lines.append("Nessun trade con SL < 20.0 pip (sui chiusi con SL calcolabile).")

    lines.append("")
    lines.append("## Note oneste")
    lines.append("")
    lines.append("- Questo è una **MISURA** (non una cura). I numeri dipendono dalla qualità dei record ML.")
    lines.append("- MFE/MAE, TF affidabile, news flag e profilo **non esistono** nei dati attuali: servono fonti/record aggiuntivi.")
    lines.append("- La soglia 20 pip è la regola A2 attuale; P0-2 la renderà per classe di asset (spread + ATR).")
    lines.append("")

    P_OUT_MD.write_text("\n".join(lines), encoding="utf-8")

    # File “pochi pip” dedicato
    righe_pochi = [
        "# P0-1 — Trade con SL “pochi pip” (SL < 20.0 pip, regola A2 attuale)",
        "",
        f"- Generato: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%SZ')}",
        f"- Totale: **{n_pochi}** su {n} chiusi.",
        "",
        "| ticket | asset | sessione_ml | apertura_utc | sl_pip | tp_pip | esito | pnl_eur | motivo_chiusura |",
        "|---|---|---|---|---:|---:|---|---:|---|",
    ]
    for r in sorted(pochi_pip, key=lambda x: (x["sl_pip"] if x["sl_pip"] is not None else 999)):
        slp = f"{r['sl_pip']:.2f}" if r["sl_pip"] is not None else "n/d"
        tpp = f"{r['tp_pip']:.2f}" if r["tp_pip"] is not None and is_num(r["tp_pip"]) else "n/d"
        pnlv = f"{r['pnl_eur']:.2f}" if is_num(r["pnl_eur"]) else "n/d"
        righe_pochi.append(
            f"| {r['ticket']} | {r['asset']} | {r['sessione_ml']} | {r['apertura_utc']} | {slp} | {tpp} | {r['esito']} | {pnlv} | {str(r['motivo_chiusura'])[:80]} |"
        )
    P_OUT_POCHI.write_text("\n".join(righe_pochi), encoding="utf-8")

    print("Wrote:", P_OUT_MD)
    print("Wrote:", P_OUT_CSV)
    print("Wrote:", P_OUT_POCHI)
    print("CHIUSI:", n, "POCHI_PIP_SL<20:", n_pochi)


if __name__ == "__main__":
    main()
