from __future__ import annotations

import os
from typing import Optional

# Convenzione pip STANDARD del progetto (P0-2, decisione MSG-0342 / misura 2026-12-11).
# Usata per convertire distanza prezzo -> pip in modo coerente. Se un broker usa una
# convenzione diversa, va adattata QUI (un solo posto), non sparsa nel codice.
PIP_SIZE: dict[str, float] = {
    # FX
    "EURUSD": 0.0001,
    "GBPUSD": 0.0001,
    "USDJPY": 0.01,
    "AUDUSD": 0.0001,
    "USDCAD": 0.0001,
    "USDCHF": 0.0001,
    "NZDUSD": 0.0001,
    # Metals
    "XAUUSD": 0.1,
    "XAGUSD": 0.01,
    # Indices (convenzione generica: 1 punto = 1 pip)
    "US500": 1.0,
    "NAS100": 1.0,
    "US30": 1.0,
    "DE30": 1.0,
}

# Soglie minime per classe (p10 misurato, arrotondato) - decisione MSG-0342.
# FX p10=6.42 -> 6 pip; METALS p10=11.35 -> 11 pip.
SOGLIA_MIN_PIP_PER_CLASSE: dict[str, float] = {
    "FX": 6.0,
    "METALS": 11.0,
    "INDICES": 10.0,  # default prudente (nessun campione RAW); override consigliato
    "ALTRO": 6.0,
}

# Mappa simbolo -> classe.
CLASSE_PER_ASSET: dict[str, str] = {
    "EURUSD": "FX", "GBPUSD": "FX", "USDJPY": "FX", "AUDUSD": "FX", "USDCAD": "FX", "USDCHF": "FX", "NZDUSD": "FX",
    "XAUUSD": "METALS", "XAGUSD": "METALS",
    "US500": "INDICES", "NAS100": "INDICES", "US30": "INDICES", "DE30": "INDICES",
}


def _norm(symbol: str) -> str:
    return str(symbol or "").upper().strip()


def classe_asset(symbol: str) -> str:
    s = _norm(symbol)
    if s in CLASSE_PER_ASSET:
        return CLASSE_PER_ASSET[s]
    if "JPY" in s and len(s) == 6:
        return "FX"
    if s.startswith("XAU") or s.startswith("XAG"):
        return "METALS"
    if s.startswith("US") or s.startswith("NAS") or s.startswith("DE"):
        return "INDICES"
    if len(s) == 6:
        return "FX"
    return "ALTRO"


def pip_size(symbol: str) -> float:
    s = _norm(symbol)
    if s in PIP_SIZE:
        return PIP_SIZE[s]
    if "JPY" in s:
        return 0.01
    if s.startswith("XAU"):
        return 0.1
    if s.startswith("XAG"):
        return 0.01
    return 0.0001


def prezzo_a_pip(symbol: str, distanza_prezzo: float) -> float:
    ps = pip_size(symbol)
    if not isinstance(distanza_prezzo, (int, float)) or ps == 0:
        return 0.0
    return float(distanza_prezzo) / float(ps)


def _env_override(symbol: str) -> Optional[float]:
    s = _norm(symbol)
    chiave = f"FBL_MIN_STOP_PIP_{s}"
    raw = os.environ.get(chiave)
    if raw is None or str(raw).strip() == "":
        return None
    try:
        return float(str(raw).strip())
    except ValueError:
        return None


def soglia_minima_pip(symbol: str) -> float:
    """Soglia minima stop in pip per asset (override env per asset > classe > default)."""
    ov = _env_override(symbol)
    if isinstance(ov, (int, float)) and ov > 0:
        return float(ov)
    classe = classe_asset(symbol)
    return float(SOGLIA_MIN_PIP_PER_CLASSE.get(classe, SOGLIA_MIN_PIP_PER_CLASSE["ALTRO"]))


def valuta_distanza_stop(symbol: str, distanza_stop_pip: float) -> tuple[bool, str]:
    """Valuta la distanza stop (in pip) contro la soglia minima per classe/asset.

    Ritorna (ok, motivo). Casi limite: esattamente al minimo = OK.
    """
    soglia = soglia_minima_pip(symbol)
    if not isinstance(distanza_stop_pip, (int, float)):
        return False, f"distanza stop non valida per {_norm(symbol)}"
    if float(distanza_stop_pip) < soglia:
        return False, (
            f"distanza stop {float(distanza_stop_pip):.2f} pip sotto minimo {soglia:.2f} pip "
            f"per {_norm(symbol)} (classe {classe_asset(symbol)})"
        )
    return True, (
        f"distanza stop {float(distanza_stop_pip):.2f} pip >= minimo {soglia:.2f} pip "
        f"per {_norm(symbol)} (classe {classe_asset(symbol)})"
    )
