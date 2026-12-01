"""CHoCH (Change of Character): il primo BOS in direzione OPPOSTA al trend in corso.

MISURATO (1 dicembre 2026): choch_detector() era uno stub vuoto, mai richiamato da
analizza_asset(). Nessuna prova usa la rete.
"""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import analista_ict as ai  # noqa: E402


def _bos(barra_utc: str, direzione: int) -> dict:
    return {"nome": "bos", "timeframe": "M1", "barra_utc": barra_utc,
            "prezzo_a": 100.0, "prezzo_b": 101.0, "direzione": direzione, "livello_rotto": 100.0}


def test_bos_tutti_nella_stessa_direzione_nessun_choch():
    bos = [_bos("2026-12-01T10:00:00Z", 1), _bos("2026-12-01T10:05:00Z", 1),
           _bos("2026-12-01T10:10:00Z", 1)]
    assert ai.choch_detector([], [], bos) == []


def test_primo_bos_opposto_al_trend_e_un_choch():
    bos = [_bos("2026-12-01T10:00:00Z", 1), _bos("2026-12-01T10:05:00Z", 1),
           _bos("2026-12-01T10:10:00Z", -1)]
    choch = ai.choch_detector([], [], bos)
    assert len(choch) == 1
    assert choch[0]["nome"] == "choch"
    assert choch[0]["direzione"] == -1
    assert choch[0]["barra_utc"] == "2026-12-01T10:10:00Z"


def test_due_inversioni_consecutive_danno_due_choch():
    bos = [_bos("2026-12-01T10:00:00Z", 1), _bos("2026-12-01T10:05:00Z", -1),
           _bos("2026-12-01T10:10:00Z", 1)]
    choch = ai.choch_detector([], [], bos)
    assert [c["direzione"] for c in choch] == [-1, 1]


def test_analizza_asset_richiama_davvero_choch_detector(monkeypatch):
    # Il bug reale: analizza_asset() non richiamava affatto choch_detector(). Qui si
    # verifica con una spia che venga richiamato per davvero per ogni timeframe con
    # candele sufficienti, e che il suo risultato finisca nell'elenco oggetti.
    import time as _time
    base_t = int(_time.time()) - 2000 * 60 - 3600  # saldamente nel passato: candele "chiuse"
    candele = []
    prezzo = 4000.0
    for i in range(2000):
        prezzo += 0.1
        candele.append({"time": base_t + i * 60, "open": prezzo - 0.05, "high": prezzo + 0.2,
                         "low": prezzo - 0.2, "close": prezzo, "volume": 100})

    def fetch_finto(url):
        return {"ok": True, "candles": candele, "utc_offset_seconds_applied": 0}

    chiamate = []
    originale = ai.choch_detector

    def spia(c, s, bos_lista):
        chiamate.append(len(bos_lista))
        return [{"nome": "choch", "timeframe": "SENTINELLA", "barra_utc": "x",
                  "prezzo_a": 1, "prezzo_b": 2, "direzione": 1}]

    monkeypatch.setattr(ai, "choch_detector", spia)
    r = ai.analizza_asset("XAUUSD", adesso_ts=base_t + 2000 * 60, fetch=fetch_finto)
    monkeypatch.setattr(ai, "choch_detector", originale)

    assert len(chiamate) >= 1, "choch_detector non viene richiamato da analizza_asset()"
    trovato = any(o.get("nome") == "choch" for lista in r["oggetti"].values() for o in lista)
    assert trovato, "l'oggetto restituito da choch_detector non finisce nell'elenco oggetti"
