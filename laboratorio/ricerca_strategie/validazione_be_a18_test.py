# -*- coding: utf-8 -*-
import os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

from validazione_be_a18 import TradePerValidazione, valida_be_su_trade, metriche_validazione


def test_valida_be_buy_profit():
    # BUY XAUUSD aperto 2000, chiuso 2010 (+10$ ~ 100 pip), movimento max +15$
    t = TradePerValidazione(
        ticket=1, asset="XAUUSD", direzione="buy",
        prezzo_apertura=2000.0, prezzo_chiusura=2010.0,
        stop_iniziale=1995.0, tp_iniziale=2020.0,
        profit_eur=100.0, commissione_eur=5.0, swap_eur=0.0,
        timeframe="M15", durata_secondi=3600,
        pip_value=0.01, cambi={"USD": 1.087},
        movimento_favore_max=15.0,
    )
    r = valida_be_su_trade(t)
    assert r["ok"] is True, f"ok=False: {r.get('motivo')}"
    assert r["stop_be_calcolato"] > t.prezzo_apertura
    assert r["chiusura_prematura"] is False


def test_valida_be_sell_loss_limitata():
    t = TradePerValidazione(
        ticket=2, asset="XAUUSD", direzione="sell",
        prezzo_apertura=2000.0, prezzo_chiusura=1990.0,
        stop_iniziale=2005.0, tp_iniziale=1980.0,
        profit_eur=-100.0, commissione_eur=5.0, swap_eur=0.0,
        timeframe="M15", durata_secondi=3600,
        pip_value=0.01, cambi={"USD": 1.087},
        movimento_favore_max=5.0,
    )
    r = valida_be_su_trade(t)
    assert r["ok"] is True, f"ok=False: {r.get('motivo')}"
    assert r["stop_be_calcolato"] < t.prezzo_apertura


def test_metriche_aggrega():
    r1 = {"ok": True, "chiusura_prematura": False, "perdita_limitata": True, "profit_eur_reale": 100.0, "asset": "XAUUSD"}
    r2 = {"ok": True, "chiusura_prematura": True, "perdita_limitata": False, "profit_eur_reale": 50.0, "asset": "XAUUSD"}
    r3 = {"ok": False, "motivo": "pareggio non calcolabile"}
    m = metriche_validazione([r1, r2, r3])
    assert m["N_totali"] == 2
    assert m["chiusure_premature"] == 1
    assert m["perdite_limitates"] == 1
    assert "XAUUSD" in m["asset_coperti"]


def test_asset_sconosciuto():
    t = TradePerValidazione(
        ticket=3, asset="PIPPO", direzione="buy",
        prezzo_apertura=100.0, prezzo_chiusura=101.0,
        stop_iniziale=99.0, tp_iniziale=102.0,
        profit_eur=10.0, commissione_eur=1.0, swap_eur=0.0,
        timeframe="M15", durata_secondi=100,
        pip_value=0.0001, cambi={"USD": 1.0},
        movimento_favore_max=2.0,
    )
    r = valida_be_su_trade(t)
    assert r["ok"] is False
    assert "non calcolabile" in r["motivo"]
