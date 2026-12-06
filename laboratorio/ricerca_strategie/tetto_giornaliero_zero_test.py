"""Prova di comportamento: tetto giornaliero a 0 = nessun tetto (regola del proprietario,
1 dicembre 2026: "se lo imposto a 0 non c'e' nessun tetto, non esiste").

Nessuna prova usa la rete.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))


def _carica(max_ordini_giorno: str):
    os.environ["FBL_MAX_ORDINI_GIORNO"] = max_ordini_giorno
    # Disattivata solo qui: la prova misura il tetto giornaliero, non la regola §12
    # (una posizione per strategia), che bloccherebbe prima per mancanza di nome_formazione.
    os.environ["FBL_UNA_POSIZIONE_PER_STRATEGIA"] = "0"
    if "esecutore_demo_live" in sys.modules:
        del sys.modules["esecutore_demo_live"]
    import esecutore_demo_live as edl
    return edl


def _prezzi(asset: str, prezzo: float) -> dict:
    return {asset: {"prezzo": prezzo, "timestamp_utc": "2026-12-01T10:00:00Z", "fonte": "prova"}}


def test_tetto_zero_non_blocca_anche_con_mille_ordini_oggi():
    edl = _carica("0")
    try:
        opp = {"entry": 100.0, "sl": 99.0, "tp": 103.0, "direzione": 1, "asset": "XAUUSD",
               "nome_formazione": "prova", "timestamp_utc": "2026-12-01T10:00:00Z",
               "barra_utc": "2026-12-01T10:00:00Z", "timeframe": "M15", "sessione": "Londra"}
        riga = edl.valuta(opp, _prezzi("XAUUSD", 100.5), {}, slot=10, inviati_oggi=1000,
                           equity=10000.0, posizioni_per_asset={}, posizioni=[], reg={},
                           segnali_gia_visti=set())
        assert "tetto giornaliero" not in riga["motivo"]
    finally:
        os.environ.pop("FBL_MAX_ORDINI_GIORNO", None)
        os.environ.pop("FBL_UNA_POSIZIONE_PER_STRATEGIA", None)


def test_tetto_diverso_da_zero_blocca_come_prima():
    edl = _carica("5")
    try:
        opp = {"entry": 100.0, "sl": 99.0, "tp": 103.0, "direzione": 1, "asset": "XAUUSD",
               "nome_formazione": "prova", "timestamp_utc": "2026-12-01T10:00:00Z",
               "barra_utc": "2026-12-01T10:00:00Z", "timeframe": "M15", "sessione": "Londra"}
        riga = edl.valuta(opp, _prezzi("XAUUSD", 100.5), {}, slot=10, inviati_oggi=5,
                           equity=10000.0, posizioni_per_asset={}, posizioni=[], reg={},
                           segnali_gia_visti=set())
        assert "tetto giornaliero di 5 ordini raggiunto" in riga["motivo"]
    finally:
        os.environ.pop("FBL_MAX_ORDINI_GIORNO", None)
        os.environ.pop("FBL_UNA_POSIZIONE_PER_STRATEGIA", None)
