"""Prove di comportamento: direzione opposta sullo stesso asset e' una DECISIONE, non un blocco.

Il 1 dicembre 2026 era stata messa una regola rigida ("mai una posizione contro l'altra").
Il 4 dicembre 2026 il proprietario l'ha corretta dopo aver misurato che quel blocco gli aveva
fatto perdere un segnale H1 corretto: «in realtà non è vietato, deve capire lui se aprirla
o meno; se vede che la struttura regge ed è validato assolutamente sì deve aprirla, valutando
anche le chiusure delle posizioni precedenti aperte prima di aprirne una in senso contrario».

Quindi: la posizione opposta viene RILEVATA e scritta nel rigo (cosi' la valutazione di
chiusura e' misurabile), ma non blocca da sola l'ordine. Lo bloccano solo i filtri veri.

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


def test_valuta_registra_la_direzione_opposta_senza_bloccare():
    # Candidata COMPLETA per la regola §12: cosi' l'unico motivo di blocco sarebbe la
    # vecchia regola della direzione opposta (che non deve piu' esserci).
    opp = {"entry": 100.0, "sl": 99.0, "tp": 103.0, "direzione": 1, "asset": "XAUUSD",
           "timestamp_utc": "2026-12-04T10:00:00Z", "barra_utc": "2026-12-04T10:00:00Z",
           "nome_formazione": "choch_mss", "timeframe": "H1", "rr": 2.0,
           "confidenza": {"punteggio": 95, "etichetta": "alta"},
           "checklist": {"passo_01": {"esito": "ok", "nota": "prova"}}}
    posizioni = [_pos("XAUUSD", "SELL")]
    riga = edl.valuta(opp, {}, {}, slot=10, inviati_oggi=0, equity=10000.0,
                       posizioni_per_asset={}, posizioni=posizioni, reg={}, segnali_gia_visti=set())
    # La posizione opposta e' REGISTRATA per la successiva valutazione di chiusura...
    assert riga.get("posizione_opposta_aperta") is not None
    assert riga["posizione_opposta_aperta"]["side"] == "SELL"
    assert riga["posizione_opposta_aperta"]["ticket"] == 1
    # ...ma NON e' un blocco: il motivo non puo' piu' parlare di direzione opposta vietata.
    assert "direzione opposta" not in str(riga["motivo"])
    assert "vietato aprire" not in str(riga["motivo"])
    # La pausa anti-impulsivita' e' sempre dichiarata (e la sua origine nel rigo).
    assert riga.get("pausa_dopo_stop_origine")


def test_valuta_procede_se_la_posizione_e_nella_stessa_direzione():
    opp = {"entry": 100.0, "sl": 99.0, "tp": 103.0, "direzione": 1, "asset": "XAUUSD",
           "timestamp_utc": "2026-12-01T10:00:00Z", "barra_utc": "2026-12-01T10:00:00Z"}
    posizioni = [_pos("XAUUSD", "BUY")]
    riga = edl.valuta(opp, {}, {}, slot=10, inviati_oggi=0, equity=10000.0,
                       posizioni_per_asset={}, posizioni=posizioni, reg={}, segnali_gia_visti=set())
    # Non deve essere bloccata dalla regola delle posizioni opposte (puo' essere scartata
    # piu' avanti per altri motivi, ma non da questa regola).
    assert "direzione opposta" not in riga["motivo"]
