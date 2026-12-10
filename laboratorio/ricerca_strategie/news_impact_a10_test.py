# -*- coding: utf-8 -*-
import os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

from news_impact_a10 import (
    TradePerNews, EventoNews, classifica_trade_per_news, genera_tabella_news_impact,
    FINESTRE,
)


def make_trade(ticket, asset, dir_, open_utc, close_utc, profit):
    return TradePerNews(
        ticket=ticket, asset=asset, direzione=dir_,
        prezzo_apertura=1.0, prezzo_chiusura=1.0,
        tempo_apertura_utc=open_utc, tempo_chiusura_utc=close_utc,
        profit_eur=profit, commissione_eur=0.5, swap_eur=0.0,
    )


def test_finestra_pre_durante_post():
    # Evento alle 100000
    ev = EventoNews("EURUSD", 100000, "High", "NFP")
    # Trade aperto 1h prima (pre)
    t1 = make_trade(1, "EURUSD", "buy", 99600, 100200, 10.0)
    # Trade aperto durante (0-30min)
    t2 = make_trade(2, "EURUSD", "buy", 100100, 100500, -5.0)
    # Trade aperto dopo (30min-4h)
    t3 = make_trade(3, "EURUSD", "buy", 102000, 104000, 20.0)
    # Trade non correlato (asset diverso)
    t4 = make_trade(4, "AUDJPY", "buy", 99600, 100200, 15.0)

    res = classifica_trade_per_news([t1, t2, t3, t4], [ev])
    high = res["per_impatto_finestra"]["High"]
    assert high["pre"]["N"] == 1
    assert high["durante"]["N"] == 1
    assert high["post"]["N"] == 1


def test_asset_matching():
    ev = EventoNews("USD", 100000, "High", "NFP")
    t1 = make_trade(1, "EURUSD", "buy", 99600, 100200, 10.0)  # match per *USD
    t2 = make_trade(2, "GBPJPY", "buy", 99600, 100200, 10.0)  # no match
    res = classifica_trade_per_news([t1, t2], [ev])
    assert res["per_impatto_finestra"]["High"]["pre"]["N"] == 1


def test_impatto_filtro():
    ev1 = EventoNews("EURUSD", 100000, "High", "NFP")
    ev2 = EventoNews("EURUSD", 200000, "Medium", "CPI")
    t1 = make_trade(1, "EURUSD", "buy", 99600, 100200, 10.0)
    t2 = make_trade(2, "EURUSD", "buy", 199600, 200200, -5.0)
    res = classifica_trade_per_news([t1, t2], [ev1, ev2], solo_impatto=["High"])
    assert "Medium" not in res["per_impatto_finestra"]
    assert res["per_impatto_finestra"]["High"]["pre"]["N"] == 1


def test_tabella_markdown():
    ev = EventoNews("EURUSD", 100000, "High", "NFP")
    t1 = make_trade(1, "EURUSD", "buy", 99600, 100200, 10.0)
    md = genera_tabella_news_impact([t1], [ev])
    assert "A10 — News Impact Table" in md
    assert "| High | pre |" in md
