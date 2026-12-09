# -*- coding: utf-8 -*-
"""Banco autocalibrazione MFE/MAE M1 (MSG-0119/0121/0123).

Casi obbligatori:
- finestra allineata
- finestra con scarto che dopo correzione si allinea
- finestra che non si allinea mai / non copre => non_calcolabile con scarto dichiarato, mai zero/numero
Casi MSG-0121 aggiunti:
- copre il trade ma non comincia esattamente dove chiesto => ACCETTATA (copertura c'e')
- allineata ma finisce prima della chiusura trade => RIFIUTATA (niente copertura)
- MFE cambierebbe se non filtrassi candele fuori vita => atteso valore filtrato
- MFE/MAE mai negativi
"""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))

from mfe_mae_m1 import autocalibra_finestra_candele, calcola_mfe_mae_m1, calcola_mfe_mae_autocalibrato, massimo_teorico_candele_vita_trade  # noqa: E402


def _csv(start_sec: int, n: int = 5, *, base: float = 100.0) -> str:
    # genera n candele M1 coerenti a partire da start_sec
    lines = ["date,open,high,low,close,volume"]
    for i in range(n):
        t = start_sec + i * 60
        from datetime import datetime, timezone
        dt = datetime.fromtimestamp(t, tz=timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        o = base + i
        h = o + 1
        l = o - 1
        c = o + 0.5
        v = 10 + i
        lines.append(f"{dt},{o},{h},{l},{c},{v}")
    return "\n".join(lines) + "\n"


def _csv_rows(rows):
    # rows: list of (time_sec, open, high, low, close)
    lines = ["date,open,high,low,close,volume"]
    from datetime import datetime, timezone
    for i, (t, o, h, l, c) in enumerate(rows):
        dt = datetime.fromtimestamp(t, tz=timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        lines.append(f"{dt},{o},{h},{l},{c},{10+i}")
    return "\n".join(lines) + "\n"


def test_finestra_allineata():
    da_ms = 1_700_000_000_000  # sec 1700000000
    a_ms = da_ms + 300_000
    calls = []

    def fetch(da, a):
        calls.append((da, a))
        return _csv(da // 1000, 5)

    res = autocalibra_finestra_candele(fetch, da_ms, a_ms, sorgente="test")
    assert res["stato_fetch"] == "ok"
    assert res["tentativi"] == 1
    assert res["scarto_sec_misurato"] == 0
    assert res["scarto_correzione_sec"] == 0
    assert len(res["candele"]) == 5
    assert calls == [(da_ms, a_ms)]


def test_finestra_scarto_poi_recuperata():
    # richiesta X ma sorgente risponde con X-3600 (scarto -3600), come difetto misurato
    richiesta_sec = 1_700_003_600
    da_ms = richiesta_sec * 1000
    a_ms = da_ms + 300_000
    calls = []

    def fetch(da, a):
        calls.append((da, a))
        # difetto: restituisce candele 3600s prima rispetto alla richiesta
        return _csv((da // 1000) - 3600, 5)

    res = autocalibra_finestra_candele(fetch, da_ms, a_ms, sorgente="test_scarto")
    assert res["stato_fetch"] == "ok"
    assert res["tentativi"] == 2
    assert res["scarto_sec_misurato"] == -3600
    assert res["scarto_correzione_sec"] == -3600
    # la seconda richiesta e' spostata in avanti di 3600s
    assert calls[0] == (da_ms, a_ms)
    assert calls[1] == (da_ms + 3_600_000, a_ms + 3_600_000)
    # candidato (retry) disponibile; copertura decide a valle
    assert len(res["candele"]) == 5


def test_finestra_non_si_allinea_mai_diagnostica():
    # anche se lo scarto resta, la calibrazione restituisce candidato + diagnostica;
    # la NON calcolabilità vera è decisa dalla COPERTURA nel calcolo.
    richiesta_sec = 1_700_003_600
    da_ms = richiesta_sec * 1000
    a_ms = da_ms + 300_000

    def fetch(da, a):
        return _csv(richiesta_sec - 7200, 5)  # sempre fisso e sbagliato

    res = autocalibra_finestra_candele(fetch, da_ms, a_ms, sorgente="test_ko")
    assert res["scarto_sec_misurato"] == -7200
    assert res["tentativi"] == 2
    # candidato presente ma con scarto residuo dichiarato
    assert res["scarto_sec_dopo_retry"] == -7200
    assert len(res["candele"]) == 5


def test_copertura_accetta_finestra_non_allineata_ma_coprente():
    # MSG-0121: finestra che copre il trade ma non comincia esattamente dove chiesto => ACCETTATA
    trade = {"side": "BUY", "timeOpen": 1_700_000_030, "timeClose": 1_700_000_210, "entry": 100.0}
    # candele partono a 1_700_000_000 (prima dell'apertura) e arrivano a 1_700_000_240 (coprono chiusura)
    candele = [
        {"time": 1_700_000_000, "high": 101, "low": 99, "open": 100, "close": 100},
        {"time": 1_700_000_060, "high": 102, "low": 99.5, "open": 100, "close": 101},
        {"time": 1_700_000_120, "high": 103, "low": 100, "open": 101, "close": 102},
        {"time": 1_700_000_180, "high": 104, "low": 100.5, "open": 102, "close": 103},
        {"time": 1_700_000_240, "high": 103.5, "low": 101, "open": 103, "close": 102},
    ]
    res = calcola_mfe_mae_m1(trade, candele, sorgente="test")
    assert res["stato"] == "calcolato"
    assert res["candele_n_filtrate_vita_trade"] == 4
    assert res["candele_n_totali_sorgente"] == 5


def test_copertura_rifiuta_finestra_allineata_ma_incompleta():
    # MSG-0121: allineata perfettamente ma finisce prima della chiusura => RIFIUTATA
    trade = {"side": "BUY", "timeOpen": 1_700_000_000, "timeClose": 1_700_000_300, "entry": 100.0}
    # candele iniziano esattamente all'apertura ma finiscono a 120s (non coprono chiusura 300)
    candele = [
        {"time": 1_700_000_000, "high": 101, "low": 99, "open": 100, "close": 100},
        {"time": 1_700_000_060, "high": 102, "low": 99.5, "open": 100, "close": 101},
        {"time": 1_700_000_120, "high": 103, "low": 100, "open": 101, "close": 102},
    ]
    res = calcola_mfe_mae_m1(trade, candele, sorgente="test")
    assert res["stato"] == "non_calcolabile"
    assert "copertura" in res["motivo"].lower()
    assert res["mfe"] is None
    assert res["mae"] is None


def test_mfe_mae_filtrati_solo_vita_trade():
    # MSG-0121: candela fuori vita (prima dell'apertura) gonfierebbe MFE; deve essere esclusa
    trade = {"side": "BUY", "timeOpen": 1_700_000_060, "timeClose": 1_700_000_180, "entry": 100.0}
    candele = [
        # PRIMA dell'apertura: high enorme che gonfierebbe MFE se incluso
        {"time": 1_700_000_000, "high": 999, "low": 50, "open": 100, "close": 100},
        # vita trade
        {"time": 1_700_000_060, "high": 103, "low": 99, "open": 100, "close": 101},
        {"time": 1_700_000_120, "high": 104, "low": 98, "open": 101, "close": 102},
        {"time": 1_700_000_180, "high": 102, "low": 99, "open": 102, "close": 101},
        # DOPO chiusura: low enorme che gonfierebbe MAE se incluso
        {"time": 1_700_000_300, "high": 200, "low": 1, "open": 101, "close": 101},
    ]
    res = calcola_mfe_mae_m1(trade, candele, sorgente="test")
    assert res["stato"] == "calcolato"
    # filtrate: 60,120 (180 inizia esattamente alla chiusura => esclusa per MSG-0126)
    assert res["candele_n_filtrate_vita_trade"] == 2
    assert res["candele_n_totali_sorgente"] == 5
    assert res["max_high_vita_trade"] == 104
    assert res["min_low_vita_trade"] == 98
    assert res["mfe"] == 4.0   # 104-100, NON 999-100
    assert res["mae"] == 2.0   # 100-98, NON 100-1
    assert res["mfe"] >= 0
    assert res["mae"] >= 0


def test_mfe_mae_mai_negativi():
    # anche se entry e' fuori range in modo strano, clamp a 0
    trade = {"side": "BUY", "timeOpen": 1000, "timeClose": 1120, "entry": 200.0}  # entry sopra max_high
    candele = [
        {"time": 960, "high": 101, "low": 99, "open": 100, "close": 100},
        {"time": 1020, "high": 102, "low": 98, "open": 100, "close": 100},
        {"time": 1080, "high": 103, "low": 97, "open": 100, "close": 100},
    ]
    res = calcola_mfe_mae_m1(trade, candele, sorgente="test")
    assert res["stato"] == "calcolato"
    assert res["mfe"] == 0.0  # max_high 103 - entry 200 => clamp 0
    assert res["mae"] == 103.0  # entry 200 - min_low 97
    assert res["mfe"] >= 0
    assert res["mae"] >= 0


def test_calcolo_autocalibrato_scarto_e_copertura():
    # trade BUY: entry 100, finestra 1700000000..1700000300
    trade = {"side": "BUY", "timeOpen": 1_700_000_000, "timeClose": 1_700_000_300, "entry": 100.0}
    calls = []

    def fetch(da, a):
        calls.append((da, a))
        # difetto reale: candele etichettate 3600s prima rispetto alla richiesta
        return _csv((da // 1000) - 3600, 120)  # abbastanza candele

    res = calcola_mfe_mae_autocalibrato(trade, fetch, sorgente="feed_test", utc_offset_seconds_applied=7200)
    assert res["stato"] == "calcolato"
    assert res["candele_n_filtrate_vita_trade"] > 0
    assert res["mfe"] is not None and res["mfe"] >= 0
    assert res["mae"] is not None and res["mae"] >= 0
    cal = res["calibrazione"]
    assert cal["scarto_sec_misurato"] == -3600
    assert cal["tentativi"] == 2
    assert cal["finestra_arrotondata_minuto"] is True
    # richiesta arrotondata al minuto
    assert cal["da_ms_richiesto"] % 60000 == 0
    assert cal["a_ms_richiesto"] % 60000 == 0


def test_calcolo_autocalibrato_non_copre():
    trade = {"side": "BUY", "timeOpen": 1_700_000_000, "timeClose": 1_700_000_300, "entry": 100.0}

    def fetch(da, a):
        # finestra fissa sbagliata: non copre il trade
        return _csv(trade["timeOpen"] - 7200 - 120, 10)

    res = calcola_mfe_mae_autocalibrato(trade, fetch, sorgente="feed_test", utc_offset_seconds_applied=7200)
    assert res["stato"] == "non_calcolabile"
    assert "copertura" in res["motivo"].lower() or "mancanti" in res["motivo"].lower()
    assert res["mfe"] is None
    assert res["mae"] is None
    assert res["calibrazione"]["scarto_sec_misurato"] is not None

def test_bordo_chiusura_esatta_sul_minuto_esclusa():
    # MSG-0126: trade apre 12:34:55 e chiude 12:35:00 esatte => candela che INIZIA a 12:35:00 e DOPO la chiusura.
    t_open = 1_700_000_000 + 55
    t_close = 1_700_000_060
    trade = {"side": "BUY", "timeOpen": t_open, "timeClose": t_close, "entry": 100.0}
    candele = [
        {"time": 1_700_000_000, "high": 100.27, "low": 99.9, "open": 100.0, "close": 100.1},
        {"time": 1_700_000_060, "high": 101.08, "low": 100.0, "open": 100.1, "close": 100.8},
    ]
    res = calcola_mfe_mae_m1(trade, candele, sorgente="test")
    assert res["stato"] == "calcolato"
    assert res["candele_n_filtrate_vita_trade"] == 1
    assert abs(res["mfe"] - 0.27) < 1e-9
    assert res["mae"] >= 0


def test_flag_granularita_m1_insufficiente():
    # durata < 120s o <=2 candele => limite superiore dichiarato
    t_open = 1_700_000_000
    t_close = 1_700_000_050
    trade = {"side": "SELL", "timeOpen": t_open, "timeClose": t_close, "entry": 100.0}
    candele = [
        {"time": 1_700_000_000, "high": 101.0, "low": 99.0, "open": 100.0, "close": 100.2},
    ]
    res = calcola_mfe_mae_m1(trade, candele, sorgente="test")
    assert res["stato"] == "calcolato"
    assert res["granularita_m1_insufficiente"] is True
    assert "limite superiore" in res["nota_granularita"].lower()


def test_durata_zero_open_uguale_close():
    # bordo: open==close (durata 0) => massimo teorico 1, candela che contiene l'istante valida
    t0 = 1_700_000_041
    trade = {"side": "BUY", "timeOpen": t0, "timeClose": t0, "entry": 100.0}
    candele = [
        {"time": 1_700_000_000, "high": 101.5, "low": 99.5, "open": 100.0, "close": 100.2},
        {"time": 1_700_000_060, "high": 999, "low": 1, "open": 100.0, "close": 100.2},  # dopo
    ]
    res = calcola_mfe_mae_m1(trade, candele, sorgente="test")
    assert massimo_teorico_candele_vita_trade(t0, t0) == 1
    assert res["stato"] == "calcolato"
    assert res["candele_n_filtrate_vita_trade"] == 1
    assert res["candele_n_massimo_teorico"] == 1
    assert res["mfe"] == 1.5


def test_invariante_no_duplicati_e_non_oltre_massimo_teorico():
    # MSG-0128: 10 trade USDJPY avevano 1 candela in piu per duplicato timestamp nella sorgente CSV.
    # Invariante: candele filtrate <= massimo teorico, nessuna etichetta ripetuta.
    t_open = 1_700_000_010
    t_close = 1_700_000_610  # 10 minuti circa
    trade = {"side": "BUY", "timeOpen": t_open, "timeClose": t_close, "entry": 100.0}
    max_t = massimo_teorico_candele_vita_trade(t_open, t_close)
    candele = [
        {"time": 1_700_000_000, "high": 101, "low": 99, "open": 100, "close": 100},
        {"time": 1_700_000_060, "high": 102, "low": 99, "open": 100, "close": 101},
        {"time": 1_700_000_120, "high": 103, "low": 100, "open": 101, "close": 102},
        {"time": 1_700_000_120, "high": 103, "low": 100, "open": 101, "close": 102},  # DUPLICATO
        {"time": 1_700_000_180, "high": 103, "low": 100, "open": 102, "close": 102},
        {"time": 1_700_000_240, "high": 103, "low": 100, "open": 102, "close": 102},
        {"time": 1_700_000_300, "high": 103, "low": 100, "open": 102, "close": 102},
        {"time": 1_700_000_360, "high": 103, "low": 100, "open": 102, "close": 102},
        {"time": 1_700_000_420, "high": 103, "low": 100, "open": 102, "close": 102},
        {"time": 1_700_000_480, "high": 103, "low": 100, "open": 102, "close": 102},
        {"time": 1_700_000_540, "high": 103, "low": 100, "open": 102, "close": 102},
        {"time": 1_700_000_600, "high": 103, "low": 100, "open": 102, "close": 102},
    ]
    res = calcola_mfe_mae_m1(trade, candele, sorgente="test")
    assert res["stato"] == "calcolato"
    assert res["candele_n_filtrate_vita_trade"] <= max_t
    assert res["candele_n_massimo_teorico"] == max_t
    # duplicato rimosso: conteggio unico
    expected = len(set([c["time"] for c in candele if c["time"] < t_close and c["time"] + 60 > t_open]))
    assert res["candele_n_filtrate_vita_trade"] == expected
