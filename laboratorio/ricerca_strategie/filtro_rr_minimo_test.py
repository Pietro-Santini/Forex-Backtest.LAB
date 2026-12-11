from __future__ import annotations
import sys
from pathlib import Path
QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

import filtro_rr_minimo as frm  # noqa: E402


def test_flag_spento_default_non_blocca(monkeypatch):
    monkeypatch.delenv('FBL_RR_MINIMO_ATTIVO', raising=False)
    blocca, motivo = frm.valuta_rr_minimo(rr=1.2)
    assert blocca is False
    assert 'disattiv' in motivo.lower()


def test_flag_acceso_blocca_rr_sotto_target(monkeypatch):
    monkeypatch.setenv('FBL_RR_MINIMO_ATTIVO', '1')
    monkeypatch.setenv('FBL_RR_MINIMO_TARGET', '2.0')
    blocca, motivo = frm.valuta_rr_minimo(rr=1.5)
    assert blocca is True
    assert 'RR_MINIMO' in motivo
    assert '1.50' in motivo
    assert '2.00' in motivo


def test_flag_acceso_accetta_rr_uguale_target(monkeypatch):
    monkeypatch.setenv('FBL_RR_MINIMO_ATTIVO', '1')
    monkeypatch.setenv('FBL_RR_MINIMO_TARGET', '2.0')
    blocca, motivo = frm.valuta_rr_minimo(rr=2.0)
    assert blocca is False


def test_flag_acceso_fail_open_su_rr_mancante(monkeypatch):
    monkeypatch.setenv('FBL_RR_MINIMO_ATTIVO', '1')
    blocca, motivo = frm.valuta_rr_minimo(rr=None)
    assert blocca is False
    assert 'fail-open' in motivo.lower() or 'non disponibile' in motivo.lower()
