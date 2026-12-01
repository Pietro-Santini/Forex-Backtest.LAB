"""Le opportunità live non escono con stop o target troppo vicini all'entrata.

Richiesta del proprietario (1 dicembre 2026, registro R56 e R49): «i valori devono essere precisi
e calcolati su una base che regge non a caso». Misurato prima della cura su
OPPORTUNITA_LIVE.json: 268 voci su 500 con rapporto rischio/rendimento da 0,000 a 0,1 - target a
due passi dall'entrata, posizioni chiuse in un tick.

Qui si misura il COMPORTAMENTO del rilevatore (`rileva`), con serie sintetiche e senza rete:
  - una formazione con livelli SOLIDI viene scritta;
  - la stessa formazione con stop o target a due passi dall'entrata NON viene scritta;
  - le soglie minime sono dichiarate (MIN_PIP, MIN_RR), non nascoste nel codice.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import monitor_live_opportunita as mon  # noqa: E402


def _serie(livello: float, ingresso: float, alto: float | None = None, barre: int = 12):
    """Serie M5 sintetica: l'ultima barra è in formazione, le precedenti chiuse.
    `alto` è il massimo delle barre chiuse (il "tetto" che limita il target della regola)."""
    if alto is None:
        alto = ingresso
    t0 = 1_800_000_000
    out = []
    for i in range(barre - 1):
        out.append({"t": t0 + i * 300, "o": ingresso, "h": alto,
                    "l": min(livello, ingresso), "c": ingresso, "in_formazione": False})
    out.append({"t": t0 + (barre - 1) * 300, "o": ingresso,
                "h": max(ingresso + 1, livello), "l": min(livello, ingresso),
                "c": ingresso, "in_formazione": True})
    return out


def test_formazione_con_livelli_solidi_viene_scritta():
    # Minimi uguali a 1998, corpo a 2000, massimi a 2004: stop e target lontani dall'entrata.
    serie = _serie(livello=1998.0, ingresso=2000.0, alto=2004.0)
    trovate = mon.rileva(serie, "M5", "XAUUSD", {}, "prova", mon.PIP_SIZE["XAUUSD"], [])
    nomi = [v["nome"] for v in trovate]
    assert "equal_lows" in nomi, "la formazione fatta bene deve comparire: " + str(nomi)
    voce = [v for v in trovate if v["nome"] == "equal_lows"][0]
    dist_stop = abs(voce["entry"] - voce["sl"])
    dist_target = abs(voce["tp"] - voce["entry"])
    assert dist_stop >= mon.MIN_PIP * mon.PIP_SIZE["XAUUSD"], dist_stop
    assert dist_target >= mon.MIN_PIP * mon.PIP_SIZE["XAUUSD"], dist_target
    assert dist_target / dist_stop >= mon.MIN_RR, dist_target / dist_stop


def test_stop_a_due_passi_dall_entrata_non_viene_scritta():
    serie = _serie(livello=1999.9, ingresso=2000.0, alto=2004.0)
    trovate = mon.rileva(serie, "M5", "XAUUSD", {}, "prova", mon.PIP_SIZE["XAUUSD"], [])
    nomi = [v["nome"] for v in trovate]
    assert "equal_lows" not in nomi, "con lo stop a due passi dall'entrata non si scrive: " + str(nomi)


def test_target_a_due_passi_dall_entrata_non_viene_scritta():
    # Stessa costruzione, ma con il livello lontano e l'ingresso ADDOSSO al secondo minimo:
    # qui si misura il target, costruendo la serie al contrario (massimi uguali alti).
    serie = _serie(livello=2000.1, ingresso=2000.0)
    trovate = mon.rileva(serie, "M5", "XAUUSD", {}, "prova", mon.PIP_SIZE["XAUUSD"], [])
    nomi = [v["nome"] for v in trovate]
    assert "equal_lows" not in nomi, "con il target a due passi dall'entrata non si scrive: " + str(nomi)


def test_le_soglie_minime_sono_dichiarate():
    assert mon.MIN_PIP >= 20, "la distanza minima in pip va dichiarata e non essere un caso"
    assert mon.MIN_RR >= 1.2, "il rapporto rischio/rendimento minimo va dichiarato (1,2 è la soglia del progetto)"


def test_serie_troppo_corta_non_inventa_niente():
    assert mon.rileva([], "M5", "XAUUSD", {}, "prova", mon.PIP_SIZE["XAUUSD"], []) == []