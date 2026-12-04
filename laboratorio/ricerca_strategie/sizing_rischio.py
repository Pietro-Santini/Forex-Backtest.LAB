"""Sizing unico per rischio percentuale (CAPITOLO 0A, 4 dicembre 2026).

Obiettivo: tutti i percorsi di apertura devono usare la stessa funzione per rispettare
il rischio percentuale dell'equity. Nessun fallback muto a 0.01 lotti.

Regole misurate:
- rischio_euro = equity * frazione_rischio
- lotti_grezzi = rischio_euro / (distanza_prezzo * valore_unita_per_lotto)
- lotti = floor(lotti_grezzi / passo_lotto) * passo_lotto
- se lotti < passo_lotto -> SCARTATO con motivo (mai 0.01 silenzioso)
- se lotti > lotto_max -> cappato a lotto_max con avvertenza
- rischio_effettivo_euro = lotti * distanza_prezzo * valore_unita_per_lotto
"""
from __future__ import annotations

import math
from typing import Any


def _num(x: Any) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(v):
        return None
    return v


def calcola_lotti_per_rischio(
    equity: Any,
    distanza_prezzo: Any,
    valore_unita_per_lotto: Any,
    *,
    frazione_rischio: float = 0.005,
    passo_lotto: float = 0.01,
    lotto_minimo: float | None = None,
    lotto_massimo: float | None = None,
) -> dict[str, Any]:
    """Calcola lotti da rischio percentuale. Non apre mai 0.01 muto sotto lotto minimo."""
    eq = _num(equity)
    dist = _num(distanza_prezzo)
    val = _num(valore_unita_per_lotto)
    passo = _num(passo_lotto)
    frac = _num(frazione_rischio)
    lotto_min = _num(lotto_minimo) if lotto_minimo is not None else passo
    lotto_max = _num(lotto_massimo)

    base = {
        "lotti": None,
        "rischio_euro_obiettivo": None,
        "rischio_euro_effettivo": None,
        "rischio_pct_effettivo": None,
        "scartato": True,
        "motivo": None,
        "avvertenze": [],
    }

    if eq is None or eq <= 0:
        base["motivo"] = "equity non valida per sizing"
        return base
    if dist is None or dist <= 0:
        base["motivo"] = "distanza stop non valida per sizing"
        return base
    if val is None or val <= 0:
        base["motivo"] = "valore unità per lotto non valido per sizing"
        return base
    if passo is None or passo <= 0:
        base["motivo"] = "passo lotto non valido"
        return base
    if frac is None or frac <= 0:
        base["motivo"] = "frazione rischio non valida"
        return base
    if lotto_min is None or lotto_min <= 0:
        lotto_min = passo

    rischio_euro = eq * frac
    lotti_grezzi = rischio_euro / (dist * val)
    lotti = math.floor(lotti_grezzi / passo + 1e-9) * passo
    lotti = round(lotti, 8)
    avvertenze: list[str] = []

    if lotto_max is not None and lotto_max > 0 and lotti > lotto_max:
        avvertenze.append(f"lotti {lotti} cappati al massimo {lotto_max}")
        lotti = round(math.floor(lotto_max / passo + 1e-9) * passo, 8)

    if lotti < lotto_min - 1e-12:
        return {
            **base,
            "rischio_euro_obiettivo": round(rischio_euro, 4),
            "motivo": (
                f"sizing sotto lotto minimo ({lotto_min}): lotti grezzi {lotti_grezzi:.6f} "
                f"con rischio obiettivo {rischio_euro:.2f} EUR; nessun ordine inviato"
            ),
            "avvertenze": avvertenze,
        }

    rischio_eff = lotti * dist * val
    return {
        "lotti": lotti,
        "rischio_euro_obiettivo": round(rischio_euro, 4),
        "rischio_euro_effettivo": round(rischio_eff, 4),
        "rischio_pct_effettivo": round((rischio_eff / eq) * 100, 6),
        "scartato": False,
        "motivo": None,
        "avvertenze": avvertenze,
    }
