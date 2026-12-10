"""A18 — gestione posizione (puro): stop-profit strutturale / chiusura anticipata.

Non piazza ordini. Restituisce una raccomandazione motivata.
"""
from __future__ import annotations

from typing import Any


def valuta_gestione(
    *,
    direzione: str,
    prezzo_corrente: float | None,
    prezzo_apertura: float | None,
    stop_corrente: float | None = None,
    struttura_valida: bool | None = None,
    gain_r: float | None = None,
    soglia_stop_profit_r: float = 1.0,
) -> dict[str, Any]:
    """Raccomanda MANTIENI / CHIUDI_ANTICIPATA / SPOSTA_STOP_PROFIT / ATTENDI_DATI."""
    if not isinstance(prezzo_corrente, (int, float)) or not isinstance(prezzo_apertura, (int, float)):
        return {"azione": "ATTENDI_DATI", "motivo": "prezzo corrente/apertura mancante"}
    direzione = str(direzione or "").upper()
    if direzione not in {"BUY", "SELL"}:
        return {"azione": "ATTENDI_DATI", "motivo": "direzione non valida"}

    if struttura_valida is False:
        return {"azione": "CHIUDI_ANTICIPATA", "motivo": "struttura invalidata contro la posizione"}

    if isinstance(gain_r, (int, float)) and gain_r >= float(soglia_stop_profit_r):
        # se stop e' gia oltre/apertura favorevole, mantieni; altrimenti suggerisci stop-profit
        if isinstance(stop_corrente, (int, float)):
            if direzione == "BUY" and stop_corrente >= prezzo_apertura:
                return {"azione": "MANTIENI", "motivo": "stop-profit/gain gia protetto"}
            if direzione == "SELL" and stop_corrente <= prezzo_apertura:
                return {"azione": "MANTIENI", "motivo": "stop-profit/gain gia protetto"}
        return {"azione": "SPOSTA_STOP_PROFIT", "motivo": f"gain {gain_r:.2f}R >= soglia {soglia_stop_profit_r:.2f}R: proteggi profitto"}

    return {"azione": "MANTIENI", "motivo": "nessuna invalidazione, soglia stop-profit non raggiunta"}
