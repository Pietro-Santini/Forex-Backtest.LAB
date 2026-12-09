# -*- coding: utf-8 -*-
"""Banco didascalie trade (MSG-0095/0115/0117).

Regola: una didascalia non puo' contenere un numero che non viene da un dato registrato
(o da un calcolo MFE/MAE dichiarato con sorgente/candele_n).
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))

from didascalia_trade import genera_didascalia_trade, numeri_nel_testo  # noqa: E402
from mfe_mae_m1 import calcola_mfe_mae_m1  # noqa: E402


def _num_tokens(testo: str) -> list[float]:
    out = []
    for tok in numeri_nel_testo(testo):
        try:
            out.append(float(tok.replace(",", ".")))
        except Exception:
            pass
    return out


def _consentiti(record: dict, risultato: dict) -> set[float]:
    # numeri ammessi: tutti i numeri presenti nel record (valori) + numeri nei fatti_usati + metadati calcolo MFE/MAE
    ammessi: set[float] = set()

    def add_num(v):
        if isinstance(v, bool):
            return
        if isinstance(v, (int, float)) and math.isfinite(float(v)):
            ammessi.add(float(v))
            # anche forma intera equivalente
            if abs(float(v) - round(float(v))) < 1e-9:
                ammessi.add(float(int(round(float(v)))))
            return
        if isinstance(v, str):
            for t in numeri_nel_testo(v):
                try:
                    fv = float(t.replace(",", "."))
                    ammessi.add(fv)
                    if abs(fv - round(fv)) < 1e-9:
                        ammessi.add(float(int(round(fv))))
                except Exception:
                    pass
            return
        if isinstance(v, dict):
            for vv in v.values():
                add_num(vv)
        elif isinstance(v, list):
            for vv in v:
                add_num(vv)

    add_num(record)
    for f in risultato.get("fatti_usati", []):
        add_num(f.get("valore"))
    calc = record.get("mfe_mae")
    if isinstance(calc, dict):
        add_num(calc.get("candele_n"))
        add_num(calc.get("timeOpen"))
        add_num(calc.get("timeClose"))
        add_num(calc.get("max_high"))
        add_num(calc.get("min_low"))
        add_num(calc.get("estremo_favore"))
        add_num(calc.get("estremo_contro"))
        add_num(calc.get("mfe"))
        add_num(calc.get("mae"))
    return ammessi


def _assert_numeri_da_dati(record: dict):
    res = genera_didascalia_trade(record)
    testo = res["didascalia"]
    ammessi = _consentiti(record, res)
    estratti = _num_tokens(testo)
    fantasmi = []
    for n in estratti:
        # tollera rappresentazioni equivalenti (1.0 vs 1)
        ok = any(abs(n - a) < 1e-9 for a in ammessi)
        if not ok:
            fantasmi.append(n)
    assert not fantasmi, f"Numeri non tracciabili nel record: {fantasmi}\nTESTO={testo}\nAMMESSI={sorted(ammessi)}"
    return res


def test_caso_completo_tutti_i_dati():
    record = {
        "ticket": 123,
        "asset": "XAUUSD",
        "direzione": "SELL",
        "entry": 3777.84,
        "sl": 3784.29,
        "tp": 3767.165,
        "prezzo_chiusura": 3784.29,
        "pnl_eur": -41.55,
        "rr_realizzato": -0.9146,
        "durata_minuti": 17.9,
        "confidenza": "alta",
        "esito": "LOSS",
        "motivo_chiusura": "stop colpito, il deal di chiusura riporta il motivo SL",
        "stop_toccato": True,
        "target_toccato": False,
        "perche_aperta": "presenti controlli da confermare: passo_02, passo_03, tf_M15",
        "analisi_post_apertura": "stop colpito prima del target",
    }
    res = _assert_numeri_da_dati(record)
    t = res["didascalia"]
    assert "XAUUSD" in t
    assert "motivazione registrata" in t.lower()
    assert "MFE/MAE non disponibili" in t
    assert "Fatti:" in t and "Mancanti:" in t
    # no invented invalidation
    assert "invalidazione" not in t.lower()


def test_caso_senza_mfe_mae_dichiara_mancanza():
    record = {
        "ticket": 1, "asset": "EURUSD", "direzione": "BUY",
        "entry": 1.1, "sl": 1.09, "tp": 1.12, "prezzo_chiusura": 1.09,
        "pnl_eur": -10.0, "rr_realizzato": -1.0, "durata_minuti": 5,
        "esito": "LOSS", "motivo_chiusura": "SL", "stop_toccato": True, "target_toccato": False,
        "perche_aperta": "setup breakout",
    }
    res = _assert_numeri_da_dati(record)
    assert "MFE/MAE non disponibili" in res["didascalia"]
    assert "mfe" in res["didascalia_dati_mancanti"]
    assert "mae" in res["didascalia_dati_mancanti"]


def test_chiusura_be():
    record = {
        "ticket": 2, "asset": "GBPUSD", "direzione": "BUY",
        "entry": 1.25, "sl": 1.25, "tp": 1.27, "prezzo_chiusura": 1.25,
        "pnl_eur": 0.0, "rr_realizzato": 0.0, "durata_minuti": 30,
        "esito": "BE", "motivo_chiusura": "break even", "stop_toccato": True, "target_toccato": False,
        "perche_aperta": "setup pullback",
    }
    res = _assert_numeri_da_dati(record)
    t = res["didascalia"]
    assert "P&L EUR 0" in t or "P&L EUR 0.0" in t or "P&L EUR 0" in t.replace(',', '.')
    assert "break even" in t.lower() or "BE" in t
    assert "MFE/MAE non disponibili" in t


def test_chiusura_anticipata_solo_se_motivo_esplicito():
    record = {
        "ticket": 3, "asset": "XAGUSD", "direzione": "SELL",
        "entry": 30.0, "sl": 30.5, "tp": 29.0, "prezzo_chiusura": 29.8,
        "pnl_eur": 5.0, "rr_realizzato": 0.4, "durata_minuti": 12,
        "esito": "WIN", "motivo_chiusura": "chiusura anticipata: invalidazione struttura",
        "stop_toccato": False, "target_toccato": False,
        "perche_aperta": "rejection",
    }
    res = _assert_numeri_da_dati(record)
    assert "invalidazione struttura" in res["didascalia"].lower()  # citazione campo esplicito


def test_esito_sconosciuto_e_motivo_mancante():
    record = {
        "ticket": 4, "asset": "USDJPY", "direzione": "BUY",
        "entry": 150.0, "sl": 149.5, "tp": 151.0,
        "perche_aperta": "dato non disponibile",
    }
    res = _assert_numeri_da_dati(record)
    t = res["didascalia"]
    assert "motivo di chiusura non registrato" in t.lower() or "non disponibile" in t.lower()
    assert "Esito dato non disponibile" in t or "esito" in t.lower()
    # no made-up reason
    assert "stop profit" not in t.lower()
    assert "invalidazione" not in t.lower()


def test_mfe_mae_calcolati_da_candele_presenti():
    trade = {"side": "BUY", "timeOpen": 1000, "timeClose": 1300, "entry": 100.0}
    candele = [
        {"time": 960, "open": 99, "high": 101, "low": 98, "close": 100},
        {"time": 1020, "open": 100, "high": 103, "low": 99.5, "close": 102},
        {"time": 1080, "open": 102, "high": 104, "low": 101, "close": 103},
        {"time": 1260, "open": 103, "high": 103.5, "low": 100.5, "close": 101},
    ]
    calc = calcola_mfe_mae_m1(trade, candele, sorgente="feed_m1_test", utc_offset_seconds_applied=0)
    assert calc["stato"] == "calcolato"
    assert calc["candele_n_filtrate_vita_trade"] == 4  # 960,1020,1080,1260 intersecano vita trade
    assert calc["max_high_vita_trade"] == 104
    assert calc["min_low_vita_trade"] == 98.0  # include 960 (interseca finestra)
    assert calc["mfe"] == 4.0
    assert calc["mae"] == 2.0  # entry 100 - min_low 98
    record = {
        "ticket": 5, "asset": "XAUUSD", "direzione": "BUY",
        "entry": 100.0, "sl": 99.0, "tp": 105.0, "prezzo_chiusura": 101.0,
        "pnl_eur": 10.0, "rr_realizzato": 1.0, "durata_minuti": 5,
        "esito": "WIN", "motivo_chiusura": "manuale",
        "stop_toccato": False, "target_toccato": False,
        "perche_aperta": "test",
        "mfe_mae": calc,
        "mfe": calc["mfe"],
        "mae": calc["mae"],
    }
    res = _assert_numeri_da_dati(record)
    t = res["didascalia"]
    assert "MFE 4" in t
    assert "MAE 2" in t
    assert "feed_m1_test" in t
    assert "candele 4" in t


def test_mfe_mae_finestra_scoperta_dichiara_non_calcolabile():
    trade = {"side": "BUY", "timeOpen": 1000, "timeClose": 1300, "entry": 100.0}
    calc = calcola_mfe_mae_m1(trade, [], sorgente="feed_m1_test", utc_offset_seconds_applied=0)
    assert calc["stato"] == "non_calcolabile"
    assert "mancanti" in calc["motivo"].lower()
    record = {
        "ticket": 6, "asset": "XAUUSD", "direzione": "BUY",
        "entry": 100.0, "sl": 99.0, "tp": 105.0, "prezzo_chiusura": 101.0,
        "pnl_eur": 10.0, "rr_realizzato": 1.0, "durata_minuti": 5,
        "esito": "WIN", "motivo_chiusura": "manuale",
        "stop_toccato": False, "target_toccato": False,
        "perche_aperta": "test",
        "mfe_mae": calc,
    }
    res = _assert_numeri_da_dati(record)
    t = res["didascalia"]
    assert "non calcolabili" in t.lower()
    assert "candele m1 mancanti" in t.lower()
    # must not invent a zero
    assert "MFE 0" not in t
    assert "MAE 0" not in t
