# -*- coding: utf-8 -*-
"""
Calcolo costi stimati e PnL netto (funzioni pure).

Unità: tutte le grandezze monetarie sono nella stessa valuta dichiarata dal
chiamante (es. EUR). Il modulo non converte valute.
"""

from __future__ import annotations

from typing import Optional, Tuple


def calcola_costi_totali_stimati(
    commissione_per_lotto_per_lato: float = 0.0,
    numero_lotti: float = 0.0,
    lati: int = 2,
    swap: float = 0.0,
    altri_costi: float = 0.0,
) -> float:
    """
    Calcola i costi totali stimati di un'operazione.

    Formula (semplice, trasparente):
        costi = (commissione_per_lotto_per_lato * numero_lotti * lati) + swap + altri_costi

    Parametri
    ---------
    commissione_per_lotto_per_lato:
        Costo commissione per 1 lotto per ogni lato (es. 1.5 EUR). Default 0.
    numero_lotti:
        Numero di lotti (può essere frazionario, es. 0.01). Default 0.
    lati:
        Numero di lati conteggiati (di solito 2 = ingresso + uscita). Default 2.
    swap:
        Costo swap (o credito, se negativo) espresso nella stessa valuta. Default 0.
    altri_costi:
        Altri costi stimati (spread extra, commissioni fisse aggiuntive, ecc.). Default 0.

    Ritorna
    -------
    float
        Costi totali stimati (può essere negativo solo se swap/altri sono crediti forti,
        ma in genere ci si aspetta >= 0; non forziamo il vincolo qui).

    Eccezioni
    ---------
    ValueError
        Se valori numerici non validi (es. numero_lotti negativo, lati < 1).
    """
    if numero_lotti < 0:
        raise ValueError("numero_lotti non può essere negativo.")
    if lati < 1:
        raise ValueError("lati deve essere almeno 1 (almeno un lato).")
    if commissione_per_lotto_per_lato < 0:
        raise ValueError("commissione_per_lotto_per_lato non può essere negativa.")

    costi_commissioni = commissione_per_lotto_per_lato * numero_lotti * float(lati)
    totale = costi_commissioni + float(swap) + float(altri_costi)
    return float(totale)


def costo_roundtrip_commissione_eur(commissione_eur_per_lotto_per_lato: float, lotti: float) -> float:
    """
    Calcola la commissione di roundtrip (entrata + uscita) in EUR.

    Parametri
    ---------
    commissione_eur_per_lotto_per_lato:
        Commissione in EUR per 1 lotto per ogni lato (ingresso o uscita).
    lotti:
        Numero di lotti (può essere frazionario, es. 0.01).

    Ritorna
    -------
    float
        Commissione totale roundtrip = commissione_eur_per_lotto_per_lato * lotti * 2.

    Eccezioni
    ---------
    ValueError
        Se lotti negativi o commissione negativa.
    """
    if lotti < 0:
        raise ValueError("lotti non può essere negativo.")
    if commissione_eur_per_lotto_per_lato < 0:
        raise ValueError("commissione_eur_per_lotto_per_lato non può essere negativa.")
    return float(commissione_eur_per_lotto_per_lato) * float(lotti) * 2.0


def calcola_costi_trade_eur(
    commissione_eur_per_lotto_per_lato: float,
    lotti: float,
    swap_eur: float = 0.0,
    altri_eur: float = 0.0,
) -> float:
    """
    Calcola i costi totali di un trade in EUR (commissioni roundtrip + swap + altri).

    Parametri
    ---------
    commissione_eur_per_lotto_per_lato:
        Commissione in EUR per 1 lotto per ogni lato.
    lotti:
        Numero di lotti.
    swap_eur:
        Swap in EUR (può essere negativo se accredito). Default 0.
    altri_eur:
        Altri costi in EUR (es. spread extra già convertito). Default 0.

    Ritorna
    -------
    float
        Totale costi in EUR.
    """
    commissioni_rt = costo_roundtrip_commissione_eur(commissione_eur_per_lotto_per_lato, lotti)
    return float(commissioni_rt) + float(swap_eur) + float(altri_eur)


def calcola_pnl_netto(pnl_lordo: float, costi_totali_stimati: float) -> float:
    """
    Calcola il PnL netto sottraendo i costi totali stimati dal PnL lordo.

    Parametri
    ---------
    pnl_lordo:
        Profitto/perdita lordo (stessa valuta dei costi).
    costi_totali_stimati:
        Costi totali stimati (valore >= 0 nella maggior parte dei casi).

    Ritorna
    -------
    float
        pnl_netto = pnl_lordo - costi_totali_stimati
    """
    return float(pnl_lordo) - float(costi_totali_stimati)


def pnl_netto_trade(pnl_lordo_eur: float, costi_eur: float) -> float:
    """
    Calcola il PnL netto del trade in EUR: pnl_lordo_eur meno costi_eur.

    Parametri
    ---------
    pnl_lordo_eur:
        PnL lordo in EUR.
    costi_eur:
        Costi totali in EUR (es. da calcola_costi_trade_eur).

    Ritorna
    -------
    float
        PnL netto in EUR.
    """
    return float(pnl_lordo_eur) - float(costi_eur)


def riepilogo_costi_e_pnl(
    pnl_lordo: float,
    commissione_per_lotto_per_lato: float = 0.0,
    numero_lotti: float = 0.0,
    lati: int = 2,
    swap: float = 0.0,
    altri_costi: float = 0.0,
) -> Tuple[float, float]:
    """
    Calcolo di comodo: ritorna (costi_totali_stimati, pnl_netto).

    Utile per test e per script rapidi.
    """
    costi = calcola_costi_totali_stimati(
        commissione_per_lotto_per_lato=commissione_per_lotto_per_lato,
        numero_lotti=numero_lotti,
        lati=lati,
        swap=swap,
        altri_costi=altri_costi,
    )
    pnl_netto = calcola_pnl_netto(pnl_lordo=pnl_lordo, costi_totali_stimati=costi)
    return (costi, pnl_netto)
