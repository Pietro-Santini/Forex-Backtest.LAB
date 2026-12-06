"""Test comportamentale: il motore comune accetta H4 (e D1) e aggrega bene.

Misura il comportamento (barre/uscite), non il testo del sorgente.
"""
from __future__ import annotations

import numpy as np

from motore_comune_backtest import _minuti, aggrega_da_m1, backtest, prepara_serie


def _m1_sintetiche(n: int, start: int = 1704067200) -> dict[str, np.ndarray]:
    # Serie M1 sintetica deterministica: un prezzo che sale di 0.1 a candela.
    t = np.asarray([start + 60 * i for i in range(n)], dtype=np.int64)
    o = 1000.0 + np.arange(n, dtype=np.float64) * 0.1
    c = o + 0.05
    h = c + 0.02
    l = o - 0.02
    return {"t": t, "o": o, "h": h, "l": l, "c": c}


def test_minuti_accetta_h4_e_d1():
    assert _minuti("H4") == 240
    assert _minuti("D1") == 1440
    assert _minuti("h4") == 240
    assert _minuti(240) == 240
    assert _minuti(1440) == 1440
    # TF esistenti non regrediscono
    assert _minuti("M1") == 1
    assert _minuti("M15") == 15
    assert _minuti("H1") == 60


def test_aggrega_m1_a_h4_barre_coerenti():
    m1 = _m1_sintetiche(480)  # 8 ore = 2 barre H4
    h4 = aggrega_da_m1(m1, 240)

    assert len(h4["t"]) == 2
    # Timestamp: inizio bucket UTC (multipli di 4 ore)
    assert int(h4["t"][0]) == 1704067200
    assert int(h4["t"][1]) == 1704067200 + 240 * 60

    # Prima barra H4 = M1 [0..239], seconda = [240..479]
    np.testing.assert_allclose(h4["o"][0], m1["o"][0])
    np.testing.assert_allclose(h4["c"][0], m1["c"][239])
    np.testing.assert_allclose(h4["h"][0], np.max(m1["h"][:240]))
    np.testing.assert_allclose(h4["l"][0], np.min(m1["l"][:240]))

    np.testing.assert_allclose(h4["o"][1], m1["o"][240])
    np.testing.assert_allclose(h4["c"][1], m1["c"][479])
    np.testing.assert_allclose(h4["h"][1], np.max(m1["h"][240:480]))
    np.testing.assert_allclose(h4["l"][1], np.min(m1["l"][240:480]))

    # Indici M1 coerenti
    assert list(h4["i0"]) == [0, 240]
    assert list(h4["i1"]) == [240, 480]

    # Nessuna candela inventata: le barre coprono esattamente le M1 date
    assert int(h4["i1"][-1] - h4["i0"][0]) == len(m1["t"])


def test_aggrega_m1_a_d1_barre_coerenti():
    # 2 giorni completi da mezzanotte UTC
    start = 1704067200  # 2024-01-01 00:00:00 UTC
    m1 = _m1_sintetiche(1440 * 2, start=start)
    d1 = aggrega_da_m1(m1, 1440)

    assert len(d1["t"]) == 2
    assert int(d1["t"][0]) == start
    assert int(d1["t"][1]) == start + 86400
    np.testing.assert_allclose(d1["o"][0], m1["o"][0])
    np.testing.assert_allclose(d1["c"][0], m1["c"][1439])
    np.testing.assert_allclose(d1["h"][0], np.max(m1["h"][:1440]))
    np.testing.assert_allclose(d1["l"][0], np.min(m1["l"][:1440]))
    np.testing.assert_allclose(d1["o"][1], m1["o"][1440])
    np.testing.assert_allclose(d1["c"][1], m1["c"][-1])
    assert list(d1["i0"]) == [0, 1440]
    assert list(d1["i1"]) == [1440, 2880]


def test_backtest_gira_su_h4_e_produce_uscite_coerenti():
    # 3 giorni di M1 (4320) => 18 barre H4. Strategia deterministica:
    # entra long alla prima barra H4 con stop sotto e target vicino.
    m1 = _m1_sintetiche(4320)

    def segnale_sempre_long(i, barre, contesto):
        if i == 1:  # seconda barra H4, dati chiusi disponibili
            prezzo = float(barre["c"][i])
            return {"dir": 1, "barra": i, "stop": prezzo - 1.0, "tp": prezzo + 2.0}
        return None

    ris = backtest(m1, "H4", segnale_sempre_long, {"rr": 2.0}, modalita="replay", nome="t-h4")
    m = ris.metriche
    assert m["timeframe"] == "H4"
    assert m["candele_tf"] == 18
    assert m["candele_m1"] == 4320
    assert m["trade_totali"] == 1
    trade = ris.trades[0]
    assert trade["dir"] == 1
    assert trade["tf"] == "H4"
    assert trade["uscita"] in ("obiettivo", "stop", "fine_dati", "timeout", "challenge")
    # Il trade è stato valutato sulle M1 (non su barre H4 inventate): gli indici M1 esistono.
    assert 0 <= trade["indice_m1_apertura"] < 4320
    assert 0 <= trade["indice_m1_chiusura"] < 4320
    assert trade["indice_m1_chiusura"] >= trade["indice_m1_apertura"]
    # Coerenza prezzo: per un long, obiettivo sopra ingresso, stop sotto.
    assert trade["tp"] > trade["prezzo"]
    assert trade["stop_iniziale"] < trade["prezzo"]


if __name__ == "__main__":
    test_minuti_accetta_h4_e_d1()
    test_aggrega_m1_a_h4_barre_coerenti()
    test_aggrega_m1_a_d1_barre_coerenti()
    test_backtest_gira_su_h4_e_produce_uscite_coerenti()
    print("OK - motore_comune_tf_test")
