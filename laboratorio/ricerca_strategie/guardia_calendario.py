"""Guardia Calendario - Pattern 1: Mercoledì Nero (Blocco A, derivato da A1/A5).

Blocca ingressi nei giorni della settimana con performance storica negativa.
Basato su baseline RAW 816: Mercoledì UTC WR 21.3% PF 0.30 vs Lunedì WR 47.4% PF 0.87.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


GIORNI_BLOCCO_DEFAULT = {2}  # 0=Lunedì ... 6=Domenica; 2=Mercoledì


def valuta_calendario(
    *,
    timestamp_apertura: int | None = None,
    giorni_blocco: set[int] | None = None,
    ora_utc_riferimento: int | None = None,
) -> dict[str, Any]:
    """Valuta se il giorno corrente è in lista blocco.

    Args:
        timestamp_apertura: timestamp UTC apertura trade (se None usa ora_utc_riferimento)
        giorni_blocco: set di int 0-6 (0=Lunedì), default {2} = Mercoledì
        ora_utc_riferimento: timestamp UTC di riferimento (default now)

    Returns:
        dict con ok (bool), motivo (str), giorno_settimana (int), giorno_nome (str)
    """
    if timestamp_apertura is None:
        timestamp_apertura = ora_utc_riferimento or int(datetime.now(timezone.utc).timestamp())

    try:
        dt = datetime.fromtimestamp(int(timestamp_apertura), tz=timezone.utc)
    except Exception:
        return {"ok": False, "motivo": "timestamp non valido", "giorno_settimana": None, "giorno_nome": None}

    giorno = dt.weekday()  # 0=Lun ... 6=Dom
    giorni_nomi = ["Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"]
    giorni_blocco = giorni_blocco or GIORNI_BLOCCO_DEFAULT

    if giorno in giorni_blocco:
        return {
            "ok": False,
            "motivo": f"Giorno bloccato: {giorni_nomi[giorno]} (storico WR/PF negativo)",
            "giorno_settimana": giorno,
            "giorno_nome": giorni_nomi[giorno],
        }

    return {
        "ok": True,
        "motivo": f"Giorno OK: {giorni_nomi[giorno]}",
        "giorno_settimana": giorno,
        "giorno_nome": giorni_nomi[giorno],
    }


def calcola_statistiche_giorno(
    trades: list[dict],
    timestamp_field: str = "timeOpen",
) -> dict[int, dict]:
    """Calcola WR/PF per giorno della settimana da lista trade.

    Args:
        trades: lista dict con timestamp_field (epoch UTC) e profit
        timestamp_field: chiave per timestamp apertura

    Returns:
        dict giorno -> {N, WR, PF, profitto_totale}
    """
    from collections import defaultdict

    stats = defaultdict(lambda: {"N": 0, "win": 0, "loss": 0, "profitto": 0.0})

    for tr in trades:
        ts = tr.get(timestamp_field)
        profit = tr.get("profit", 0)
        if ts is None:
            continue
        try:
            giorno = datetime.fromtimestamp(int(ts), tz=timezone.utc).weekday()
        except Exception:
            continue
        s = stats[giorno]
        s["N"] += 1
        s["profitto"] += float(profit)
        if profit > 0:
            s["win"] += 1
        elif profit < 0:
            s["loss"] += 1

    out = {}
    for giorno, s in stats.items():
        n = s["N"]
        wr = 100.0 * s["win"] / n if n else 0.0
        pf = s["win"] / s["loss"] if s["loss"] > 0 else (float("inf") if s["win"] > 0 else 0.0)
        out[giorno] = {"N": n, "WR": round(wr, 2), "PF": round(pf, 2), "profitto": round(s["profitto"], 2)}

    return out
