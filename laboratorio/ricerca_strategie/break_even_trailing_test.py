"""RICHIESTO dal proprietario (3 dicembre 2026 notte): break-even e trailing automatici,
veri e funzionanti, con soglia NON fissa (basata su 1R di rischio e sulla struttura, mai una
percentuale del target) e trailing che segue la struttura ICT (mai una distanza fissa in
pip, mai all'indietro). Nessuna prova usa la rete: le funzioni sono pure.
"""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import controllo_posizioni_live as cpl  # noqa: E402


def _buy(price_open=100.0, sl=99.0, price_current=100.0):
    return {"ticket": 1, "symbol": "XAUUSD", "side": "BUY",
            "price_open": price_open, "sl": sl, "price_current": price_current}


def _sell(price_open=100.0, sl=101.0, price_current=100.0):
    return {"ticket": 2, "symbol": "XAUUSD", "side": "SELL",
            "price_open": price_open, "sl": sl, "price_current": price_current}


def _struttura(invalidata=False, riferimento=None):
    return {"invalidata": invalidata, "riferimento": riferimento}


# ===================== distanza_r / progresso_r =====================

def test_distanza_r_none_senza_sl_dichiarato():
    assert cpl.distanza_r({"price_open": 100.0, "sl": None}) is None
    assert cpl.distanza_r({"price_open": 100.0, "sl": 0}) is None


def test_distanza_r_valore_assoluto():
    assert cpl.distanza_r(_buy(price_open=100.0, sl=99.0)) == 1.0
    assert cpl.distanza_r(_sell(price_open=100.0, sl=101.0)) == 1.0


def test_progresso_r_buy_a_favore():
    pos = _buy(price_open=100.0, sl=99.0, price_current=101.0)
    assert cpl.progresso_r(pos) == 1.0


def test_progresso_r_sell_a_favore():
    pos = _sell(price_open=100.0, sl=101.0, price_current=99.0)
    assert cpl.progresso_r(pos) == 1.0


def test_progresso_r_contro_e_negativo():
    pos = _buy(price_open=100.0, sl=99.0, price_current=99.5)
    assert cpl.progresso_r(pos) == -0.5


def test_progresso_r_none_senza_r():
    assert cpl.progresso_r({"price_open": 100.0, "sl": None, "price_current": 101.0,
                            "side": "BUY"}) is None


# ===================== decidi_breakeven =====================

def test_breakeven_nessuna_azione_sotto_soglia_1r():
    pos = _buy(price_open=100.0, sl=99.0, price_current=100.5)  # 0.5R
    assert cpl.decidi_breakeven(pos, _struttura(), pip=0.1) is None


def test_breakeven_nessuna_azione_se_struttura_non_confermata():
    pos = _buy(price_open=100.0, sl=99.0, price_current=102.0)  # 2R
    assert cpl.decidi_breakeven(pos, _struttura(invalidata=True), pip=0.1) is None
    assert cpl.decidi_breakeven(pos, _struttura(invalidata=None), pip=0.1) is None


def test_breakeven_scatta_a_1r_buy_con_margine_a_favore():
    pos = _buy(price_open=100.0, sl=99.0, price_current=101.0)  # esattamente 1R
    azione = cpl.decidi_breakeven(pos, _struttura(invalidata=False), pip=0.1)
    assert azione is not None
    assert azione["nuovo_sl"] > 100.0  # mai contro: margine a favore, non all'entrata esatta


def test_breakeven_scatta_a_1r_sell_con_margine_a_favore():
    pos = _sell(price_open=100.0, sl=101.0, price_current=99.0)  # esattamente 1R
    azione = cpl.decidi_breakeven(pos, _struttura(invalidata=False), pip=0.1)
    assert azione is not None
    assert azione["nuovo_sl"] < 100.0


def test_breakeven_nessuna_azione_se_sl_gia_oltre_il_pareggio():
    pos = _buy(price_open=100.0, sl=100.5, price_current=102.0)  # 2R ma SL gia' oltre
    assert cpl.decidi_breakeven(pos, _struttura(invalidata=False), pip=0.1) is None


# ===================== decidi_trailing =====================

def test_trailing_nessuna_azione_se_non_ancora_in_pareggio():
    pos = _buy(price_open=100.0, sl=99.0, price_current=101.0)  # SL ancora sotto l'entrata
    azione = cpl.decidi_trailing(pos, _struttura(invalidata=False, riferimento=100.5), pip=0.1)
    assert azione is None


def test_trailing_segue_la_struttura_buy():
    pos = _buy(price_open=100.0, sl=100.1, price_current=102.0)  # gia' in pareggio
    azione = cpl.decidi_trailing(pos, _struttura(invalidata=False, riferimento=101.0), pip=0.1)
    assert azione is not None
    assert azione["nuovo_sl"] < 101.0  # margine di 0,1 pip, mai oltre il riferimento
    assert azione["nuovo_sl"] > pos["sl"]  # solo avanti, mai all'indietro


def test_trailing_segue_la_struttura_sell():
    pos = _sell(price_open=100.0, sl=99.9, price_current=98.0)  # gia' in pareggio
    azione = cpl.decidi_trailing(pos, _struttura(invalidata=False, riferimento=99.0), pip=0.1)
    assert azione is not None
    assert azione["nuovo_sl"] > 99.0
    assert azione["nuovo_sl"] < pos["sl"]


def test_trailing_non_arretra_mai_lo_stop():
    pos = _buy(price_open=100.0, sl=101.0, price_current=101.5)  # SL gia' avanti al riferimento
    azione = cpl.decidi_trailing(pos, _struttura(invalidata=False, riferimento=100.8), pip=0.1)
    assert azione is None


def test_trailing_nessuna_azione_senza_riferimento():
    pos = _buy(price_open=100.0, sl=100.1, price_current=102.0)
    assert cpl.decidi_trailing(pos, _struttura(invalidata=False, riferimento=None), pip=0.1) is None


def test_trailing_nessuna_azione_se_struttura_non_confermata():
    pos = _buy(price_open=100.0, sl=100.1, price_current=102.0)
    azione = cpl.decidi_trailing(pos, _struttura(invalidata=True, riferimento=101.0), pip=0.1)
    assert azione is None
