"""Test comportamentale cache TF di analista_ict (punto 59, 6 dic 2026).

Misura/assicura che:
- a input identico l'output è identico (stesso comportamento);
- la seconda chiamata riusa la cache per-TF (niente recompute pieno dei detector);
- quando cambia solo la coda (nuova candela) i TF la cui impronta resta uguale restano in cache.
"""
from __future__ import annotations

import json
import sys
from math import sin
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import analista_ict as ai  # noqa: E402

# Tempo fisso: rende il fetch deterministico (niente dipendenza da time.time() reale).
ADESSO_FISSO = 1_700_000_000


@pytest.fixture(autouse=True)
def _isola_magazzino(tmp_path, monkeypatch):
    import magazzino_candele as mc
    monkeypatch.setattr(mc, "MAGAZZINO", mc.MagazzinoCandele(tmp_path / "magazzino"))

    # Bypass magazzino: questo test verifica la cache di analista_ict, non il magazzino.
    # Il magazzino ha logica incrementale che confligge con un fetch finto a finestra fissa.
    def _serie_diretta(asset, timeframe, fetch, storia_piena=2000, max_barre=None):
        import urllib.parse as up
        url = f"http://127.0.0.1:8001/history?symbol={asset}&timeframe={timeframe}&count={storia_piena}"
        dati = fetch(url)
        candele = []
        for c in dati.get("candles", []):
            t = int(c["time"])
            o = float(c["open"]); h = float(c["high"]); l = float(c["low"]); cl = float(c["close"])
            if h < l or h < o or h < cl or l > o or l > cl:
                continue
            candele.append({"t": t, "o": o, "h": h, "l": l, "c": cl, "v": c.get("volume", 0)})
        candele.sort(key=lambda x: x["t"])
        tfm = ai.TF_MAP.get(timeframe.upper(), 1)
        return [c for c in candele if c["t"] + 60 * tfm <= ADESSO_FISSO]

    monkeypatch.setattr(mc, "serie", _serie_diretta)
    ai.cache_analista_reset()
    yield
    ai.cache_analista_reset()


def _fetch_zigzag(offset: int = 0, extra_m1: int = 0, adesso: int = ADESSO_FISSO):
    """Fetch finto deterministico. extra_m1 aggiunge N candele M1 in coda (solo M1 cambia)."""
    import urllib.parse as up

    def fetch(url):
        qs = up.urlparse(url).query
        params = up.parse_qs(qs)
        tf = params.get("timeframe", ["M1"])[0]
        count = int(params.get("count", ["300"])[0])
        passo_secondi = ai.TF_MAP[tf] * 60
        # base_t stabile per TF non-M1: solo M1 riceve coda extra, gli altri restano identici.
        extra = extra_m1 if tf == "M1" else 0
        base_t = adesso - offset - (count + 2) * passo_secondi
        n = count + extra
        candele = []
        base = 4000.0
        for i in range(n):
            prezzo = base + sin(i / 5) * 8
            candele.append({
                "time": base_t + i * passo_secondi,
                "open": prezzo - 1, "high": prezzo + 3, "low": prezzo - 3,
                "close": prezzo + sin(i / 5) * 1.5, "volume": 100,
            })
        return {"ok": True, "candles": candele, "utc_offset_seconds_applied": 0}
    return fetch


def _normalizza(ris):
    """Output confrontabile: solo struttura/dati, senza dipendere da ordine non garantito."""
    return json.dumps({
        "asset": ris["asset"],
        "oggetti_per_tf": ris["oggetti_per_tf"],
        "oggetti": ris["oggetti"],
        "confluenze": ris["confluenze"],
    }, sort_keys=True)


def test_stesso_input_stesso_output_e_cache_hit():
    fetch = _fetch_zigzag()
    ai.cache_analista_reset()
    r1 = ai.analizza_asset("XAUUSD", adesso_ts=ADESSO_FISSO, fetch=fetch)
    s1 = ai.cache_analista_stats()
    r2 = ai.analizza_asset("XAUUSD", adesso_ts=ADESSO_FISSO, fetch=fetch)
    s2 = ai.cache_analista_stats()

    # comportamento identico
    assert _normalizza(r1) == _normalizza(r2)
    # prima chiamata: tutti miss; seconda: tutti hit, nessun nuovo miss
    assert s1["miss"] > 0
    assert s1["hit"] == 0
    assert s2["miss"] == s1["miss"]
    assert s2["hit"] == s1["miss"]  # un hit per ogni TF calcolato


def test_coda_m1_nuova_riusa_tf_non_cambiati():
    """Aggiungere una candela M1 cambia la serie M1 ma non H4/D1: i TF invariati restano in cache."""
    base = _fetch_zigzag(extra_m1=0)
    ai.cache_analista_reset()
    ai.analizza_asset("XAUUSD", adesso_ts=ADESSO_FISSO, fetch=base)
    s1 = ai.cache_analista_stats()

    # stessa base ma con 1 candela M1 in più: M1 cambia, H4/D1 in genere no
    coda = _fetch_zigzag(extra_m1=1)
    ai.analizza_asset("XAUUSD", adesso_ts=ADESSO_FISSO, fetch=coda)
    s2 = ai.cache_analista_stats()

    nuovi_hit = s2["hit"] - s1["hit"]
    nuovi_miss = s2["miss"] - s1["miss"]
    totale_tf = s1["miss"]  # numero TF calcolati
    # almeno un TF deve essere ricalcolato (M1 è cambiato) e almeno i TF lunghi invariati riusati
    assert nuovi_miss >= 1, f"atteso almeno un miss (M1 cambiato), got {nuovi_miss}"
    assert nuovi_hit >= 1, f"atteso almeno un hit da TF invariati, got hit={nuovi_hit} miss={nuovi_miss} tot={totale_tf}"
    assert nuovi_hit + nuovi_miss == totale_tf
