from __future__ import annotations
import sys, os
from pathlib import Path
QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

import veto_macro_soft as vms  # noqa: E402
from macro_report_a6 import MacroEvento, MacroReport  # noqa: E402


def _report(decisione='normale', regime='risk_on', eventi=None):
    return MacroReport(
        data_utc='2026-12-11', generato_utc='2026-12-11T12:00:00Z',
        dxy={'esito':'favorevole'}, eventi_high_oggi=eventi or [],
        regime_rischio=regime, regola_applicata='x', decisione_rischio=decisione,
        dettagli={}
    )


def test_flag_spento_default_nessun_blocco(monkeypatch):
    monkeypatch.delenv('FBL_MACRO_VETO_ATTIVO', raising=False)
    blocca, motivo = vms.valuta_veto_macro(report=_report('veto'))
    assert blocca is False
    assert 'disattiv' in motivo.lower()


def test_flag_acceso_blocca_su_veto(monkeypatch):
    monkeypatch.setenv('FBL_MACRO_VETO_ATTIVO', '1')
    ev=[MacroEvento('USD','13:30:00','High','NFP')]
    blocca, motivo = vms.valuta_veto_macro(report=_report('veto','rischio_estremo',ev))
    assert blocca is True
    assert 'MACRO_VETO' in motivo
    assert 'NFP' in motivo


def test_flag_acceso_non_blocca_normale(monkeypatch):
    monkeypatch.setenv('FBL_MACRO_VETO_ATTIVO', '1')
    blocca, motivo = vms.valuta_veto_macro(report=_report('normale','risk_on',[]))
    assert blocca is False
    assert 'ok' in motivo.lower() or 'normale' in motivo.lower()


def test_flag_acceso_blocca_solo_veto_non_riduci(monkeypatch):
    monkeypatch.setenv('FBL_MACRO_VETO_ATTIVO', '1')
    blocca, motivo = vms.valuta_veto_macro(report=_report('riduci_rischio','rischio_elevato',[]))
    assert blocca is False
