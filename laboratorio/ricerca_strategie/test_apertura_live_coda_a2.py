"""Test A2 per apertura_live_coda.valuta_segnale (comportamentale)."""
from __future__ import annotations

import apertura_live_coda as alc


def _prezzo_vivo_ok(asset, cache):
    return ({"prezzo": 1.1005, "timestamp_utc": "2025-01-06T08:01:00Z", "fonte": "test", "utc_offset_seconds_applied": 0}, None)


def _base_seg():
    metodo = {
        "tf": "M15",
        "metodo": "A",
        "sessione": "londra",
        "sessione_utc_da": 7,
        "sessione_utc_a": 16,
        "primo_ritest": True,
        "stop_tipo": "struttura",
        "target_tipo": "struttura",
        "tp1modo": "app",
        "cap_stop_pip": 50.0,
        "rischio_pct": 0.5,
        "gestione": "nessuna",
        "lotti_fissi": False,
    }
    seg = {
        "asset": "EURUSD",
        "timeframe": "M15",
        "timestamp_utc": "2025-01-06T08:00:00Z",
        "barra_utc": "2025-01-06T08:00:00Z",
        "nome_formazione": "bos_pullback",
        "sessione": "Londra",
        "stato": "in_attesa",
        "provenienza": {"formazione_via": "test"},
        "direzione": 1,
        "entry": 1.1000,
        "sl": 1.0980,  # 20 pips con pip 0.0001
        "tp": 1.1040,
        "pip_size": 0.0001,
        "valore_unita_euro": 100000.0,
        "parametri": dict(metodo),
        "config_id": "PB5A",
    }
    return seg, metodo


def test_a2_distanza_sotto_20(monkeypatch):
    seg, metodo = _base_seg()
    # dist_pip = |1.1000-1.0995|/0.0001 = 5
    seg["sl"] = 1.0995
    monkeypatch.setattr(alc, "prezzo_vivo", _prezzo_vivo_ok)
    val = alc.valuta_segnale(seg, metodo, 10000.0, {})
    assert val["idoneo"] is False
    motivo = val.get("motivo") or ""
    assert "A2_RIFIUTATO (distanza)" in motivo
    assert "soglia=20.00" in motivo
    assert "asset=EURUSD" in motivo
    assert "comment=A2 iniziale" in motivo


def test_a2_rr_sotto_12(monkeypatch):
    seg, metodo = _base_seg()
    # entry 1.1000, sl 1.0980 => 20 pips; tp 1.1010 => reward 10 pips => rr 0.5
    seg["sl"] = 1.0980
    seg["tp"] = 1.1010
    monkeypatch.setattr(alc, "prezzo_vivo", _prezzo_vivo_ok)
    val = alc.valuta_segnale(seg, metodo, 10000.0, {})
    assert val["idoneo"] is False
    motivo = val.get("motivo") or ""
    assert "A2_RIFIUTATO (RR)" in motivo
    assert "soglia=1.20" in motivo
    assert "asset=EURUSD" in motivo
    assert "comment=A2 iniziale" in motivo


def test_a2_dati_mancanti(monkeypatch):
    seg, metodo = _base_seg()
    seg["pip_size"] = None
    monkeypatch.setattr(alc, "prezzo_vivo", _prezzo_vivo_ok)
    val = alc.valuta_segnale(seg, metodo, 10000.0, {})
    assert val["idoneo"] is False
    motivo = val.get("motivo") or ""
    assert "A2_RIFIUTATO" in motivo
    assert "dati mancanti" in motivo