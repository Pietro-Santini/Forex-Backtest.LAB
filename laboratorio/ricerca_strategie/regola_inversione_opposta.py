"""Regola 14 (punto LISTA MAIN): chiudi posizione opposta per aprire nel verso nuovo.

Decisione prudente (misurata su richiesta 6 maggio 2026):
- l'apertura in direzione opposta e' gia' consentita dal motore (esecutore 1b2 registra
  la posizione opposta ma non la chiude);
- chiudere automaticamente una posizione in perdita realizza la perdita: azione rischiosa.
Quindi la regola e' implementata come OPZIONE CONFIGURABILE, FAIL-CLOSED:
  - default OFF (`FBL_CHIUDI_OPPOSTA_IN_PERDITA_PER_APRIRE=0`);
  - si attiva solo con valore esplicito "1";
  - chiude l'opposta SOLO se: conto demo verificato, ticket opposto noto, profitto opposto
    noto e strettamente negativo, perdita entro tetto massimo configurato;
  - mai su conto reale/non verificato, mai con dati mancanti, mai per "guadagno" o pareggio.

La funzione e' pura: nessun ordine, nessun I/O. L'esecutore decide e registra.
"""
from __future__ import annotations

import os
from typing import Any

FLAG_ENV = "FBL_CHIUDI_OPPOSTA_IN_PERDITA_PER_APRIRE"
MAX_PERDITA_ENV = "FBL_CHIUDI_OPPOSTA_MAX_PERDITA_EUR"
MAX_PERDITA_DEFAULT_EUR = 10.0


def _numero(val: Any) -> float | None:
    try:
        if val is None or isinstance(val, bool):
            return None
        n = float(val)
    except (TypeError, ValueError):
        return None
    if n != n or n in (float("inf"), float("-inf")):
        return None
    return n


def regola_attiva(env: dict[str, str] | None = None) -> bool:
    src = os.environ if env is None else env
    return str(src.get(FLAG_ENV, "0")).strip() == "1"


def max_perdita_eur(env: dict[str, str] | None = None) -> float:
    src = os.environ if env is None else env
    raw = src.get(MAX_PERDITA_ENV)
    n = _numero(raw)
    if n is None or n <= 0:
        return MAX_PERDITA_DEFAULT_EUR
    return n


def valuta_chiusura_opposta(
    *,
    opposta: dict | None,
    conto_demo_verificato: bool,
    abilitata: bool,
    max_perdita_eur: float = MAX_PERDITA_DEFAULT_EUR,
) -> dict:
    """Decide se chiudere la posizione opposta prima di aprire il nuovo verso.

    Ritorna sempre un dizionario con:
    - azione: "CHIUDI_OPPOSTA" | "NON_CHIUDERE"
    - motivo: stringa esplicita
    - ticket: ticket opposto o None
    - perdita_eur: perdita (numero positivo) o None
    """
    base = {
        "azione": "NON_CHIUDERE",
        "motivo": "",
        "ticket": None,
        "perdita_eur": None,
        "flag_abilitata": bool(abilitata),
    }
    if not abilitata:
        base["motivo"] = (
            f"regola inversione opposta disattivata (default prudente, {FLAG_ENV}=0): "
            "nessuna chiusura automatica"
        )
        return base
    if not conto_demo_verificato:
        base["motivo"] = "conto demo non verificato: chiusura opposta bloccata (fail-closed)"
        return base
    if not isinstance(opposta, dict):
        base["motivo"] = "nessuna posizione opposta dichiarata: niente da chiudere"
        return base
    ticket = opposta.get("ticket")
    if ticket is None or str(ticket).strip() == "":
        base["motivo"] = "ticket posizione opposta mancante: chiusura bloccata (fail-closed)"
        return base
    base["ticket"] = ticket
    profit = _numero(opposta.get("profit"))
    if profit is None:
        base["motivo"] = (
            f"profit posizione opposta ticket {ticket} non noto: chiusura bloccata (fail-closed)"
        )
        return base
    if profit >= 0:
        base["motivo"] = (
            f"posizione opposta ticket {ticket} non in perdita (profit {profit}): "
            "la regola chiude solo perdite, nessuna azione"
        )
        return base
    perdita = abs(profit)
    base["perdita_eur"] = perdita
    limite = _numero(max_perdita_eur)
    if limite is None or limite <= 0:
        base["motivo"] = "tetto max perdita non valido: chiusura bloccata (fail-closed)"
        return base
    if perdita > limite:
        base["motivo"] = (
            f"perdita opposta {perdita:.2f} EUR supera tetto {limite:.2f} EUR "
            f"(ticket {ticket}): chiusura automatica bloccata, serve valutazione manuale"
        )
        return base
    base["azione"] = "CHIUDI_OPPOSTA"
    base["motivo"] = (
        f"opposta ticket {ticket} in perdita {perdita:.2f} EUR entro tetto {limite:.2f} EUR: "
        "chiusura automatica autorizzata prima dell'apertura nel verso nuovo"
    )
    return base
