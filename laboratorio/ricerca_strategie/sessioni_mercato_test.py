"""Test comportamentali per la fonte canonica sessioni/orari (punto 13 scaletta).

Verificano comportamento, non stringhe nel sorgente: stessa ora di Roma produce
finestre UTC diverse in CET vs CEST (scarto 1 ora), classificazione sessione e
vicinanza al cambio sessione sono DST-aware, e lo spread di apertura sessione
viene registrato con deduplica e senza inventare valori.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

from sessioni_mercato import (  # noqa: E402
    FUSI,
    FASCE_RICERCA_PROFILI,
    SESSIONI_PANNELLO_DEFAULT,
    SESSIONI_POST_TRADE_UTC,
    SESSIONI_RICERCA_UTC,
    dichiara_ora_locale_roma,
    fasce_dichiarate,
    finestre_trading_utc,
    locale_a_utc,
    offset_utc,
    registra_spread_apertura,
    sessioni_pannello_default,
    sessione_trading_utc,
    spread_apertura_record,
    vicino_cambio_sessione,
)


# --- una sorgente sola per le ricerche (le 4 copie divergenti) ---

def test_tabella_ricerca_e_la_conversione_invernale_canonica():
    # Le fasce usate dagli agenti di ricerca sono la conversione INVERNALE
    # (CET, UTC+1) delle stesse finestre canoniche dichiarate in ora di Roma.
    # In estate (CEST) le stesse finestre sono 1 ora prima: è proprio lo scarto
    # che la conversione fissa produceva.
    inv = finestre_trading_utc(dt.datetime(2026, 1, 15, 12, 0, tzinfo=UTC))
    est = finestre_trading_utc(dt.datetime(2026, 7, 15, 12, 0, tzinfo=UTC))
    for nome in ("sydney", "tokyo", "londra", "newyork"):
        a, z = SESSIONI_RICERCA_UTC[nome]
        assert (f"{a:02d}:00", f"{z:02d}:00") == (inv[nome]["utc_start"], inv[nome]["utc_end"])
        assert est[nome]["utc_start"] != inv[nome]["utc_start"]


def _regola_storica_agente22(ora: int) -> tuple[str, ...]:
    """La regola di `agente22_motore.py:62-76` PRIMA della cura, riscritta per confronto."""
    out = ["tutte"]
    if ora >= 22 or ora < 7:
        out.append("sydney")
    if 0 <= ora < 9:
        out.append("tokio")
    if 8 <= ora < 17:
        out.append("londra")
    if 13 <= ora < 22:
        out.append("newyork")
    if 13 <= ora < 17:
        out.append("overlap_londra_newyork")
    return tuple(out)


def test_agenti_di_ricerca_usano_la_tavola_canonica():
    # Comportamento misurato, non stringa nel sorgente: importando i quattro
    # agenti che prima avevano ciascuno la sua copia, le loro fasce devono
    # essere IDENTICHE alla tavola canonica. Se una copia locale torna a
    # divergere (o viene corretta in un posto solo), questo test cade.
    # Stub minimi per dipendenze pesanti non presenti in CI: il test verifica
    # solo la tavola sessioni, non il motore di backtest.
    import sys, types
    class _Stub(types.ModuleType):
        def __getattr__(self, name):
            if name.startswith("_"): raise AttributeError(name)
            val = lambda *a, **k: None
            setattr(self, name, val)
            return val
    for mod, attrs in [("motore_comune_backtest", {"CAPITALE_INIZIALE": 10000, "ParametriUscita": type("ParametriUscita", (), {})}),
                       ("motore_multi_asset", {"CAPITALE_INIZIALE": 10000, "backtest_asset": None, "carica_asset": None, "carica_manifesto": None, "pip_size": None}),
                       ("motore_scalato", {"backtest_scalato": None, "ConfigurazioneScalata": type("ConfigurazioneScalata", (), {})})]:
        if mod not in sys.modules:
            s = _Stub(mod)
            for k, v in attrs.items(): setattr(s, k, v)
            sys.modules[mod] = s
    # agenti archiviati (C-3): import dal percorso archivio
    import importlib.util, pathlib as _pathlib
    _arch = _pathlib.Path(__file__).resolve().parent / "archivio" / "2026-12" / "agente"
    def _imp(nome):
        spec = importlib.util.spec_from_file_location(nome, _arch / f"{nome}.py")
        mod = importlib.util.module_from_spec(spec)
        sys.modules[nome] = mod
        spec.loader.exec_module(mod)
        return mod
    agente10_ricerca = _imp("agente10_ricerca")
    agente11_segnali = _imp("agente11_segnali")
    agente2_motore = _imp("agente2_motore")
    agente22_motore = _imp("agente22_motore")

    for modulo in (agente2_motore, agente10_ricerca, agente11_segnali):
        for chiave, valore in modulo.SESSIONI_UTC.items():
            if chiave == "nessuno":
                assert valore is None
                continue
            assert tuple(valore) == SESSIONI_RICERCA_UTC[chiave], (modulo.__name__, chiave)
    # agente22 classifica con gli stessi confini su tutte le 24 ore.
    for ora in range(24):
        assert agente22_motore.sessione_di(ora) == _regola_storica_agente22(ora), ora


def test_fasce_profili_dichiarate_come_convenzione_divergente():
    # Stessi nomi, confini diversi dalle sessioni di trading: la differenza
    # resta DICHIARATA in un posto solo invece di essere riscritta in tre.
    assert FASCE_RICERCA_PROFILI["londra"] == (7, 12)
    assert SESSIONI_RICERCA_UTC["londra"] == (8, 17)
    assert FASCE_RICERCA_PROFILI["tutte"] is None


def test_fasce_dichiarate_combaciano_con_le_etichette_prodotte():
    # Il difetto misurato: l'elenco fisso della checklist ("Londra (08-17 UTC)")
    # non combaciava con l'etichetta prodotta dalla stessa classificazione
    # ("Londra (08:00-17:00 UTC)"), quindi il controllo «dentro la fascia
    # dichiarata» non era MAI vero. Qui le due cose sono generate dallo stesso
    # posto, per l'istante, e devono combaciare in inverno e in estate.
    import monitor_live_opportunita

    for giorno in (dt.datetime(2026, 1, 15, tzinfo=UTC), dt.datetime(2026, 7, 15, tzinfo=UTC)):
        ts = int(giorno.timestamp())
        fasce = monitor_live_opportunita.fasce_dichiarate_ora(ts)
        for ora in range(24):
            etichetta = sessione_trading_utc(giorno.replace(hour=ora))
            if "Londra" in etichetta or "New York" in etichetta:
                assert etichetta in fasce, (giorno.month, ora, etichetta)
        # in estate le finestre UTC sono 1 ora prima che in inverno
    inv = fasce_dichiarate(dt.datetime(2026, 1, 15, 12, 0, tzinfo=UTC))
    est = fasce_dichiarate(dt.datetime(2026, 7, 15, 12, 0, tzinfo=UTC))
    assert inv[0] == "Londra (08:00-17:00 UTC)"
    assert est[0] == "Londra (07:00-16:00 UTC)"


def test_ml_post_trade_legge_la_sua_convenzione_dalla_fonte_unica():
    # La convenzione del post-trade ha i suoi confini (diversi da quelli delle
    # sessioni di trading): va letti da qui, non riscritti in ml_post_trade.py.
    import ml_post_trade

    assert ml_post_trade.SESSIONI_UTC == SESSIONI_POST_TRADE_UTC
    ora_9 = int(dt.datetime(2026, 7, 15, 9, 30, tzinfo=UTC).timestamp())
    ora_23 = int(dt.datetime(2026, 7, 15, 23, 30, tzinfo=UTC).timestamp())
    assert ml_post_trade.sessione_da_utc(ora_9)[0] == "Londra (08-13 UTC)"
    assert ml_post_trade.sessione_da_utc(ora_23)[0] == "Sydney (22-23 UTC)"


def test_sessioni_pannello_default_coerenti_con_app_html():
    # Il default salvato dal pannello (app.html:43396-43398) non e' identico alle
    # finestre dei profili volumetrici (app.html:18069-18074): sono due scelte
    # diverse e qui resta DICHIARATA la differenza, con la fonte.
    p = sessioni_pannello_default()
    assert (p["sydney"], p["tokyo"], p["londra"], p["newyork"]) == (
        "01:00-08:00", "02:00-09:00", "09:00-16:00", "14:30-00:00")
    assert p["finestraMinuti"] == 15
    assert SESSIONI_PANNELLO_DEFAULT["dst"].startswith("Ora LOCALE Europa/Rome")
    # Una copia, non il riferimento: chi la modifica non sposta il default.
    assert sessioni_pannello_default() is not SESSIONI_PANNELLO_DEFAULT

UTC = dt.timezone.utc


def ts(y, m, d, hh, mm=0):
    return int(dt.datetime(y, m, d, hh, mm, tzinfo=UTC).timestamp())


# --- scarto Roma/UTC (1 ora) ---

def test_finestre_trading_utc_cambiano_di_un_ora_tra_cet_e_cest():
    inverno = dt.datetime(2026, 1, 15, 12, 0, tzinfo=UTC)  # CET UTC+1
    estate = dt.datetime(2026, 7, 15, 12, 0, tzinfo=UTC)   # CEST UTC+2
    fi = finestre_trading_utc(inverno)["londra"]
    fe = finestre_trading_utc(estate)["londra"]
    assert (fi["utc_start"], fi["utc_end"], fi["offset_roma_ore"]) == ("08:00", "17:00", 1)
    assert (fe["utc_start"], fe["utc_end"], fe["offset_roma_ore"]) == ("07:00", "16:00", 2)
    # La stessa ora di Roma (09:00-18:00) corrisponde a UTC diverso: gap 1 ora.
    assert fi["roma_start"] == fe["roma_start"] == "09:00"


def test_sessione_trading_utc_e_dst_aware():
    # 07:30 UTC: in inverno e' ancora Tokyo (00-09 UTC), in estate e' gia' Londra (07-16 UTC).
    inverno = ts(2026, 1, 15, 7, 30)
    estate = ts(2026, 7, 15, 7, 30)
    assert "Tokyo" in sessione_trading_utc(inverno)
    assert "Londra" in sessione_trading_utc(estate)
    # 12:30 UTC: inverno Londra, estate overlap Londra/New York (12-16).
    assert "Londra" in sessione_trading_utc(ts(2026, 1, 15, 12, 30))
    assert "overlap" in sessione_trading_utc(ts(2026, 7, 15, 12, 30))


# --- vicino_cambio_sessione ---

def test_vicino_cambio_sessione_usa_canonico_dst_aware_senza_pannello():
    # Estate CEST: Londra chiude 16:00 UTC (18:00 Roma). 15:55 UTC = 5 min prima.
    ora = ts(2026, 7, 15, 15, 55)
    vicino, motivo = vicino_cambio_sessione(ora, finestra_minuti=10)
    assert vicino is True
    assert "londra" in motivo.lower()
    # In inverno, 15:55 UTC non e' a 5 min dalla chiusura Londra (17:00 UTC).
    ora_inv = ts(2026, 1, 15, 15, 55)
    vicino_inv, _ = vicino_cambio_sessione(ora_inv, finestra_minuti=10)
    assert vicino_inv is False


def test_vicino_cambio_sessione_pannello_roma_locale_convertito_dst():
    # Pannello VERO, cosi' come app.html:43396-43398 lo salva e app.html:43522-43529
    # lo rilegge: ore in ora locale di Roma, dichiarate nel campo `dst`.
    # Estate (CEST, UTC+2): Londra 09:00-16:00 Roma = 07:00-14:00 UTC.
    sessioni = sessioni_pannello_default()
    vicino_est, motivo = vicino_cambio_sessione(ts(2026, 7, 15, 13, 55), sessioni, 10)
    assert vicino_est is True
    assert "londra" in motivo.lower()
    # Inverno (CET, UTC+1): la stessa fascia Roma = 08:00-15:00 UTC, quindi
    # 13:55 UTC NON e' a 5 minuti dalla chiusura Londra (ci arriva alle 15:00).
    vicino_inv, _ = vicino_cambio_sessione(ts(2026, 1, 15, 13, 55), sessioni, 10)
    assert vicino_inv is False


def test_pannello_default_dichiara_roma_e_conversione_dst_di_un_ora():
    # La nota `dst` del pannello (app.html:43526) deve essere riconosciuta come
    # ora locale di Roma: prima della cura il confronto esatto perdeva questo
    # caso reale e tratta quegli orari come UTC - lo scarto di 1 ora punto.
    assert dichiara_ora_locale_roma(sessioni_pannello_default()["dst"]) is True
    est = finestre_trading_utc(dt.datetime(2026, 7, 15, 12, 0, tzinfo=UTC))
    inv = finestre_trading_utc(dt.datetime(2026, 1, 15, 12, 0, tzinfo=UTC))
    # Le finestre canoniche (Roma locale) in CEST sono 1 ora prima che in CET.
    assert est["londra"]["utc_start"] != inv["londra"]["utc_start"]
    assert (int(est["londra"]["utc_start"][:2]) - int(inv["londra"]["utc_start"][:2])) == -1


def test_vicino_cambio_sessione_sessioni_utc_esplicite_restano_utc():
    # Compatibilita': senza dst/Roma, i valori HH:MM sono trattati come UTC.
    sessioni = {"londra": "09:00-10:00", "finestraMinuti": 15}
    vicino, _ = vicino_cambio_sessione(ts(2026, 12, 1, 9, 58), sessioni, 5)
    assert vicino is True
    vicino2, _ = vicino_cambio_sessione(ts(2026, 12, 1, 9, 30), sessioni, 5)
    assert vicino2 is False


# --- DST primitives (sorgente canonica) ---

def test_offset_utc_roma_cet_cest():
    assert offset_utc("Europe/Rome", dt.datetime(2026, 1, 15, 12, 0, tzinfo=UTC)) == 1
    assert offset_utc("Europe/Rome", dt.datetime(2026, 7, 15, 12, 0, tzinfo=UTC)) == 2


def test_locale_a_utc_roma():
    # 09:00 Roma in inverno = 08:00 UTC; in estate = 07:00 UTC.
    inv = locale_a_utc("Europe/Rome", dt.date(2026, 1, 15), 9, 0)
    est = locale_a_utc("Europe/Rome", dt.date(2026, 7, 15), 9, 0)
    assert inv == dt.datetime(2026, 1, 15, 8, 0, tzinfo=UTC)
    assert est == dt.datetime(2026, 7, 15, 7, 0, tzinfo=UTC)


# --- spread apertura sessione ---

def test_spread_apertura_record_calcola_spread_valido():
    r = spread_apertura_record("Londra", "2026-07-15T07:00:00Z", "EURUSD",
                               1.1000, 1.1002, "2026-07-15T06:59:50Z", "bridge:/quote")
    assert r["spread"] == pytest.approx(0.0002)
    assert r["motivo_assente"] is None
    assert r["fonte"] == "bridge:/quote"


def test_spread_apertura_record_non_inventa_valori_mancanti():
    r = spread_apertura_record("Londra", "2026-07-15T07:00:00Z", "EURUSD",
                               None, 1.1002, "2026-07-15T06:59:50Z", "bridge:/quote")
    assert r["spread"] is None
    assert r["motivo_assente"] == "bid/ask assenti"
    r2 = spread_apertura_record("Londra", "2026-07-15T07:00:00Z", "EURUSD",
                                1.1002, 1.1000, "2026-07-15T06:59:50Z", "bridge:/quote")
    assert r2["spread"] is None
    assert r2["motivo_assente"] == "ask < bid"


def test_registra_spread_apertura_deduplica_e_persiste(tmp_path):
    p = tmp_path / "SPREAD_APERTURA_SESSIONE.json"
    rec = spread_apertura_record("Londra", "2026-07-15T07:00:00Z", "EURUSD",
                                 1.1, 1.1002, "2026-07-15T06:59:50Z", "bridge:/quote")
    e1 = registra_spread_apertura(str(p), rec)
    e2 = registra_spread_apertura(str(p), dict(rec, spread=999))  # stesso key, non sovrascrive
    assert e1["aggiunto"] is True
    assert e2["aggiunto"] is False
    dati = json.loads(p.read_text(encoding="utf-8"))
    assert len(dati) == 1
    assert dati[0]["spread"] == pytest.approx(0.0002)
