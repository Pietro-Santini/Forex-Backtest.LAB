# -*- coding: utf-8 -*-
"""
Test comportamentali per gate.py e sizing.py (solo libreria standard).

Esecuzione:
  python test_gate_sizing.py
"""

from __future__ import annotations

import sys
import traceback

from gate import calcola_rr, valida_gate
from sizing import calcola_lotti_da_rischio


def test_rr_ok_long() -> None:
    # long: entry=100, sl=99 (rischio 1), tp=102 (ricompensa 2) => RR 2.0
    rr = calcola_rr(entry=100.0, sl=99.0, tp=102.0, direzione="long")
    assert abs(rr - 2.0) < 1e-9, f"Atteso RR 2.0, ottenuto {rr}"


def test_rr_ok_short() -> None:
    # short: entry=100, sl=101 (rischio 1), tp=98 (ricompensa 2) => RR 2.0
    rr = calcola_rr(entry=100.0, sl=101.0, tp=98.0, direzione="short")
    assert abs(rr - 2.0) < 1e-9, f"Atteso RR 2.0, ottenuto {rr}"


def test_rr_non_valido_rischio_zero_o_negativo_long() -> None:
    # sl >= entry in long => rischio non positivo
    try:
        calcola_rr(entry=100.0, sl=100.0, tp=102.0, direzione="long")
        raise AssertionError("Doveva sollevare ValueError per rischio non valido (sl == entry).")
    except ValueError:
        pass


def test_gate_rr_ok_soglia_default() -> None:
    # RR 2.0 >= 1.2
    ok, motivo = valida_gate(entry=100.0, sl=99.0, tp=102.0, direzione="long")
    assert ok is True, f"Atteso ok True, motivo={motivo}"
    assert "Gate superato" in motivo, f"Motivo inatteso: {motivo}"


def test_gate_rr_sotto_soglia() -> None:
    # RR 1.0 < 1.2
    ok, motivo = valida_gate(entry=100.0, sl=99.0, tp=101.0, direzione="long", rr_minimo=1.2)
    assert ok is False, f"Atteso ok False, motivo={motivo}"
    assert "RR inferiore alla soglia minima" in motivo, f"Motivo inatteso: {motivo}"


def test_gate_distanza_minima_placeholder_blocca() -> None:
    # distanza |100-99.5| = 0.5, minimo placeholder 1.0 => blocca
    ok, motivo = valida_gate(
        entry=100.0,
        sl=99.5,
        tp=103.0,
        direzione="long",
        rr_minimo=1.2,
        distanza_minima_placeholder=1.0,
    )
    assert ok is False, f"Atteso ok False, motivo={motivo}"
    assert "Distanza entry-stop inferiore al minimo placeholder" in motivo, f"Motivo inatteso: {motivo}"


def test_gate_distanza_minima_placeholder_ok() -> None:
    ok, motivo = valida_gate(
        entry=100.0,
        sl=98.0,
        tp=105.0,
        direzione="long",
        rr_minimo=1.2,
        distanza_minima_placeholder=1.0,
    )
    assert ok is True, f"Atteso ok True, motivo={motivo}"


def test_sizing_caso_semplice_ok() -> None:
    # equity=10000, rischio 0.5% => 50 valuta
    # distanza_prezzo=10, perdita_per_lotto_per_unita_distanza=1 => perdita_per_lotto=10
    # lotti_grezzi=5 => 5.0 con passo 0.01, minimo 0.01
    ok, valore, motivo = calcola_lotti_da_rischio(
        equity=10000.0,
        distanza_prezzo=10.0,
        perdita_per_lotto_per_unita_distanza=1.0,
        rischio_percentuale=0.5,
        lotto_minimo=0.01,
        lotto_passo=0.01,
    )
    assert ok is True, f"Atteso ok True, motivo={motivo}"
    assert isinstance(valore, float), f"Atteso float, ottenuto {type(valore)}"
    assert abs(valore - 5.0) < 1e-9, f"Atteso 5.0 lotti, ottenuto {valore}"


def test_sizing_floor_al_passo() -> None:
    # rischio 50 su perdita_per_lotto=9 => 50/9=5.555... => floor a passo 0.01 => 5.55
    ok, valore, motivo = calcola_lotti_da_rischio(
        equity=10000.0,
        distanza_prezzo=9.0,
        perdita_per_lotto_per_unita_distanza=1.0,
        rischio_percentuale=0.5,  # 50
        lotto_minimo=0.01,
        lotto_passo=0.01,
    )
    assert ok is True, f"Atteso ok True, motivo={motivo}"
    assert abs(float(valore) - 5.55) < 1e-9, f"Atteso 5.55, ottenuto {valore}"


def test_sizing_sotto_minimo_scarto_con_motivo() -> None:
    # Rischio molto piccolo: equity=100, 0.5% => 0.5
    # distanza_prezzo=100, perdita_per_lotto_per_unita_distanza=1 => perdita_per_lotto=100
    # lotti_grezzi=0.005 => sotto minimo 0.01 => scarto
    ok, valore, motivo = calcola_lotti_da_rischio(
        equity=100.0,
        distanza_prezzo=100.0,
        perdita_per_lotto_per_unita_distanza=1.0,
        rischio_percentuale=0.5,
        lotto_minimo=0.01,
        lotto_passo=0.01,
    )
    assert ok is False, f"Atteso ok False, valore={valore}, motivo={motivo}"
    assert valore == "", f"Atteso valore vuoto in caso di scarto, ottenuto {valore!r}"
    assert "Sotto lotto minimo" in motivo, f"Motivo atteso contenente 'Sotto lotto minimo', ottenuto: {motivo}"


def esegui_tutti_i_test() -> int:
    test_fn = [
        test_rr_ok_long,
        test_rr_ok_short,
        test_rr_non_valido_rischio_zero_o_negativo_long,
        test_gate_rr_ok_soglia_default,
        test_gate_rr_sotto_soglia,
        test_gate_distanza_minima_placeholder_blocca,
        test_gate_distanza_minima_placeholder_ok,
        test_sizing_caso_semplice_ok,
        test_sizing_floor_al_passo,
        test_sizing_sotto_minimo_scarto_con_motivo,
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
