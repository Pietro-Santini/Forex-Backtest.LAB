"""Test comportamentali per sizing_rischio (CAPITOLO 0A)."""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import sizing_rischio as sr  # noqa: E402


def test_stop_vicino_aumenta_lotti_per_rispettare_0_5_pct():
    # equity 5140, rischio 0.5% = 25.7 EUR. Stop molto vicino: servono più lotti.
    r = sr.calcola_lotti_per_rischio(5140, 0.5, 100, frazione_rischio=0.005, passo_lotto=0.01)
    assert r["scartato"] is False
    assert r["lotti"] > 0.01
    assert r["rischio_euro_effettivo"] is not None
    assert abs(r["rischio_euro_effettivo"] - 25.7) < 1.0


def test_stop_lontano_sotto_lotto_minimo_viene_scartato_non_forzato_a_001():
    # distanza enorme => lotti grezzi < 0.01, deve essere SCARTATO, non 0.01 muto
    r = sr.calcola_lotti_per_rischio(5140, 5000, 100, frazione_rischio=0.005, passo_lotto=0.01)
    assert r["scartato"] is True
    assert r["lotti"] is None
    assert "lotto minimo" in (r["motivo"] or "").lower()


def test_non_restituisce_mai_001_muto_se_sotto_minimo():
    r = sr.calcola_lotti_per_rischio(1000, 10000, 100, frazione_rischio=0.005, passo_lotto=0.01)
    assert r["scartato"] is True
    assert r["lotti"] != 0.01


def test_rischio_effettivo_tracciato():
    r = sr.calcola_lotti_per_rischio(10000, 10, 100, frazione_rischio=0.005, passo_lotto=0.01)
    assert r["scartato"] is False
    assert r["rischio_euro_obiettivo"] == 50.0
    assert r["rischio_euro_effettivo"] == r["lotti"] * 10 * 100
    assert r["rischio_pct_effettivo"] is not None


def test_cappa_a_lotto_massimo_con_avvertenza():
    r = sr.calcola_lotti_per_rischio(100000, 0.1, 100, frazione_rischio=0.005, passo_lotto=0.01, lotto_massimo=1.0)
    assert r["scartato"] is False
    assert r["lotti"] == 1.0
    assert any("cappat" in a.lower() for a in r["avvertenze"])


def test_input_invalidi_scartano():
    assert sr.calcola_lotti_per_rischio(None, 10, 100)["scartato"] is True
    assert sr.calcola_lotti_per_rischio(1000, 0, 100)["scartato"] is True
    assert sr.calcola_lotti_per_rischio(1000, 10, 0)["scartato"] is True
