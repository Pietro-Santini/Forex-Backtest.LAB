# -*- coding: utf-8 -*-
"""Stato persistito della challenge/prop firm (I/O atomico, file JSON).

File: laboratorio/ricerca_strategie/risultati/STATO_CHALLENGE.json
Contiene: equity_iniziale, equity_picco, equity_start_giorno, giorno_chiave,
stato, fase, motivo, aggiornato_utc. Supporta reset.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from typing import Any

QUI = os.path.dirname(os.path.abspath(__file__))
RISULTATI = os.path.join(QUI, "risultati")
PERCORSO_STATO_CHALLENGE = os.path.join(RISULTATI, "STATO_CHALLENGE.json")


def _ora_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _giorno_chiave_utc(ora: datetime | None = None) -> str:
    dt = ora or datetime.now(timezone.utc)
    return dt.strftime("%Y-%m-%d")


def _num(x: Any) -> float | None:
    try:
        v = float(x)
    except Exception:
        return None
    if v != v or v in (float("inf"), float("-inf")):
        return None
    return v


def stato_default() -> dict[str, Any]:
    return {
        "equity_iniziale": None,
        "equity_picco": None,
        "equity_start_giorno": None,
        "equity_base_fase": None,
        "giorno_chiave": None,
        "stato": "libero",
        "contesto": "libero",
        "fase": 0,
        "sfida_superata": False,
        "motivo": None,
        "aggiornato_utc": None,
    }


def _scrivi_atomico(percorso: str, oggetto: dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    tmp = os.path.join(
        os.path.dirname(percorso),
        f".{os.path.basename(percorso)}.{os.getpid()}.tmp",
    )
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(oggetto, f, ensure_ascii=False, indent=2)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, percorso)


def carica_stato_challenge(percorso: str | None = None) -> dict[str, Any]:
    path = percorso or PERCORSO_STATO_CHALLENGE
    try:
        with open(path, "r", encoding="utf-8") as f:
            dati = json.load(f)
    except (OSError, ValueError, TypeError):
        return stato_default()
    if not isinstance(dati, dict):
        return stato_default()
    base = stato_default()
    base.update({k: dati.get(k) for k in base.keys() if k in dati})
    # preserva campi extra utili (metriche, config snapshot) senza imporre schema rigido
    for k, v in dati.items():
        if k not in base:
            base[k] = v
    return base


def salva_stato_challenge(stato: dict[str, Any], percorso: str | None = None) -> dict[str, Any]:
    path = percorso or PERCORSO_STATO_CHALLENGE
    dati = stato_default()
    if isinstance(stato, dict):
        dati.update(stato)
    dati["aggiornato_utc"] = _ora_utc()
    _scrivi_atomico(path, dati)
    return dati


def reset_stato_challenge(
    *,
    equity_iniziale: Any = None,
    percorso: str | None = None,
    motivo: str = "reset",
) -> dict[str, Any]:
    stato = stato_default()
    eq = _num(equity_iniziale)
    if eq is not None and eq > 0:
        stato["equity_iniziale"] = eq
        stato["equity_picco"] = eq
        stato["equity_start_giorno"] = eq
    stato["giorno_chiave"] = _giorno_chiave_utc()
    stato["stato"] = "in_corso" if eq is not None else "libero"
    stato["motivo"] = motivo
    return salva_stato_challenge(stato, percorso=percorso)


def aggiorna_stato_challenge(
    valutazione: dict[str, Any],
    *,
    percorso: str | None = None,
) -> dict[str, Any]:
    """Persiste il risultato di valuta_stato_challenge in forma stabile."""
    prec = carica_stato_challenge(percorso)
    stato = dict(prec)
    if not isinstance(valutazione, dict):
        return salva_stato_challenge(stato, percorso=percorso)
    stato["stato"] = valutazione.get("stato", stato.get("stato"))
    stato["fase"] = valutazione.get("fase_corrente", stato.get("fase", 0))
    stato["motivo"] = valutazione.get("motivo", stato.get("motivo"))
    stato["giorno_chiave"] = valutazione.get("giorno_chiave", stato.get("giorno_chiave"))
    for k in ("equity_iniziale", "equity_picco", "equity_start_giorno", "equity_base_fase", "equity_iniziale_fase"):
        v = _num(valutazione.get(k))
        if v is not None:
            stato[k] = v
    # metriche utili per UI/debug
    for k in ("dd_giornaliero_pct", "dd_totale_pct", "profit_pct", "target_profit_pct",
              "limite_daily_dd_pct", "limite_total_dd_pct", "fase_nome", "modalita",
              "tipo_challenge", "giorni_fase", "contesto", "sfida_superata", "limiti_attivi"):
        if k in valutazione:
            stato[k] = valutazione.get(k)
    return salva_stato_challenge(stato, percorso=percorso)


def equity_snapshot_da_conto(conto: dict[str, Any] | None) -> dict[str, float | None]:
    account = conto.get("account") if isinstance(conto, dict) else None
    if not isinstance(account, dict):
        return {"equity": None, "balance": None, "margin": None}
    return {
        "equity": _num(account.get("equity")),
        "balance": _num(account.get("balance")),
        "margin": _num(account.get("margin")),
    }

def sintesi_challenge_per_health(stato: dict[str, Any] | None) -> dict[str, Any]:
    """Sintesi read-only per /health: espone solo campi utili e stabili."""
    src = stato if isinstance(stato, dict) else {}
    limiti_src = src.get("limiti_attivi") if isinstance(src.get("limiti_attivi"), dict) else {}
    # "attiva": challenge/funded attivi (non libero). Fail-safe: se stato esplicito non libero => attiva.
    modalita = src.get("modalita")
    stato_nome = src.get("stato")
    attiva = bool(modalita == "challenge" or stato_nome in ("in_corso", "superata", "funded", "fallita"))
    contesto = src.get("contesto")
    if not contesto:
        contesto = "libero" if stato_nome in (None, "libero") else ("funded" if stato_nome == "funded" else "challenge")
    fase = {
        "indice": src.get("fase", src.get("fase_corrente")),
        "nome": src.get("fase_nome"),
    }
    # contesto fase1/fase2/funded richiesto: espone nome fase/contesto in modo esplicito
    fase_label = src.get("fase_nome") or contesto
    limiti_attivi = {
        "rischio_per_operazione_pct": limiti_src.get("rischio_per_operazione_pct", src.get("rischio_per_operazione_pct")),
        "max_daily_drawdown_pct": limiti_src.get("max_daily_drawdown_pct", src.get("limite_daily_dd_pct")),
        "max_total_drawdown_pct": limiti_src.get("max_total_drawdown_pct", src.get("limite_total_dd_pct")),
        "dd_cap_pct": limiti_src.get("max_total_drawdown_pct", src.get("limite_total_dd_pct")),
        "max_posizioni_aperte": limiti_src.get("max_posizioni_aperte"),
        "max_margine_pct": limiti_src.get("max_margine_pct"),
        "min_days": limiti_src.get("min_days", src.get("min_days")),
        "giorni_min": limiti_src.get("min_days", src.get("min_days")),
    }
    capitale_iniziale = _num(src.get("equity_iniziale"))
    balance_picco = _num(src.get("equity_picco"))
    return {
        "attiva": attiva,
        "stato": stato_nome,
        "contesto": contesto,
        "fase": fase_label,
        "fase_dettaglio": fase,
        "limiti_attivi": limiti_attivi,
        "motivo_blocco": src.get("motivo"),
        "motivo": src.get("motivo"),
        "capitale_iniziale": capitale_iniziale,
        "balance_picco": balance_picco,
        "equity_iniziale": capitale_iniziale,
        "equity_picco": balance_picco,
        "sfida_superata": bool(src.get("sfida_superata")) if src.get("sfida_superata") is not None else None,
        "aggiornato_utc": src.get("aggiornato_utc"),
    }
