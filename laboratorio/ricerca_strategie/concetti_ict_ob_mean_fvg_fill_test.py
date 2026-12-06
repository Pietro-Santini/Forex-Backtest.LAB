"""Test comportamentali: ob_mean_threshold e fvg_fill_levels.

Misura il comportamento su candele sintetiche: gli oggetti emessi devono avere
i campi attesi e l'esito deve corrispondere ai numeri (non a stringhe nel sorgente).
"""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

from concetti_ict import Contesto, registro

PIP = 0.01


def _c(t, o, h, l, c, v=100):
    return {"t": int(t), "o": float(o), "h": float(h), "l": float(l), "c": float(c), "v": v}


def _iso(ts):
    from datetime import datetime, timezone
    return datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _serie(base, step, ohlc_list):
    return [_c(base + i * step, *o) for i, o in enumerate(ohlc_list)]


def _stato(candele, base=None, asset="XAUUSD", tf="M1"):
    return Contesto(
        asset=asset, timeframe=tf, candele=candele, pip=PIP,
        adesso_ts=int(candele[-1]["t"]) + 60,
        swings=[], toll_uguali=0.0, base=base or {}, correlati={},
    )


def solo(oggetti, nome):
    return [o for o in oggetti if o.get("nome") == nome]


# ---------------- OB MEAN THRESHOLD ----------------

def _ob(direzione, t, zona_da, zona_a):
    return {
        "nome": "order_block", "timeframe": "M1", "barra_utc": _iso(t),
        "prezzo_a": zona_da, "prezzo_b": zona_a, "motivo": "finto",
        "confidenza": "alta", "fonte_post": "finto",
        "direzione": direzione, "zona_da": zona_da, "zona_a": zona_a,
    }


def test_ob_mean_threshold_rialzista_rispettato():
    base = 1_700_000_000
    step = 60
    # OB rialzista a indice 2, zona 100.0-101.0 mean 100.5
    candele = _serie(base, step, [
        (100.5, 100.8, 100.2, 100.6),  # 0
        (100.6, 100.9, 100.3, 100.7),  # 1
        (100.7, 101.2, 100.4, 101.0),  # 2 = OB bar
        (101.2, 101.5, 101.1, 101.4),  # 3 lontano (sopra la zona, nessun tocco)
        (101.1, 101.2, 100.6, 100.9),  # 4 retest: low 100.6 >= mean 100.5 => rispettato
        (100.9, 101.1, 100.7, 101.0),  # 5
    ])
    ob = _ob(1, base + 2 * step, 100.0, 101.0)
    trovati = solo(registro.carica("ob_mean_threshold").calcola(_stato(candele, base={"order_block": [ob]})), "ob_mean_threshold")
    assert len(trovati) == 1, trovati
    o = trovati[0]
    assert o["mean_50"] == 100.5
    assert o["esito_retest"] == "rispettato"
    assert o["retest_utc"] == _iso(base + 4 * step)
    assert o["direzione"] == 1
    assert o["zona_da"] == 100.0 and o["zona_a"] == 101.0
    assert "RISPETTATO" in o["motivo"]


def test_ob_mean_threshold_rialzista_violato():
    base = 1_700_000_000
    step = 60
    candele = _serie(base, step, [
        (100.5, 100.8, 100.2, 100.6),
        (100.6, 100.9, 100.3, 100.7),
        (100.7, 101.2, 100.4, 101.0),  # OB
        (101.2, 101.5, 101.1, 101.4),  # lontano (sopra la zona)
        (101.1, 101.2, 100.2, 100.4),  # retest: low 100.2 < mean 100.5 => violato
        (100.4, 100.6, 100.1, 100.3),
    ])
    ob = _ob(1, base + 2 * step, 100.0, 101.0)
    trovati = solo(registro.carica("ob_mean_threshold").calcola(_stato(candele, base={"order_block": [ob]})), "ob_mean_threshold")
    assert len(trovati) == 1
    o = trovati[0]
    assert o["esito_retest"] == "violato"
    assert o["retest_utc"] == _iso(base + 4 * step)
    assert "VIOLATO" in o["motivo"]


def test_ob_mean_threshold_nessun_retest():
    base = 1_700_000_000
    step = 60
    candele = _serie(base, step, [
        (100.5, 100.8, 100.2, 100.6),
        (100.6, 100.9, 100.3, 100.7),
        (100.7, 101.2, 100.4, 101.0),  # OB
        (101.5, 102.0, 101.3, 101.8),  # mai torna nella zona
        (101.8, 102.2, 101.6, 102.0),
    ])
    ob = _ob(1, base + 2 * step, 100.0, 101.0)
    trovati = solo(registro.carica("ob_mean_threshold").calcola(_stato(candele, base={"order_block": [ob]})), "ob_mean_threshold")
    assert len(trovati) == 1
    o = trovati[0]
    assert o["esito_retest"] == "nessuno"
    assert o["retest_utc"] is None
    assert "nessun retest" in o["motivo"].lower()


def test_ob_mean_threshold_ribassista_rispettato_e_violato():
    base = 1_700_000_000
    step = 60
    # rispettato: high resta <= mean 100.5
    candele_ok = _serie(base, step, [
        (100.5, 100.8, 100.2, 100.4),
        (100.4, 100.7, 100.1, 100.3),
        (100.3, 100.6, 99.8, 100.0),   # OB ribassista
        (99.7, 99.9, 99.5, 99.8),      # lontano (sotto la zona)
        (99.7, 100.4, 99.6, 99.9),     # retest: high 100.4 <= 100.5 => rispettato
    ])
    ob = _ob(-1, base + 2 * step, 100.0, 101.0)
    trovati = solo(registro.carica("ob_mean_threshold").calcola(_stato(candele_ok, base={"order_block": [ob]})), "ob_mean_threshold")
    assert trovati[0]["esito_retest"] == "rispettato"
    assert trovati[0]["direzione"] == -1

    # violato: high supera mean 100.5
    candele_ko = _serie(base, step, [
        (100.5, 100.8, 100.2, 100.4),
        (100.4, 100.7, 100.1, 100.3),
        (100.3, 100.6, 99.8, 100.0),
        (99.7, 99.9, 99.5, 99.8),      # lontano (sotto la zona)
        (99.7, 100.8, 99.6, 100.2),    # retest: high 100.8 > 100.5 => violato
    ])
    trovati2 = solo(registro.carica("ob_mean_threshold").calcola(_stato(candele_ko, base={"order_block": [ob]})), "ob_mean_threshold")
    assert trovati2[0]["esito_retest"] == "violato"


# ---------------- FVG FILL LEVELS ----------------

def _fvg(direzione, t, gap_basso, gap_alto):
    return {
        "nome": "fvg", "timeframe": "M1", "barra_utc": _iso(t),
        "prezzo_a": gap_basso, "prezzo_b": gap_alto, "motivo": "finto",
        "confidenza": "alta", "fonte_post": "finto",
        "direzione": direzione, "gap_basso": gap_basso, "gap_alto": gap_alto,
    }


def test_fvg_fill_levels_rialzista_ce50():
    base = 1_700_000_000
    step = 60
    # FVG rialzista 100.0-101.0 (altezza 1.0). CE=100.5, IOFED25=100.75, FULL=100.0
    candele = _serie(base, step, [
        (100.5, 101.0, 100.4, 100.8),
        (100.8, 101.2, 100.7, 101.1),
        (101.1, 101.5, 101.0, 101.3),  # 2 = FVG bar
        (101.3, 101.6, 101.2, 101.5),  # 3 lontano (sopra il gap)
        (101.2, 101.3, 100.4, 100.9),  # 4 primo tocco: low 100.4 => penetrazione 0.6 => 60% (CE)
        (100.9, 101.2, 100.8, 101.1),
    ])
    fvg = _fvg(1, base + 2 * step, 100.0, 101.0)
    trovati = solo(registro.carica("fvg_fill_levels").calcola(_stato(candele, base={"fvg": [fvg]})), "fvg_fill_levels")
    assert len(trovati) == 1, trovati
    o = trovati[0]
    assert o["ce_50"] == 100.5
    assert o["iofed_25"] == 100.75
    assert o["full_100"] == 100.0
    assert o["livello_toccato"] == "ce_50"
    assert 50.0 <= o["riempimento_pct"] < 100.0
    assert o["barra_reazione_utc"] == _iso(base + 4 * step)
    assert o["fvg_utc"] == _iso(base + 2 * step)
    # candela di reazione: open 101.2, close 100.9 => chiude giù (contro FVG rialzista)
    assert o["reazione_direzione"] == -1


def test_fvg_fill_levels_rialzista_full():
    base = 1_700_000_000
    step = 60
    candele = _serie(base, step, [
        (100.5, 101.0, 100.4, 100.8),
        (100.8, 101.2, 100.7, 101.1),
        (101.1, 101.5, 101.0, 101.3),  # FVG
        (101.3, 101.6, 101.2, 101.5),  # lontano
        (101.0, 101.1, 99.8, 100.2),   # tocco: low 99.8 => full (>=100%)
    ])
    fvg = _fvg(1, base + 2 * step, 100.0, 101.0)
    trovati = solo(registro.carica("fvg_fill_levels").calcola(_stato(candele, base={"fvg": [fvg]})), "fvg_fill_levels")
    o = trovati[0]
    assert o["livello_toccato"] == "full_100"
    assert o["riempimento_pct"] == 100.0


def test_fvg_fill_levels_ribassista_iofed_e_reazione():
    base = 1_700_000_000
    step = 60
    # FVG ribassista 100.0-101.0. IOFED25 = 100.0 + 0.25 = 100.25, CE=100.5, FULL=101.0
    candele = _serie(base, step, [
        (100.5, 100.8, 100.2, 100.4),
        (100.4, 100.6, 100.1, 100.2),
        (100.2, 100.4, 99.8, 100.0),   # FVG bar
        (99.8, 99.9, 99.6, 99.7),      # 3 lontano (sotto il gap, nessun tocco)
        (99.9, 100.3, 99.8, 100.0),    # 4 primo tocco: high 100.3 => 30% => iofed_25
    ])
    fvg = _fvg(-1, base + 2 * step, 100.0, 101.0)
    trovati = solo(registro.carica("fvg_fill_levels").calcola(_stato(candele, base={"fvg": [fvg]})), "fvg_fill_levels")
    o = trovati[0]
    assert o["iofed_25"] == 100.25
    assert o["ce_50"] == 100.5
    assert o["full_100"] == 101.0
    assert o["livello_toccato"] == "iofed_25"
    assert 25.0 <= o["riempimento_pct"] < 50.0
    # bearish FVG, candela chiude su (100.0) > open (99.9) => reazione contro il FVG
    assert o["reazione_direzione"] == 1


def test_fvg_fill_levels_nessun_tocco():
    base = 1_700_000_000
    step = 60
    candele = _serie(base, step, [
        (100.5, 101.0, 100.4, 100.8),
        (100.8, 101.2, 100.7, 101.1),
        (101.1, 101.5, 101.0, 101.3),  # FVG 100.0-101.0
        (101.5, 101.8, 101.3, 101.6),  # mai tocca il gap
        (101.6, 102.0, 101.5, 101.9),
    ])
    fvg = _fvg(1, base + 2 * step, 100.0, 101.0)
    trovati = solo(registro.carica("fvg_fill_levels").calcola(_stato(candele, base={"fvg": [fvg]})), "fvg_fill_levels")
    o = trovati[0]
    assert o["livello_toccato"] == "nessuno"
    assert o["riempimento_pct"] == 0.0
    assert o["barra_reazione_utc"] is None
    assert o["reazione_direzione"] == 0
