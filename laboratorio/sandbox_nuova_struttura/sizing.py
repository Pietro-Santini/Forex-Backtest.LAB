# -*- coding: utf-8 -*-
"""
Sizing minimo (funzioni pure) per la sandbox.

Nessun accesso a file o rete. Calcoli deterministici a partire dagli input.
"""

from __future__ import annotations

import math
from typing import Tuple, Union


def calcola_lotti_da_rischio(
    equity: float,
    distanza_prezzo: float,
    perdita_per_lotto_per_unita_distanza: float,
    rischio_percentuale: float = 0.5,
    lotto_minimo: float = 0.01,
    lotto_passo: float = 0.01,
) -> Tuple[bool, Union[float, str], str]:
    """
    Calcola la dimensione posizione (lotti) a rischio percentuale dell'equity.

    Modello (astratto, puro):
    - rischio_moneta = equity * (rischio_percentuale / 100)
    - perdita_per_lotto = distanza_prezzo * perdita_per_lotto_per_unita_distanza
      (quanto si perde in valuta conto per 1 lotto se il prezzo si muove di distanza_prezzo)
    - lotti_grezzi = rischio_moneta / perdita_per_lotto
    - lotti = floor(lotti_grezzi / lotto_passo) * lotto_passo

    Regole:
    - Se perdita_per_lotto <= 0 o input non validi => scarto con motivo.
    - Se lotti < lotto_minimo => scarto con motivo (nessun arrotondamento silenzioso a lotto_minimo).
    - Altrimenti ok con lotti arrotondati per difetto al lotto_passo.

    Parametri
    ---------
    equity:
        Capitale/equity di riferimento (stessa valuta del rischio monetario).
    distanza_prezzo:
        Distanza assoluta tra entry e SL in unità di prezzo (|entry-sl|).
    perdita_per_lotto_per_unita_distanza:
        Perdita (valuta conto) per 1 lotto per ogni 1.0 di distanza_prezzo.
    rischio_percentuale:
        Percentuale di equity da rischiare (default 0.5 = 0,5%).
    lotto_minimo:
        Lotto minimo consentito (es. 0.01).
    lotto_passo:
        Passo di incremento lotto (es. 0.01).

    Ritorna
    -------
    (ok, valore, motivo)
        ok True e valore = lotti (float) se ammesso.
        ok False e valore = "" (stringa vuota) con motivo in italiano se rifiutato.
    """
    if equity <= 0:
        return (False, "", "Equity non valida: deve essere maggiore di zero.")
    if rischio_percentuale <= 0:
        return (False, "", "Rischio percentuale non valido: deve essere maggiore di zero.")
    if distanza_prezzo <= 0:
        return (False, "", "Distanza prezzo non valida: deve essere maggiore di zero.")
    if perdita_per_lotto_per_unita_distanza <= 0:
        return (
            False,
            "",
            "Parametro non valido: perdita_per_lotto_per_unita_distanza deve essere maggiore di zero.",
        )
    if lotto_minimo <= 0:
        return (False, "", "Configurazione non valida: lotto_minimo deve essere maggiore di zero.")
    if lotto_passo <= 0:
        return (False, "", "Configurazione non valida: lotto_passo deve essere maggiore di zero.")

    rischio_moneta = equity * (rischio_percentuale / 100.0)
    perdita_per_lotto = distanza_prezzo * perdita_per_lotto_per_unita_distanza

    if perdita_per_lotto <= 0:
        return (False, "", "Perdita per lotto non valida: calcolo non ammissibile.")

    lotti_grezzi = rischio_moneta / perdita_per_lotto
    # Arrotonda per difetto al multiplo di lotto_passo
    passi = math.floor(lotti_grezzi / lotto_passo + 1e-12)
    lotti = passi * lotto_passo

    # Correzione numerica: evita 0.30000000000000004 ecc.
    lotti = round(lotti, 10)

    if lotti < lotto_minimo - 1e-12:
        return (
            False,
            "",
            (
                "Sotto lotto minimo: lotti calcolati "
                f"{lotti:.10g} < lotto_minimo {lotto_minimo:.10g} "
                "(nessun arrotondamento forzato al minimo)."
            ),
        )

    motivo = (
        f"Sizing ok: rischio {rischio_percentuale:.4g}% di equity {equity} => "
        f"{rischio_moneta:.6g} di valuta; lotti={lotti:.10g} (passo {lotto_passo:.10g})."
    )
    return (True, lotti, motivo)
