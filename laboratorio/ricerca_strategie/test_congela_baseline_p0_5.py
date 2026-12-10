#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test comportamentale congela_baseline_p0_5.py"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCRIPT = ROOT / "laboratorio" / "ricerca_strategie" / "congela_baseline_p0_5.py"
OUT_JSON = ROOT / "laboratorio" / "ricerca_strategie" / "risultati" / "BASELINE_P0_5.json"
OUT_MD = ROOT / "laboratorio" / "ricerca_strategie" / "risultati" / "BASELINE_P0_5.md"


def test_congela_baseline():
    res = subprocess.run([sys.executable, str(SCRIPT)], capture_output=True, text=True, encoding="utf-8")
    assert res.returncode == 0, res.stderr
    assert OUT_JSON.exists() and OUT_MD.exists()
    data = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    assert "baseline_scelta" in data
    assert data["baseline_scelta"] is not None
    print("OK")


if __name__ == "__main__":
    test_congela_baseline()
