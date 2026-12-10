# -*- coding: utf-8 -*-
"""Test per apprendimento_ict.py."""
import os
import sys
import importlib.util

QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)


def _carica():
    spec = importlib.util.spec_from_file_location(
        "apprendimento_ict",
        os.path.join(QUI, "apprendimento_ict.py")
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_normalizza_concetto():
    mod = _carica()
    assert mod.normalizza_concetto("liquidity_sweep") == "liquidity_sweep"
    assert mod.normalizza_concetto("FVG") == "fvg"
    assert mod.normalizza_concetto("ORDER_BLOCK") == "order_block"
    assert mod.normalizza_concetto("sconosciuto") == "sconosciuto"
    assert mod.normalizza_concetto("") == "non_attribuito"
    assert mod.normalizza_concetto(None) == "non_attribuito"
    # Test rimozione prefisso ICT_
    assert mod.normalizza_concetto("ICT_FVG") == "fvg"
    assert mod.normalizza_concetto("ICT_liquidity_sweep") == "liquidity_sweep"


def test_attribuisci_formazione():
    mod = _carica()
    trade = {"tecnica": "liquidity_sweep"}
    assert mod.attribuisci_formazione(trade) == "liquidity_sweep"

    trade = {"nome_formazione": "fvg"}
    assert mod.attribuisci_formazione(trade) == "fvg"

    trade = {"strategia": "order_block"}
    assert mod.attribuisci_formazione(trade) == "order_block"

    trade = {}
    assert mod.attribuisci_formazione(trade) == "non_attribuito"

    # Test con prefisso ICT_
    trade = {"tecnica": "ICT_FVG"}
    assert mod.attribuisci_formazione(trade) == "fvg"


def test_analizza_campione_insufficiente():
    mod = _carica()
    trades = [
        {"tecnica": "fvg", "esito": "WIN", "pnl_netto_eur": 100.0},
        {"tecnica": "fvg", "esito": "LOSS", "pnl_netto_eur": -50.0},
    ]  # solo 2 trade, min_campione=30
    analisi = mod.analizza(trades, min_campione=30)
    assert "concetti" in analisi
    fvg = analisi["concetti"].get("fvg")
    assert fvg is not None
    assert fvg["verdetto"]["stato"] == "campione_insufficiente"


def test_analizza_campione_sufficiente_win():
    mod = _carica()
    # 30 trade WIN, win rate 100%, R medio > 0
    trades = [
        {"tecnica": "fvg", "esito": "WIN", "pnl_netto_eur": 100.0, "r_realizzato": 2.0}
        for _ in range(30)
    ]
    analisi = mod.analizza(trades, min_campione=30)
    fvg = analisi["concetti"].get("fvg")
    assert fvg is not None
    assert fvg["verdetto"]["stato"] == "promosso"


def test_analizza_campione_sufficiente_loss():
    mod = _carica()
    # 30 trade LOSS, win rate 0%
    trades = [
        {"tecnica": "fvg", "esito": "LOSS", "pnl_netto_eur": -50.0, "r_realizzato": -1.0}
        for _ in range(30)
    ]
    analisi = mod.analizza(trades, min_campione=30)
    fvg = analisi["concetti"].get("fvg")
    assert fvg is not None
    assert fvg["verdetto"]["stato"] == "bocciato"


def test_verdetto_campione_insufficiente():
    mod = _carica()
    metriche = {"trade_chiusi": 10}
    v = mod.verdetto(metriche)
    assert v["stato"] == "campione_insufficiente"


def test_propone_aggiustamenti_sotto_campione():
    mod = _carica()
    metriche = {"trade_chiusi": 10}
    prop = mod.proponere_aggiustamenti(metriche)
    assert prop == []


def test_misura_concetto_vuoto():
    mod = _carica()
    m = mod.misura_concetto([])
    assert m["trade_chiusi"] == 0


if __name__ == "__main__":
    import pytest
    sys.exit(pytest.main([__file__, "-v"]))
