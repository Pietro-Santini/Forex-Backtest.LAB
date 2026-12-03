"""SEGNALATO dal proprietario (2 dicembre 2026): la riprezzatura scartava XAGUSD/US500/USDJPY
con "nessun tick MT5 per l'asset" — corretto a riprova "impossibile, i dati li trasmettono
correttamente". Misurato: tick_da_posizioni legge bid/ask SOLO da GET /positions (una posizione
aperta su quell'asset); un asset senza posizioni non aveva nessun'altra fonte. Cura: GET /quote
(bridge.py) + tick_da_quote() come riserva in riprezza_riga, prima di dichiarare "nessun tick".

Nessuna prova usa la rete: get_json è sostituito con una funzione finta.
"""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))


def _carica():
    if "esecutore_demo_live" in sys.modules:
        del sys.modules["esecutore_demo_live"]
    import esecutore_demo_live as edl
    return edl


def test_tick_da_quote_legge_il_ponte_senza_posizioni():
    edl = _carica()
    chieste = []

    def get_json_finto(url):
        chieste.append(url)
        return {"symbol": "XAGUSD", "bid": 44.237, "ask": 44.257, "spread": 0.02}, {}, None

    edl.get_json = get_json_finto
    tick = edl.tick_da_quote("XAGUSD")
    assert tick["bid"] == 44.237 and tick["ask"] == 44.257
    assert round(tick["spread"], 6) == 0.02
    assert tick["fonte"] == \
        "GET /quote (bid/ask del tick MT5, sola lettura, senza posizioni aperte)"
    assert chieste and "/quote?symbol=XAGUSD" in chieste[0]


def test_tick_da_quote_torna_none_se_il_ponte_non_risponde():
    edl = _carica()
    edl.get_json = lambda url: (None, {}, "errore di rete")
    assert edl.tick_da_quote("XAGUSD") is None


def test_riprezza_riga_usa_la_riserva_quando_non_ci_sono_posizioni_aperte():
    """Il caso vero segnalato: zero posizioni su XAGUSD, nessun tick da /positions, ma il
    prezzo arriva comunque da /quote — "nessun tick MT5" non deve piu' comparire."""
    edl = _carica()
    edl.ultimo_m1 = lambda asset: ({"prezzo": 44.24, "time_unix": 0,
                                     "timestamp_utc": "2026-12-02T23:40:00Z", "offset": 0,
                                     "digits": 3, "fonte": "prova", "candele_valide": 3}, None)
    edl.get_json = lambda url: ({"symbol": "XAGUSD", "bid": 44.237, "ask": 44.257}, {}, None)
    edl.DECISIONE_PROPRIETARIO = "prova"

    riga = {"id_opportunita": "1", "asset": "XAGUSD", "timeframe": "M5",
            "nome_formazione": "rejection_wick", "direzione_testo": "SHORT",
            "sessione": "Londra", "prezzo_segnale": 44.3, "stop_segnale": 44.4,
            "target_segnale": 44.1, "pip_size": 0.01, "valore_unita_euro": 50.0,
            "timestamp_opportunita_utc": "2026-12-02T23:35:00Z"}

    out = edl.riprezza_riga(riga, conto={"balance": 5700.0}, posizioni=[], slot=80,
                             inviati_oggi=0, reg={})
    assert "ask" in out and "bid" in out, "il tick deve arrivare dalla riserva /quote"
    assert out["fonte_tick"] == \
        "GET /quote (bid/ask del tick MT5, sola lettura, senza posizioni aperte)"
