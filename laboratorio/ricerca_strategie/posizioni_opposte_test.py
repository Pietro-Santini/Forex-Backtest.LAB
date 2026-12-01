"""Prove di comportamento: mai una posizione contro l'altra sullo stesso asset.

MISURATO dal vivo (1 dicembre 2026): BUY e SELL aperti insieme su XAUUSD nello stesso
momento. Richiesta esplicita del proprietario: quando si segue una strategia e il mercato
cambia direzione, prima si chiude (da sola o dal controllo invalidazione), poi si apre
nella nuova direzione; non si apre mai nella direzione opposta mentre l'altra resta aperta.

Nessuna prova usa la rete: nessun GET, nessun POST, nessun ordine.
"""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import esecutore_demo_live as edl  # noqa: E402


def _pos(symbol: str, side: str) -> dict:
    return {"symbol": symbol, "side": side, "ticket": 1, "profit": 0.0}


def test_direzione_posizione_aperta_legge_side():
    assert edl.direzione_posizione_aperta({"side": "BUY"}) == 1
    assert edl.direzione_posizione_aperta({"side": "sell"}) == -1
    assert edl.direzione_posizione_aperta({"side": "boh"}) is None
    assert edl.direzione_posizione_aperta({"type": 0}) == 1
    assert edl.direzione_posizione_aperta({"type": 1}) == -1
    assert edl.direzione_posizione_aperta({}) is None


def test_nessuna_posizione_opposta_via_libera():
    posizioni = [_pos("XAUUSD", "BUY")]
    assert edl.direzione_opposta_aperta("XAUUSD", 1, posizioni) is None  # stessa direzione
    assert edl.direzione_opposta_aperta("EURUSD", -1, posizioni) is None  # altro asset


def test_posizione_opposta_sullo_stesso_asset_rilevata():
    posizioni = [_pos("XAUUSD", "BUY")]
    assert edl.direzione_opposta_aperta("XAUUSD", -1, posizioni) == "BUY"
    posizioni = [_pos("XAUUSD", "SELL")]
    assert edl.direzione_opposta_aperta("XAUUSD", 1, posizioni) == "SELL"


def test_valuta_non_invia_se_esiste_la_direzione_opposta():
    opp = {"entry": 100.0, "sl": 99.0, "tp": 103.0, "direzione": 1, "asset": "XAUUSD",
           "timestamp_utc": "2026-12-01T10:00:00Z", "barra_utc": "2026-12-01T10:00:00Z"}
    posizioni = [_pos("XAUUSD", "SELL")]
    riga = edl.valuta(opp, {}, {}, slot=10, inviati_oggi=0, equity=10000.0,
                       posizioni_per_asset={}, posizioni=posizioni, reg={}, segnali_gia_visti=set())
    assert riga["esito"] == "NON INVIATO"
    assert "gia' aperta SELL su XAUUSD" in riga["motivo"]
    assert "direzione opposta" in riga["motivo"]


def test_valuta_procede_se_la_posizione_e_nella_stessa_direzione():
    opp = {"entry": 100.0, "sl": 99.0, "tp": 103.0, "direzione": 1, "asset": "XAUUSD",
           "timestamp_utc": "2026-12-01T10:00:00Z", "barra_utc": "2026-12-01T10:00:00Z"}
    posizioni = [_pos("XAUUSD", "BUY")]
    riga = edl.valuta(opp, {}, {}, slot=10, inviati_oggi=0, equity=10000.0,
                       posizioni_per_asset={}, posizioni=posizioni, reg={}, segnali_gia_visti=set())
    # Non deve essere bloccata dalla regola delle posizioni opposte (puo' essere scartata
    # piu' avanti per altri motivi, ma non da questa regola).
    assert "direzione opposta" not in riga["motivo"]
