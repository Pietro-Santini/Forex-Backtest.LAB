"""Test comportamentali: body_close_rejection, mss_quality, daily_bias.

Verificano oggetti emessi su candele sintetiche (non stringhe nel sorgente).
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


def _stato(candele, base=None, asset="XAUUSD", tf="M1", pip=PIP):
    return Contesto(
        asset=asset, timeframe=tf, candele=candele, pip=pip,
        adesso_ts=int(candele[-1]["t"]) + 60,
        swings=[], toll_uguali=0.0, base=base or {}, correlati={},
    )


def solo(oggetti, nome):
    return [o for o in oggetti if o.get("nome") == nome]


# ---------------- body_close_rejection ----------------

def test_body_close_rejection_pdh_rejection_fakeout():
    base = 1_700_000_000
    step = 60
    # range normale sotto PDH 100.00, poi una candela buca con wick ma richiude dentro
    candele = _serie(base, step, [
        (99.90, 99.95, 99.85, 99.92),
        (99.92, 99.96, 99.88, 99.94),
        (99.94, 100.02, 99.90, 99.98),  # wick sopra PDH 100.00, close dentro
        (99.98, 99.99, 99.90, 99.95),
    ])
    base_obj = {
        "prev_day_high_low": [{
            "nome": "prev_day_high_low", "barra_utc": _iso(base),
            "high": 100.00, "low": 99.00, "prezzo_a": 99.00, "prezzo_b": 100.00,
        }]
    }
    trovati = solo(registro.carica("body_close_rejection").calcola(_stato(candele, base=base_obj)), "body_close_rejection")
    # deve esserci almeno la rejection sulla PDH per la candela che buca
    rej = [o for o in trovati if o["livello_tipo"] == "pdh" and o["esito"] == "rejection_fakeout"]
    assert len(rej) >= 1, trovati
    o = rej[-1]
    assert o["livello_prezzo"] == 100.00
    assert o["close_dentro"] is True
    assert o["wick_oltre"] > 0
    assert o["close"] == 99.98
    assert o["barra_utc"] == _iso(base + 2 * step)


def test_body_close_rejection_pdl_body_break():
    base = 1_700_000_000
    step = 60
    # PDL a 99.00: candela buca sotto e chiude sotto => body_break
    candele = _serie(base, step, [
        (99.20, 99.25, 99.10, 99.15),
        (99.15, 99.18, 99.05, 99.10),
        (99.10, 99.12, 98.96, 98.97),  # low sotto PDL, close sotto PDL => body_break
        (98.97, 99.05, 98.95, 99.00),
    ])
    base_obj = {
        "prev_day_high_low": [{
            "nome": "prev_day_high_low", "barra_utc": _iso(base),
            "high": 100.00, "low": 99.00, "prezzo_a": 99.00, "prezzo_b": 100.00,
        }]
    }
    trovati = solo(registro.carica("body_close_rejection").calcola(_stato(candele, base=base_obj)), "body_close_rejection")
    brk = [o for o in trovati if o["livello_tipo"] == "pdl" and o["esito"] == "body_break"]
    assert len(brk) >= 1, trovati
    o = brk[0]
    assert o["livello_prezzo"] == 99.00
    assert o["close_dentro"] is False
    assert o["wick_oltre"] > 0
    assert o["close"] == 98.97
    # la candela senza rottura non deve generare body_break PDL
    # (indice 0,1 non toccano PDL 99.00)
    brk_barre = [x["barra_utc"] for x in brk]
    assert _iso(base + 0 * step) not in brk_barre
    assert _iso(base + 1 * step) not in brk_barre


def test_body_close_rejection_equal_high_rejection():
    base = 1_700_000_000
    step = 60
    candele = _serie(base, step, [
        (100.10, 100.20, 100.05, 100.12),
        (100.12, 100.35, 100.10, 100.18),  # buca equal high 100.30, richiude sotto
        (100.18, 100.22, 100.08, 100.15),
    ])
    base_obj = {
        "equal_high_low": [{
            "nome": "equal_high_low", "barra_utc": _iso(base),
            "tipo": "equal_high", "livello": 100.30, "prezzo_a": 100.30, "prezzo_b": 100.30,
        }]
    }
    trovati = solo(registro.carica("body_close_rejection").calcola(_stato(candele, base=base_obj)), "body_close_rejection")
    rej = [o for o in trovati if o["livello_tipo"] == "equal_high" and o["esito"] == "rejection_fakeout"]
    assert len(rej) == 1, trovati
    assert rej[0]["livello_prezzo"] == 100.30
    assert rej[0]["close_dentro"] is True


# ---------------- mss_quality ----------------

def _candeline_piatte(base, step, n, prezzo=100.0):
    return _serie(base, step, [(prezzo, prezzo + 0.05, prezzo - 0.05, prezzo + 0.01)] * n)


def test_mss_quality_valido_score_4():
    base = 1_700_000_000
    step = 60
    n = 120
    candele = _candeline_piatte(base, step, n, 100.0)
    # rendi la candela dell'evento un BOS long chiaro (close sopra livello)
    ev_i = 100
    candele[ev_i] = _c(base + ev_i * step, 100.0, 100.60, 99.95, 100.50)
    ev_utc = _iso(base + ev_i * step)

    base_obj = {
        "bos": [{
            "nome": "bos", "timeframe": "M1", "barra_utc": ev_utc,
            "prezzo_a": 100.20, "prezzo_b": 100.50, "direzione": 1,
            "livello_rotto": 100.20, "motivo": "bos", "confidenza": "alta", "fonte_post": "x",
        }],
        "liquidity_sweep": [{
            "nome": "liquidity_sweep", "timeframe": "M1", "barra_utc": _iso(base + (ev_i - 10) * step),
            "tipo_sweep": "low_sweep", "prezzo_a": 99.8, "prezzo_b": 99.9,
        }],
        "displacement": [{
            "nome": "displacement", "timeframe": "M1", "barra_utc": _iso(base + (ev_i - 1) * step),
            "direzione": 1, "prezzo_a": 100.0, "prezzo_b": 100.5,
        }],
        "prev_day_high_low": [{
            "nome": "prev_day_high_low", "barra_utc": _iso(base),
            "high": 100.20, "low": 99.00, "prezzo_a": 99.00, "prezzo_b": 100.20,
        }],
    }
    trovati = solo(registro.carica("mss_quality").calcola(_stato(candele, base=base_obj)), "mss_quality")
    assert len(trovati) == 1, trovati
    o = trovati[0]
    assert o["bos_utc"] == ev_utc
    assert o["direzione"] == 1
    assert o["score_0_4"] == 4
    assert o["valido"] is True
    assert o["label"] == "mss_valido"
    assert o["criteri"]["sweep_precedente"] is True
    assert o["criteri"]["close_oltre_swing"] is True
    assert o["criteri"]["displacement_o_fvg"] is True
    assert o["criteri"]["livello_htf_vicino"] is True


def test_mss_quality_debole_senza_conferme():
    base = 1_700_000_000
    step = 60
    n = 120
    candele = _candeline_piatte(base, step, n, 100.0)
    ev_i = 100
    # close sopra livello (criterio 2 vero) ma nessuno sweep/displacement/livello htf vicino
    candele[ev_i] = _c(base + ev_i * step, 100.0, 100.60, 99.95, 100.50)
    ev_utc = _iso(base + ev_i * step)

    base_obj = {
        "bos": [{
            "nome": "bos", "timeframe": "M1", "barra_utc": ev_utc,
            "prezzo_a": 100.20, "prezzo_b": 100.50, "direzione": 1,
            "livello_rotto": 100.20, "motivo": "bos", "confidenza": "alta", "fonte_post": "x",
        }],
        # nessun sweep, nessun displacement/fvg, nessun livello HTF vicino
        "prev_day_high_low": [{
            "nome": "prev_day_high_low", "barra_utc": _iso(base),
            "high": 105.00, "low": 95.00, "prezzo_a": 95.00, "prezzo_b": 105.00,
        }],
    }
    trovati = solo(registro.carica("mss_quality").calcola(_stato(candele, base=base_obj)), "mss_quality")
    assert len(trovati) == 1, trovati
    o = trovati[0]
    assert o["valido"] is False
    assert o["label"] == "mss_debole"
    assert o["score_0_4"] <= 2
    assert o["criteri"]["sweep_precedente"] is False
    assert o["criteri"]["displacement_o_fvg"] is False
    assert o["criteri"]["livello_htf_vicino"] is False
    assert o["criteri"]["close_oltre_swing"] is True


# ---------------- daily_bias ----------------

def test_daily_bias_long_quando_struttura_discount_sopra_pdh():
    base = 1_700_000_000
    step = 60
    # close finale sopra PDH
    candele = _candeline_piatte(base, step, 60, 100.0)
    candele[-1] = _c(base + 59 * step, 101.0, 101.30, 100.90, 101.20)
    base_obj = {
        "prev_day_high_low": [{
            "nome": "prev_day_high_low", "barra_utc": _iso(base),
            "high": 101.00, "low": 99.00, "prezzo_a": 99.00, "prezzo_b": 101.00,
        }],
        "premium_discount": [{
            "nome": "premium_discount", "barra_utc": _iso(base + 58 * step),
            "zona": "discount", "equilibrio": 101.50, "prezzo_attuale": 101.20,
        }],
        "bos": [{
            "nome": "bos", "barra_utc": _iso(base + 55 * step),
            "direzione": 1, "prezzo_a": 100.0, "prezzo_b": 100.5,
        }],
    }
    trovati = solo(registro.carica("daily_bias_pdh_pdl").calcola(_stato(candele, base=base_obj)), "daily_bias")
    assert len(trovati) == 1, trovati
    o = trovati[0]
    assert o["bias"] == "long"
    assert o["prezzo_vs_pdh_pdl"] == "above_pdh"
    assert o["zona_premium_discount"] == "discount"
    assert o["direzione_struttura"] == 1
    assert o["confidenza_score"] == 3
    assert o["confidenza"] == "alta"
    assert o["pdh"] == 101.00
    assert o["pdl"] == 99.00


def test_daily_bias_neutro_quando_segnali_confliggono():
    base = 1_700_000_000
    step = 60
    candele = _candeline_piatte(base, step, 60, 100.0)
    candele[-1] = _c(base + 59 * step, 100.0, 100.20, 99.90, 100.10)  # inside PDH/PDL
    base_obj = {
        "prev_day_high_low": [{
            "nome": "prev_day_high_low", "barra_utc": _iso(base),
            "high": 101.00, "low": 99.00, "prezzo_a": 99.00, "prezzo_b": 101.00,
        }],
        "premium_discount": [{
            "nome": "premium_discount", "barra_utc": _iso(base + 58 * step),
            "zona": "premium", "equilibrio": 99.50, "prezzo_attuale": 100.10,
        }],
        "bos": [{
            "nome": "bos", "barra_utc": _iso(base + 55 * step),
            "direzione": 1, "prezzo_a": 100.0, "prezzo_b": 100.5,
        }],
    }
    trovati = solo(registro.carica("daily_bias_pdh_pdl").calcola(_stato(candele, base=base_obj)), "daily_bias")
    assert len(trovati) == 1, trovati
    o = trovati[0]
    # struttura long (+1) + inside (0) + premium (-1) = 0 => neutro
    assert o["bias"] == "neutro"
    assert o["prezzo_vs_pdh_pdl"] == "inside"
    assert o["zona_premium_discount"] == "premium"
    assert o["ultima_struttura"].startswith("bos_long")
    assert o["confidenza"] == "bassa"
