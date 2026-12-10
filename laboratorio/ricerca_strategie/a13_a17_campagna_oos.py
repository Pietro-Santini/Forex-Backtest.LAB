#!/usr/bin/env python3
"""Campagna OOS misurabile A13/A17 (10 dicembre 2026).

Obiettivo (richiesta proprietario, blocco A A13/A17):
- Candidato: Confluence C (base+sweep A1) come in A13.
- Regole da confrontare (A17): A1+A2 sweep, MSS score, premium/discount.
- Metrica comune: WR/PF/expectancy_R (o PnL medio)/DD dove disponibile.
- OOS quando possibile, N>=100 quando possibile.

Nessun ordine reale. Nessun tocco a ponte/app/live.

Come viene misurato
- Motore: motore_comune_backtest.py (replay M1, stop-before-target stessa candela).
- Dati: dati/candele_M1.npz (XAUUSD, HistData M1 2022-01-02..2025-12-31 UTC).
- Segnale base: backtest_confluence_ablazione.build_signal (sorgente .py non presente nel
  repo in questo stato; si carica dal pycache .pyc presente, stessa cartella). Il pycache
  viene usato solo come sorgente del segnale canonico A13; la logica e' verificabile dal
  disassembly e coerente con REGOLE_STRATEGIE_CANDIDATE_v1.md.
- Split OOS: train 2022-2023 / test 2024-2025 (stesso split dichiarato in A13).
- TF: M15/M30/H1 (come A13/misura BE).

Regole A17 implementate come filtri misurabili sul segnale C:
- A1+A2 sweep: Confluence C = base + sweep A1 (il gate sweep e' la componente A1; A2 in
  A17 blocca BOS senza sweep precedente -> equivalente "sweep richiesto"). Riportato anche
  il controllo A_base_no_sweep (rottura/pullback senza sweep).
- MSS score proxy (0-4): c1 sweep precedente (finestra 20 barre TF) + c2 displacement
  (range>=1.8*mediana50 e body>50% su barra segnale o entro 5 barre precedenti) + c3 close
  oltre swing recente 20 barre nella direzione + c4 vicino estremo range 50 barre (proxy
  livello/liquidita'). Valido se score>=3. PROXY: manca conferma HTF PDH/PDL/sessione dal
  motore live ICT; criterio 4 e' approssimazione dichiarata.
- Premium/Discount: long solo in discount (close < equilibrio), short solo in premium
  (close > equilibrio), range rolling 200 barre TF, eq=50% (A17).

Limiti dichiarati
- Solo XAUUSD 2022-2025. Nessun altro asset/TF.
- Proxy sessione UTC fisso 07:00-16:00 (DST non gestito), ereditato dal segnale candidato.
- MSS e' proxy (non il modulo live analista_ict su Contesto); non sostituisce validazione OOS del modulo live.
- Costi fissi 0.20 EUR/trade; no slippage variabile/spread reale.
- Nessuna modifica al default live.
"""
from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import math
import os
import sys
from dataclasses import replace
from datetime import datetime, timezone

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

from motore_comune_backtest import (  # noqa: E402
    COSTO_DEFAULT,
    ParametriUscita,
    aggrega_da_m1,
    backtest,
    carica_m1,
)

RISULTATI_DIR = os.path.join(QUI, "risultati")
SPLIT_TS = int(datetime(2024, 1, 1, tzinfo=timezone.utc).timestamp())  # OOS = da qui in poi


def carica_build_signal():
    """Carica build_signal dal modulo ablation (sorgente o pycache)."""
    try:
        from backtest_confluence_ablazione import build_signal  # type: ignore

        return build_signal, "sorgente backtest_confluence_ablazione.py"
    except Exception:
        pass
    pyc = os.path.join(QUI, "__pycache__", "backtest_confluence_ablazione.cpython-314.pyc")
    if not os.path.exists(pyc):
        # cerca qualunque pyc matching
        cache = os.path.join(QUI, "__pycache__")
        if os.path.isdir(cache):
            for n in os.listdir(cache):
                if n.startswith("backtest_confluence_ablazione.") and n.endswith(".pyc"):
                    pyc = os.path.join(cache, n)
                    break
    loader = importlib.machinery.SourcelessFileLoader("backtest_confluence_ablazione", pyc)
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["backtest_confluence_ablazione"] = mod
    loader.exec_module(mod)
    return mod.build_signal, f"pycache {os.path.basename(pyc)}"


def mesi_pos_su_tot(trades: list[dict]) -> tuple[int, int, dict[str, float]]:
    by_month: dict[str, float] = {}
    for t in trades:
        ts = int(t.get("t_chiusura") or t.get("t_apertura") or 0)
        key = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m")
        by_month[key] = by_month.get(key, 0.0) + float(t.get("pnl_euro") or 0.0)
    pos = sum(1 for v in by_month.values() if v > 0)
    return pos, len(by_month), by_month


def metriche_risultato(res, nome_regola: str, tf: str, split: str) -> dict:
    m = res.metriche
    trades = res.trades
    pos, tot, _ = mesi_pos_su_tot(trades)
    n = int(m["trade_totali"])
    pnl = float(m["pnl_netto_euro"])
    expectancy_eur = (pnl / n) if n > 0 else 0.0
    expectancy_r = float(m["R_medio"])
    return {
        "regola": nome_regola,
        "timeframe": tf,
        "split": split,
        "N": n,
        "WR_pct": round(float(m["win_rate_pct"]), 2),
        "PF": None if m["profit_factor"] is None else round(float(m["profit_factor"]), 4),
        "expectancy_R": round(expectancy_r, 4),
        "expectancy_eur": round(expectancy_eur, 4),
        "pnl_eur": round(pnl, 2),
        "DD_pct": round(float(m["max_drawdown_pct"]), 2),
        "DD_giorno_pct": round(float(m["max_dd_giornaliero_pct"]), 2),
        "mesi_pos": pos,
        "mesi_tot": tot,
        "mesi_pos_su_tot": f"{pos}/{tot}",
        "R_totale": round(float(m["R_totale"]), 4),
        "costo_per_trade_eur": float(m["costo_per_trade_euro"]),
    }


def filtra_trades_periodo(trades: list[dict], start_ts: int | None, end_ts: int | None) -> list[dict]:
    out = []
    for t in trades:
        ts = int(t.get("t_apertura") or 0)
        if start_ts is not None and ts < start_ts:
            continue
        if end_ts is not None and ts >= end_ts:
            continue
        out.append(t)
    return out


def metriche_da_trades(trades: list[dict], nome_regola: str, tf: str, split: str, costo: float) -> dict:
    """Ricalcola metriche comuni da una lista di trade (per split OOS su backtest pieno)."""
    n = len(trades)
    pnl_list = [float(t.get("pnl_euro") or 0.0) for t in trades]
    r_list = [float(t.get("R") or 0.0) for t in trades]
    vinti = [x for x in pnl_list if x > 0]
    persi = [x for x in pnl_list if x < 0]
    somma_vinti = sum(vinti)
    somma_persi_ass = abs(sum(persi))
    pf = (somma_vinti / somma_persi_ass) if somma_persi_ass > 0 else None
    pnl = sum(pnl_list)
    # DD sequenziale sul PnL (equity simulata su trade stream, rischio fisso per-trade coerente)
    eq = 0.0
    peak = 0.0
    dd = 0.0
    for p in pnl_list:
        eq += p
        if eq > peak:
            peak = eq
        dd = min(dd, eq - peak)  # negativo o 0
    # DD in % rispetto a capitale iniziale 10000 come convenzione motore
    dd_pct = abs(dd) / 10000.0 * 100.0
    pos, tot, _ = mesi_pos_su_tot(trades)
    return {
        "regola": nome_regola,
        "timeframe": tf,
        "split": split,
        "N": n,
        "WR_pct": round(100.0 * len(vinti) / n, 2) if n else 0.0,
        "PF": None if pf is None else round(pf, 4),
        "expectancy_R": round(sum(r_list) / n, 4) if n else 0.0,
        "expectancy_eur": round(pnl / n, 4) if n else 0.0,
        "pnl_eur": round(pnl, 2),
        "DD_pct": round(dd_pct, 2),
        "DD_giorno_pct": None,  # non ricalcolato da trade list (serve stream M1)
        "mesi_pos": pos,
        "mesi_tot": tot,
        "mesi_pos_su_tot": f"{pos}/{tot}",
        "R_totale": round(sum(r_list), 4),
        "costo_per_trade_eur": costo,
    }


# ------------------------------ filtri A17 (proxy misurabili) ------------------------------

def _rolling_max(arr: np.ndarray, window: int) -> np.ndarray:
    # semplice O(n*window) sufficiente per ~100k barre TF max
    out = np.full(len(arr), np.nan)
    for i in range(window - 1, len(arr)):
        out[i] = np.max(arr[i - window + 1 : i + 1])
    return out


def _rolling_min(arr: np.ndarray, window: int) -> np.ndarray:
    out = np.full(len(arr), np.nan)
    for i in range(window - 1, len(arr)):
        out[i] = np.min(arr[i - window + 1 : i + 1])
    return out


def _median_last(arr: np.ndarray, end: int, window: int) -> float:
    start = max(0, end - window + 1)
    seg = arr[start : end + 1]
    return float(np.median(seg)) if len(seg) else float("nan")


def precompute_filtri(barre_tf: dict) -> dict:
    """Precalcola indicatori necessari ai filtri A17 sul TF."""
    high = np.asarray(barre_tf["h"], dtype=np.float64)
    low = np.asarray(barre_tf["l"], dtype=np.float64)
    close = np.asarray(barre_tf["c"], dtype=np.float64)
    opn = np.asarray(barre_tf["o"], dtype=np.float64)
    n = len(close)
    body = np.abs(close - opn)
    rng = high - low
    # displacement: range >= 1.8 * mediana(range,50) e body/range > 0.5
    disp = np.zeros(n, dtype=bool)
    for i in range(50, n):
        med = _median_last(rng, i, 50)
        if med > 0 and rng[i] >= 1.8 * med and rng[i] > 0 and (body[i] / rng[i]) > 0.5:
            disp[i] = True
    # rolling ranges per premium/discount e per MSS criterio 4
    pd_high200 = _rolling_max(high, 200)
    pd_low200 = _rolling_min(low, 200)
    liq_high50 = _rolling_max(high, 50)
    liq_low50 = _rolling_min(low, 50)
    # swing reference 20 barre (esclusa barra corrente): max high / min low delle 20 precedenti
    swing_high20 = np.full(n, np.nan)
    swing_low20 = np.full(n, np.nan)
    for i in range(20, n):
        swing_high20[i] = float(np.max(high[i - 20 : i]))
        swing_low20[i] = float(np.min(low[i - 20 : i]))
    return {
        "high": high,
        "low": low,
        "close": close,
        "open": opn,
        "disp": disp,
        "pd_high200": pd_high200,
        "pd_low200": pd_low200,
        "liq_high50": liq_high50,
        "liq_low50": liq_low50,
        "swing_high20": swing_high20,
        "swing_low20": swing_low20,
    }


def premium_discount_ok(flt: dict, i: int, direzione: int) -> bool | None:
    """Ritorna True/False, o None se dato non disponibile."""
    hi = flt["pd_high200"][i]
    lo = flt["pd_low200"][i]
    if not (math.isfinite(hi) and math.isfinite(lo)) or hi <= lo:
        return None
    eq = (float(hi) + float(lo)) / 2.0
    prezzo = float(flt["close"][i])
    if direzione == 1:
        return bool(prezzo < eq)  # discount
    return bool(prezzo > eq)  # premium


def mss_score_proxy(flt: dict, i: int, direzione: int, sweep_recent: bool) -> tuple[int, dict]:
    """Score 0-4 proxy (A17 MSS). Vedi docstring modulo per limiti."""
    # c1 sweep precedente
    c1 = bool(sweep_recent)
    # c2 displacement entro 5 barre (inclusa i)
    c2 = False
    for k in range(max(0, i - 5), i + 1):
        if flt["disp"][k]:
            c2 = True
            break
    # c3 close oltre swing recente 20 barre
    c3 = False
    sh = flt["swing_high20"][i]
    sl = flt["swing_low20"][i]
    c = float(flt["close"][i])
    if direzione == 1 and math.isfinite(sh):
        c3 = bool(c > float(sh))
    elif direzione == -1 and math.isfinite(sl):
        c3 = bool(c < float(sl))
    # c4 vicino estremo range 50 barre (proxy livello/liquidita' HTF locale)
    c4 = False
    hi50 = flt["liq_high50"][i]
    lo50 = flt["liq_low50"][i]
    if math.isfinite(hi50) and math.isfinite(lo50) and hi50 > lo50:
        rng50 = float(hi50) - float(lo50)
        # "vicino" = entro 35% del range dall'estremo rilevante (proxy zona liquidita')
        if direzione == 1:
            c4 = bool((c - float(lo50)) <= 0.35 * rng50)  # long nato vicino alla parte bassa/liquidita' sell-side
        else:
            c4 = bool((float(hi50) - c) <= 0.35 * rng50)
    score = int(sum([c1, c2, c3, c4]))
    return score, {"sweep": c1, "displacement_5bar": c2, "close_oltre_swing20": c3, "vicino_estremo_range50": c4}


def wrap_signal_con_filtri(base_build_signal, regola: str):
    """Ritorna builder (prepara,segnale) che applica filtro A17 sul segnale base C."""
    def builder(use_session: bool, use_regime: bool, use_sweep: bool):
        prepara_base, segnale_base = base_build_signal(use_session, use_regime, use_sweep)
        state = {"flt": None}

        def prepara(barre_tf):
            prepara_base(barre_tf)
            state["flt"] = precompute_filtri(barre_tf)

        def segnale(i, barre, contesto):
            sig = segnale_base(i, barre, contesto)
            if sig is None:
                return None
            flt = state["flt"]
            if flt is None or i >= len(flt["close"]):
                return None
            direzione = int(sig.get("dir", 0))
            # ricostruisco sweep_recent dal segnale stesso: C usa use_sweep; se arrivo qui
            # con use_sweep True il base ha gia' richiesto sweep. Per MSS/premium serve dir.
            sweep_recent = bool(use_sweep)  # nel candidato C il gate sweep e' gia' attivo

            if regola == "C_base_piu_sweep_a1":
                return sig

            if regola == "C_plus_premium_discount":
                ok = premium_discount_ok(flt, i, direzione)
                if ok is True:
                    s = dict(sig)
                    s["nota"] = (s.get("nota", "") + "+pd").strip("+")
                    s["filtro_pd"] = "ok"
                    return s
                return None

            if regola == "C_plus_mss_score3":
                score, criteri = mss_score_proxy(flt, i, direzione, sweep_recent)
                if score >= 3:
                    s = dict(sig)
                    s["nota"] = (s.get("nota", "") + f"+mss{score}").strip("+")
                    s["mss_score"] = score
                    s["mss_criteri"] = criteri
                    return s
                return None

            if regola == "C_plus_pd_e_mss_score3":
                ok = premium_discount_ok(flt, i, direzione)
                if ok is not True:
                    return None
                score, criteri = mss_score_proxy(flt, i, direzione, sweep_recent)
                if score >= 3:
                    s = dict(sig)
                    s["nota"] = (s.get("nota", "") + f"+pd+mss{score}").strip("+")
                    s["mss_score"] = score
                    s["mss_criteri"] = criteri
                    return s
                return None

            return sig

        return prepara, segnale

    return builder


def carica_m1_disponibile():
    """Carica M1: preferisce dati/candele_M1.npz (4 anni HistData), poi magazzino."""
    try:
        from motore_comune_backtest import carica_m1
        return carica_m1(), "dati/candele_M1.npz (HistData 4 anni, sorgente canonica)"
    except Exception:
        pass
    # fallback: magazzino feed
    cand = os.path.join(RISULTATI_DIR, "magazzino_candele", "XAUUSD__M1__feed-8001.npz")
    if os.path.exists(cand):
        z = np.load(cand, allow_pickle=False)
        serie = {k: z[k] for k in ("t", "o", "h", "l", "c") if k in z.files}
        return serie, f"magazzino_candele/XAUUSD__M1__feed-8001.npz (feed 8001, NON HistData 4 anni)"
    raise FileNotFoundError(
        "Nessun M1 XAUUSD disponibile: manca dati/candele_M1.npz e magazzino_candele/XAUUSD__M1__feed-8001.npz"
    )


def esegui_campagna():
    os.makedirs(RISULTATI_DIR, exist_ok=True)
    build_signal, sorgente_segnale = carica_build_signal()
    m1, sorgente_dati = carica_m1_disponibile()

    timeframes = ["M15", "M30", "H1"]
    # regole: (nome, use_sweep, tipo_filtro)
    regole = [
        ("A_base_no_sweep", False, "base"),
        ("C_base_piu_sweep_a1_A2", True, "base"),
        ("C_plus_mss_score3_proxy", True, "mss"),
        ("C_plus_premium_discount", True, "pd"),
        ("C_plus_pd_e_mss_score3_proxy", True, "pd_mss"),
    ]

    params = ParametriUscita(
        rr=2.0,
        break_even_dopo_r=1.0,
        break_even_a_r=0.0,
        trailing_dopo_r=1.5,
        trailing_distanza_r=1.0,
        costo=COSTO_DEFAULT,
        one_position=True,
        limite_giornaliero_pct=None,
        limite_totale_pct=None,
    )

    righe = []
    dettagli = []
    for tf in timeframes:
        minuti = {"M15": 15, "M30": 30, "H1": 60}[tf]
        barre_tf = aggrega_da_m1(m1, minuti)
        for nome_regola, use_sweep, tipo in regole:
            if tipo == "base":
                prepara, segnale = build_signal(use_session=True, use_regime=False, use_sweep=use_sweep)
            else:
                builder = wrap_signal_con_filtri(build_signal, {
                    "mss": "C_plus_mss_score3",
                    "pd": "C_plus_premium_discount",
                    "pd_mss": "C_plus_pd_e_mss_score3",
                }[tipo])
                prepara, segnale = builder(use_session=True, use_regime=False, use_sweep=True)

            prepara(barre_tf)
            res = backtest(m1, tf, segnale, params, modalita="replay", nome=f"{nome_regola}__{tf}", campiona_equity=False)
            trades = list(res.trades)

            full = metriche_da_trades(trades, nome_regola, tf, "FULL_2022-2025", params.costo)
            train = metriche_da_trades(
                filtra_trades_periodo(trades, None, SPLIT_TS), nome_regola, tf, "TRAIN_2022-2023", params.costo
            )
            test = metriche_da_trades(
                filtra_trades_periodo(trades, SPLIT_TS, None), nome_regola, tf, "TEST_OOS_2024-2025", params.costo
            )
            # aggiungi DD giorno dal risultato pieno solo come riferimento (non per split)
            full["DD_giorno_pct_motore_full"] = round(float(res.metriche["max_dd_giornaliero_pct"]), 2)
            for r in (full, train, test):
                r["DD_giorno_pct_nota"] = "DD giorno non ricalcolato per split trade-stream; vedi DD_giorno_pct_motore_full sul FULL"
                righe.append(r)

            dettagli.append({
                "regola": nome_regola,
                "tf": tf,
                "n_full": full["N"],
                "n_train": train["N"],
                "n_test_oos": test["N"],
            })
            print(f"DONE {nome_regola} {tf} | FULL N={full['N']} PF={full['PF']} WR={full['WR_pct']} expR={full['expectancy_R']} DD={full['DD_pct']} | OOS N={test['N']} PF={test['PF']} WR={test['WR_pct']} expR={test['expectancy_R']} DD={test['DD_pct']}")

    # confronto vs baseline C
    confronti = []
    for tf in timeframes:
        base = next(r for r in righe if r["regola"] == "C_base_piu_sweep_a1_A2" and r["timeframe"] == tf and r["split"] == "TEST_OOS_2024-2025")
        for nome_regola, _, _ in regole:
            r = next(x for x in righe if x["regola"] == nome_regola and x["timeframe"] == tf and x["split"] == "TEST_OOS_2024-2025")
            if nome_regola == "C_base_piu_sweep_a1_A2":
                continue
            def delta(a, b):
                if a is None or b is None:
                    return None
                return round(float(a) - float(b), 4)
            confronti.append({
                "timeframe": tf,
                "split": "TEST_OOS_2024-2025",
                "regola": nome_regola,
                "baseline": "C_base_piu_sweep_a1_A2",
                "N": r["N"],
                "N_baseline": base["N"],
                "delta_PF": delta(r["PF"], base["PF"]),
                "delta_WR_pct": delta(r["WR_pct"], base["WR_pct"]),
                "delta_expectancy_R": delta(r["expectancy_R"], base["expectancy_R"]),
                "delta_DD_pct": delta(r["DD_pct"], base["DD_pct"]),
                "PF": r["PF"],
                "PF_baseline": base["PF"],
                "expectancy_R": r["expectancy_R"],
                "expectancy_R_baseline": base["expectancy_R"],
                "DD_pct": r["DD_pct"],
                "DD_pct_baseline": base["DD_pct"],
            })

    report = {
        "meta": {
            "titolo": "Campagna OOS A13/A17 - Confluence C + regole ICT (misura)",
            "data_utc": datetime.now(timezone.utc).isoformat(),
            "dati": sorgente_dati,
            "motore": "motore_comune_backtest.py replay M1, stop-before-target stessa candela",
            "sorgente_segnale_candidato": sorgente_segnale,
            "candidato_A13": "Confluence C = base + sweep A1 (A1+A2 sweep richiesto)",
            "regole_A17_confrontate": [r[0] for r in regole],
            "split_oos": {"train": "2022-01-01..2023-12-31", "test": "2024-01-01..2025-12-31", "split_ts_utc": SPLIT_TS},
            "timeframe": timeframes,
            "parametri_fissi": params.come_detto(),
            "metrica_comune": ["N", "WR_pct", "PF", "expectancy_R", "expectancy_eur", "pnl_eur", "DD_pct", "mesi_pos_su_tot"],
            "limiti": [
                "Solo XAUUSD 2022-2025, M15/M30/H1. Nessun ordine reale.",
                "Proxy sessione UTC fisso 07:00-16:00 (DST non gestito) ereditato dal candidato.",
                "MSS score e' PROXY (4 criteri bar-based: sweep, displacement 1.8*mediana50 body>50% entro 5 barre, close oltre swing20, vicino estremo range50). Non usa oggetti live analista_ict/HTF PDH/PDL/sessione.",
                "Premium/Discount: range rolling 200 barre TF, eq 50%, long<eq short>eq (A17).",
                "DD_giorno_pct non ricalcolato per split trade-stream (solo FULL da motore).",
                "Sorgente segnale ablation: pycache locale (sorgente .py assente); logica confermata da disassembly e coerenza con A13.",
                "Costi fissi 0.20 EUR/trade; no slippage/spread variabile.",
            ],
        },
        "righe": righe,
        "confronti_vs_C_oos": confronti,
        "dettagli": dettagli,
    }

    json_path = os.path.join(RISULTATI_DIR, "A13_A17_CAMPAGNA_OOS_2026-12-10.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"JSON: {json_path}")
    return report, json_path


def scrivi_report_md(report: dict) -> str:
    md_path = os.path.join(RISULTATI_DIR, "A13_A17_CAMPAGNA_OOS_2026-12-10.md")
    meta = report["meta"]
    righe = report["righe"]
    confronti = report["confronti_vs_C_oos"]
    lines = []
    lines.append("# A13/A17 - Campagna OOS Confluence C + regole ICT")
    lines.append("")
    lines.append("Misura REALE su storico replay M1. **Nessun ordine reale. Nessuna modifica a ponte/app/live.**")
    lines.append("")
    lines.append(f"- Data misura UTC: {meta['data_utc']}")
    lines.append(f"- Dati: {meta['dati']}")
    lines.append(f"- Motore: {meta['motore']}")
    lines.append(f"- Sorgente segnale candidato: {meta['sorgente_segnale_candidato']}")
    lines.append(f"- Candidato A13: {meta['candidato_A13']}")
    lines.append(f"- Split OOS: train {meta['split_oos']['train']} / test {meta['split_oos']['test']}")
    lines.append(f"- Timeframe: {', '.join(meta['timeframe'])}")
    lines.append("- Parametri fissi: " + ", ".join(f"{k}={v}" for k, v in meta["parametri_fissi"].items()))
    lines.append("")
    lines.append("## Regole confrontate")
    lines.append("")
    lines.append("| regola | significato | nota |")
    lines.append("|---|---|---|")
    lines.append("| A_base_no_sweep | Controllo: base senza sweep A1 | baseline negativa/controllo |")
    lines.append("| C_base_piu_sweep_a1_A2 | Confluence C (A13): base + sweep A1; A2=richiede sweep prima ingresso | candidato |")
    lines.append("| C_plus_mss_score3_proxy | C + MSS score proxy >=3 (0-4) | PROXY bar-based, non modulo live ICT |")
    lines.append("| C_plus_premium_discount | C + long in discount / short in premium (range 200, eq 50%) | regola A17 misurabile |")
    lines.append("| C_plus_pd_e_mss_score3_proxy | C + premium/discount + MSS score proxy >=3 | combinazione restrittiva |")
    lines.append("")
    lines.append("## Metriche (comuni)")
    lines.append("")
    lines.append("| regola | TF | split | N | WR% | PF | expectancy_R | expectancy_EUR | PnL EUR | DD% | mesi+/tot |")
    lines.append("|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in righe:
        pf = "" if r["PF"] is None else f"{r['PF']:.4f}"
        lines.append(
            f"| {r['regola']} | {r['timeframe']} | {r['split']} | {r['N']} | {r['WR_pct']:.2f} | {pf} | {r['expectancy_R']:.4f} | {r['expectancy_eur']:.4f} | {r['pnl_eur']:.2f} | {r['DD_pct']:.2f} | {r['mesi_pos_su_tot']} |"
        )
    lines.append("")
    lines.append("## Confronto OOS vs C (test 2024-2025)")
    lines.append("")
    lines.append("| TF | regola | N | PF | dPF vs C | WR% | dWR | expR | dExpR | DD% | dDD |")
    lines.append("|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for c in confronti:
        pf = "" if c["PF"] is None else f"{c['PF']:.4f}"
        dpf = "" if c["delta_PF"] is None else f"{c['delta_PF']:.4f}"
        lines.append(
            f"| {c['timeframe']} | {c['regola']} | {c['N']} | {pf} | {dpf} | {c['WR_pct'] if 'WR_pct' in c else ''} | {c['delta_WR_pct']} | {c['expectancy_R']:.4f} | {c['delta_expectancy_R']:.4f} | {c['DD_pct']:.2f} | {c['delta_DD_pct']:.4f} |"
        )
    # Fix missing WR_pct in confronti (added below) - compute from rows
    # (confronti already built without WR_pct field in row dict except delta; patch by lookup)
    # rebuild that table properly
    lines2 = []
    lines2.append("| TF | regola | N | PF | dPF vs C | expR | dExpR | DD% | dDD | N base |")
    lines2.append("|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for c in confronti:
        pf = "" if c["PF"] is None else f"{c['PF']:.4f}"
        dpf = "" if c["delta_PF"] is None else f"{c['delta_PF']:.4f}"
        lines2.append(
            f"| {c['timeframe']} | {c['regola']} | {c['N']} | {pf} | {dpf} | {c['expectancy_R']:.4f} | {c['delta_expectancy_R']:.4f} | {c['DD_pct']:.2f} | {c['delta_DD_pct']:.4f} | {c['N_baseline']} |"
        )
    # replace the broken table (from the header line)
    # find and replace
    out = []
    skip = False
    replaced = False
    for i, line in enumerate(lines):
        if line.startswith("| TF | regola | N | PF | dPF vs C | WR%"):
            skip = True
            replaced = True
            out.extend(lines2)
            continue
        if skip:
            if line.startswith("|") :
                continue
            skip = False
        out.append(line)
    lines = out
    if not replaced:
        lines.extend(["", "## Confronto OOS vs C (test 2024-2025)"] + lines2)

    lines.append("")
    lines.append("## Lettura sintetica (fatti)")
    lines.append("")
    # compute facts
    oos_rows = [r for r in righe if r["split"] == "TEST_OOS_2024-2025"]
    for tf in meta["timeframe"]:
        base = next(r for r in oos_rows if r["regola"] == "C_base_piu_sweep_a1_A2" and r["timeframe"] == tf)
        lines.append(f"- {tf} OOS (2024-2025): C base+sweep A1/A2 N={base['N']} PF={base['PF']} WR={base['WR_pct']} expR={base['expectancy_R']} DD={base['DD_pct']}%.")
        for reg in ["A_base_no_sweep", "C_plus_mss_score3_proxy", "C_plus_premium_discount", "C_plus_pd_e_mss_score3_proxy"]:
            rr = next(r for r in oos_rows if r["regola"] == reg and r["timeframe"] == tf)
            lines.append(f"  - {reg}: N={rr['N']} PF={rr['PF']} WR={rr['WR_pct']} expR={rr['expectancy_R']} DD={rr['DD_pct']}% mesi+ {rr['mesi_pos_su_tot']}.")
    lines.append("")
    lines.append("## Limiti (obbligatori)")
    lines.append("")
    for lim in meta["limiti"]:
        lines.append(f"- {lim}")
    lines.append("")
    lines.append("## File")
    lines.append("")
    lines.append("- Script: `laboratorio/ricerca_strategie/a13_a17_campagna_oos.py`")
    lines.append("- JSON: `laboratorio/ricerca_strategie/risultati/A13_A17_CAMPAGNA_OOS_2026-12-10.json`")
    lines.append("- Report: `laboratorio/ricerca_strategie/risultati/A13_A17_CAMPAGNA_OOS_2026-12-10.md`")

    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"MD: {md_path}")
    return md_path


if __name__ == "__main__":
    report, _ = esegui_campagna()
    scrivi_report_md(report)
