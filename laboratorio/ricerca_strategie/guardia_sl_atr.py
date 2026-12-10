"""Guardia SL/ATR Normalizzato - Pattern 2 (Blocco A, derivato da A2/A15).

Valida che la distanza SL sia in un range sano rispetto all'ATR corrente.
Sostituisce il filtro fisso 20 pip con ratio SL/ATR configurabile.
Basato su baseline RAW 816: 20 pip fissi = 0.1% ATR (BTCUSD) a 424% (USDJPY).
"""
from __future__ import annotations

from typing import Any

try:
    from costi_uscita import atr_mediano
except Exception:
    from laboratorio.ricerca_strategie.costi_uscita import atr_mediano


RATIO_MIN_DEFAULT = 0.15  # SL >= 0.15 * ATR
RATIO_MAX_DEFAULT = 0.50  # SL <= 0.50 * ATR


def valuta_sl_atr(
    *,
    asset: str,
    timeframe: str | None,
    distanza_stop_pip: float | None,
    atr_pip: float | None = None,
    ratio_min: float = RATIO_MIN_DEFAULT,
    ratio_max: float = RATIO_MAX_DEFAULT,
) -> dict[str, Any]:
    """Valida distanza SL rispetto ad ATR.

    Args:
        asset: simbolo (es. XAUUSD)
        timeframe: timeframe segnale (es. M15, H1)
        distanza_stop_pip: distanza entry-SL in pip
        atr_pip: ATR in pip (se None calcolato da costi_uscita.atr_mediano)
        ratio_min: minimo ratio SL/ATR (default 0.15)
        ratio_max: massimo ratio SL/ATR (default 0.50)

    Returns:
        dict con ok, motivo, ratio_effettivo, atr_pip, distanza_stop_pip
    """
    if not isinstance(distanza_stop_pip, (int, float)) or distanza_stop_pip <= 0:
        return {"ok": False, "motivo": "distanza stop mancante/non positiva", "ratio_effettivo": None}

    if atr_pip is None:
        atr_prezzo = atr_mediano(asset, timeframe)
        if atr_prezzo is None:
            return {"ok": False, "motivo": f"ATR non disponibile per {asset} {timeframe}", "ratio_effettivo": None}
        # Conversione prezzo -> pip dipende da asset, qui approssimazione
        # Per implementazione corretta servirebbe pip_value per asset
        return {"ok": False, "motivo": "atr_pip richiesto (conversione prezzo->pip per asset non banale)", "ratio_effettivo": None}

    if not isinstance(atr_pip, (int, float)) or atr_pip <= 0:
        return {"ok": False, "motivo": "ATR pip non valido", "ratio_effettivo": None}

    ratio = float(distanza_stop_pip) / float(atr_pip)
    ratio_min_f = max(0.0, float(ratio_min))
    ratio_max_f = max(ratio_min_f, float(ratio_max))

    if ratio < ratio_min_f:
        return {
            "ok": False,
            "motivo": f"SL/ATR ratio {ratio:.3f} < minimo {ratio_min_f:.3f} (stop troppo stretto vs volatilità)",
            "ratio_effettivo": round(ratio, 3),
            "atr_pip": round(atr_pip, 1),
            "distanza_stop_pip": round(distanza_stop_pip, 1),
        }
    if ratio > ratio_max_f:
        return {
            "ok": False,
            "motivo": f"SL/ATR ratio {ratio:.3f} > massimo {ratio_max_f:.3f} (stop troppo largo vs volatilità)",
            "ratio_effettivo": round(ratio, 3),
            "atr_pip": round(atr_pip, 1),
            "distanza_stop_pip": round(distanza_stop_pip, 1),
        }

    return {
        "ok": True,
        "motivo": f"SL/ATR ratio {ratio:.3f} in range [{ratio_min_f:.2f}, {ratio_max_f:.2f}]",
        "ratio_effettivo": round(ratio, 3),
        "atr_pip": round(atr_pip, 1),
        "distanza_stop_pip": round(distanza_stop_pip, 1),
    }


def calcola_sl_dinamico_da_atr(
    *,
    asset: str,
    timeframe: str | None,
    direzione: str,
    prezzo_apertura: float,
    atr_pip: float,
    ratio_target: float = 0.25,
    pip_value: float | None = None,
) -> float | None:
    """Calcola prezzo SL basato su ratio ATR target.

    Args:
        asset: simbolo
        timeframe: timeframe per ATR
        direzione: "buy" o "sell"
        prezzo_apertura: prezzo entry
        atr_pip: ATR in pip
        ratio_target: ratio SL/ATR target (default 0.25)
        pip_value: valore 1 pip in prezzo (se None approssimazione)

    Returns:
        Prezzo SL calcolato o None se errore
    """
    if not isinstance(atr_pip, (int, float)) or atr_pip <= 0:
        return None
    if not isinstance(prezzo_apertura, (int, float)):
        return None

    distanza_pip = float(ratio_target) * float(atr_pip)
    if pip_value is None:
        # Approssimazione generica: per XAUUSD 1 pip = 0.01, per EURUSD 0.0001
        # In produzione usare pip_value per asset da tabella
        if "JPY" in asset.upper():
            pip_value = 0.01
        elif "XAU" in asset.upper() or "XAG" in asset.upper():
            pip_value = 0.01
        else:
            pip_value = 0.0001

    distanza_prezzo = distanza_pip * pip_value
    if direzione.lower() == "buy":
        return round(prezzo_apertura - distanza_prezzo, 5)
    else:
        return round(prezzo_apertura + distanza_prezzo, 5)
