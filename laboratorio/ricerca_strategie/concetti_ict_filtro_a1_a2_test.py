"""Test comportamentali per filtro A1+A2 (sweep BSL/SSL obbligatorio, no BOS casuale).

Misura il comportamento: dato un contesto con sweep/BOS, il modulo deve bloccare i BOS
senza sweep precedente e ammettere quelli con sweep precedente.
"""
from __future__ import annotations

import sys
from pathlib import Path

# esecuzione diretta: aggiunge laboratorio/ricerca_strategie al path
QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

from concetti_ict import Contesto, registro


def _candela(t, o, h, l, c):
    return {"t": t, "o": o, "h": h, "l": l, "c": c, "v": 1.0}


def _serie_base(n=120, start=1_700_000_000, step=300):
    # serie semplice crescente
    out = []
    prezzo = 100.0
    for i in range(n):
        o = prezzo
        c = prezzo + 0.2
        h = c + 0.1
        l = o - 0.1
        out.append(_candela(start + i * step, o, h, l, c))
        prezzo = c
    return out


def stato_con_oggetti(candele, sweep=None, bos=None, choch=None):
    base = {}
    if sweep:
        base["liquidity_sweep"] = sweep
    if bos:
        base["bos"] = bos
    if choch:
        base["choch"] = choch
    return Contesto(
        asset="XAUUSD",
        timeframe="M5",
        candele=candele,
        pip=0.01,
        adesso_ts=candele[-1]["t"],
        swings=[],
        toll_uguali=0.5,
        base=base,
        correlati={},
    )


def solo(oggetti, nome):
    return [o for o in oggetti if o.get("nome") == nome]


def test_a2_blocca_bos_senza_sweep_precedente():
    c = _serie_base()
    bos = [{
        "nome": "bos", "t": c[80]["t"], "barra_utc": "2026-01-01T00:00:00Z",
        "prezzo_a": 110.0, "prezzo_b": 111.0, "direzione": 1,
    }]
    trovati = solo(registro.carica("filtro_a1_a2_sweep").calcola(stato_con_oggetti(c, bos=bos)), "a2_bos_senza_sweep")
    assert len(trovati) == 1, f"atteso 1 BOS bloccato da A2, trovati {len(trovati)}: {trovati}"
    o = trovati[0]
    assert o["bloccato"] is True
    assert o["sweep_precedenti"] == 0
    assert "senza liquidity sweep" in o["motivo"].lower() or "senza liquidity sweep" in o["motivo"]


def test_a1_ammette_bos_con_sweep_precedente():
    c = _serie_base()
    sweep = [{"nome": "liquidity_sweep", "t": c[70]["t"], "tipo_sweep": "low_sweep"}]
    bos = [{
        "nome": "bos", "t": c[80]["t"], "barra_utc": "2026-01-01T00:00:00Z",
        "prezzo_a": 110.0, "prezzo_b": 111.0, "direzione": 1,
    }]
    trovati = solo(registro.carica("filtro_a1_a2_sweep").calcola(stato_con_oggetti(c, sweep=sweep, bos=bos)), "a1_sweep_prima_di_bos")
    assert len(trovati) == 1, f"atteso 1 BOS ammesso da A1, trovati {len(trovati)}: {trovati}"
    o = trovati[0]
    assert o["bloccato"] is False
    assert o["sweep_precedenti"] >= 1
    assert "A1 soddisfatto" in o["motivo"]


def test_sweep_dopo_bos_non_vale_come_precedente():
    c = _serie_base()
    sweep = [{"nome": "liquidity_sweep", "t": c[90]["t"], "tipo_sweep": "high_sweep"}]  # dopo il BOS
    bos = [{
        "nome": "bos", "t": c[80]["t"], "barra_utc": "2026-01-01T00:00:00Z",
        "prezzo_a": 110.0, "prezzo_b": 111.0, "direzione": -1,
    }]
    bloccati = solo(registro.carica("filtro_a1_a2_sweep").calcola(stato_con_oggetti(c, sweep=sweep, bos=bos)), "a2_bos_senza_sweep")
    ammessi = solo(registro.carica("filtro_a1_a2_sweep").calcola(stato_con_oggetti(c, sweep=sweep, bos=bos)), "a1_sweep_prima_di_bos")
    assert len(bloccati) == 1, "uno sweep DOPO il BOS non deve sbloccare A2"
    assert len(ammessi) == 0


def test_choch_senza_sweep_bloccato():
    c = _serie_base()
    choch = [{
        "nome": "choch", "t": c[80]["t"], "barra_utc": "2026-01-01T00:00:00Z",
        "prezzo_a": 110.0, "prezzo_b": 111.0, "direzione": -1,
    }]
    trovati = solo(registro.carica("filtro_a1_a2_sweep").calcola(stato_con_oggetti(c, choch=choch)), "a2_bos_senza_sweep")
    assert len(trovati) == 1
    assert trovati[0]["bos_nome"] == "choch"
    assert trovati[0]["bloccato"] is True


def test_nessun_bos_nessun_oggetto():
    c = _serie_base()
    trovati = registro.carica("filtro_a1_a2_sweep").calcola(stato_con_oggetti(c, sweep=[{"t": c[10]["t"]}]))
    assert trovati == []
