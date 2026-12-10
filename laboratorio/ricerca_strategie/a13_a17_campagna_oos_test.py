#!/usr/bin/env python3
"""Test minimi per a13_a17_campagna_oos.py (puri, senza dataset M1)."""
from __future__ import annotations

import math
import os
import sys

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

from a13_a17_campagna_oos import (  # noqa: E402
    filtra_trades_periodo,
    metriche_da_trades,
    mss_score_proxy,
    premium_discount_ok,
)


def test_filtra_trades_periodo():
    trades = [
        {"t_apertura": 100, "pnl_euro": 1},
        {"t_apertura": 200, "pnl_euro": -1},
        {"t_apertura": 300, "pnl_euro": 2},
    ]
    assert len(filtra_trades_periodo(trades, 200, None)) == 2
    assert len(filtra_trades_periodo(trades, None, 200)) == 1
    assert len(filtra_trades_periodo(trades, 150, 250)) == 1
    assert filtra_trades_periodo(trades, 150, 250)[0]["t_apertura"] == 200


def test_metriche_da_trades_base():
    trades = [
        {"pnl_euro": 10.0, "R": 2.0, "t_apertura": 100, "t_chiusura": 200},
        {"pnl_euro": -5.0, "R": -1.0, "t_apertura": 300, "t_chiusura": 400},
        {"pnl_euro": -5.0, "R": -1.0, "t_apertura": 500, "t_chiusura": 600},
        {"pnl_euro": 10.0, "R": 2.0, "t_apertura": 700, "t_chiusura": 800},
    ]
    m = metriche_da_trades(trades, "r", "M15", "FULL", 0.2)
    assert m["N"] == 4
    assert m["WR_pct"] == 50.0
    assert m["PF"] == 2.0
    assert m["expectancy_R"] == 0.5
    assert m["pnl_eur"] == 10.0
    assert m["expectancy_eur"] == 2.5
    assert m["DD_pct"] >= 0


def test_metriche_da_trades_vuoto():
    m = metriche_da_trades([], "r", "M15", "FULL", 0.2)
    assert m["N"] == 0
    assert m["PF"] is None
    assert m["WR_pct"] == 0.0
    assert m["expectancy_R"] == 0.0


def test_premium_discount_ok():
    # range 200 barre: high costante 110, low 90 -> eq 100
    n = 260
    flt = {
        "pd_high200": np.array([np.nan] * 199 + [110.0] * (n - 199)),
        "pd_low200": np.array([np.nan] * 199 + [90.0] * (n - 199)),
        "close": np.array([100.0] * n),
    }
    # prezzo esattamente a eq -> non discount, non premium
    flt["close"][250] = 100.0
    assert premium_discount_ok(flt, 250, 1) is False
    assert premium_discount_ok(flt, 250, -1) is False
    # long in discount
    flt["close"][250] = 95.0
    assert premium_discount_ok(flt, 250, 1) is True
    assert premium_discount_ok(flt, 250, -1) is False
    # short in premium
    flt["close"][250] = 105.0
    assert premium_discount_ok(flt, 250, 1) is False
    assert premium_discount_ok(flt, 250, -1) is True
    # dato non disponibile
    assert premium_discount_ok(flt, 10, 1) is None


def test_mss_score_proxy_range():
    n = 300
    rng = np.full(n, 1.0)
    close = np.full(n, 100.0)
    high = close + 0.5
    low = close - 0.5
    opn = close.copy()
    disp = np.zeros(n, dtype=bool)
    flt = {
        "high": high,
        "low": low,
        "close": close,
        "open": opn,
        "disp": disp,
        "pd_high200": np.full(n, 110.0),
        "pd_low200": np.full(n, 90.0),
        "liq_high50": np.full(n, 102.0),
        "liq_low50": np.full(n, 98.0),
        "swing_high20": np.full(n, 101.0),
        "swing_low20": np.full(n, 99.0),
    }
    score, crit = mss_score_proxy(flt, 250, 1, sweep_recent=False)
    assert 0 <= score <= 4
    assert set(crit.keys()) == {"sweep", "displacement_5bar", "close_oltre_swing20", "vicino_estremo_range50"}
    # sweep gives +1
    score2, _ = mss_score_proxy(flt, 250, 1, sweep_recent=True)
    assert score2 == score + 1
    # displacement in window gives +1
    flt2 = dict(flt)
    flt2["disp"] = disp.copy()
    flt2["disp"][248] = True
    score3, crit3 = mss_score_proxy(flt2, 250, 1, sweep_recent=False)
    assert crit3["displacement_5bar"] is True
    assert score3 == score + 1


def main():
    tests = [
        test_filtra_trades_periodo,
        test_metriche_da_trades_base,
        test_metriche_da_trades_vuoto,
        test_premium_discount_ok,
        test_mss_score_proxy_range,
    ]
    ok = 0
    for t in tests:
        t()
        ok += 1
        print(f"OK {t.__name__}")
    print(f"TUTTO OK ({ok} test)")


if __name__ == "__main__":
    main()
