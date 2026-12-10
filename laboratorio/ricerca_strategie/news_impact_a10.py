"""A10 — Tabella resa per impatto news (puro, solo misura).

Analizza trade chiusi intorno a eventi news per impatto (Medium/High) e finestre
pre/durante/post. Produce metriche per uso in arbitro (shadow).
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any


@dataclass
class TradePerNews:
    ticket: int
    asset: str
    direzione: str          # "buy" | "sell"
    prezzo_apertura: float
    prezzo_chiusura: float
    tempo_apertura_utc: int
    tempo_chiusura_utc: int
    profit_eur: float
    commissione_eur: float
    swap_eur: float


@dataclass
class EventoNews:
    asset: str
    timestamp_utc: int
    impatto: str            # "High" | "Medium" | "Low"
    tipo: str               # "NFP" | "CPI" | "FOMC" | ...
    valore_precedente: str | None = None
    valore_consenso: str | None = None
    valore_effettivo: str | None = None


FINESTRE = {
    "pre": (-3600, 0),      # -1h .. 0
    "durante": (0, 1800),   # 0 .. +30min
    "post": (1800, 14400),  # +30min .. +4h
}


def _in_finestra(t: int, base: int, finestra: tuple[int, int]) -> bool:
    return finestra[0] <= (t - base) <= finestra[1]


def _match_asset(trade_asset: str, news_asset: str) -> bool:
    # Semplificato: match se news asset è substring di trade asset o viceversa
    # oppure se condividono valuta base/quote
    ta = trade_asset.upper()
    na = news_asset.upper()
    if na in ta or ta in na:
        return True
    # EURUSD match con EUR* o *USD
    if len(ta) == 6 and len(na) == 6:
        if ta[:3] == na[:3] or ta[3:] == na[3:]:
            return True
    return False


def classifica_trade_per_news(
    trades: list[TradePerNews],
    eventi: list[EventoNews],
    solo_impatto: list[str] | None = None,
) -> dict[str, Any]:
    """Raggruppa trade per evento/finestra/impatto e calcola metriche."""
    if solo_impatto is None:
        solo_impatto = ["High", "Medium"]

    # Mappa evento -> lista trade per finestra
    per_evento: dict[int, dict[str, list[TradePerNews]]] = defaultdict(
        lambda: defaultdict(list)
    )

    for ev in eventi:
        if ev.impatto not in solo_impatto:
            continue
        for tr in trades:
            if not _match_asset(tr.asset, ev.asset):
                continue
            for nome_fin, (ini, fin) in FINESTRE.items():
                if _in_finestra(tr.tempo_apertura_utc, ev.timestamp_utc, (ini, fin)):
                    per_evento[ev.timestamp_utc][nome_fin].append(tr)

    # Aggrega per impatto/finestra
    risultati: dict[str, dict[str, dict]] = defaultdict(
        lambda: defaultdict(dict)
    )

    for ev_ts, finestre in per_evento.items():
        ev = next(e for e in eventi if e.timestamp_utc == ev_ts)
        impatto = ev.impatto
        for fin, tlist in finestre.items():
            if not tlist:
                continue
            n = len(tlist)
            win = sum(1 for t in tlist if t.profit_eur > 0)
            loss = sum(1 for t in tlist if t.profit_eur < 0)
            be = sum(1 for t in tlist if t.profit_eur == 0)
            pl_eur = sum(t.profit_eur + t.commissione_eur + t.swap_eur for t in tlist)
            pl_pos = sum(t.profit_eur + t.commissione_eur + t.swap_eur for t in tlist if t.profit_eur > 0)
            pl_neg = abs(sum(t.profit_eur + t.commissione_eur + t.swap_eur for t in tlist if t.profit_eur < 0))
            pf = pl_pos / pl_neg if pl_neg > 0 else (float("inf") if pl_pos > 0 else 0.0)
            wr = 100.0 * win / n if n else 0.0
            risultati[impatto][fin] = {
                "N": n,
                "WR_pct": round(wr, 2),
                "PF": round(pf, 2) if pf != float("inf") else "inf",
                "PnL_eur": round(pl_eur, 2),
                "win": win,
                "loss": loss,
                "be": be,
            }

    # Converte defaultdict in dict normale
    out = {}
    for impatto, finestre in risultati.items():
        out[impatto] = dict(finestre)

    return {"per_impatto_finestra": out, "eventi_considerati": len([e for e in eventi if e.impatto in solo_impatto])}


def genera_tabella_news_impact(
    trades: list[TradePerNews],
    eventi: list[EventoNews],
) -> str:
    """Genera tabella markdown per report."""
    res = classifica_trade_per_news(trades, eventi)
    lines = ["# A10 — News Impact Table", "", "| Impatto | Finestra | N | WR% | PF | PnL EUR | Win | Loss | BE |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for impatto in ["High", "Medium"]:
        if impatto not in res["per_impatto_finestra"]:
            continue
        for fin in ["pre", "durante", "post"]:
            m = res["per_impatto_finestra"][impatto].get(fin)
            if not m:
                continue
            lines.append(f"| {impatto} | {fin} | {m['N']} | {m['WR_pct']} | {m['PF']} | {m['PnL_eur']} | {m['win']} | {m['loss']} | {m['be']} |")
    return "\n".join(lines)
