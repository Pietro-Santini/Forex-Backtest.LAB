"""Arbitro unico di apertura (Blocco A, A2) — puro, senza side effect.

Restituisce una decisione leggibile: APRI / NON_APRIRE / ATTENDI.
Non invia ordini. Non legge rete. Non modifica stato.
"""
from __future__ import annotations

from typing import Any


def _motivo(base: str, dettagli: list[str]) -> str:
    dettagli = [d for d in dettagli if d]
    return base + (": " + "; ".join(dettagli) if dettagli else "")


def arbitra_apertura(
    *,
    guardia_stop: dict[str, Any] | None = None,
    guardia_rr: dict[str, Any] | None = None,
    confidenza: dict[str, Any] | None = None,
    news: dict[str, Any] | None = None,
    contesto: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Decide APRI / NON_APRIRE / ATTENDI con motivo leggibile.

    Ogni input e' un dizionario con almeno `ok` (bool) e opzionale `motivo`/`motivi`.
    `contesto` puo' contenere `sessione_ok`, `spread_ok`, `dati_ok`, `motivo`.
    """
    guardia_stop = guardia_stop or {}
    guardia_rr = guardia_rr or {}
    confidenza = confidenza or {}
    news = news or {}
    contesto = contesto or {}

    motivi_blocco: list[str] = []
    motivi_attesa: list[str] = []

    # Dati/contesto mancanti => ATTENDI (non APRI, non NON_APRIRE definitivo)
    if contesto.get("dati_ok") is False:
        motivi_attesa.append(str(contesto.get("motivo") or "dati insufficienti"))
    if contesto.get("sessione_ok") is False:
        motivi_attesa.append(str(contesto.get("motivo_sessione") or "fuori sessione"))

    # Blocchi duri
    if guardia_stop.get("ok") is False:
        motivi_blocco.extend([str(m) for m in (guardia_stop.get("motivi") or [guardia_stop.get("motivo") or "stop non valido"]) if m])
    if guardia_rr.get("ok") is False:
        motivi_blocco.extend([str(m) for m in (guardia_rr.get("motivi") or [guardia_rr.get("motivo") or "RR non valido"]) if m])
    if confidenza.get("ok") is False:
        motivi_blocco.append(str(confidenza.get("motivo") or "confidenza sotto soglia"))
    if news.get("blocca") is True:
        motivi_blocco.append(str(news.get("motivo") or "news ad alto impatto/blocco"))
    if contesto.get("spread_ok") is False:
        motivi_blocco.append(str(contesto.get("motivo_spread") or "spread non accettabile"))

    if motivi_blocco:
        return {"decisione": "NON_APRIRE", "motivo": _motivo("bloccato", motivi_blocco), "motivi": motivi_blocco}
    if motivi_attesa:
        return {"decisione": "ATTENDI", "motivo": _motivo("attesa", motivi_attesa), "motivi": motivi_attesa}

    # Se mancano input essenziali, meglio attendere che aprire alla cieca.
    essenziali_mancanti = []
    if not guardia_stop:
        essenziali_mancanti.append("guardia_stop mancante")
    if not guardia_rr:
        essenziali_mancanti.append("guardia_rr mancante")
    if essenziali_mancanti:
        return {"decisione": "ATTENDI", "motivo": _motivo("attesa", essenziali_mancanti), "motivi": essenziali_mancanti}

    return {"decisione": "APRI", "motivo": "controlli superati", "motivi": []}
