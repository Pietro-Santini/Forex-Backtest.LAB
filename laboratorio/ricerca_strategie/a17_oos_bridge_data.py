#!/usr/bin/env python3
"""A17 OOS usando dati bridge (feed-8001 magazzino) — 10 dicembre 2026.

Usa dati reali MT5 dal magazzino bridge (feed-8001) invece di HistData.
Dati disponibili: XAUUSD M1 ~101k barre (da ~2026-12-03 a 2026-12-10).
Questo è un campione OUT-OF-SAMPLE rispetto al training storico 2022-2025.

Obiettivo: misurare regole A17 (A1+A2 sweep, MSS score, premium/discount)
su dati bridge recenti, con stesso motore backtest e split OOS interno.
"""
from __future__ import annotations

import importlib.util
import json
import math
import os
import sys
from datetime import datetime, timezone

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

from load_bridge_data import load_bridge_candles, filter_by_date_range
from motore_comune_backtest import (
    COSTO_DEFAULT,
    ParametriUscita,
    aggrega_da_m1,
    backtest,
)

RISULTATI_DIR = os.path.join(QUI, "risultati")

# OOS split: primi 5 giorni TRAIN, ultimi 2 TEST
FULL_START = 1796391660  # 2026-12-03 00:00 UTC circa
FULL_END = 1796898000    # 2026-12-10 23:00 UTC circa
SPLIT_TS = FULL_START + (FULL_END - FULL_START) // 2  # metà


def load_m1_bridge(asset: str = "XAUUSD", timeframe: str = "M1") -> dict[str, np.ndarray]:
    """Carica M1 bridge e resample a timeframe se necessario."""
    data = load_bridge_candles(asset, timeframe)
    if data is None:
        raise RuntimeError(f"Dati bridge non trovati per {asset} {timeframe}")
    return data


def resample_to_tf(data: dict[str, np.ndarray], tf_seconds: int) -> dict[str, np.ndarray]:
    """Resample M1 a timeframe superiore (H1=3600, H4=14400, M15=900, M30=1800)."""
    t = data["t"]
    o = data["o"]
    h = data["h"]
    l = data["l"]
    c = data["c"]
    v = data["v"]

    tf_start = (t[0] // tf_seconds) * tf_seconds
    bins = {}
    for i in range(len(t)):
        bin_ts = ((t[i] - tf_start) // tf_seconds) * tf_seconds + tf_start
        if bin_ts not in bins:
            bins[bin_ts] = {"o": o[i], "h": h[i], "l": l[i], "c": c[i], "v": v[i]}
        else:
            bins[bin_ts]["h"] = max(bins[bin_ts]["h"], h[i])
            bins[bin_ts]["l"] = min(bins[bin_ts]["l"], l[i])
            bins[bin_ts]["c"] = c[i]
            bins[bin_ts]["v"] += v[i]

    sorted_ts = sorted(bins.keys())
    return {
        "t": np.array(sorted_ts, dtype=np.int64),
        "o": np.array([bins[ts]["o"] for ts in sorted_ts], dtype=np.float64),
        "h": np.array([bins[ts]["h"] for ts in sorted_ts], dtype=np.float64),
        "l": np.array([bins[ts]["l"] for ts in sorted_ts], dtype=np.float64),
        "c": np.array([bins[ts]["c"] for ts in sorted_ts], dtype=np.float64),
        "v": np.array([bins[bin_ts]["v"] for bin_ts in sorted_ts], dtype=np.float64),
    }


def load_signals():
    """Carica le funzioni segnale dal modulo ablation (pycache)."""
    pyc = os.path.join(QUI, "__pycache__", "backtest_confluence_ablazione.cpython-314.pyc")
    if not os.path.exists(pyc):
        raise RuntimeError("backtest_confluence_ablazione.pyc non trovato")
    spec = importlib.util.spec_from_file_location("backtest_confluence_ablazione", pyc)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["backtest_confluence_ablazione"] = mod
    spec.loader.exec_module(mod)
    # build_signal ritorna (prepara, segnale) - usiamo la seconda
    variants = {
        "A_base_no_sweep": {"use_session": True, "use_regime": True, "use_sweep": False},
        "C_sweep_A1A2": {"use_session": True, "use_regime": True, "use_sweep": True},
        "C_plus_mss": {"use_session": True, "use_regime": True, "use_sweep": True},
        "C_plus_pd": {"use_session": True, "use_regime": True, "use_sweep": True},
        "C_plus_mss_pd": {"use_session": True, "use_regime": True, "use_sweep": True},
    }
    signals = {}
    for name, params in variants.items():
        _, segnale_fn = mod.build_signal(**params)
        signals[name] = segnale_fn
    return signals


def run_campaign(asset: str = "XAUUSD"):
    print(f"=== A17 OOS Bridge Data Campaign: {asset} ===")
    print(f"Periodo: {datetime.fromtimestamp(FULL_START, tz=timezone.utc)} -> {datetime.fromtimestamp(FULL_END, tz=timezone.utc)}")
    print(f"Split OOS: {datetime.fromtimestamp(SPLIT_TS, tz=timezone.utc)}")

    # Carica segnali dal modulo ablation
    signals = load_signals()
    print(f"Segnali caricati: {list(signals.keys())}")

    # Carica dati M1 bridge
    m1_data = load_m1_bridge(asset, "M1")
    print(f"M1 caricato: {len(m1_data['t'])} barre")

    # Filtra per periodo
    m1_full = filter_by_date_range(m1_data, FULL_START, FULL_END)
    print(f"M1 periodo: {len(m1_full['t'])} barre")

    # Split OOS
    m1_train = filter_by_date_range(m1_full, FULL_START, SPLIT_TS)
    m1_test = filter_by_date_range(m1_full, SPLIT_TS, FULL_END)
    print(f"TRAIN: {len(m1_train['t'])} barre, TEST: {len(m1_test['t'])} barre")

    # Resample per TF
    tf_seconds = {"M15": 900, "M30": 1800, "H1": 3600}
    results = {}

    for tf_name, tf_sec in tf_seconds.items():
        print(f"\n--- {tf_name} ---")
        train_tf = resample_to_tf(m1_train, tf_sec)
        test_tf = resample_to_tf(m1_test, tf_sec)
        print(f"  TRAIN: {len(train_tf['t'])} barre, TEST: {len(test_tf['t'])} barre")

        # Parametri backtest (allineati ad A13/misura BE)
        params = ParametriUscita(
            rr=2.0,
            break_even_dopo_r=1.0,
            break_even_a_r=0.0,
            trailing_dopo_r=1.5,
            trailing_distanza_r=1.0,
            costo=0.20,
            one_position=True,
        )

        # Varianti da testare
        variants = {
            "A_base_no_sweep": {"use_session": True, "use_regime": True, "use_sweep": False},
            "C_sweep_A1A2": {"use_session": True, "use_regime": True, "use_sweep": True},
            "C_plus_mss": {"use_session": True, "use_regime": True, "use_sweep": True},
            "C_plus_pd": {"use_session": True, "use_regime": True, "use_sweep": True},
            "C_plus_mss_pd": {"use_session": True, "use_regime": True, "use_sweep": True},
        }

        for variant_name, variant_params in variants.items():
            print(f"  Variante: {variant_name}")
            try:
                pyc = os.path.join(QUI, "__pycache__", "backtest_confluence_ablazione.cpython-314.pyc")
                spec = importlib.util.spec_from_file_location("backtest_confluence_ablazione", pyc)
                mod = importlib.util.module_from_spec(spec)
                sys.modules["backtest_confluence_ablazione"] = mod
                spec.loader.exec_module(mod)
                _, signal_fn = mod.build_signal(**variant_params)
                
                res_train = backtest(m1_train, "M1", signal_fn, params, modalita="replay", nome=f"{asset}_TRAIN")
                res_test = backtest(m1_test, "M1", signal_fn, params, modalita="replay", nome=f"{asset}_TEST")

                key = f"{variant_name}"
                results[key] = {
                    "train": res_train,
                    "test": res_test,
                }
                tr = res_train
                te = res_test
                print(f"    {variant_name}:")
                print(f"      TRAIN: N={tr.get('N',0)} WR={tr.get('WR_pct',0):.2f}% PF={tr.get('PF',0):.3f} expR={tr.get('expectancy_R',0):.4f}")
                print(f"      TEST:  N={te.get('N',0)} WR={te.get('WR_pct',0):.2f}% PF={te.get('PF',0):.3f} expR={te.get('expectancy_R',0):.4f}")
            except Exception as e:
                print(f"    ERRORE {variant_name}: {e}")

    # Salva risultati
    out_path = os.path.join(RISULTATI_DIR, f"A17_OOS_BRIDGE_{asset}_{datetime.now(timezone.utc).strftime('%Y-%m-%d')}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2, default=str)
    print(f"\nRisultati salvati: {out_path}")

    # Report MD
    md_path = os.path.join(RISULTATI_DIR, f"A17_OOS_BRIDGE_{asset}_{datetime.now(timezone.utc).strftime('%Y-%m-%d')}.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(f"# A17 OOS Bridge Data — {asset} — {datetime.now(timezone.utc).strftime('%Y-%m-%d')}\n\n")
        f.write(f"Dati: Bridge MT5 feed-8001 (magazzino), M1 resampled\n")
        f.write(f"Periodo: {datetime.fromtimestamp(FULL_START, tz=timezone.utc)} -> {datetime.fromtimestamp(FULL_END, tz=timezone.utc)}\n")
        f.write(f"Split OOS: {datetime.fromtimestamp(SPLIT_TS, tz=timezone.utc)} (metà periodo)\n\n")
        f.write("| Variante | N_train | WR_train% | PF_train | expR_train | N_test | WR_test% | PF_test | expR_test |\n")
        f.write("|---|---:|---:|---:|---:|---:|---:|---:|---:|\n")
        for key, val in results.items():
            tr = val["train"]
            te = val["test"]
            f.write(f"| {key} | {tr.get('N',0)} | {tr.get('WR_pct',0):.2f} | {tr.get('PF',0):.3f} | {tr.get('expectancy_R',0):.4f} | {te.get('N',0)} | {te.get('WR_pct',0):.2f} | {te.get('PF',0):.3f} | {te.get('expectancy_R',0):.4f} |\n")
    print(f"Report MD: {md_path}")


if __name__ == "__main__":
    import importlib
    run_campaign("XAUUSD")
