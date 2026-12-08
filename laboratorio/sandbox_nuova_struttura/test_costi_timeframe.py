# -*- coding: utf-8 -*-
"""
Test comportamentali per costi.py e timeframe.py (solo libreria standard).

Esecuzione (dalla cartella laboratorio/sandbox_nuova_struttura):
  python test_costi_timeframe.py
oppure:
  pytest -q test_costi_timeframe.py
"""

from __future__ import annotations

import sys
import traceback

from costi import (
    calcola_costi_totali_stimati,
    calcola_pnl_netto,
    riepilogo_costi_e_pnl,
)
from timeframe import normalizza_timeframe, valida_timeframe


def test_costi_caso_noto_roundtrip_swap() -> None:
    """
    Caso noto: 2 lotti, commissione 3 EUR/lotto roundtrip, swap 1.5 EUR.
    Interpretazione: commissione_per_lotto_per_lato = 1.5 EUR, lati = 2 => 1.5*2*2 = 6 EUR.
    swap = 1.5 EUR => totale 7.5 EUR.
    pnl_lordo = 100 EUR => pnl_netto = 92.5 EUR.
    """
    costi = calcola_costi_totali_stimati(
        commissione_per_lotto_per_lato=1.5,
        numero_lotti=2.0,
        lati=2,
        swap=1.5,
        altri_costi=0.0,
    )
    assert abs(costi - 7.5) < 1e-9, f"Atteso costi 7.5, ottenuto {costi}"

    pnl_netto = calcola_pnl_netto(pnl_lordo=100.0, costi_totali_stimati=costi)
    assert abs(pnl_netto - 92.5) < 1e-9, f"Atteso pnl_netto 92.5, ottenuto {pnl_netto}"


def test_costi_riepilogo_comodo() -> None:
    costi, pnl_netto = riepilogo_costi_e_pnl(
        pnl_lordo=50.0,
        commissione_per_lotto_per_lato=0.0,
        numero_lotti=1.0,
        lati=2,
        swap=0.0,
        altri_costi=0.0,
    )
    assert abs(costi - 0.0) < 1e-9
    assert abs(pnl_netto - 50.0) < 1e-9


def test_costi_numero_lotti_negativo_blocca() -> None:
    try:
        calcola_costi_totali_stimati(numero_lotti=-1.0)
        raise AssertionError("Doveva sollevare ValueError per numero_lotti negativo.")
    except ValueError:
        pass


def test_timeframe_normalizza_minuscolo_e_spazi() -> None:
    assert normalizza_timeframe(" m5 ") == "M5"
    assert normalizza_timeframe("h1") == "H1"
    assert normalizza_timeframe("d1") == "D1"


def test_timeframe_valida_ok_e_ko() -> None:
    ok, motivo = valida_timeframe("M15")
    assert ok is True, motivo
    assert "Timeframe ok" in motivo

    ok2, motivo2 = valida_timeframe("XX")
    assert ok2 is False, motivo2
    assert "non riconosciuto" in motivo2.lower() or "non riconosciuto" in motivo2


def esegui_tutti_i_test() -> int:
    test_fn = [
        test_costi_caso_noto_roundtrip_swap,
        test_costi_riepilogo_comodo,
        test_costi_numero_lotti_negativo_blocca,
        test_timeframe_normalizza_minuscolo_e_spazi,
        test_timeframe_valida_ok_e_ko,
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
