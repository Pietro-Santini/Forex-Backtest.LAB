"""analista_ict.py girava solo come CLI one-shot (nessun loop, nessuna scrittura su disco).
Qui si misura il ciclo H24 (un_ciclo_loop): scrittura atomica, errore per singolo asset
che non ferma gli altri. Nessuna prova usa la rete vera (fetch finto).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import analista_ict as ai  # noqa: E402


def _fetch_candele_finto(n: int = 600, passo: float = 0.3):
    import time as _time
    base_t = int(_time.time()) - n * 60 - 3600  # saldamente nel passato: candele "chiuse"

    def fetch(url):
        candele = []
        prezzo = 4000.0
        for i in range(n):
            prezzo += passo
            candele.append({"time": base_t + i * 60, "open": prezzo - 0.1, "high": prezzo + 0.3,
                             "low": prezzo - 0.3, "close": prezzo, "volume": 100})
        return {"ok": True, "candles": candele, "utc_offset_seconds_applied": 0}
    return fetch


def test_un_ciclo_scrive_il_file_in_modo_atomico(tmp_path, monkeypatch):
    monkeypatch.setattr(ai, "P_ANALISI_JSON", tmp_path / "ANALISI_ICT_LIVE.json")
    monkeypatch.setattr(ai, "P_ANALISI_LOG", tmp_path / "analista_ict_loop.log")
    r = ai.un_ciclo_loop(simboli=["XAUUSD"], fetch=_fetch_candele_finto())
    assert r["errori"] == {}
    assert "XAUUSD" in r["asset"]
    salvato = json.loads((tmp_path / "ANALISI_ICT_LIVE.json").read_text(encoding="utf-8"))
    assert salvato["asset"]["XAUUSD"]["asset"] == "XAUUSD"
    assert (tmp_path / "analista_ict_loop.log").exists()


def test_errore_su_un_asset_non_ferma_gli_altri(tmp_path, monkeypatch):
    monkeypatch.setattr(ai, "P_ANALISI_JSON", tmp_path / "ANALISI_ICT_LIVE.json")
    monkeypatch.setattr(ai, "P_ANALISI_LOG", tmp_path / "analista_ict_loop.log")

    def fetch_misto(url):
        if "ROTTO" in url:
            raise ValueError("GET fallita apposta")
        return _fetch_candele_finto()(url)

    r = ai.un_ciclo_loop(simboli=["ROTTO", "XAUUSD"], fetch=fetch_misto)
    assert "ROTTO" in r["errori"]
    assert "XAUUSD" in r["asset"] and "XAUUSD" not in r["errori"]


def test_nessun_post_nessun_ordine_nel_modulo():
    vietati = [n for n in dir(ai) if any(
        parola in n.lower() for parola in ("post_", "ordine", "order_send", "buy", "sell_order"))]
    assert vietati == [], "l'analista non deve avere funzioni di trading: " + str(vietati)
