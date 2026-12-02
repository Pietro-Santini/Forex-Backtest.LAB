"""Motore di apprendimento — prove sul collegamento con esecutore_demo_live.py.

Prove comportamentali: nessun ordine viene inviato (DRY-RUN), nessuna POST. Un gruppo
copre parametri_strategia() (sola lettura di risultati/PARAMETRI_STRATEGIA.json,
fail-safe su file assente/malformato), l'altro copre il suo effetto dentro valuta()
(strategia disattivata, RR minimo e distanza minima effettivi sostituiti SOLO se il
file contiene quella chiave).
"""
from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

mod = importlib.import_module("esecutore_demo_live")

BARRA = "2026-11-30T01:45:00Z"


def opp(**campi) -> dict:
    base = {
        "timestamp_utc": "2026-11-30T01:52:41Z",
        "barra_utc": BARRA,
        "asset": "XAUUSD",
        "timeframe": "M15",
        "sessione": "London (07-16 UTC)",
        "nome_formazione": "choch_mss",
        "direzione": 1,
        "in_formazione": True,
        "livelli": {},
        "entry": 3690.0,
        "sl": 3680.0,
        "tp": 3710.0,
        "rr": 2.0,
        "pip_size": 0.01,
        "valore_unita_euro": 100.0,
        "checklist": {"passo_01": {"esito": "ok", "nota": "prova"}},
    }
    base.update(campi)
    return base


def prezzi() -> dict:
    return {"XAUUSD": {"prezzo": 3690.0, "timestamp_utc": BARRA, "fonte": "prova"}}


def valuta_segnale(segnale: dict) -> dict:
    return mod.valuta(segnale, prezzi(), {}, 10, 0, 10000.0, {}, None, None, None)


# --------------------------------------------------------------------- parametri_strategia


def test_file_assente_restituisce_dizionario_vuoto(tmp_path):
    percorso = tmp_path / "non_esiste.json"
    assert mod.parametri_strategia("X", "XAUUSD", percorso=str(percorso)) == {}


def test_senza_strategia_o_asset_restituisce_vuoto(tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {"X::XAUUSD": {"attiva": False}}}),
                         encoding="utf-8")
    assert mod.parametri_strategia(None, "XAUUSD", percorso=str(percorso)) == {}
    assert mod.parametri_strategia("X", "", percorso=str(percorso)) == {}


def test_json_malformato_non_lancia_eccezioni(tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text("{ non e' json valido", encoding="utf-8")
    assert mod.parametri_strategia("X", "XAUUSD", percorso=str(percorso)) == {}


def test_chiave_corrispondente_restituisce_la_voce(tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {
        "choch_mss::XAUUSD": {"attiva": False, "motivo": "prova"},
    }}), encoding="utf-8")
    voce = mod.parametri_strategia("choch_mss", "XAUUSD", percorso=str(percorso))
    assert voce == {"attiva": False, "motivo": "prova"}


def test_chiave_con_sessione_vince_su_quella_senza(tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {
        "choch_mss::XAUUSD": {"rr_min": 2.0},
        "choch_mss::XAUUSD::Londra": {"rr_min": 1.2},
    }}), encoding="utf-8")
    voce = mod.parametri_strategia("choch_mss", "XAUUSD", "Londra", percorso=str(percorso))
    assert voce["rr_min"] == 1.2


def test_chiave_assente_restituisce_vuoto(tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {"ALTRO::EURUSD": {"attiva": False}}}),
                         encoding="utf-8")
    assert mod.parametri_strategia("choch_mss", "XAUUSD", percorso=str(percorso)) == {}


# --------------------------------------------------------------------- effetto dentro valuta()


def test_senza_file_comportamento_identico_a_prima(monkeypatch, tmp_path):
    """Fail-safe: file inesistente -> nessuna regressione, stessa soglia di sempre."""
    monkeypatch.setattr(mod, "P_PARAMETRI_STRATEGIA", str(tmp_path / "assente.json"))
    riga = valuta_segnale(opp())
    assert riga["esito"] == "DRY-RUN"
    assert "motore di apprendimento" not in (riga.get("motivo") or "")


def test_strategia_disattivata_non_invia(monkeypatch, tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {
        "choch_mss::XAUUSD": {"attiva": False, "motivo": "campione sfavorevole misurato"},
    }}), encoding="utf-8")
    monkeypatch.setattr(mod, "P_PARAMETRI_STRATEGIA", str(percorso))
    riga = valuta_segnale(opp())
    assert riga["esito"] == "NON INVIATO"
    assert "motore di apprendimento" in riga["motivo"]
    assert "campione sfavorevole misurato" in riga["motivo"]


def test_rr_min_effettivo_sostituisce_il_globale(monkeypatch, tmp_path):
    """RR del segnale e' 2.0 (tp 3710, entry 3690, sl 3680 -> rr=2.0). Con rr_min
    appreso a 2.5 il segnale va scartato per RR sotto soglia; con rr_min globale
    (1.5 di default) lo stesso segnale passerebbe questo controllo."""
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {
        "choch_mss::XAUUSD": {"rr_min": 2.5, "motivo": "prova"},
    }}), encoding="utf-8")
    monkeypatch.setattr(mod, "P_PARAMETRI_STRATEGIA", str(percorso))
    riga = valuta_segnale(opp())
    assert riga["esito"] == "SCARTATO"
    assert "RR" in riga["motivo"] and "2.5" in riga["motivo"]


def test_distanza_min_pip_effettiva_sostituisce_il_globale(monkeypatch, tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {
        "choch_mss::XAUUSD": {"distanza_min_pip": 2000, "motivo": "prova"},
    }}), encoding="utf-8")
    monkeypatch.setattr(mod, "P_PARAMETRI_STRATEGIA", str(percorso))
    riga = valuta_segnale(opp())
    assert riga["esito"] == "SCARTATO"
    assert "distanza entry-stop" in riga["motivo"]


def test_sessione_qualificata_usata_quando_presente(monkeypatch, tmp_path):
    percorso = tmp_path / "parametri.json"
    percorso.write_text(json.dumps({"parametri": {
        "choch_mss::XAUUSD": {"rr_min": 1.0},
        "choch_mss::XAUUSD::London (07-16 UTC)": {"rr_min": 2.5},
    }}), encoding="utf-8")
    monkeypatch.setattr(mod, "P_PARAMETRI_STRATEGIA", str(percorso))
    riga = valuta_segnale(opp(sessione="London (07-16 UTC)"))
    assert riga["esito"] == "SCARTATO"
    assert "2.5" in riga["motivo"]
