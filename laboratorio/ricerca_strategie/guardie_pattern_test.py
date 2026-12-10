# -*- coding: utf-8 -*-
"""Test per i 5 moduli guardia pattern (Blocco A, derivati A1/A2/A5/A15/A18)."""
import os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

from guardia_calendario import valuta_calendario, calcola_statistiche_giorno
from guardia_sl_atr import valuta_sl_atr, calcola_sl_dinamico_da_atr
from guardia_early_mae import valuta_early_mae, aggiorna_mae_state, MAEState
from guardia_finestre_asset import valuta_finestra_asset, calcola_statistiche_finestra
from guardia_size_vol import valuta_size_asset, valuta_risk_based_size, calcola_lotto_ottimale


# Timestamp corretti (UTC)
TS_MONDAY_12 = 1796644800    # 2026-12-07 12:00 UTC (Monday)
TS_TUESDAY_12 = 1796731200   # 2026-12-08 12:00 UTC (Tuesday)
TS_WED_8 = 1796803200        # 2026-12-09 08:00 UTC (Wednesday) - XAUUSD window
TS_WED_12 = 1796817600       # 2026-12-09 12:00 UTC (Wednesday)
TS_THU_12 = 1796904000       # 2026-12-10 12:00 UTC (Thursday)


def test_calendario_mercoledi_blocco():
    # Mercoledì 9 dic 2026 12:00 UTC = weekday 2
    r = valuta_calendario(timestamp_apertura=TS_WED_12, giorni_blocco={2})
    assert r["ok"] is False
    assert r["giorno_settimana"] == 2
    assert "Mercoled" in r["motivo"]


def test_calendario_lunedi_ok():
    # Lunedì 7 dic 2026 12:00 UTC = weekday 0
    r = valuta_calendario(timestamp_apertura=TS_MONDAY_12, giorni_blocco={2})
    assert r["ok"] is True
    assert r["giorno_settimana"] == 0
    assert "Luned" in r["motivo"]


def test_sl_atr_ratio_ok():
    r = valuta_sl_atr(asset="XAUUSD", timeframe="M15", distanza_stop_pip=30, atr_pip=100, ratio_min=0.15, ratio_max=0.50)
    assert r["ok"] is True
    assert r["ratio_effettivo"] == 0.3


def test_sl_atr_ratio_troppo_stretto():
    r = valuta_sl_atr(asset="XAUUSD", timeframe="M15", distanza_stop_pip=10, atr_pip=100, ratio_min=0.15, ratio_max=0.50)
    assert r["ok"] is False
    assert r["ratio_effettivo"] == 0.1
    assert "troppo stretto" in r["motivo"]


def test_sl_atr_ratio_troppo_largo():
    r = valuta_sl_atr(asset="XAUUSD", timeframe="M15", distanza_stop_pip=60, atr_pip=100, ratio_min=0.15, ratio_max=0.50)
    assert r["ok"] is False
    assert r["ratio_effettivo"] == 0.6
    assert "troppo largo" in r["motivo"]


def test_early_mae_cut_trigger():
    r = valuta_early_mae(mae_r=0.20, tempo_trascorso_sec=120, soglia_mae_r=0.15, tempo_max_sec=300)
    assert r["ok"] is False
    assert r["trigger"] is True
    assert r["mae_r"] == 0.20


def test_early_mae_no_cut_fuori_finestra():
    r = valuta_early_mae(mae_r=0.50, tempo_trascorso_sec=600, soglia_mae_r=0.15, tempo_max_sec=300)
    assert r["ok"] is True
    assert r["trigger"] is False
    assert "fuori finestra" in r["motivo"]


def test_early_mae_no_cut_sotto_soglia():
    r = valuta_early_mae(mae_r=0.10, tempo_trascorso_sec=120, soglia_mae_r=0.15, tempo_max_sec=300)
    assert r["ok"] is True
    assert r["trigger"] is False


def test_finestra_asset_xauusd_dentro():
    # Mercoledì 9 dic 2026 08:00 UTC = dentro finestra 06-10
    r = valuta_finestra_asset(asset="XAUUSD", timestamp=TS_WED_8)
    assert r["ok"] is True
    assert r["in_finestra"] is True
    assert r["finestra_attiva"] == (6, 10)


def test_finestra_asset_xauusd_fuori_boost():
    # Mercoledì 9 dic 2026 14:00 UTC = fuori 06-10, modalità boost = non blocca
    ts = 1796824800  # 2026-12-09 14:00 UTC
    r = valuta_finestra_asset(asset="XAUUSD", timestamp=ts, modalita="boost")
    assert r["ok"] is True
    assert r["in_finestra"] is False
    assert "boost" in r["motivo"]


def test_finestra_asset_xauusd_fuori_block():
    ts = 1796824800  # 14:00 UTC
    r = valuta_finestra_asset(asset="XAUUSD", timestamp=ts, modalita="block")
    assert r["ok"] is False
    assert r["in_finestra"] is False
    assert "Fuori finestra" in r["motivo"]


def test_size_asset_sana():
    r = valuta_size_asset(asset="XAUUSD", lotti=0.05)
    assert r["ok"] is True
    assert r["zona"] == "sana"


def test_size_asset_sotto_minimo():
    r = valuta_size_asset(asset="XAUUSD", lotti=0.01)
    assert r["ok"] is False
    assert r["zona"] == "sotto_minimo"
    assert "minimo" in r["motivo"]


def test_size_asset_sopra_massimo():
    r = valuta_size_asset(asset="XAUUSD", lotti=0.20)
    assert r["ok"] is False
    assert r["zona"] == "sopra_massimo"
    assert "massimo" in r["motivo"]


def test_risk_based_size_ok():
    r = valuta_risk_based_size(asset="XAUUSD", lotti=1.0, sl_pip=50, pip_value=1.0, equity=10000, rischio_pct=0.005)
    assert r["ok"] is True
    assert abs(r["ratio"] - 1.0) < 0.01


def test_risk_based_size_troppo_alto():
    r = valuta_risk_based_size(asset="XAUUSD", lotti=2.0, sl_pip=50, pip_value=1.0, equity=10000, rischio_pct=0.005)
    assert r["ok"] is False
    assert r["ratio"] > 1.2


def test_risk_based_size_troppo_basso():
    r = valuta_risk_based_size(asset="XAUUSD", lotti=0.4, sl_pip=50, pip_value=1.0, equity=10000, rischio_pct=0.005)
    assert r["ok"] is False
    assert r["ratio"] < 0.5


def test_lotto_ottimale_clamp_min():
    r = calcola_lotto_ottimale(asset="XAUUSD", equity=1000, rischio_pct=0.005, sl_pip=50, pip_value=1.0)
    assert r["ok"] is True
    assert 0.02 <= r["lotto_ottimale"] <= 0.13


def test_lotto_ottimale_clamp_max():
    r = calcola_lotto_ottimale(asset="XAUUSD", equity=100000, rischio_pct=0.005, sl_pip=10, pip_value=1.0)
    assert r["ok"] is True
    assert r["lotto_ottimale"] == 0.13


def test_mae_state_aggiornamento():
    state = MAEState()
    new_state = aggiorna_mae_state(state, prezzo_corrente=1990, prezzo_apertura=2000, stop_iniziale=1995, direzione="buy", tempo_trascorso_sec=60)
    assert new_state.max_mae_r == 2.0
    assert new_state.early_cut_triggered is True


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-v"]))
