"""A6 — Quadro macro giornaliero/settimanale (puro, demo/shadow).

Costruisce un report datato con: DXY, news HIGH, regime rischio, veto/riduzione rischio.
NON blocca esecuzione reale. Solo log/report.
"""
from __future__ import annotations

import json
import urllib.request
from dataclasses import dataclass, asdict
from datetime import datetime, timezone, timedelta
from typing import Any

try:
    from dxy_conferma import valuta_segnale, feed_demo
except Exception:
    from laboratorio.ricerca_strategie.dxy_conferma import valuta_segnale, feed_demo

FEED = "http://127.0.0.1:8001"


@dataclass
class MacroEvento:
    asset: str
    tempo_utc: str
    impatto: str              # "High" | "Medium" | "Low"
    tipo: str                 # "NFP" | "CPI" | "FOMC" | "Earnings" | "Speech" | ...
    valore_precedente: str | None = None
    valore_consenso: str | None = None
    valore_effettivo: str | None = None


@dataclass
class MacroReport:
    data_utc: str
    generato_utc: str
    dxy: dict[str, Any]       # output di valuta_segnale o fallback
    eventi_high_oggi: list[MacroEvento]
    regime_rischio: str       # "risk_on" | "risk_off" | "neutro" | "indefinito"
    regola_applicata: str
    decisione_rischio: str    # "normale" | "riduci_rischio" | "veto"
    dettagli: dict[str, Any]


def _fetch_json(path: str) -> dict | None:
    try:
        with urllib.request.urlopen(FEED + path, timeout=10) as r:
            return json.loads(r.read().decode("utf-8", errors="replace"))
    except Exception:
        return None


def _estrai_news_high(data: dict | None, giorno_utc: str) -> list[MacroEvento]:
    """Estrae eventi HIGH per il giorno UTC dato dal feed /news."""
    if not data or "eventi" not in data:
        return []
    out = []
    for ev in data.get("eventi", []):
        impatto = str(ev.get("impatto", "")).capitalize()
        if impatto != "High":
            continue
        ts = ev.get("timestamp") or ev.get("tempo")
        if not ts:
            continue
        try:
            dt = datetime.fromtimestamp(int(ts), tz=timezone.utc)
        except Exception:
            continue
        if dt.strftime("%Y-%m-%d") != giorno_utc:
            continue
        out.append(MacroEvento(
            asset=ev.get("asset", ""),
            tempo_utc=dt.strftime("%H:%M:%S"),
            impatto=impatto,
            tipo=ev.get("tipo", "Economico"),
            valore_precedente=ev.get("precedente"),
            valore_consenso=ev.get("consenso"),
            valore_effettivo=ev.get("effettivo"),
        ))
    return out


def _calcola_regime_rischio(dxy_out: dict, eventi_high: list[MacroEvento]) -> tuple[str, str, str]:
    """Ritorna (regime, regola, decisione)."""
    # Regola base: se DXY non disponibile -> neutro
    esito_dxy = dxy_out.get("esito", "non disponibile")
    if esito_dxy == "non disponibile":
        return "indefinito", "dxy_non_disponibile", "normale"

    # Se DXY favorevole per USD (dollaro forte) -> risk_on per USD, risk_off per risk assets
    # Semplificato: uso segno DXY + evento HIGH come filtri
    dollaro_su = dxy_out.get("forza", 0) > 0
    n_high = len(eventi_high)

    # Logica dichiarata (sperimentazione):
    # - Se >2 eventi HIGH oggi -> riduci_rischio (incertezza)
    # - Se 1 evento HIGH (es. NFP/FOMC/CPI) + DXY forte -> veto su trade contro dollaro
    # - Altrimenti normale
    if n_high >= 2:
        return "rischio_elevato", "multi_high_events", "riduci_rischio"

    if n_high == 1:
        ev = eventi_high[0]
        tipo_ev = ev.tipo.upper()
        if tipo_ev in ("NFP", "FOMC", "CPI", "PCE", "ISM") and dollaro_su:
            return "evento_critico_dollaro_forte", f"high_{tipo_ev}_dxy_up", "veto"
        return "evento_high_singolo", f"high_{tipo_ev}", "riduci_rischio"

    # Nessun evento HIGH
    if esito_dxy == "favorevole":
        return "risk_on", "dxy_favorevole", "normale"
    if esito_dxy == "sfavorevole":
        return "risk_off", "dxy_sfavorevole", "normale"
    return "neutro", "dxy_neutro", "normale"


def genera_report_macro(
    *,
    asset_riferimento: str = "XAUUSD",
    direzione_riferimento: str = "LONG",
    sessione: str = "tutte",
    timeframe: str = "H1",
    ora_utc: int | None = None,
) -> MacroReport:
    """Genera report macro per data/ora (default ora corrente)."""
    ora_utc = ora_utc or int(datetime.now(timezone.utc).timestamp())
    dt_utc = datetime.fromtimestamp(ora_utc, tz=timezone.utc)
    giorno_utc = dt_utc.strftime("%Y-%m-%d")
    generato_utc = dt_utc.isoformat()

    # DXY
    segnale = {
        "asset": asset_riferimento,
        "direzione": direzione_riferimento,
        "sessione": sessione,
        "timeframe": timeframe,
    }
    dxy_out = valuta_segnale(segnale, feed=feed_demo, ora=ora_utc)

    # News
    news_data = _fetch_json("/news")
    eventi_high = _estrai_news_high(news_data, giorno_utc)

    # Regime
    regime, regola, decisione = _calcola_regime_rischio(dxy_out, eventi_high)

    return MacroReport(
        data_utc=giorno_utc,
        generato_utc=generato_utc,
        dxy=dxy_out,
        eventi_high_oggi=eventi_high,
        regime_rischio=regime,
        regola_applicata=regola,
        decisione_rischio=decisione,
        dettagli={
            "asset_riferimento": asset_riferimento,
            "direzione_riferimento": direzione_riferimento,
            "n_high_events": len(eventi_high),
            "dxy_esito": dxy_out.get("esito"),
            "dxy_fonte": dxy_out.get("fonte"),
        },
    )


def report_a_json(report: MacroReport) -> str:
    d = asdict(report)
    d["eventi_high_oggi"] = [asdict(e) for e in report.eventi_high_oggi]
    return json.dumps(d, ensure_ascii=False, indent=2)


def salva_report_macro(report: MacroReport, path: str | None = None) -> str:
    if path is None:
        path = f"laboratorio/ricerca_strategie/risultati/MACRO_REPORT_{report.data_utc}.json"
    with open(path, "w", encoding="utf-8") as f:
        f.write(report_a_json(report))
    return path
