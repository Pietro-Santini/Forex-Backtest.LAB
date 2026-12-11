# -*- coding: utf-8 -*-
from pathlib import Path
"""Test macro_report_a6 (puro, mock feed)."""
import os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

import json
from unittest.mock import patch, MagicMock
from macro_report_a6 import (
    classifica_news_strategiche,
    genera_report_macro, _estrai_news_high, _calcola_regime_rischio,
    MacroEvento, MacroReport, genera_report_settimanale, NEWS_FEED_DEFAULT,
)


def test_estrai_news_high_filtra():
    data = {"eventi": [
        {"impatto": "High", "timestamp": 1733808000, "asset": "EURUSD", "tipo": "CPI", "precedente": "2.0", "consenso": "2.1", "effettivo": "2.2"},
        {"impatto": "Medium", "timestamp": 1733808000, "asset": "GBPUSD", "tipo": "GDP"},
        {"impatto": "High", "timestamp": 1733894400, "asset": "USDJPY", "tipo": "NFP"},  # giorno dopo
    ]}
    # 2024-12-10
    out = _estrai_news_high(data, "2024-12-10")
    assert len(out) == 1
    assert out[0].tipo == "CPI"


def test_regime_multi_high_riduci():
    dxy = {"esito": "favorevole", "forza": 0.002}
    ev = [MacroEvento("EURUSD", "12:00", "High", "CPI"), MacroEvento("GBPUSD", "14:00", "High", "GDP")]
    regime, regola, dec = _calcola_regime_rischio(dxy, ev)
    assert regime == "rischio_elevato"
    assert dec == "riduci_rischio"


def test_regime_high_nfp_dxy_su_veto():
    dxy = {"esito": "favorevole", "forza": 0.002}
    ev = [MacroEvento("EURUSD", "12:00", "High", "NFP")]
    regime, regola, dec = _calcola_regime_rischio(dxy, ev)
    assert dec == "veto"
    assert "NFP" in regola


def test_regime_nessun_high_normale():
    dxy = {"esito": "favorevole", "forza": 0.002}
    regime, regola, dec = _calcola_regime_rischio(dxy, [])
    assert dec == "normale"
    assert regime == "risk_on"


def test_genera_report_struttura():
    # mock feed_demo per evitare chiamata rete
    with patch("macro_report_a6.feed_demo") as m_feed:
        m_feed.return_value = {"candele": []}
        with patch("macro_report_a6.valuta_segnale") as m_val:
            m_val.return_value = {"esito": "favorevole", "forza": 0.001, "fonte": {"simbolo": "UUP", "tipo": "etf"}}
            with patch("macro_report_a6._fetch_json") as m_fetch:
                m_fetch.return_value = {"eventi": []}
                r = genera_report_macro(ora_utc=1733808000)
                assert isinstance(r, MacroReport)
                assert r.data_utc == "2024-12-10"
                assert r.decisione_rischio in ("normale", "riduci_rischio", "veto")
                assert r.regime_rischio in ("risk_on", "risk_off", "neutro", "indefinito", "rischio_elevato", "evento_critico_dollaro_forte", "evento_high_singolo")


def test_salva_report(tmp_path):
    r = MacroReport(
        data_utc="2024-12-10",
        generato_utc="2024-12-10T12:00:00+00:00",
        dxy={"esito": "favorevole"},
        eventi_high_oggi=[],
        regime_rischio="risk_on",
        regola_applicata="dxy_favorevole",
        decisione_rischio="normale",
        dettagli={},
    )
    from macro_report_a6 import salva_report_macro
    p = tmp_path / "test_macro.json"
    out = salva_report_macro(r, str(p))
    assert Path(out).exists()
    loaded = json.loads(Path(out).read_text(encoding="utf-8"))
    assert loaded["data_utc"] == "2024-12-10"


def test_news_feed_default_punta_al_bridge_8000():
    assert "127.0.0.1:8000" in NEWS_FEED_DEFAULT

def test_estrai_news_high_formato_bridge_reale():
    # formato reale /news bridge: events/date/impact/title/country (date ISO con timezone)
    data = {"events": [
        {"title": "Cash Rate", "country": "AUD", "date": "2026-12-07T22:30:00-05:00", "impact": "High", "forecast": "4.85%", "previous": "4.85%", "actual": None},
        {"title": "CPI m/m", "country": "USD", "date": "2026-12-08T08:30:00-05:00", "impact": "High", "forecast": "0.3%", "previous": "0.2%", "actual": None},
        {"title": "Low thing", "country": "USD", "date": "2026-12-08T08:30:00-05:00", "impact": "Low", "forecast": "", "previous": "", "actual": None},
    ]}
    eventi = _estrai_news_high(data, "2026-12-08")
    # 2026-12-07T22:30:00-05:00 => 2026-12-08T03:30:00Z (entra nel giorno 08 UTC)
    # 2026-12-08T08:30:00-05:00 => 2026-12-08T13:30:00Z
    assert len(eventi) == 2
    assert all(e.impatto == "High" for e in eventi)
    assert {e.tipo for e in eventi} == {"Cash Rate", "CPI m/m"}

def test_classifica_news_medium_high_pre_post():
    data = {
        "events": [
            {"currency":"USD","impact":"High","title":"CPI","time": 1000},
            {"currency":"USD","impact":"Medium","title":"PMI","time": 2000},
            {"currency":"USD","impact":"Low","title":"Minor","time": 1500},
        ]
    }
    out = classifica_news_strategiche(data, ora_utc_ts=1500, finestra_pre_min=60, finestra_post_min=60)
    assert len(out["high"]) == 1
    assert len(out["medium"]) == 1
    assert out["low_ignorati"] == 1
    assert [e.tipo for e in out["pre"]] == ["PMI"]
    assert [e.tipo for e in out["post"]] == ["CPI"]
    assert out["azione_suggerita"] == "ATTENZIONE"


def test_genera_report_settimanale():
    def fake_news():
        return {"events": [
            {"title": "NFP", "country": "USD", "date": "2026-12-08T13:30:00+00:00", "impact": "High", "forecast": "", "previous": "", "actual": None},
            {"title": "CPI", "country": "USD", "date": "2026-12-10T13:30:00+00:00", "impact": "High", "forecast": "", "previous": "", "actual": None},
        ]}
    report = genera_report_settimanale(giorno_utc="2026-12-11", dxy_feed=None, news_fetcher=fake_news)
    assert report["tipo"] == "settimanale"
    assert report["giorno_fine_utc"] == "2026-12-11"
    assert len(report["giorni"]) == 7
    assert report["totale_eventi_high"] == 2
    assert report["giorni"][0]["data_utc"] == "2026-12-05"
