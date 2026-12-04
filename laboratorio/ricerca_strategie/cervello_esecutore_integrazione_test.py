# -*- coding: utf-8 -*-
"""Test mirati: cablaggio cervello_decisioni nell'esecutore (punti 3/6/7/9/19C).

Verifica comportamento (non stringhe nel sorgente):
- stessa direzione con 1 posizione esistente ma contesto ok -> può aprire (no blocco fisso)
- stessa direzione con accumulo e rischio alto -> BLOCCA con motivo
- funded con limiti permette apertura
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

BARRA = "2026-12-03T10:15:00Z"


def ricarica():
    for name in list(sys.modules):
        if name == "esecutore_demo_live" or name.startswith("esecutore_demo_live."):
            sys.modules.pop(name, None)
    for name in list(sys.modules):
        if name == "cervello_decisioni" or name.startswith("cervello_decisioni."):
            sys.modules.pop(name, None)
    return importlib.import_module("esecutore_demo_live")


def opp(**campi) -> dict:
    base = {
        "timestamp_utc": "2026-12-03T10:16:41Z",
        "barra_utc": BARRA,
        "asset": "XAUUSD",
        "timeframe": "M5",
        "sessione": "London (07-16 UTC)",
        "nome_formazione": "choch_mss",
        "direzione": 1,
        "in_formazione": True,
        "livelli": {},
        "motivo": "prova",
        "entry": 3690.0,
        "sl": 3680.0,
        "tp": 3710.0,
        "rr": 2.0,
        "pip_size": 0.01,
        "valore_unita_euro": 100.0,
        "checklist": {"passo_01": {"esito": "ok", "nota": "prova"}},
        "confidenza": {"punteggio": 90, "etichetta": "alta"},
    }
    base.update(campi)
    return base


def prezzi() -> dict:
    return {"XAUUSD": {"prezzo": 3690.0, "timestamp_utc": BARRA, "fonte": "prova"}}


def pos_buy(ticket=111):
    return {"symbol": "XAUUSD", "type": 0, "ticket": ticket, "price_open": 3680.0, "sl": 3670.0, "tp": 3700.0, "profit": 10.0}


@pytest.fixture(autouse=True)
def _env_pulito(monkeypatch):
    # default dinamico: nessun cap fisso
    monkeypatch.delenv("FBL_MAX_POSIZIONI_STESSA_DIREZIONE", raising=False)
    monkeypatch.delenv("FBL_RISCHIO_FRAZIONE", raising=False)
    monkeypatch.delenv("FBL_SOGLIA_CONFIDENZA", raising=False)
    yield


def test_stessa_direzione_una_posizione_contesto_ok_apre(monkeypatch):
    """1 posizione stessa direzione + contesto ok => NESSUN blocco fisso, può aprire."""
    monkeypatch.delenv("FBL_MAX_POSIZIONI_STESSA_DIREZIONE", raising=False)
    mod = ricarica()
    riga = mod.valuta(
        opp(),
        prezzi(),
        {},
        slot=10,
        inviati_oggi=0,
        equity=10000.0,
        posizioni_per_asset={"XAUUSD": 1},
        posizioni=[pos_buy(111)],
        reg={},
        segnali_gia_visti=set(),
        config_conto={"modalita": "libero"},
        stato_challenge_valutato={"stato": "libero", "contesto": "libero"},
        conto_snapshot={"account": {"equity": 10000.0, "margin": 100.0}},
    )
    # deve passare i filtri (DRY-RUN/PRONTO_INVIO), NON essere bloccato per accumulo
    assert riga["esito"] in ("DRY-RUN", "PRONTO_INVIO")
    assert "cervello(" not in str(riga.get("motivo") or "")
    assert "stessa direzione" not in str(riga.get("motivo") or "").lower()
    # decisione tracciata presente
    dec = riga.get("decisione_cervello")
    assert isinstance(dec, dict)
    assert dec.get("applicata") is True
    assert dec.get("azione") == "APRI"
    assert dec.get("motivo_blocco") is None


def test_stessa_direzione_accumulo_rischio_alto_blocca_con_motivo(monkeypatch):
    """Accumulo stessa direzione + rischio/drawdown alto => BLOCCA con motivo chiaro."""
    monkeypatch.delenv("FBL_MAX_POSIZIONI_STESSA_DIREZIONE", raising=False)
    mod = ricarica()
    # drawdown oltre limite (contesto sfavorevole / rischio alto) -> il cervello deve bloccare
    stato = {
        "stato": "in_corso",
        "contesto": "challenge",
        "dd_totale_pct": 9.5,
        "limiti_attivi": {
            "contesto": "challenge",
            "max_total_drawdown_pct": 5.0,
            "max_daily_drawdown_pct": 5.0,
            "rischio_per_operazione_pct": 0.5,
            "max_posizioni_aperte": 10,
            "max_margine_pct": 50.0,
        },
    }
    riga = mod.valuta(
        opp(),
        prezzi(),
        {},
        slot=10,
        inviati_oggi=0,
        equity=10000.0,
        posizioni_per_asset={"XAUUSD": 1},
        posizioni=[pos_buy(111)],
        reg={},
        segnali_gia_visti=set(),
        config_conto={"modalita": "challenge"},
        stato_challenge_valutato=stato,
        conto_snapshot={"account": {"equity": 10000.0, "margin": 100.0}},
    )
    assert riga["esito"] == "NON INVIATO"
    motivo = str(riga.get("motivo") or "")
    assert "cervello(" in motivo
    assert ("drawdown" in motivo.lower()) or ("rischio" in motivo.lower())
    dec = riga.get("decisione_cervello")
    assert isinstance(dec, dict)
    assert dec.get("applicata") is False
    assert dec.get("azione") == "BLOCCA"
    assert dec.get("motivo_blocco") in ("rischio_oltre_limite", "drawdown_oltre_limite", "accumulo_stessa_direzione")
    assert dec.get("perche")


def test_funded_con_limiti_permette_apertura(monkeypatch):
    """Challenge superata -> contesto funded con limiti: apertura consentita (non blocco terminale)."""
    monkeypatch.delenv("FBL_MAX_POSIZIONI_STESSA_DIREZIONE", raising=False)
    mod = ricarica()
    stato_funded = {
        "stato": "funded",
        "contesto": "funded",
        "motivo": "sfida superata: conto funded operativo (limiti funded attivi)",
        "sfida_superata": True,
        "dd_totale_pct": 1.0,
        "dd_giornaliero_pct": 0.2,
        "limiti_attivi": {
            "contesto": "funded",
            "max_daily_drawdown_pct": 5.0,
            "max_total_drawdown_pct": 10.0,
            "rischio_per_operazione_pct": 0.5,
            "max_posizioni_aperte": 10,
            "max_margine_pct": 50.0,
            "target_profit_pct": None,
        },
    }
    config = {
        "modalita": "challenge",
        "passa_a_funded_dopo_superata": True,
        "rischio_per_operazione_pct": 0.5,
        "max_posizioni_aperte": 10,
        "max_margine_pct": 50.0,
        "fasi": [{"nome": "fase1", "target_profit_pct": 8.0, "max_daily_drawdown_pct": 5.0, "max_total_drawdown_pct": 10.0, "min_days": 0}],
        "funded": {"max_daily_drawdown_pct": 5.0, "max_total_drawdown_pct": 10.0, "rischio_per_operazione_pct": 0.5, "max_posizioni_aperte": 10, "max_margine_pct": 50.0},
    }
    riga = mod.valuta(
        opp(),
        prezzi(),
        {},
        slot=10,
        inviati_oggi=0,
        equity=10000.0,
        posizioni_per_asset={},
        posizioni=[],
        reg={},
        segnali_gia_visti=set(),
        config_conto=config,
        stato_challenge_valutato=stato_funded,
        conto_snapshot={"account": {"equity": 10000.0, "margin": 100.0}},
    )
    assert riga["esito"] in ("DRY-RUN", "PRONTO_INVIO")
    assert "challenge fallita" not in str(riga.get("motivo") or "").lower()
    assert "non valutabile" not in str(riga.get("motivo") or "").lower()
    # contesto/limiti scritti nel rigo
    assert riga.get("challenge_contesto") == "funded"
    assert isinstance(riga.get("challenge_limiti_attivi"), dict)
    assert riga["challenge_limiti_attivi"].get("contesto") == "funded"
