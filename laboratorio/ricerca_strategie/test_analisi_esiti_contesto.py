#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test comportamentale per analisi_esiti_contesto.py (P0-1)."""

import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent.parent  # repo root da laboratorio/ricerca_strategie
SCRIPT = ROOT / "laboratorio" / "ricerca_strategie" / "analisi_esiti_contesto.py"
RIS = ROOT / "laboratorio" / "ricerca_strategie" / "risultati"
P_ML = RIS / "ML_POST_TRADE.json"
P_CSV = RIS / "P0_1_ESITI_CHIUSI_CONTESTO.csv"
P_MD = RIS / "REPORT_P0_1_ESITI_CONTESTO.md"
P_POCHI = RIS / "P0_1_TRADE_POCHI_PIP.md"


def _ml_ha_chiuse_vere():
    try:
        ml = json.loads(P_ML.read_text(encoding="utf-8"))
    except Exception:
        return False
    return any(p.get("stato") == "CHIUSA" for p in ml.get("posizioni", []))


# ML_POST_TRADE.json e' generato solo dal bot live sul PC del proprietario (mai committato, e'
# dato di conto reale): su un checkout pulito (GitHub, un altro PC) non esiste. Stesso schema di
# laboratorio/ponte/test_credenziali_mt5_su_disco.py:_SOLO_WINDOWS e di
# test_popolazione_chiuse.py:_SERVE_ML_VERO.
@pytest.mark.skipif(
    not _ml_ha_chiuse_vere(),
    reason="ML_POST_TRADE.json con chiuse vere non esiste qui (file locale del bot live, mai "
           "committato): lo script non ha niente da misurare su questa macchina/CI.")
def test_script_produce_output_coerente():
    # Esegui lo script
    res = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True, encoding="utf-8")
    assert res.returncode == 0, "script fallito:\n" + res.stderr

    assert P_CSV.exists(), "CSV mancante"
    assert P_MD.exists(), "report MD mancante"
    assert P_POCHI.exists(), "report pochi pip mancante"

    ml = json.loads(P_ML.read_text(encoding="utf-8"))
    chiusi = [p for p in ml.get("posizioni", []) if p.get("stato") == "CHIUSA"]

    with P_CSV.open("r", encoding="utf-8", newline="") as f:
        righe = list(csv.DictReader(f))
    assert len(righe) == len(chiusi), f"righe CSV {len(righe)} != chiusi ML {len(chiusi)}"

    # colonne chiave richieste
    for col in ["ticket", "asset", "sessione_ml", "sl_pip", "tp_pip", "esito", "pnl_eur", "motivo_chiusura", "tf", "mfe", "mae", "news_flag", "profilo"]:
        assert col in righe[0], f"colonna mancante: {col}"


if __name__ == "__main__":
    test_script_produce_output_coerente()
    print("OK")
