from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

import soglie_minime_asset as sma  # noqa: E402


def test_convenzione_pip_standard_documentata():
    assert sma.PIP_SIZE['EURUSD'] == 0.0001
    assert sma.PIP_SIZE['USDJPY'] == 0.01
    assert sma.PIP_SIZE['XAUUSD'] == 0.1
    assert sma.PIP_SIZE['XAGUSD'] == 0.01


def test_classe_asset():
    assert sma.classe_asset('EURUSD') == 'FX'
    assert sma.classe_asset('USDJPY') == 'FX'
    assert sma.classe_asset('XAUUSD') == 'METALS'
    assert sma.classe_asset('XAGUSD') == 'METALS'
    assert sma.classe_asset('US500') == 'INDICES'


def test_soglia_minima_per_classe_p10_arrotondato():
    # P0-2 misura: FX p10 6.42 -> 6 pip; METALS p10 11.35 -> 11 pip
    assert sma.soglia_minima_pip('EURUSD') == 6.0
    assert sma.soglia_minima_pip('GBPUSD') == 6.0
    assert sma.soglia_minima_pip('XAUUSD') == 11.0
    assert sma.soglia_minima_pip('XAGUSD') == 11.0


def test_env_override_per_asset(monkeypatch):
    monkeypatch.setenv('FBL_MIN_STOP_PIP_XAUUSD', '15')
    assert sma.soglia_minima_pip('XAUUSD') == 15.0
    monkeypatch.delenv('FBL_MIN_STOP_PIP_XAUUSD', raising=False)


def test_valuta_distanza_stop_casi_limite():
    # sotto minimo
    ok, motivo = sma.valuta_distanza_stop('EURUSD', 5.9)
    assert ok is False
    assert 'sotto minimo' in motivo.lower()
    # esattamente al minimo
    ok, motivo = sma.valuta_distanza_stop('EURUSD', 6.0)
    assert ok is True
    # sopra
    ok, motivo = sma.valuta_distanza_stop('EURUSD', 6.1)
    assert ok is True
    # metals
    ok, _ = sma.valuta_distanza_stop('XAUUSD', 10.9)
    assert ok is False
    ok, _ = sma.valuta_distanza_stop('XAUUSD', 11.0)
    assert ok is True


def test_distanza_prezzo_a_pip():
    # EURUSD: 0.00060 = 6 pip
    assert abs(sma.prezzo_a_pip('EURUSD', 0.00060) - 6.0) < 1e-9
    # XAUUSD: 1.1 = 11 pip (pip_size 0.1)
    assert abs(sma.prezzo_a_pip('XAUUSD', 1.1) - 11.0) < 1e-9
