# -*- coding: utf-8 -*-
"""
Normalizzazione e validazione timeframe (funzioni pure).

In futuro i timeframe arriveranno dal ponte MT5 (fonte affidabile): qui si lavora
solo su stringhe/parametri, senza I/O.
"""

from __future__ import annotations

from typing import Tuple

# Insieme di timeframe ammessi nella sandbox (estendibile in futuro).
TIMEFRAME_AMMESSI = ("M1", "M5", "M15", "M30", "H1", "H4", "D1", "W1", "MN1")


def normalizza_timeframe(tf: str) -> str:
    """
    Normalizza un timeframe in forma canonica (es. "m5" -> "M5").

    Regole semplici:
    - rimuove spazi iniziali/finali;
    - converte in maiuscolo;
    - mantiene i suffissi alfanumerici tipici (M, H, D, W, MN).

    Parametri
    ---------
    tf:
        Timeframe in ingresso (es. "m15", "H1").

    Ritorna
    -------
    str
        Timeframe normalizzato.

    Eccezioni
    ---------
    ValueError
        Se il valore è vuoto o non è una stringa utilizzabile.
    """
    if tf is None:
        raise ValueError("Timeframe mancante: fornire una stringa non vuota.")
    testo = str(tf).strip().upper()
    if not testo:
        raise ValueError("Timeframe vuoto: fornire un valore come M1, M5, H1, D1.")
    return testo


def valida_timeframe(tf: str, ammessi: Tuple[str, ...] = TIMEFRAME_AMMESSI) -> Tuple[bool, str]:
    """
    Valida un timeframe normalizzato rispetto a un insieme di valori ammessi.

    Parametri
    ---------
    tf:
        Timeframe in ingresso (verrà normalizzato internamente).
    ammessi:
        Tupla di timeframe consentiti (default: TIMEFRAME_AMMESSI).

    Ritorna
    -------
    (ok, motivo)
        ok True se il timeframe è ammesso, altrimenti False con motivo in italiano.
    """
    try:
        tf_norm = normalizza_timeframe(tf)
    except ValueError as exc:
        return (False, f"Timeframe non valido: {exc}")

    if tf_norm in ammessi:
        return (True, f"Timeframe ok: {tf_norm}.")

    elencati = ", ".join(ammessi)
    return (
        False,
        f"Timeframe non riconosciuto: '{tf_norm}'. Valori ammessi: {elencati}.",
    )
