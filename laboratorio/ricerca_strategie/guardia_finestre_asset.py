"""Guardia Finestre Asset-Specific - Pattern 4 (Blocco A, derivato da A5/A10).

Valida se l'orario corrente rientra in finestre favorevoli per quell'asset.
Basato su baseline RAW 816: XAUUSD 06-10 UTC PF 1.42-2.08 vs 10-18 UTC PF 0.20-0.50.
Confluence C hardcoda sessione NY 13-21 UTC, manca finestre asset-specifiche.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


# Finestre favorevoli per asset (ora UTC inizio, ora UTC fine) - basate su A2_MISURE_BASELINE_816
FINESTRE_ASSET_DEFAULT = {
    "XAUUSD": [(6, 10)],        # 06-10 UTC: PF 1.42-2.08, WR 57-59%
    "XAGUSD": [(8, 12), (13, 17)],  # ipotetico, da validare
    "EURUSD": [(7, 11), (13, 17)],  # Londra + NY overlap
    "GBPUSD": [(7, 11), (13, 17)],  # Londra + NY overlap
    "USDJPY": [(0, 3), (12, 15)],   # Asia + NY pomeriggio
    "US30": [(13, 17), (17, 20)],   # NY session
    "US500": [(13, 17), (17, 20)],  # NY session
}


def valuta_finestra_asset(
    *,
    asset: str,
    timestamp: int | None = None,
    finestre_asset: dict[str, list[tuple[int, int]]] | None = None,
    modalita: str = "boost",  # "boost" = favorisce, "block" = blocca fuori finestra
) -> dict[str, Any]:
    """Valuta se orario corrente è in finestra favorevole per asset.

    Args:
        asset: simbolo (es. XAUUSD)
        timestamp: timestamp UTC (default now)
        finestre_asset: dict asset -> lista (ora_inizio, ora_fine) UTC
        modalita: "boost" (solo favorisce, non blocca) o "block" (blocca fuori finestra)

    Returns:
        dict con ok, motivo, in_finestra (bool), finestra_attiva (tuple), ora_utc (int)
    """
    if timestamp is None:
        timestamp = int(datetime.now(timezone.utc).timestamp())

    try:
        dt = datetime.fromtimestamp(timestamp, tz=timezone.utc)
    except Exception:
        return {"ok": False, "motivo": "timestamp non valido", "in_finestra": False}

    ora_utc = dt.hour
    finestre = finestre_asset or FINESTRE_ASSET_DEFAULT
    asset_finestre = finestre.get(asset.upper(), [])

    in_finestra = any(inizio <= ora_utc < fine for inizio, fine in asset_finestre)

    if in_finestra:
        finestra_attiva = next((f for f in asset_finestre if f[0] <= ora_utc < f[1]), None)
        return {
            "ok": True,
            "motivo": f"Finestra favorevole {asset} {finestra_attiva[0]:02d}-{finestra_attiva[1]:02d} UTC",
            "in_finestra": True,
            "finestra_attiva": finestra_attiva,
            "ora_utc": ora_utc,
        }

    # Fuori finestra
    if modalita == "block":
        return {
            "ok": False,
            "motivo": f"Fuori finestra favorevole {asset} (ora {ora_utc:02d} UTC). Finestre: {asset_finestre}",
            "in_finestra": False,
            "finestra_attiva": None,
            "ora_utc": ora_utc,
        }
    else:  # boost mode: solo favorisce, non blocca
        return {
            "ok": True,
            "motivo": f"Fuori finestra favorevole {asset} (ora {ora_utc:02d} UTC) - modalità boost: non blocca",
            "in_finestra": False,
            "finestra_attiva": None,
            "ora_utc": ora_utc,
        }


def calcola_statistiche_finestra(
    trades: list[dict],
    asset: str,
    timestamp_field: str = "timeOpen",
) -> dict[str, Any]:
    """Calcola WR/PF per finestre orarie (2h bins) per un asset.

    Args:
        trades: lista trade con timestamp_field e profit
        asset: filtra per asset
        timestamp_field: chiave timestamp

    Returns:
        dict fascia_oraria -> {N, WR, PF, profitto}
    """
    from collections import defaultdict

    stats = defaultdict(lambda: {"N": 0, "win": 0, "loss": 0, "profitto": 0.0})

    for tr in trades:
        if tr.get("symbol") != asset:
            continue
        ts = tr.get(timestamp_field)
        profit = tr.get("profit", 0)
        if ts is None:
            continue
        try:
            ora = datetime.fromtimestamp(int(ts), tz=timezone.utc).hour
        except Exception:
            continue
        fascia = (ora // 2) * 2  # bin 2h: 0,2,4...22
        key = f"{fascia:02d}-{fascia+2:02d}"
        s = stats[key]
        s["N"] += 1
        s["profitto"] += float(profit)
        if profit > 0:
            s["win"] += 1
        elif profit < 0:
            s["loss"] += 1

    out = {}
    for key, s in sorted(stats.items()):
        n = s["N"]
        wr = 100.0 * s["win"] / n if n else 0.0
        pf = s["win"] / s["loss"] if s["loss"] > 0 else (float("inf") if s["win"] > 0 else 0.0)
        out[key] = {"N": n, "WR": round(wr, 2), "PF": round(pf, 2), "profitto": round(s["profitto"], 2)}

    return out


def genera_mappa_finestre_da_trades(
    trades: list[dict],
    min_trades_per_fascia: int = 30,
) -> dict[str, list[tuple[int, int]]]:
    """Genera mappa finestre favorevoli da dati trade storici.

    Args:
        trades: lista trade
        min_trades_per_fascia: minimo trade per considerare fascia affidabile

    Returns:
        dict asset -> lista (inizio, fine) UTC
    """
    from collections import defaultdict

    asset_fasce = defaultdict(lambda: defaultdict(lambda: {"N": 0, "win": 0, "loss": 0}))

    for tr in trades:
        asset = tr.get("symbol", "").upper()
        ts = tr.get("timeOpen")
        profit = tr.get("profit", 0)
        if not asset or ts is None:
            continue
        try:
            ora = datetime.fromtimestamp(int(ts), tz=timezone.utc).hour
        except Exception:
            continue
        fascia = (ora // 2) * 2
        key = f"{fascia:02d}-{fascia+2:02d}"
        s = asset_fasce[asset][key]
        s["N"] += 1
        if profit > 0:
            s["win"] += 1
        elif profit < 0:
            s["loss"] += 1

    out = {}
    for asset, fasce in asset_fasce.items():
        finestre = []
        for key in sorted(fasce.keys()):
            s = fasce[key]
            if s["N"] >= min_trades_per_fascia:
                wr = 100.0 * s["win"] / s["N"] if s["N"] else 0
                pf = s["win"] / s["loss"] if s["loss"] > 0 else (float("inf") if s["win"] > 0 else 0)
                if pf >= 1.0 and wr >= 50.0:  # criteri minimi
                    inizio = int(key.split("-")[0])
                    fine = int(key.split("-")[1])
                    finestre.append((inizio, fine))
        # Unifica finestre adiacenti
        finestre_unite = []
        for f in sorted(finestre):
            if not finestre_unite or f[0] > finestre_unite[-1][1]:
                finestre_unite.append(list(f))
            else:
                finestre_unite[-1][1] = f[1]
        out[asset] = [tuple(f) for f in finestre_unite]

    return out
