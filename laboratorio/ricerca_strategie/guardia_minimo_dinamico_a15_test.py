# -*- coding: utf-8 -*-
import os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

from guardia_minimo_dinamico_a15 import valuta_minimo_dinamico


def test_blocca_sotto_minimo_dinamico():
    # XAUUSD: comm ~0.0576 prezzo (5 EUR/lotto su contratto 100, cambio 1.152), ATR M1 1.729, quota 0.1 => atr_quota 0.1729
    # spread 0.20 => minimo ~0.4305
    r = valuta_minimo_dinamico(asset="XAUUSD", timeframe="M1", distanza_stop_prezzo=0.30, spread_prezzo=0.20, cambi=1.152, quota_atr=0.10)
    assert r["ok"] is False
    assert "sotto minimo dinamico" in r["motivo"]
    assert r["componenti"]["minimo_dinamico_prezzo"] > 0.30


def test_passa_sopra_minimo_dinamico():
    r = valuta_minimo_dinamico(asset="XAUUSD", timeframe="M1", distanza_stop_prezzo=1.00, spread_prezzo=0.20, cambi=1.152, quota_atr=0.10)
    assert r["ok"] is True


def test_fail_closed_dati_mancanti():
    r = valuta_minimo_dinamico(asset="XAUUSD", timeframe="M1", distanza_stop_prezzo=None, spread_prezzo=0.2, cambi=1.152)
    assert r["ok"] is False
    r2 = valuta_minimo_dinamico(asset="XAUUSD", timeframe="M1", distanza_stop_prezzo=1.0, spread_prezzo=None, cambi=1.152)
    assert r2["ok"] is False


def test_asset_sconosciuto_blocca():
    r = valuta_minimo_dinamico(asset="ZZZUSD", timeframe="M1", distanza_stop_prezzo=1.0, spread_prezzo=0.1, cambi=1.0)
    assert r["ok"] is False
