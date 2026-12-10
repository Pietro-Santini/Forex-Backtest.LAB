"""Guardia A15: minimo dinamico stop (spread + commissioni + quota ATR).

Puro, nessun side effect. Non cablato nel live.
Obiettivo: bloccare stop troppo vicini rispetto a costo reale + rumore minimo.
"""
from __future__ import annotations

from typing import Any

try:
    from costi_uscita import distanza_pareggio_netto, atr_mediano
except Exception:
    from laboratorio.ricerca_strategie.costi_uscita import distanza_pareggio_netto, atr_mediano


def valuta_minimo_dinamico(
    *,
    asset: str,
    timeframe: str | None,
    distanza_stop_prezzo: float | None,
    spread_prezzo: float | None,
    cambi: float | dict | None = None,
    quota_atr: float = 0.10,
) -> dict[str, Any]:
    """Valuta se la distanza stop copre almeno spread + commissioni + quota ATR.

    - spread_prezzo: spread corrente in PREZZO (ask-bid), non in pip.
    - quota_atr: frazione di ATR mediano richiesta come margine anti-rumore.
    Ritorna dict con ok/motivo/componenti; fail-closed su dati mancanti.
    """
    if not isinstance(distanza_stop_prezzo, (int, float)) or distanza_stop_prezzo <= 0:
        return {"ok": False, "motivo": "distanza stop mancante/non positiva", "componenti": {}}
    if not isinstance(spread_prezzo, (int, float)) or spread_prezzo < 0:
        return {"ok": False, "motivo": "spread mancante/non valido", "componenti": {}}

    comm = distanza_pareggio_netto(asset, cambi)
    atr = atr_mediano(asset, timeframe)
    if comm is None:
        return {"ok": False, "motivo": f"commissione/asset non noto per {asset}", "componenti": {"spread": spread_prezzo}}
    if atr is None:
        return {"ok": False, "motivo": f"ATR non disponibile per {asset} {timeframe}", "componenti": {"spread": spread_prezzo, "commissioni": comm}}

    atr_quota = max(0.0, float(quota_atr)) * float(atr)
    minimo = float(spread_prezzo) + float(comm) + atr_quota
    componenti = {
        "spread_prezzo": float(spread_prezzo),
        "commissioni_prezzo": float(comm),
        "atr": float(atr),
        "quota_atr": float(quota_atr),
        "atr_quota_prezzo": atr_quota,
        "minimo_dinamico_prezzo": minimo,
        "distanza_stop_prezzo": float(distanza_stop_prezzo),
    }
    if float(distanza_stop_prezzo) + 1e-12 < minimo:
        return {"ok": False, "motivo": f"stop sotto minimo dinamico ({distanza_stop_prezzo:.5f} < {minimo:.5f} = spread+commissioni+quotaATR)", "componenti": componenti}
    return {"ok": True, "motivo": "stop sopra minimo dinamico", "componenti": componenti}
