"""Lifecycle ordini pendenti (A11) — modulo puro/demo.

Decide se mantenere o cancellare un ordine pendente in base a invalidazione.
Non invia ordini. Non tocca il ponte.
"""
from __future__ import annotations

from typing import Any


def valuta_pending(
    *,
    prezzo_corrente: float | None,
    direzione: str,
    invalidazione_prezzo: float | None = None,
    scadenza_utc: str | None = None,
    ora_utc_corrente: str | None = None,
    news_blocca: bool = False,
    struttura_valida: bool | None = None,
) -> dict[str, Any]:
    """Ritorna AZIONE: MANTIENI / CANCELLA / ATTENDI_DATI."""
    if not isinstance(prezzo_corrente, (int, float)):
        return {"azione": "ATTENDI_DATI", "motivo": "prezzo corrente mancante"}
    direzione = str(direzione or "").upper()
    if direzione not in {"BUY", "SELL"}:
        return {"azione": "ATTENDI_DATI", "motivo": "direzione non valida"}

    if news_blocca:
        return {"azione": "CANCELLA", "motivo": "news HIGH/blocco attivo"}
    if struttura_valida is False:
        return {"azione": "CANCELLA", "motivo": "struttura invalidata"}

    # scadenza semplice ISO string confronto lessicografico (UTC ISO8601)
    if scadenza_utc and ora_utc_corrente:
        if str(ora_utc_corrente) >= str(scadenza_utc):
            return {"azione": "CANCELLA", "motivo": "ordine pendente scaduto"}

    if isinstance(invalidazione_prezzo, (int, float)):
        if direzione == "BUY" and prezzo_corrente <= float(invalidazione_prezzo):
            return {"azione": "CANCELLA", "motivo": "prezzo ha invalidato setup BUY"}
        if direzione == "SELL" and prezzo_corrente >= float(invalidazione_prezzo):
            return {"azione": "CANCELLA", "motivo": "prezzo ha invalidato setup SELL"}

    return {"azione": "MANTIENI", "motivo": "condizioni ancora valide"}
