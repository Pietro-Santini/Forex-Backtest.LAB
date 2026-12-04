# -*- coding: utf-8 -*-
"""Test comportamentali per cervello_decisioni (16A/15A/14B).

Verificano che il cervello produca decisioni tracciate (input -> regola -> azione)
e che i guardrail blocchino casi rischiosi. Nessun I/O, nessun ordine reale.
"""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

import cervello_decisioni as cd  # noqa: E402


def _campi_tracciati(decisione: dict) -> None:
    for campo in [
        "id",
        "ts",
        "modulo",
        "contesto",
        "input",
        "regola",
        "azione",
        "prima",
        "dopo",
        "perche",
        "campione",
        "applicata",
        "motivo_blocco",
    ]:
        assert campo in decisione, f"manca campo tracciato: {campo}"


def test_apertura_blocca_accumulo_stessa_direzione_ed_e_tracciata():
    decisione = cd.decidi_apertura(
        {
            "ts": "2026-12-04T10:00:00Z",
            "asset": "XAUUSD",
            "direzione": "BUY",
            "confidenza": 0.8,
            "rischio_perc": 0.5,
            "limite_rischio_perc": 1.0,
            "drawdown_perc": 2.0,
            "limite_drawdown_perc": 10.0,
            "posizioni_aperte": [
                {"asset": "XAUUSD", "direzione": "BUY", "ticket": 1},
            ],
            "max_posizioni_stessa_direzione": 1,
        }
    )

    _campi_tracciati(decisione)
    assert decisione["modulo"] == "apertura"
    assert decisione["applicata"] is False
    assert decisione["azione"] == "BLOCCA"
    assert decisione["motivo_blocco"] == "accumulo_stessa_direzione"
    assert decisione["input"]["posizioni_aperte_stessa_direzione"] == 1
    assert "Accumulo stessa direzione" in decisione["perche"]
    assert decisione["contesto"]["asset"] == "XAUUSD"
    assert decisione["contesto"]["direzione"] == "BUY"


def test_apertura_con_dati_mancanti_blocca_per_guardrail():
    decisione = cd.decidi_apertura(
        {
            "ts": "2026-12-04T10:00:00Z",
            "asset": "EURUSD",
            "direzione": "BUY",
            # confidenza mancante
            "rischio_perc": 0.5,
        }
    )

    _campi_tracciati(decisione)
    assert decisione["applicata"] is False
    assert decisione["motivo_blocco"] == "dati_mancanti"
    assert "confidenza" in decisione["perche"]


def test_gestione_chiude_anticipata_vicino_tp_con_struttura_invalida():
    decisione = cd.decidi_gestione(
        {
            "ts": "2026-12-04T10:05:00Z",
            "asset": "XAUUSD",
            "direzione": "BUY",
            "entry": 100.0,
            "sl": 95.0,
            "tp": 110.0,
            "prezzo_attuale": 106.2,  # progresso 0.62
            "struttura_invalida": True,
            "be_attivo": False,
            "trailing_attivo": False,
        }
    )

    _campi_tracciati(decisione)
    assert decisione["modulo"] == "gestione"
    assert decisione["applicata"] is True
    assert decisione["azione"] == "CHIUDI_ANTICIPATA"
    assert decisione["input"]["progresso_tp"] >= 0.6
    assert decisione["input"]["struttura_invalida"] is True
    assert decisione["prima"]["posizione"] == "aperta"
    assert decisione["dopo"]["posizione"] == "chiusa"
    assert "struttura invalidata" in decisione["perche"].lower()


def test_gestione_non_chiude_anticipata_sotto_soglia():
    decisione = cd.decidi_gestione(
        {
            "ts": "2026-12-04T10:05:00Z",
            "asset": "XAUUSD",
            "direzione": "BUY",
            "entry": 100.0,
            "sl": 95.0,
            "tp": 110.0,
            "prezzo_attuale": 105.0,  # progresso 0.5
            "struttura_invalida": True,
        }
    )

    assert decisione["azione"] != "CHIUDI_ANTICIPATA"
    assert decisione["applicata"] is True
    assert decisione["motivo_blocco"] is None


def test_parametro_non_applicato_sotto_campione_minimo():
    decisione = cd.decidi_parametri(
        {
            "ts": "2026-12-04T10:10:00Z",
            "asset": "XAUUSD",
            "parametro": "rr_min",
            "prima": 1.5,
            "dopo": 1.8,
            "campione": 12,
            "campione_minimo": 30,
            "motivo": "RR medio migliorato ma campione piccolo",
        }
    )

    _campi_tracciati(decisione)
    assert decisione["modulo"] == "parametri"
    assert decisione["applicata"] is False
    assert decisione["azione"] == "BLOCCA"
    assert decisione["motivo_blocco"] == "campione_insufficiente"
    assert decisione["prima"] == 1.5
    assert decisione["dopo"] == 1.5  # non applicato
    assert decisione["campione"] == 12
    assert "Campione insufficiente" in decisione["perche"]


def test_parametro_applicato_sopra_soglia_con_prima_dopo_perche():
    decisione = cd.decidi_parametri(
        {
            "ts": "2026-12-04T10:15:00Z",
            "asset": "XAUUSD",
            "parametro": "pausa_dopo_stop",
            "prima": 10,
            "dopo": 20,
            "campione": 45,
            "campione_minimo": 30,
            "motivo": "Dopo stop ravvicinati il drawdown cala con pausa piu' lunga.",
        }
    )

    _campi_tracciati(decisione)
    assert decisione["applicata"] is True
    assert decisione["azione"] == "APPLICA_PARAMETRO"
    assert decisione["prima"] == 10
    assert decisione["dopo"] == 20
    assert "Dopo stop ravvicinati" in decisione["perche"]
    assert decisione["campione"] == 45
    assert decisione["motivo_blocco"] is None


def test_applica_guardrail_blocca_aumento_rischio_oltre_limite():
    decisione = cd.decidi_parametri(
        {
            "ts": "2026-12-04T10:20:00Z",
            "asset": "EURUSD",
            "parametro": "rr_min",
            "prima": 1.2,
            "dopo": 1.1,
            "campione": 80,
            "campione_minimo": 30,
            "motivo": "Proposta",
        }
    )
    # forzo scenario rischio tramite guardrail esplicito
    bloccata = cd.applica_guardrail(
        decisione,
        {
            "rischio_attuale_perc": 1.0,
            "rischio_nuovo_perc": 2.5,
            "limite_rischio_perc": 1.0,
            "campione_minimo": 30,
        },
    )

    _campi_tracciati(bloccata)
    assert bloccata["applicata"] is False
    assert bloccata["azione"] == "BLOCCA"
    assert bloccata["motivo_blocco"] == "rischio_oltre_limite"
    assert bloccata["dopo"] == 1.2  # torna al prima
    assert "Guardrail" in bloccata["perche"]


def test_applica_guardrail_rispetta_campione_minimo_configurabile():
    decisione = cd._decisione(
        modulo="gestione",
        contesto={"ts": "2026-12-04T10:25:00Z", "asset": "XAUUSD", "direzione": "BUY"},
        input_dati={"progresso_tp": 0.7},
        regola="test",
        azione="MUOVI_BE",
        prima={"be_attivo": False},
        dopo={"be_attivo": True},
        perche="test",
        campione=5,
        applicata=True,
        motivo_blocco=None,
    )

    bloccata = cd.applica_guardrail(decisione, {"campione_minimo": 10})

    assert bloccata["applicata"] is False
    assert bloccata["motivo_blocco"] == "campione_insufficiente"
    assert bloccata["azione"] == "BLOCCA"


def test_decisione_ha_id_e_ts_stabili_se_forniti():
    base = {
        "id": "dec_test_1",
        "ts": "2026-12-04T11:00:00Z",
        "asset": "EURUSD",
        "direzione": "SELL",
        "confidenza": 0.9,
        "rischio_perc": 0.2,
        "posizioni_aperte": [],
    }
    a = cd.decidi_apertura(base)
    b = cd.decidi_apertura(base)
    assert a["id"] == "dec_test_1" == b["id"]
    assert a["ts"] == "2026-12-04T11:00:00Z"
