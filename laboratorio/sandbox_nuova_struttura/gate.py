# -*- coding: utf-8 -*-
"""
Gate minimale (funzioni pure) per la sandbox.

Nessun accesso a file o rete. Tutte le funzioni sono pensate per essere testate
con input/output deterministici.
"""

from __future__ import annotations

from typing import Optional, Tuple


def calcola_rr(entry: float, sl: float, tp: float, direzione: str) -> float:
    """
    Calcola il rapporto rischio/rendimento (R/R) per un'operazione.

    Parametri
    ---------
    entry:
        Prezzo di ingresso.
    sl:
        Prezzo dello stop loss.
    tp:
        Prezzo del take profit.
    direzione:
        "long" oppure "short" (case-insensitive).

    Ritorna
    -------
    float
        Valore di R/R (ricompensa / rischio).

    Eccezioni
    ---------
    ValueError
        Se direzione non valida, rischi o ricompense non positivi, o divisione non definita.
    """
    dir_norm = (direzione or "").strip().lower()
    if dir_norm not in ("long", "short"):
        raise ValueError("Direzione non valida: usare 'long' o 'short'.")

    if dir_norm == "long":
        rischio = entry - sl
        ricompensa = tp - entry
    else:  # short
        rischio = sl - entry
        ricompensa = entry - tp

    if rischio <= 0:
        raise ValueError(
            "Rischio non valido: la distanza entry-stop deve essere positiva per la direzione indicata."
        )
    if ricompensa <= 0:
        raise ValueError(
            "Ricompensa non valida: la distanza entry-take profit deve essere positiva per la direzione indicata."
        )

    return ricompensa / rischio


def valida_gate(
    entry: float,
    sl: float,
    tp: float,
    direzione: str,
    rr_minimo: float = 1.2,
    distanza_minima_placeholder: Optional[float] = None,
) -> Tuple[bool, str]:
    """
    Verifica le condizioni minime di ingresso (gate) in modo puramente logico.

    Controlli effettuati:
    - R/R calcolato >= rr_minimo (configurabile, default 1.2).
    - Se distanza_minima_placeholder è impostato (numero > 0), verifica che sia
      rispettata una distanza minima "placeholder" da calibrare: qui si applica
      come distanza minima assoluta tra entry e sl (|entry-sl|). È un segnaposto
      volutamente semplice fino alla calibrazione con dati/ponte.

    Parametri
    ---------
    entry, sl, tp:
        Prezzi dell'operazione.
    direzione:
        "long" o "short".
    rr_minimo:
        Soglia minima di R/R (es. 1.2). Deve essere > 0.
    distanza_minima_placeholder:
        Se fornito, distanza minima assoluta richiesta tra entry e sl. None = non applicato.

    Ritorna
    -------
    (ok, motivo)
        ok True se tutti i controlli passano, altrimenti False con motivo in italiano.
    """
    if rr_minimo <= 0:
        return (False, "Configurazione non valida: rr_minimo deve essere maggiore di zero.")

    if distanza_minima_placeholder is not None:
        if distanza_minima_placeholder <= 0:
            return (
                False,
                "Configurazione non valida: distanza_minima_placeholder deve essere maggiore di zero.",
            )
        distanza_sl = abs(entry - sl)
        if distanza_sl < distanza_minima_placeholder:
            return (
                False,
                (
                    "Distanza entry-stop inferiore al minimo placeholder: "
                    f"{distanza_sl} < {distanza_minima_placeholder} (da calibrare)."
                ),
            )

    try:
        rr = calcola_rr(entry=entry, sl=sl, tp=tp, direzione=direzione)
    except ValueError as exc:
        return (False, f"R/R non calcolabile: {exc}")

    if rr < rr_minimo:
        return (
            False,
            f"RR inferiore alla soglia minima: R/R={rr:.4f} < {rr_minimo:.4f}.",
        )

    return (True, f"Gate superato: R/R={rr:.4f} >= {rr_minimo:.4f}.")
