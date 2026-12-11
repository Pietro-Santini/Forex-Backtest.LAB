"""A6 — Quadro macro giornaliero/settimanale (puro, demo/shadow).

Costruisce un report datato con: DXY, news HIGH, regime rischio, veto/riduzione rischio.
NON blocca esecuzione reale. Solo log/report.
"""
from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass, asdict
from datetime import datetime, timezone, timedelta
from typing import Any

try:
    from dxy_conferma import valuta_segnale, feed_demo
except Exception:
    from laboratorio.ricerca_strategie.dxy_conferma import valuta_segnale, feed_demo

FEED_DXY_DEFAULT = "http://127.0.0.1:8001"
NEWS_FEED_DEFAULT = os.environ.get("FBL_NEWS_FEED", "http://127.0.0.1:8000")
FEED = FEED_DXY_DEFAULT  # compat: vecchio nome, usato per DXY/feed demo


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


def _fetch_json(path: str, base_url: str | None = None) -> dict | None:
    base = NEWS_FEED_DEFAULT if base_url is None else base_url
    try:
        with urllib.request.urlopen(base + path, timeout=10) as r:
            return json.loads(r.read().decode("utf-8", errors="replace"))
    except Exception:
        return None


def _parse_dt_utc(val: Any) -> datetime | None:
    if val is None or val == "":
        return None
    # epoch seconds
    if isinstance(val, (int, float)):
        try:
            return datetime.fromtimestamp(int(val), tz=timezone.utc)
        except Exception:
            return None
    txt = str(val).strip()
    if txt.isdigit():
        try:
            return datetime.fromtimestamp(int(txt), tz=timezone.utc)
        except Exception:
            return None
    # ISO 8601 (bridge: "2026-12-07T22:30:00-05:00")
    try:
        iso = txt.replace("Z", "+00:00")
        dt = datetime.fromisoformat(iso)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except Exception:
        return None


def _estrai_news_high(data: dict | None, giorno_utc: str) -> list[MacroEvento]:
    """Estrae eventi HIGH per il giorno UTC dato dal feed /news.

    Supporta due formati:
    - formato interno/mock: {"eventi":[{"impatto","timestamp","asset","tipo",...}]}
    - formato bridge reale: {"events":[{"impact","date","country","title",...}]} (ISO tz)
    """
    if not data:
        return []
    # formato bridge reale
    if isinstance(data.get("events"), list):
        rows = data.get("events", [])
        out: list[MacroEvento] = []
        for ev in rows:
            impatto = str(ev.get("impact", "")).capitalize()
            if impatto != "High":
                continue
            dt = _parse_dt_utc(ev.get("date") or ev.get("time") or ev.get("datetime"))
            if dt is None or dt.strftime("%Y-%m-%d") != giorno_utc:
                continue
            out.append(MacroEvento(
                asset=str(ev.get("country") or ev.get("currency") or ev.get("asset") or ""),
                tempo_utc=dt.strftime("%H:%M:%S"),
                impatto=impatto,
                tipo=str(ev.get("title") or ev.get("tipo") or "Economico"),
                valore_precedente=ev.get("previous"),
                valore_consenso=ev.get("forecast"),
                valore_effettivo=ev.get("actual"),
            ))
        return out

    # formato interno/mock
    if "eventi" not in data:
        return []
    out = []
    for ev in data.get("eventi", []):
        impatto = str(ev.get("impatto", "")).capitalize()
        if impatto != "High":
            continue
        dt = _parse_dt_utc(ev.get("timestamp") or ev.get("tempo"))
        if dt is None or dt.strftime("%Y-%m-%d") != giorno_utc:
            continue
        out.append(MacroEvento(
            asset=str(ev.get("asset", "")),
            tempo_utc=dt.strftime("%H:%M:%S"),
            impatto=impatto,
            tipo=str(ev.get("tipo", "Economico")),
            valore_precedente=ev.get("precedente"),
            valore_consenso=ev.get("consenso"),
            valore_effettivo=ev.get("effettivo"),
        ))
    return out



def classifica_news_strategiche(data: dict | None, ora_utc_ts: int | float | None = None, finestra_pre_min: int = 60, finestra_post_min: int = 60) -> dict[str, Any]:
    """Classifica news medium/high e distingue pre/post (P1-3).

    - pre: evento entro finestra_pre_min nel futuro (attenzione prima).
    - post: evento entro finestra_post_min nel passato (gestione dopo).
    - low ignorati (solo conteggio).
    Non blocca: restituisce azione suggerita.
    """
    eventi = []
    for e in (data or {}).get("events", []):
        imp = str(e.get("impact") or e.get("importance") or e.get("impatto") or "").strip().lower()
        if imp not in ("high", "medium", "low"):
            continue
        dt = _parse_dt_utc(e.get("time") or e.get("ts") or e.get("datetime") or e.get("date"))
        ts = dt.timestamp() if dt else None
        eventi.append(MacroEvento(
            asset=str(e.get("currency") or e.get("asset") or e.get("pair") or ""),
            tempo_utc=dt.isoformat().replace("+00:00", "Z") if dt else str(e.get("time") or e.get("date") or ""),
            impatto=imp.capitalize(),
            tipo=str(e.get("title") or e.get("event") or e.get("tipo") or e.get("name") or ""),
            valore_precedente=e.get("previous"),
            valore_consenso=e.get("forecast") or e.get("consensus"),
            valore_effettivo=e.get("actual"),
        ))
    # attach ts via parallel list
    # rebuild with ts
    rows = []
    for e_raw in (data or {}).get("events", []):
        imp = str(e_raw.get("impact") or e_raw.get("importance") or e_raw.get("impatto") or "").strip().lower()
        if imp not in ("high", "medium", "low"):
            continue
        dt = _parse_dt_utc(e_raw.get("time") or e_raw.get("ts") or e_raw.get("datetime") or e_raw.get("date"))
        ts = dt.timestamp() if dt else None
        ev = MacroEvento(
            asset=str(e_raw.get("currency") or e_raw.get("asset") or e_raw.get("pair") or ""),
            tempo_utc=dt.isoformat().replace("+00:00", "Z") if dt else str(e_raw.get("time") or e_raw.get("date") or ""),
            impatto=imp.capitalize(),
            tipo=str(e_raw.get("title") or e_raw.get("event") or e_raw.get("tipo") or e_raw.get("name") or ""),
            valore_precedente=e_raw.get("previous"),
            valore_consenso=e_raw.get("forecast") or e_raw.get("consensus"),
            valore_effettivo=e_raw.get("actual"),
        )
        rows.append((ts, ev))

    high = [ev for _, ev in rows if ev.impatto.lower() == "high"]
    medium = [ev for _, ev in rows if ev.impatto.lower() == "medium"]
    low = [ev for _, ev in rows if ev.impatto.lower() == "low"]
    pre=[]; post=[]
    now = float(ora_utc_ts) if ora_utc_ts is not None else None
    for ts, ev in rows:
        if ev.impatto.lower() not in ("high", "medium"):
            continue
        if now is None or ts is None:
            continue
        delta_min = (ts - now) / 60.0
        if 0 <= delta_min <= finestra_pre_min:
            pre.append(ev)
        elif -finestra_post_min <= delta_min < 0:
            post.append(ev)
    azione = "NORMALE"
    if any(e.impatto.lower() == "high" for e in pre):
        azione = "RIDUCI_RISCHIO"
    elif any(e.impatto.lower() == "medium" for e in pre) or post:
        azione = "ATTENZIONE"
    return {
        "high": [asdict(e) for e in high],
        "medium": [asdict(e) for e in medium],
        "low_ignorati": len(low),
        "pre": pre,
        "post": post,
        "azione_suggerita": azione,
        "nota": "Classificazione P1-3: pre/post su medium+high, nessun blocco automatico.",
    }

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
    news_fetcher: Any = None,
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
    try:
        dxy_out = valuta_segnale(segnale, feed=feed_demo, ora=ora_utc)
    except Exception:
        dxy_out = {"esito": "indefinito", "forza": None, "motivo": "DXY non disponibile", "fonte": "errore"}

    # News
    news_data = news_fetcher() if callable(news_fetcher) else _fetch_json("/news")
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




def genera_report_settimanale(
    giorno_utc: str | None = None,
    dxy_feed: Any = None,
    news_fetcher: Any = None,
) -> dict[str, Any]:
    """Report macro settimanale (7 giorni) basato sulle fonti disponibili.

    Aggrega il report giornaliero esistente per giorno_fine_utc-6 .. giorno_fine_utc.
    Non è un veto/cablaggio live: solo report/contesto.
    """
    if giorno_utc is None:
        giorno_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    fine = datetime.strptime(giorno_utc, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    giorni = []
    totale_high = 0
    giorni_con_veto = 0
    giorni_con_riduzione = 0
    for i in range(6, -1, -1):
        g_dt = fine - timedelta(days=i)
        g = g_dt.strftime("%Y-%m-%d")
        ora_utc = int(g_dt.replace(hour=12, minute=0, second=0).timestamp())
        rep = genera_report_macro(ora_utc=ora_utc, news_fetcher=news_fetcher)
        high_n = len(rep.eventi_high_oggi)
        totale_high += high_n
        if rep.decisione_rischio == "veto":
            giorni_con_veto += 1
        elif rep.decisione_rischio == "riduci_rischio":
            giorni_con_riduzione += 1
        giorni.append({
            "data_utc": rep.data_utc,
            "regime_rischio": rep.regime_rischio,
            "decisione_rischio": rep.decisione_rischio,
            "eventi_high_n": high_n,
        })
    if giorni_con_veto > 0:
        decisione = "riduci_rischio"
        nota = f"{giorni_con_veto} giorno/i con veto nel periodo; usare cautela settimanale"
    elif giorni_con_riduzione > 0:
        decisione = "riduci_rischio"
        nota = f"{giorni_con_riduzione} giorno/i con riduzione rischio nel periodo"
    else:
        decisione = "normale"
        nota = "nessun veto/riduzione giornaliero nel periodo"
    return {
        "tipo": "settimanale",
        "schema": "macro-report-a6-settimanale-1",
        "giorno_fine_utc": giorno_utc,
        "generato_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "giorni": giorni,
        "totale_eventi_high": totale_high,
        "giorni_con_veto": giorni_con_veto,
        "giorni_con_riduzione_rischio": giorni_con_riduzione,
        "decisione_rischio_settimanale": decisione,
        "nota": nota,
        "fonti": {
            "news": NEWS_FEED_DEFAULT + "/news",
            "dxy": "dxy_conferma.feed_demo (default 127.0.0.1:8001)",
        },
    }

def salva_report_macro(report: MacroReport, path: str | None = None) -> str:
    if path is None:
        path = f"laboratorio/ricerca_strategie/risultati/MACRO_REPORT_{report.data_utc}.json"
    with open(path, "w", encoding="utf-8") as f:
        f.write(report_a_json(report))
    return path
