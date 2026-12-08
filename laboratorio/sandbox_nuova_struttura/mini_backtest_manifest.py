# -*- coding: utf-8 -*-
"""
Mini "backtest" su manifest: legge solo metadati da MANIFESTO.json e
MANIFESTO-MULTIASSET.json, produce un riepilogo (stdout e/o file JSON).

Nessun caricamento di array di candele. Nessuna rete. Riproducibile.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def trova_radice_repo(script_path: Path) -> Path:
    """
    Trova la radice del repository: cartella che contiene la sottocartella 'laboratorio'.
    """
    corrente = script_path.resolve().parent
    for _ in range(10):
        if corrente.name == "laboratorio":
            return corrente.parent
        if (corrente / "laboratorio").is_dir() and corrente.name != "laboratorio":
            return corrente
        if corrente.parent == corrente:
            break
        corrente = corrente.parent
    # Fallback: se script è in laboratorio/sandbox_nuova_struttura -> genitore di laboratorio
    if script_path.resolve().parent.name == "sandbox_nuova_struttura":
        return script_path.resolve().parents[2]
    return script_path.resolve().parents[2]


def carica_json(percorso: Path) -> Optional[Dict[str, Any]]:
    if not percorso.is_file():
        return None
    with percorso.open("r", encoding="utf-8") as f:
        return json.load(f)


def riepilogo_manifesto_principale(dati: Dict[str, Any]) -> Dict[str, Any]:
    tf = dati.get("timeframe") or {}
    timeframe_list = []
    for nome_tf, info in tf.items():
        if not isinstance(info, dict):
            continue
        intervallo = info.get("intervallo_date_utc") or {}
        timeframe_list.append(
            {
                "timeframe": nome_tf,
                "file": info.get("file"),
                "candele": info.get("candele"),
                "intervallo_date_utc": intervallo,
                "buchi_conteggio": info.get("buchi_conteggio"),
                "barre_mancanti_totali_stimate": info.get("barre_mancanti_totali_stimate"),
            }
        )
    return {
        "sorgente_file": "MANIFESTO.json",
        "generato_utc": dati.get("generato_utc"),
        "scopo": dati.get("scopo"),
        "timeframe_riepilogo": timeframe_list,
        "conteggio_timeframe": len(timeframe_list),
    }


def riepilogo_manifesto_multiasset(dati: Dict[str, Any]) -> Dict[str, Any]:
    asset = dati.get("asset") or {}
    asset_riepilogo: List[Dict[str, Any]] = []
    if isinstance(asset, dict):
        for simbolo, info in asset.items():
            if not isinstance(info, dict):
                continue
            periodi = info.get("periodi") or []
            periodi_ridotti = []
            for p in periodi:
                if not isinstance(p, dict):
                    continue
                periodi_ridotti.append(
                    {
                        "nome": p.get("nome"),
                        "fuori_campione": p.get("fuori_campione"),
                        "prima_utc": p.get("prima_utc"),
                        "ultima_utc": p.get("ultima_utc"),
                        "candele_m1": p.get("candele_m1"),
                        "buchi_conteggio": p.get("buchi_conteggio"),
                        "sorgente": p.get("sorgente"),
                    }
                )
            asset_riepilogo.append(
                {
                    "simbolo": simbolo,
                    "esito": info.get("esito"),
                    "ha_csv_storico": info.get("ha_csv_storico"),
                    "digits": info.get("digits"),
                    "pip_size": info.get("pip_size"),
                    "candele_m1_totali": info.get("candele_m1_totali"),
                    "periodi": periodi_ridotti,
                }
            )
    # Ordina per simbolo per output stabile
    asset_riepilogo.sort(key=lambda x: str(x.get("simbolo", "")))
    return {
        "sorgente_file": "MANIFESTO-MULTIASSET.json",
        "generato_utc": dati.get("generato_utc"),
        "scopo": dati.get("scopo"),
        "regola_fondamentale": dati.get("regola_fondamentale"),
        "commissioni_slippage": dati.get("commissioni_slippage"),
        "conteggio_asset": len(asset_riepilogo),
        "asset": asset_riepilogo,
    }


def costruisci_report(radice_repo: Path) -> Dict[str, Any]:
    dati_dir = radice_repo / "laboratorio" / "ricerca_strategie" / "dati"
    path_m = dati_dir / "MANIFESTO.json"
    path_ma = dati_dir / "MANIFESTO-MULTIASSET.json"

    report: Dict[str, Any] = {
        "generato_report_utc": datetime.now(timezone.utc).isoformat(),
        "radice_repo_individuata": str(radice_repo),
        "cartella_dati": str(dati_dir),
        "manifesti": {},
        "note": [
            "Report generato solo da metadati dei manifest (nessuna candela caricata).",
            "Esecuzione offline, senza rete.",
        ],
    }

    m = carica_json(path_m)
    if m is not None:
        report["manifesti"]["MANIFESTO.json"] = riepilogo_manifesto_principale(m)
    else:
        report["manifesti"]["MANIFESTO.json"] = {"errore": f"File non trovato: {path_m}"}

    ma = carica_json(path_ma)
    if ma is not None:
        report["manifesti"]["MANIFESTO-MULTIASSET.json"] = riepilogo_manifesto_multiasset(ma)
    else:
        report["manifesti"]["MANIFESTO-MULTIASSET.json"] = {"errore": f"File non trovato: {path_ma}"}

    return report


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Mini riepilogo da manifest (solo metadati), senza caricare candele."
    )
    parser.add_argument(
        "--salva",
        action="store_true",
        help="Salva il report JSON in laboratorio/sandbox_nuova_struttura/output/report_manifest.json",
    )
    args = parser.parse_args()

    script_path = Path(__file__)
    radice = trova_radice_repo(script_path)
    report = costruisci_report(radice)

    testo_json = json.dumps(report, ensure_ascii=False, indent=2)
    print(testo_json)

    if args.salva:
        out_dir = script_path.resolve().parent / "output"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / "report_manifest.json"
        out_file.write_text(testo_json + "\n", encoding="utf-8")
        print(f"\n[salvato] {out_file}", file=__import__("sys").stderr)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
