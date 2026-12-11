from __future__ import annotations

"""P2-3: simulazione ordini pendenti (SPEC + sim). Nessun invio reale."""

from dataclasses import dataclass, asdict
from typing import Any

SCHEMA = "ordini-pending-sim-p2-3-1"


def config_default() -> dict[str, Any]:
    return {
        "attivo": False,  # FBL_PENDING_ORDINI_ATTIVO default OFF
        "max_pending_per_asset": 1,
        "max_pending_totali": 2,
        "expiry_ore_default": 4,
        "expiry_ore_max": 24,
    }


def _rr(entry: float, sl: float, tp: float, direzione_buy: bool) -> float | None:
    if direzione_buy:
        rischio = entry - sl
        reward = tp - entry
    else:
        rischio = sl - entry
        reward = entry - tp
    if rischio <= 0:
        return None
    return reward / rischio


def simula_pending(*, tipo: str, prezzo_corrente: float, entry: float, sl: float, tp: float, asset: str) -> dict[str, Any]:
    tipo = str(tipo).upper()
    direzione_buy = tipo.startswith("BUY")
    out = {"schema": SCHEMA, "asset": asset, "tipo": tipo, "prezzo_corrente": prezzo_corrente, "entry": entry, "sl": sl, "tp": tp}
    if tipo not in {"BUY_LIMIT", "SELL_LIMIT", "BUY_STOP", "SELL_STOP"}:
        return {**out, "esito": "SIM_RIFIUTO", "motivo": "tipo pending non supportato"}
    # compatibilità prezzo
    if tipo == "BUY_LIMIT" and not (entry < prezzo_corrente):
        return {**out, "esito": "SIM_RIFIUTO", "motivo": "BUY_LIMIT richiede entry sotto prezzo corrente"}
    if tipo == "SELL_LIMIT" and not (entry > prezzo_corrente):
        return {**out, "esito": "SIM_RIFIUTO", "motivo": "SELL_LIMIT richiede entry sopra prezzo corrente"}
    if tipo == "BUY_STOP" and not (entry > prezzo_corrente):
        return {**out, "esito": "SIM_RIFIUTO", "motivo": "BUY_STOP richiede entry sopra prezzo corrente"}
    if tipo == "SELL_STOP" and not (entry < prezzo_corrente):
        return {**out, "esito": "SIM_RIFIUTO", "motivo": "SELL_STOP richiede entry sotto prezzo corrente"}
    rr = _rr(entry, sl, tp, direzione_buy)
    if rr is None:
        return {**out, "esito": "SIM_RIFIUTO", "motivo": "SL/entry non valido"}
    if direzione_buy and not (sl < entry < tp):
        return {**out, "esito": "SIM_RIFIUTO", "motivo": "livelli incoerenti per BUY"}
    if (not direzione_buy) and not (tp < entry < sl):
        return {**out, "esito": "SIM_RIFIUTO", "motivo": "livelli incoerenti per SELL"}
    return {**out, "esito": "SIM_OK", "rr": round(rr, 4), "motivo": "simulazione ok (nessun ordine inviato)"}
