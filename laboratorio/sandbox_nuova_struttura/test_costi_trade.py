# -*- coding: utf-8 -*-
"""
Test comportamentali per le nuove funzioni costi in costi.py (solo libreria standard).

Esecuzione (dalla cartella laboratorio/sandbox_nuova_struttura):
  python test_costi_trade.py
oppure:
  pytest -q test_costi_trade.py
"""
from __future__ import annotations

import sys
import traceback

from costi import (
    costo_roundtrip_commissione_eur,
    calcola_costi_trade_eur,
    pnl_netto_trade,
)


def test_costo_roundtrip_commissione_eur_caso_noto() -> None:
    # 1.5 EUR per lotto per lato, 2 lotti => 1.5 * 2 * 2 = 6.0 EUR
    totale = costo_roundtrip_commissione_eur(
        commissione_eur_per_lotto_per_lato=1.5, lotti=2.0
    )
    assert abs(totale - 6.0) < 1e-9, f"Atteso 6.0, ottenuto {totale}"


def test_calcola_costi_trade_eur_caso_noto() -> None:
    # commissione 1.5 EUR/lotto/lato, 2 lotti => roundtrip 6.0; swap 1.5; altri 0.5 => totale 8.0
    totale = calcola_costi_trade_eur(
        commissione_eur_per_lotto_per_lato=1.5,
        lotti=2.0,
        swap_eur=1.5,
        altri_eur=0.5,
    )
    assert abs(totale - 8.0) < 1e-9, f"Atteso 8.0, ottenuto {totale}"


def test_pnl_netto_trade_caso_noto() -> None:
    # pnl lordo 100 EUR, costi 8 EUR => netto 92 EUR
    netto = pnl_netto_trade(pnl_lordo_eur=100.0, costi_eur=8.0)
    assert abs(netto - 92.0) < 1e-9, f"Atteso 92.0, ottenuto {netto}"


def test_costo_roundtrip_commissione_eur_lotti_negativi_blocca() -> None:
    try:
        costo_roundtrip_commissione_eur(commissione_eur_per_lotto_per_lato=1.5, lotti=-0.1)
        raise AssertionError("Doveva sollevare ValueError per lotti negativi.")
    except ValueError:
        pass


def esegui_tutti_i_test() -> int:
    test_fn = [
        test_costo_roundtrip_commissione_eur_caso_noto,
        test_calcola_costi_trade_eur_caso_noto,
        test_pnl_netto_trade_caso_noto,
        test_costo_roundtrip_commissione_eur_lotti_negativi_blocca,
    ]
    falliti = 0
    for fn in test_fn:
        try:
            fn()
            print(f"[OK] {fn.__name__}")
        except Exception as exc:  # noqa: BLE001
            falliti += 1
            print(f"[ERRORE] {fn.__name__}: {exc}")
            traceback.print_exc()
    print(f"\nTotale: {len(test_fn)} test, falliti: {falliti}")
    return 0 if falliti == 0 else 1


if __name__ == "__main__":
    sys.exit(esegui_tutti_i_test())
