#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Analisi risultati reali (solo lettura dati). Genera REPORT_ANALISI_RISULTATI_REALI_2026-12-07.md
Uso: python laboratorio/ricerca_strategie/analisi_risultati_reali.py
"""
from __future__ import annotations

import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


ROOT = Path(__file__).resolve().parent
RISULTATI = ROOT / "risultati"

P_ML = RISULTATI / "ML_POST_TRADE.json"
P_ESITI = RISULTATI / "ESITI_TRADE_CONDIVISI.json"
P_REGISTRO = RISULTATI / "REGISTRO_TRADE_LIVE.json"
P_EVENTI = RISULTATI / "osserva_trade_eventi.json"
P_OUT = RISULTATI / "REPORT_ANALISI_RISULTATI_REALI_2026-12-07.md"


def load_json(p: Path) -> Any:
    with p.open("r", encoding="utf-8") as f:
        return json.load(f)


def is_num(x: Any) -> bool:
    return isinstance(x, (int, float)) and not (isinstance(x, float) and (x != x))


def parse_utc(s: Any) -> Optional[datetime]:
    if not isinstance(s, str):
        return None
    ss = s.strip()
    if not ss or ss == "dato non disponibile":
        return None
    try:
        if ss.endswith("Z"):
            ss = ss[:-1] + "+00:00"
        dt = datetime.fromisoformat(ss)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        return None


PIP_SIZE_BY_ASSET = {
    "EURUSD": 0.0001,
    "GBPUSD": 0.0001,
    "USDJPY": 0.01,
    "XAUUSD": 0.01,
    "XAGUSD": 0.01,
    "US30": 0.01,
    "US500": 0.01,
}


def pip_size_for(asset: str) -> Optional[float]:
    return PIP_SIZE_BY_ASSET.get(asset)


def dist_pips(entry: Any, sl: Any, asset: str) -> Optional[float]:
    if not is_num(entry) or not is_num(sl):
        return None
    ps = pip_size_for(asset)
    if not ps or ps <= 0:
        return None
    return abs(float(entry) - float(sl)) / ps


def dist_pips_tp(entry: Any, tp: Any, asset: str) -> Optional[float]:
    if not is_num(entry) or not is_num(tp):
        return None
    ps = pip_size_for(asset)
    if not ps or ps <= 0:
        return None
    return abs(float(tp) - float(entry)) / ps


def r_from_prices(entry: Any, sl: Any, close: Any, direction: Any) -> Optional[float]:
    if not (is_num(entry) and is_num(sl) and is_num(close)):
        return None
    entry_f = float(entry)
    sl_f = float(sl)
    close_f = float(close)
    if direction == "BUY":
        risk = entry_f - sl_f
        if risk == 0:
            return None
        return (close_f - entry_f) / risk
    if direction == "SELL":
        risk = sl_f - entry_f
        if risk == 0:
            return None
        return (entry_f - close_f) / risk
    return None


def fmt_pct(x: float) -> str:
    return f"{x:.2f}%"


def group_stats(chiusi: List[Dict[str, Any]], key_fn) -> List[Tuple[str, Dict[str, Any]]]:
    buckets: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for p in chiusi:
        k = key_fn(p)
        buckets[str(k)].append(p)
    rows = []
    for k in sorted(buckets.keys()):
        arr = buckets[k]
        wins = sum(1 for p in arr if p.get("esito") == "WIN")
        losses = sum(1 for p in arr if p.get("esito") == "LOSS")
        bes = sum(1 for p in arr if p.get("esito") == "BE")
        pnl = sum(float(p.get("pnl_eur")) for p in arr if is_num(p.get("pnl_eur")))
        gp = sum(float(p.get("pnl_eur")) for p in arr if is_num(p.get("pnl_eur")) and float(p.get("pnl_eur")) > 0)
        gl = sum(-float(p.get("pnl_eur")) for p in arr if is_num(p.get("pnl_eur")) and float(p.get("pnl_eur")) < 0)
        pf = (gp / gl) if gl > 0 else (float("inf") if gp > 0 else 0.0)
        wr = (wins / len(arr) * 100.0) if arr else 0.0
        rows.append((k, {
            "n": len(arr), "win": wins, "loss": losses, "be": bes,
            "wr_pct": wr, "pnl": pnl, "pf": pf
        }))
    rows.sort(key=lambda x: x[1]["n"], reverse=True)
    return rows


def main() -> None:
    ml = load_json(P_ML)
    esiti = load_json(P_ESITI)
    registro = load_json(P_REGISTRO)
    eventi = load_json(P_EVENTI)

    pos_all = list(ml.get("posizioni", []))
    chiusi = [p for p in pos_all if p.get("stato") == "CHIUSA"]
    aperte = [p for p in pos_all if p.get("stato") != "CHIUSA"]

    st_counts = Counter([p.get("stato") for p in pos_all])
    es_counts_all = Counter([p.get("esito") for p in pos_all])
    es_counts_chiusi = Counter([p.get("esito") for p in chiusi])

    opens = []
    closes = []
    for p in pos_all:
        dt_o = parse_utc(p.get("apertura_utc") or p.get("orario_apertura_utc") or p.get("orario"))
        dt_c = parse_utc(p.get("chiusura_utc"))
        if dt_o:
            opens.append(dt_o)
        if dt_c:
            closes.append(dt_c)
    tmin = min(opens) if opens else None
    tmax_open = max(opens) if opens else None
    tmax_close = max(closes) if closes else None

    pnl_vals = [float(p.get("pnl_eur")) for p in chiusi if is_num(p.get("pnl_eur"))]
    pnl_missing = sum(1 for p in chiusi if not is_num(p.get("pnl_eur")))
    pnl_total_chiusi = sum(pnl_vals) if pnl_vals else 0.0
    gross_profit = sum(v for v in pnl_vals if v > 0)
    gross_loss_abs = sum(-v for v in pnl_vals if v < 0)
    pf = (gross_profit / gross_loss_abs) if gross_loss_abs > 0 else (float("inf") if gross_profit > 0 else 0.0)

    n_chiusi = len(chiusi)
    n_win = es_counts_chiusi.get("WIN", 0)
    n_loss = es_counts_chiusi.get("LOSS", 0)
    n_be = es_counts_chiusi.get("BE", 0)
    n_other_chiusi = n_chiusi - n_win - n_loss - n_be
    wr_all_closed = (n_win / n_chiusi * 100.0) if n_chiusi > 0 else 0.0
    denom_ex_be = n_win + n_loss
    wr_ex_be = (n_win / denom_ex_be * 100.0) if denom_ex_be > 0 else 0.0

    r_list = []
    r_source_counts = Counter()
    for p in chiusi:
        r_used = None
        src = None
        for key in ("r_multiple", "rr_realizzato", "r"):
            v = p.get(key)
            if is_num(v):
                r_used = float(v)
                src = f"campo:{key}"
                break
        if r_used is None:
            r_used = r_from_prices(p.get("entry"), p.get("sl"), p.get("prezzo_chiusura"), p.get("direzione"))
            if r_used is not None:
                src = "calcolato da (entry,sl,prezzo_chiusura,direzione)"
        if r_used is not None:
            r_list.append((r_used, src))
            r_source_counts[src] += 1
        else:
            r_source_counts["non_disponibile"] += 1
    expectancy_r = (sum(r for r, _ in r_list) / len(r_list)) if r_list else None

    rr_nom_list = []
    for p in chiusi:
        e = p.get("entry"); sl = p.get("sl"); tp = p.get("tp")
        if is_num(e) and is_num(sl) and is_num(tp):
            risk = abs(float(e) - float(sl))
            reward = abs(float(tp) - float(e))
            if risk > 0:
                rr_nom_list.append(reward / risk)
    rr_medio_nom = (sum(rr_nom_list) / len(rr_nom_list)) if rr_nom_list else None

    seq = []
    for p in chiusi:
        dt = parse_utc(p.get("chiusura_utc")) or parse_utc(p.get("apertura_utc"))
        v = p.get("pnl_eur")
        if dt and is_num(v):
            seq.append((dt, float(v)))
    seq.sort(key=lambda x: x[0])
    eq = 0.0
    peak = 0.0
    max_dd = 0.0
    for _, v in seq:
        eq += v
        if eq > peak:
            peak = eq
        dd = eq - peak
        if dd < max_dd:
            max_dd = dd

    sl_pips = [d for d in (dist_pips(p.get("entry"), p.get("sl"), p.get("asset") or "") for p in chiusi) if d is not None]
    tp_pips = [d for d in (dist_pips_tp(p.get("entry"), p.get("tp"), p.get("asset") or "") for p in chiusi) if d is not None]
    sl_pips_missing = n_chiusi - len(sl_pips)
    tp_pips_missing = n_chiusi - len(tp_pips)

    def stats_list(arr: List[float]) -> Dict[str, Any]:
        if not arr:
            return {"n": 0}
        arr2 = sorted(arr)
        n = len(arr2)
        med = arr2[n // 2] if n % 2 == 1 else (arr2[n // 2 - 1] + arr2[n // 2]) / 2.0
        return {"n": n, "min": arr2[0], "max": arr2[-1], "media": sum(arr2) / n, "mediana": med}

    sl_pips_stats = stats_list(sl_pips)
    tp_pips_stats = stats_list(tp_pips)

    # Groupings
    by_asset = group_stats(chiusi, lambda p: p.get("asset") or "N/D")
    by_sessione = group_stats(chiusi, lambda p: p.get("sessione") or "N/D")

    def dow_name(p):
        dt = parse_utc(p.get("apertura_utc") or p.get("orario_apertura_utc") or p.get("orario"))
        if not dt:
            return "N/D"
        names = ["Lun", "Mar", "Mer", "Gio", "Ven", "Sab", "Dom"]
        return names[dt.weekday()]
    by_dow = group_stats(chiusi, dow_name)

    def tecnica_key(p):
        t = p.get("tecnica")
        if t and t != "dato non disponibile":
            return t
        s = p.get("strategia")
        if isinstance(s, dict):
            return s.get("nome_formazione") or "N/D"
        if isinstance(s, str) and s:
            return s
        return "N/D"
    by_tecnica = group_stats(chiusi, tecnica_key)

    # Duration
    dur_vals = [float(p.get("durata_minuti")) for p in chiusi if is_num(p.get("durata_minuti"))]
    dur_stats = stats_list(dur_vals)

    # R distribution summary
    r_vals_only = [r for r, _ in r_list]
    r_stats = stats_list(r_vals_only)

    # Profit lost / management signals (from ML fields + eventi)
    n_be_chiusi = n_be
    # chiusi in guadagno ma non WIN? (esito BE o WIN? WIN means win; some may have positive pnl but esito BE rare) - use pnl
    closed_pos_pnl = [p for p in chiusi if is_num(p.get("pnl_eur")) and float(p.get("pnl_eur")) > 0]
    closed_zero_or_neg = [p for p in chiusi if is_num(p.get("pnl_eur")) and float(p.get("pnl_eur")) <= 0]
    # stopped out: motivo_chiusura_normalizzato SL or motivo contains SL
    sl_closed = sum(1 for p in chiusi if (p.get("motivo_chiusura_normalizzato") == "SL") or (isinstance(p.get("motivo_chiusura"), str) and "stop" in p.get("motivo_chiusura","").lower()))
    tp_closed = sum(1 for p in chiusi if (p.get("motivo_chiusura_normalizzato") == "TP") or (isinstance(p.get("motivo_chiusura"), str) and "target" in p.get("motivo_chiusura","").lower()))
    # SL moved
    sl_moved = sum(1 for p in chiusi if isinstance(p.get("sl_spostamenti"), list) and len(p.get("sl_spostamenti")) > 0)
    be_moved = sum(1 for p in chiusi if isinstance(p.get("be_spostamenti"), list) and len(p.get("be_spostamenti")) > 0)
    trailing_moved = sum(1 for p in chiusi if isinstance(p.get("trailing_spostamenti"), list) and len(p.get("trailing_spostamenti")) > 0)
    storico_disp_true = sum(1 for p in chiusi if p.get("storico_sl_be_trailing_disponibile") is True)
    storico_disp_false = sum(1 for p in chiusi if p.get("storico_sl_be_trailing_disponibile") is False)
    # stop_toccato/target_toccato
    stop_toccato_true = sum(1 for p in chiusi if p.get("stop_toccato") is True)
    stop_toccato_false = sum(1 for p in chiusi if p.get("stop_toccato") is False)
    target_toccato_true = sum(1 for p in chiusi if p.get("target_toccato") is True)
    target_toccato_false = sum(1 for p in chiusi if p.get("target_toccato") is False)

    # Eventi: count chiusure_nuova
    eventi_list = eventi if isinstance(eventi, list) else []
    ev_chiusure = [e for e in eventi_list if e.get("tipo") == "chiusura_nuova"]
    # Try to find how many closed with positive pl in eventi that might overlap (not a strict join here)
    ev_pos = sum(1 for e in ev_chiusure if is_num(e.get("pl_eur")) and float(e.get("pl_eur")) > 0)

    # Registro tentativi summary
    tent = registro.get("tentativi", []) if isinstance(registro, dict) else []
    tent_stats = registro.get("statistiche", {}) if isinstance(registro, dict) else {}

    # Build report text
    lines: List[str] = []
    lines.append("# Report analisi risultati reali (Forex Backtest LAB)")
    lines.append("")
    lines.append(f"- Data generazione report: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%SZ')} (UTC)")
    lines.append("- Script riproducibile: `laboratorio/ricerca_strategie/analisi_risultati_reali.py` (da root repo: `python laboratorio/ricerca_strategie/analisi_risultati_reali.py`)")
    lines.append("- Fonti (sola lettura): `ML_POST_TRADE.json`, `ESITI_TRADE_CONDIVISI.json`, `REGISTRO_TRADE_LIVE.json`, `osserva_trade_eventi.json`.")
    lines.append("")
    lines.append("## Numeri chiave (in testa)")
    lines.append("")
    lines.append(f"- **Record ML_POST_TRADE (posizioni totali)**: {len(pos_all)} (misurato). Preliminari coordinatore indicavano 162: **corretto a {len(pos_all)}**.")
    lines.append(f"- **Stati**: {dict(st_counts)}; **esiti (tutti)**: {dict(es_counts_all)}.")
    lines.append(f"- **Chiusi (stato CHIUSA)**: **{n_chiusi}** (esiti: {dict(es_counts_chiusi)}). Non chiusi: **{len(aperte)}** (esclusi da PF/win rate/PnL chiuso sotto salvo nota).")
    if tmin and (tmax_close or tmax_open):
        lines.append(f"- **Periodo aperture**: {tmin.strftime('%Y-%m-%d %H:%M:%SZ')} → {(tmax_open or tmin).strftime('%Y-%m-%d %H:%M:%SZ')}. Ultima chiusura: **{tmax_close.strftime('%Y-%m-%d %H:%M:%SZ') if tmax_close else 'N/D'}**.")
    lines.append("")
    lines.append("### Su chiusi (n={})".format(n_chiusi))
    lines.append("")
    lines.append(f"- **Win rate ufficiale (decisione confermata Q1.1, WR = A)**: **A) WIN / (WIN + LOSS + BE)** (definizione ufficiale unica). Valore: {n_win}/{n_chiusi} = **{wr_all_closed:.2f}%** (WIN su WIN+LOSS+BE). Usare sempre questo come **WR ufficiale** in tutti i report.")
    lines.append(f"- **Win rate B (solo riferimento, esclude BE)**: {n_win}/{denom_ex_be} = **{wr_ex_be:.2f}%**" + ("" if denom_ex_be > 0 else " (n/d).") + " — non sostituisce il WR ufficiale (A).")
    lines.append(f"- **Profit factor (pnl_eur, chiusi)**: {gross_profit:.2f} / {gross_loss_abs:.2f} = **{('∞' if pf == float('inf') else f'{pf:.3f}')}** (pnl_eur mancanti: {pnl_missing}).")
    lines.append(f"- **P/L totale EUR (somma pnl_eur chiusi, numerici)**: **{pnl_total_chiusi:.2f} EUR**. *Nota Q1.3 (confermata): in ML_POST_TRADE `pnl_eur` oggi **non include** commissioni e swap (assenza esplicita). In futuro si testeranno anche su conti/prove **con commissioni e swap**: va **previsto e allineato** l'inserimento dei costi (commissioni, swap/rollover) in modo coerente; **allineare** con `ESITI_TRADE_CONDIVISI` (campi dedicati costi/commissioni/swap quando presenti) e dichiarare sempre se PF/PL sono **lordi** o **netti** dei costi. Finchè non specificato diversamente, numeri da trattare come **al lordo di commissioni e swap**.*")
    lines.append(f"- **Expectancy R**: **{(f'{expectancy_r:.4f} R' if expectancy_r is not None else 'n/d')}** (n={len(r_list)}; fonti R: {dict(r_source_counts)}).")
    lines.append(f"- **R/R medio nominale (|TP-entry|/|entry-SL|)**: **{(f'{rr_medio_nom:.3f}' if rr_medio_nom is not None else 'n/d')}** (n={len(rr_nom_list)}).")
    lines.append(f"- **Drawdown appross. cumulato (serie chiusure, pnl_eur)**: **{max_dd:.2f} EUR** (minimo sotto picco cumulato).")
    lines.append("")
    lines.append("## Metodologia e definizioni (sintesi)")
    lines.append("")
    lines.append("- Chiusi = `stato == \"CHIUSA\"`. Esclusi gli altri da metriche chiuse.")
    lines.append("- **Win rate ufficiale (Q1.1, confermato — definizione A)**: **WR ufficiale = WIN / (WIN + LOSS + BE)**. È la sola definizione da riportare come \"Win rate ufficiale\"; il **Win rate B** (WIN/(WIN+LOSS), esclude BE) è solo riferimento comparativo e **non** sostituisce A.")
    lines.append("- Profit factor: somma profitti positivi / somma |perdite| su `pnl_eur` numerici (chiusi).")
    lines.append("- **Costi (Q1.3, confermato)**: in ML_POST_TRADE `pnl_eur` oggi **non include** commissioni né swap. In futuro si effettueranno test anche su conti/prove **con commissioni e swap**: occorre **prevedere e allineare** i costi nei calcoli (includerli quando disponibili), **allineare** con `ESITI_TRADE_CONDIVISI` (campi dedicati come costi/commissioni/swap se presenti) e dichiarare sempre se PF/PL sono **al lordo** o **al netto** dei costi. Ogni confronto tra periodi/conti deve esplicitare presenza/assenza di costi.")
    lines.append("- R: prima valore numerico tra `r_multiple`, `rr_realizzato`, `r`; altrimenti calcolato da (entry,sl,prezzo_chiusura,direzione).")
    lines.append("- **Timeframe (Q1.4, confermato)**: nei record ML il `timeframe` **non è presente in modo affidabile**. Va **ricavato direttamente dal ponte MT5** (campo/timeframe esposto dalla fonte ponte), da considerare **fonte affidabile** per analisi per timeframe. In assenza di quel campo nei dati ML, non si inferisce il timeframe da altri indizi senza tracciabilità.")
    lines.append("- Pip: pip_size per asset da mappa dichiarata (EURUSD/GBPUSD 0.0001; USDJPY/XAUUSD/XAGUSD/US30/US500 0.01 come osservato in REGISTRO tentativi). Distanza pip = |Δ|/pip_size.")
    lines.append("- **Asset prioritari (Q2.1, confermato)**: test iniziali su **qualsiasi Forex + indici**; focus mirato successivo su **XAUUSD** e altri **indici** selezionati. Il dataset attuale è fortemente sbilanciato (prevalenza XAUUSD): interpretare metriche per asset con cautela fuori da questo perimetro prioritario.")
    lines.append("- **Orario/operatività (Q3.1, confermato)**: riferimento operativo **H24 (orario Roma)**; il sistema è **elastico** e va **calibrato sui dati** (non assumere finestre rigide finchè non supportate dall'evidenza).")
    lines.append("- **Gestione rischio/uscita (Q11.1, confermato)**: massima libertà nella sperimentazione; indicazione suggerita **R/R minimo 1:2** da **calibrare** sui risultati (non vincolo rigido automatico nei dati attuali).")
    lines.append("- **Riferimenti stile prop firm (Q14.1, confermato)**: tenere come riferimento **daily loss** e **max drawdown** (limiti e monitoraggio da impostare in linea con tali vincoli quando applicabili).")
    lines.append("")
    lines.append("## Statistiche per esito (chiusi)")
    lines.append("")
    lines.append("| Esito | n | % su chiusi |")
    lines.append("|---|---:|---:|")
    for ex in ["WIN", "LOSS", "BE", "OPEN", "ALTRO"]:
        c = es_counts_chiusi.get(ex, 0)
        if ex == "ALTRO":
            c = n_other_chiusi
        if c == 0 and ex not in ("WIN","LOSS","BE"):
            continue
        pct = (c / n_chiusi * 100.0) if n_chiusi > 0 else 0.0
        lines.append(f"| {ex} | {c} | {pct:.2f}% |")
    # list any other keys
    for k, v in es_counts_chiusi.items():
        if k not in ("WIN", "LOSS", "BE"):
            lines.append(f"| {k} | {v} | {(v/n_chiusi*100.0):.2f}% |")
    lines.append("")
    lines.append("## Statistiche per asset (chiusi)")
    lines.append("")
    lines.append("| Asset | n | WIN | LOSS | BE | WR% (A) | PnL EUR | PF |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for k, s in by_asset:
        pf_s = ("∞" if s["pf"] == float("inf") else f'{s["pf"]:.3f}')
        lines.append(f"| {k} | {s['n']} | {s['win']} | {s['loss']} | {s['be']} | {s['wr_pct']:.2f}% | {s['pnl']:.2f} | {pf_s} |")
    lines.append("")
    lines.append("## Statistiche per sessione (chiusi)")
    lines.append("")
    lines.append("| Sessione | n | WIN | LOSS | BE | WR% (A) | PnL EUR | PF |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for k, s in by_sessione:
        pf_s = ("∞" if s["pf"] == float("inf") else f'{s["pf"]:.3f}')
        lines.append(f"| {k} | {s['n']} | {s['win']} | {s['loss']} | {s['be']} | {s['wr_pct']:.2f}% | {s['pnl']:.2f} | {pf_s} |")
    lines.append("")
    lines.append("## Statistiche per giorno della settimana (apertura, chiusi)")
    lines.append("")
    lines.append("| Giorno | n | WIN | LOSS | BE | WR% (A) | PnL EUR | PF |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    order_dow = ["Lun", "Mar", "Mer", "Gio", "Ven", "Sab", "Dom", "N/D"]
    by_dow_map = {k: s for k, s in by_dow}
    for dname in order_dow:
        if dname in by_dow_map:
            s = by_dow_map[dname]
            pf_s = ("∞" if s["pf"] == float("inf") else f'{s["pf"]:.3f}')
            lines.append(f"| {dname} | {s['n']} | {s['win']} | {s['loss']} | {s['be']} | {s['wr_pct']:.2f}% | {s['pnl']:.2f} | {pf_s} |")
    lines.append("")
    lines.append("## Statistiche per tecnica/strategia (campo `tecnica` o `strategia.nome_formazione`, chiusi)")
    lines.append("")
    lines.append("| Tecnica/strategia | n | WIN | LOSS | BE | WR% (A) | PnL EUR | PF |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for k, s in by_tecnica[:30]:
        pf_s = ("∞" if s["pf"] == float("inf") else f'{s["pf"]:.3f}')
        lines.append(f"| {k} | {s['n']} | {s['win']} | {s['loss']} | {s['be']} | {s['wr_pct']:.2f}% | {s['pnl']:.2f} | {pf_s} |")
    if len(by_tecnica) > 30:
        lines.append(f"| … | … | … | … | … | … | … | … (altri {len(by_tecnica)-30} gruppi omessi per brevità) |")
    lines.append("")
    lines.append("## Durata (minuti, chiusi)")
    lines.append("")
    if dur_stats["n"] > 0:
        lines.append(f"- n={dur_stats['n']}, min={dur_stats['min']:.2f}, mediana={dur_stats['mediana']:.2f}, media={dur_stats['media']:.2f}, max={dur_stats['max']:.2f}.")
    else:
        lines.append("- Nessun dato numerico di durata disponibile.")
    lines.append("")
    lines.append("## R realizzato (distribuzione sui chiusi con R)")
    lines.append("")
    if r_stats["n"] > 0:
        lines.append(f"- n={r_stats['n']}, min={r_stats['min']:.4f}, mediana={r_stats['mediana']:.4f}, media={r_stats['media']:.4f}, max={r_stats['max']:.4f}.")
    else:
        lines.append("- Nessun R disponibile.")
    lines.append("")
    lines.append("## Distanze entry→SL e entry→TP in pip (chiusi)")
    lines.append("")
    lines.append(f"- SL: calcolati **{sl_pips_stats.get('n',0)}** su {n_chiusi} (mancanti/non calcolabili: **{sl_pips_missing}**). " + (f"min={sl_pips_stats['min']:.2f}, mediana={sl_pips_stats['mediana']:.2f}, media={sl_pips_stats['media']:.2f}, max={sl_pips_stats['max']:.2f} pip." if sl_pips_stats.get('n',0)>0 else ""))
    lines.append(f"- TP: calcolati **{tp_pips_stats.get('n',0)}** su {n_chiusi} (mancanti/non calcolabili: **{tp_pips_missing}**). " + (f"min={tp_pips_stats['min']:.2f}, mediana={tp_pips_stats['mediana']:.2f}, media={tp_pips_stats['media']:.2f}, max={tp_pips_stats['max']:.2f} pip." if tp_pips_stats.get('n',0)>0 else ""))
    lines.append("")
    lines.append("## Analisi “profitto perso” (evidenze dai dati disponibili)")
    lines.append("")
    lines.append("Questa sezione usa solo campi presenti in ML_POST_TRADE e conteggi da `osserva_trade_eventi.json`. **Dove non è ricostruibile in modo onesto, è scritto esplicitamente.**")
    lines.append("")
    lines.append(f"- Chiusi con esito **BE**: **{n_be_chiusi}** (su {n_chiusi}).")
    lines.append(f"- Chiusi con `pnl_eur > 0` (qualsiasi esito, numerico): **{len(closed_pos_pnl)}**; con `pnl_eur <= 0`: **{len(closed_zero_or_neg)}**.")
    lines.append(f"- `motivo_chiusura_normalizzato == \"SL\"` (o testo contiene “stop”): **{sl_closed}**; contiene/indica **TP/target**: **{tp_closed}** (classificazione euristica sui testi disponibili).")
    lines.append(f"- Chiusi con **almeno uno spostamento SL** registrato (`sl_spostamenti` non vuoto): **{sl_moved}**.")
    lines.append(f"- Chiusi con **break-even** registrato (`be_spostamenti` non vuoto): **{be_moved}**.")
    lines.append(f"- Chiusi con **trailing** registrato (`trailing_spostamenti` non vuoto): **{trailing_moved}**.")
    lines.append(f"- `storico_sl_be_trailing_disponibile`: True={storico_disp_true}, False={storico_disp_false}.")
    lines.append(f"- Campi `stop_toccato`: True={stop_toccato_true}, False={stop_toccato_false}, altri/mancanti non contati come True/False sopra.")
    lines.append(f"- Campi `target_toccato`: True={target_toccato_true}, False={target_toccato_false}, altri/mancanti non contati come True/False sopra.")
    lines.append("")
    lines.append("**Eventi (`osserva_trade_eventi.json`, lista di {} elementi)**: eventi di tipo `chiusura_nuova` = **{}**; di questi con `pl_eur > 0` = **{}**. ".format(len(eventi_list), len(ev_chiusure), ev_pos))
    lines.append("Questo file descrive eventi osservati ma **non fornisce in modo uniforme** una ricostruzione completa di “quanti trade hanno toccato il TP e poi sono stati chiusi peggio” né prezzi intrabar dettagliati in tutti i casi: pertanto **non è misurabile in modo affidabile** dal solo contenuto attuale il “profitto perso” per inversione dopo picco, se non tramite analisi manuale/estesa fuori da questo script.")
    lines.append("")
    lines.append("**Sintesi onesta**: dai campi ML emerge che esistono gestioni con BE/trailing/spostamenti SL (numeri sopra), ma **mancano dati strutturati** (es. MFE/MAE per trade, sequenza tick/barra di tocco TP poi ritorno) per quantificare euro persi per “uscita anticipata dal meglio”. → **“Profitto perso stimato in EUR”: non misurabile dai dati attuali** senza fonti aggiuntive (log tick, snapshot intermedi, o campi MFE/MAE).")
    lines.append("")
    lines.append("## Contesto: ESITI_TRADE_CONDIVISI.json (cross-check leggero)")
    lines.append("")
    etrade = esiti.get("trade", []) if isinstance(esiti, dict) else []
    lines.append(f"- Record in `trade`: **{len(etrade)}**. Campo `ticket` presente: sì (esempi letti). Questo dataset è **diverso** per numerosità/finestra da ML_POST_TRADE (65 vs 163): **non** è stato fatto un join completo ticket-per-ticket in questo report automatico; usare solo come riferimento/incrocio manuale se serve.")
    lines.append("")
    lines.append("## Contesto: REGISTRO_TRADE_LIVE.json (tentativi)")
    lines.append("")
    lines.append(f"- `tentativi`: **{len(tent)}** record (opportunità/registrazioni). `statistiche` (riassunto nel file): {json.dumps(tent_stats, ensure_ascii=False) if tent_stats else 'n/d'}.")
    lines.append("- Questi **non** sono trade chiusi con P/L finale nello stesso senso di ML: vanno letti come contesto di flusso/filtri, non come risultato economico chiuso.")
    lines.append("")
    lines.append("## Tabella sintetica “cosa va bene / cosa va male” (solo dove n sufficiente)")
    lines.append("")
    lines.append("Soglia indicativa usata qui: commenti qualitativi solo se **n ≥ 10** nel gruppo (altrove “campione ridotto, non conclusivo”).")
    lines.append("")
    # simple heuristics
    lines.append("**Per asset (chiusi):**")
    for k, s in by_asset:
        if s["n"] < 10:
            lines.append(f"- {k}: n={s['n']} (campione ridotto) — dati insufficienti per conclusioni stabili.")
        else:
            note = "critico" if s["pnl"] < 0 and s["wr_pct"] < 45 else ("da monitorare" if s["pnl"] < 0 else "migliore contesto")
            lines.append(f"- {k}: n={s['n']}, WR(A)={s['wr_pct']:.1f}%, PnL={s['pnl']:.2f} EUR, PF={('∞' if s['pf']==float('inf') else f'{s['pf']:.2f}')} → {note}.")
    lines.append("")
    lines.append("**Per sessione:**")
    for k, s in by_sessione:
        if s["n"] < 10:
            lines.append(f"- {k}: n={s['n']} (campione ridotto).")
        else:
            lines.append(f"- {k}: n={s['n']}, WR(A)={s['wr_pct']:.1f}%, PnL={s['pnl']:.2f} EUR, PF={('∞' if s['pf']==float('inf') else f'{s['pf']:.2f}')}.")
    lines.append("")
    lines.append("## Note confermate / domande aperte residue")
    lines.append("")
    lines.append("1. **Win rate (Q1.1, confermato)**: definizione ufficiale **A) WIN/(WIN+LOSS+BE)**. Nei report usare questa come WR principale (B solo riferimento).")
    lines.append("2. **P/L e costi (Q1.3, confermato)**: in ML `pnl_eur` oggi **senza commissioni/swap**. Futuri test su conti/prove **con commissioni/swap**: prevedere e allineare i costi; allineare con ESITI_TRADE_CONDIVISI quando presenti. Dichiarare sempre lordo/netto.")
    lines.append("3. **Timeframe (Q1.4, confermato)**: assente nei record ML; ricavarlo **direttamente dal ponte MT5** (campo affidabile della fonte ponte).")
    lines.append("4. **Periodo/contenitore dati**: questi record ML coprono una finestra breve (pochi giorni): valutare se ampliare il campione a un periodo più lungo prima di conclusioni stabili.")
    lines.append("5. **Asset (Q2.1, confermato)**: test su **qualsiasi Forex + indici**, poi focus mirato (es. **XAUUSD** e altri indici). Attuale sbilanciamento verso XAUUSD da tenere a mente.")
    lines.append("6. **Orari (Q3.1, confermato)**: **H24 Roma**, sistema **elastico** da calibrare sui dati.")
    lines.append("7. **Rischio/exit logic (Q11.1, confermato)**: massima libertà; suggerito **R/R minimo 1:2** da calibrare.")
    lines.append("8. **Prop firm (Q14.1, confermato)**: riferimenti **daily loss** e **max drawdown** da considerare nei limiti/monitoraggio.")
    lines.append("9. **“Profitto perso”**: servono MFE/MAE o log di tocco TP prima uscita per quantificarlo in EUR; ad oggi **non misurabile** dai dati presenti.")
    lines.append("10. **Allineamento ML vs ESITI**: valutare join ufficiale per `ticket` e riconciliazione PnL/esiti divergenti.")
    lines.append("")
    lines.append("---")
    lines.append(f"*Fine report generato automaticamente da `analisi_risultati_reali.py` il {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%SZ')}.*")

    P_OUT.write_text("\n".join(lines), encoding="utf-8")
    print("Wrote full report to", P_OUT)


if __name__ == "__main__":
    main()
