"""Guardia Size/Vol Normalizzato - Pattern 5 (Blocco A, derivato da A2/A15).

Valida che il position size sia in range storico sano per quell'asset/volatilità.
Basato su baseline RAW 816: lotti ≤p25 (0.02) WR 27% PF 0.53; lotti >p75 (0.13) PF 0.59.
Zona sana: 0.02-0.13 lotti. Size non normalizzato per ATR asset.
"""
from __future__ import annotations

from typing import Any


# Range lotti storicamente sani per asset (da validare per asset)
LOTTI_RANGE_DEFAULT = {
    "XAUUSD": (0.02, 0.13),
    "XAGUSD": (0.02, 0.10),
    "EURUSD": (0.01, 0.50),
    "GBPUSD": (0.01, 0.50),
    "USDJPY": (0.01, 0.50),
    "DEFAULT": (0.01, 0.50),
}


def valuta_size_asset(
    *,
    asset: str,
    lotti: float | None,
    atr_pip: float | None = None,
    sl_pip: float | None = None,
    pip_value: float | None = None,
) -> dict[str, Any]:
    """Valida se size è in range storico sano per asset.

    Args:
        asset: simbolo
        lotti: position size in lotti
        atr_pip: ATR in pip (opzionale, per validazione risk-based)
        sl_pip: distanza SL in pip (opzionale)
        pip_value: valore 1 pip in valuta conto (opzionale)

    Returns:
        dict con ok, motivo, range_usato, lotti
    """
    if not isinstance(lotti, (int, float)) or lotti <= 0:
        return {"ok": False, "motivo": "lotti mancanti/non positivi", "lotti": lotti}

    asset_up = asset.upper()
    range_asset = LOTTI_RANGE_DEFAULT.get(asset_up, LOTTI_RANGE_DEFAULT["DEFAULT"])
    min_lotti, max_lotti = range_asset

    if lotti < min_lotti:
        return {
            "ok": False,
            "motivo": f"Size {lotti:.4f} < minimo storico {min_lotti:.4f} per {asset} (WR/PF degradato sotto {min_lotti:.4f})",
            "lotti": lotti,
            "range_consigliato": [min_lotti, max_lotti],
            "zona": "sotto_minimo",
        }
    if lotti > max_lotti:
        return {
            "ok": False,
            "motivo": f"Size {lotti:.4f} > massimo storico {max_lotti:.4f} per {asset} (PF degradato sopra {max_lotti:.4f})",
            "lotti": lotti,
            "range_consigliato": [min_lotti, max_lotti],
            "zona": "sopra_massimo",
        }

    return {
        "ok": True,
        "motivo": f"Size {lotti:.4f} in range storico sano [{min_lotti:.4f}, {max_lotti:.4f}] per {asset}",
        "lotti": lotti,
        "range_consigliato": [min_lotti, max_lotti],
        "zona": "sana",
    }


def valuta_risk_based_size(
    *,
    asset: str,
    lotti: float | None,
    sl_pip: float | None,
    pip_value: float | None,
    equity: float | None,
    rischio_pct: float = 0.005,  # 0.5%
) -> dict[str, Any]:
    """Valida size basato su rischio valuta (equity * rischio_pct).

    Args:
        asset: simbolo
        lotti: position size
        sl_pip: distanza SL in pip
        pip_value: valore 1 pip in valuta conto
        equity: equity conto
        rischio_pct: % rischio per trade (default 0.5%)

    Returns:
        dict con ok, motivo, rischio_calcolato, rischio_target
    """
    if not all(isinstance(x, (int, float)) and x > 0 for x in [lotti, sl_pip, pip_value, equity]):
        return {"ok": False, "motivo": "parametri mancanti/non validi per risk-based size"}

    rischio_target = equity * rischio_pct
    rischio_calcolato = lotti * sl_pip * pip_value

    # Tolleranza ±20% sul rischio target
    if rischio_calcolato > rischio_target * 1.2:
        return {
            "ok": False,
            "motivo": f"Rischio {rischio_calcolato:.2f} > 120% target {rischio_target:.2f} (size eccessivo)",
            "rischio_calcolato": round(rischio_calcolato, 2),
            "rischio_target": round(rischio_target, 2),
            "ratio": round(rischio_calcolato / rischio_target, 3),
        }
    if rischio_calcolato < rischio_target * 0.5:
        return {
            "ok": False,
            "motivo": f"Rischio {rischio_calcolato:.2f} < 50% target {rischio_target:.2f} (size insufficiente)",
            "rischio_calcolato": round(rischio_calcolato, 2),
            "rischio_target": round(rischio_target, 2),
            "ratio": round(rischio_calcolato / rischio_target, 3),
        }

    return {
        "ok": True,
        "motivo": f"Rischio {rischio_calcolato:.2f} ≈ target {rischio_target:.2f} (ratio {rischio_calcolato/rischio_target:.2f})",
        "rischio_calcolato": round(rischio_calcolato, 2),
        "rischio_target": round(rischio_target, 2),
        "ratio": round(rischio_calcolato / rischio_target, 3),
    }


def calcola_lotto_ottimale(
    *,
    asset: str,
    equity: float,
    rischio_pct: float = 0.005,
    sl_pip: float,
    pip_value: float,
    atr_pip: float | None = None,
) -> dict[str, Any]:
    """Calcola lotto ottimale combinando rischio % e range storico asset.

    Args:
        asset: simbolo
        equity: equity conto
        rischio_pct: % rischio per trade
        sl_pip: distanza SL in pip
        pip_value: valore 1 pip
        atr_pip: ATR in pip (opzionale, per validazione SL/ATR)

    Returns:
        dict con lotto_ottimale, range_storico, risk_based, note
    """
    if not all(isinstance(x, (int, float)) and x > 0 for x in [equity, sl_pip, pip_value]):
        return {"ok": False, "motivo": "parametri base mancanti"}

    rischio_target = equity * rischio_pct
    lotto_risk = rischio_target / (sl_pip * pip_value)

    range_asset = LOTTI_RANGE_DEFAULT.get(asset.upper(), LOTTI_RANGE_DEFAULT["DEFAULT"])
    min_lotti, max_lotti = range_asset

    # Clamp al range storico
    lotto_clamped = max(min_lotti, min(max_lotti, lotto_risk))

    note = []
    if lotto_risk < min_lotti:
        note.append(f"risk-based {lotto_risk:.4f} < min storico {min_lotti:.4f} → clamp a {min_lotti:.4f}")
    elif lotto_risk > max_lotti:
        note.append(f"risk-based {lotto_risk:.4f} > max storico {max_lotti:.4f} → clamp a {max_lotti:.4f}")
    else:
        note.append(f"risk-based {lotto_risk:.4f} dentro range storico [{min_lotti:.4f}, {max_lotti:.4f}]")

    return {
        "ok": True,
        "lotto_ottimale": round(lotto_clamped, 4),
        "lotto_risk_based": round(lotto_risk, 4),
        "range_storico": [min_lotti, max_lotti],
        "note": "; ".join(note),
    }
