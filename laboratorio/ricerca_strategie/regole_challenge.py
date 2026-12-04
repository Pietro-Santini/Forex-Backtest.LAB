# -*- coding: utf-8 -*-
"""Regole conto libero vs prop firm/challenge (modulo puro, nessun I/O, nessun ordine).

Modello:
- modalita: "libero" | "challenge"
- tipo_challenge: "instant" | "one_step" | "two_step"
- fasi: lista ordinata; ogni fase può avere target_profit_pct, max_daily_drawdown_pct,
  max_total_drawdown_pct, min_days. Se fasi manca, viene derivata da tipo_challenge.
- limiti globali challenge: max_daily_drawdown_pct, max_total_drawdown_pct,
  max_posizioni_aperte, max_margine_pct (None = nessun limite), rischio_per_operazione_pct.
- total_drawdown_tipo: "iniziale" (default) o "picco" (trailing dal picco equity).

Stati challenge: "in_corso" | "superata" | "fallita". Modalità libero: "libero".
Il fallimento su DD giornaliero o totale è terminale finché non si chiama reset_challenge.
"""

from __future__ import annotations

import copy
import math
from typing import Any

STATI_TERMINALI = {"superata", "fallita"}
MODALITA_VALIDE = {"libero", "challenge"}
TIPI_CHALLENGE_VALIDI = {"instant", "one_step", "two_step"}
TIPI_DD_TOTALI_VALIDI = {"iniziale", "picco"}


def _num(x: Any) -> float | None:
    try:
        v = float(x)
    except Exception:
        return None
    if not math.isfinite(v):
        return None
    return v


def _int(x: Any) -> int | None:
    v = _num(x)
    if v is None:
        return None
    return int(v)


def _pct(x: Any, default: float | None = None) -> float | None:
    v = _num(x)
    if v is None:
        return default
    return v


def default_config() -> dict[str, Any]:
    """Default sensati e configurabili. Nessun valore è imposto come vincolo nascosto."""
    return {
        "modalita": "libero",
        "tipo_challenge": "one_step",
        "max_daily_drawdown_pct": 5.0,
        "max_total_drawdown_pct": 10.0,
        "total_drawdown_tipo": "iniziale",
        "target_profit_pct": 10.0,
        "max_posizioni_aperte": 5,
        "max_margine_pct": None,
        "rischio_per_operazione_pct": 0.5,
        "fasi": None,
    }


def _default_fasi(tipo: str, cfg: dict[str, Any]) -> list[dict[str, Any]]:
    daily = _pct(cfg.get("max_daily_drawdown_pct"), 5.0)
    total = _pct(cfg.get("max_total_drawdown_pct"), 10.0)
    target = _pct(cfg.get("target_profit_pct"), 10.0)
    if tipo == "instant":
        return [
            {
                "nome": "instant",
                "target_profit_pct": target if target is not None else 10.0,
                "max_daily_drawdown_pct": daily,
                "max_total_drawdown_pct": total,
                "min_days": 0,
            }
        ]
    if tipo == "two_step":
        # Default sensati: 8%/5% se l'utente non specifica fasi; ma il target globale
        # resta configurabile tramite fasi esplicite.
        t1 = _pct(cfg.get("target_fase1_profit_pct"), 8.0)
        t2 = _pct(cfg.get("target_fase2_profit_pct"), 5.0)
        return [
            {
                "nome": "fase1",
                "target_profit_pct": t1 if t1 is not None else 8.0,
                "max_daily_drawdown_pct": daily,
                "max_total_drawdown_pct": total,
                "min_days": 0,
            },
            {
                "nome": "fase2",
                "target_profit_pct": t2 if t2 is not None else 5.0,
                "max_daily_drawdown_pct": daily,
                "max_total_drawdown_pct": total,
                "min_days": 0,
            },
        ]
    # one_step
    return [
        {
            "nome": "fase1",
            "target_profit_pct": target if target is not None else 10.0,
            "max_daily_drawdown_pct": daily,
            "max_total_drawdown_pct": total,
            "min_days": 0,
        }
    ]


def _normalizza_fase(fase: Any, cfg: dict[str, Any], idx: int) -> dict[str, Any]:
    f = fase if isinstance(fase, dict) else {}
    daily = _pct(cfg.get("max_daily_drawdown_pct"), 5.0)
    total = _pct(cfg.get("max_total_drawdown_pct"), 10.0)
    target = _pct(cfg.get("target_profit_pct"), 10.0)
    nome = f.get("nome")
    if not isinstance(nome, str) or not nome.strip():
        nome = f"fase{idx + 1}"
    return {
        "nome": nome.strip(),
        "target_profit_pct": _pct(f.get("target_profit_pct"), target),
        "max_daily_drawdown_pct": _pct(f.get("max_daily_drawdown_pct"), daily),
        "max_total_drawdown_pct": _pct(f.get("max_total_drawdown_pct"), total),
        "min_days": max(0, _int(f.get("min_days")) or 0),
    }


def normalizza_config(config: dict[str, Any] | None) -> dict[str, Any]:
    """Normalizza config tollerando campi mancanti/invalidi. Non muta l'input."""
    raw = copy.deepcopy(config) if isinstance(config, dict) else {}
    d = default_config()

    modalita = raw.get("modalita", d["modalita"])
    if not isinstance(modalita, str):
        modalita = d["modalita"]
    modalita = modalita.strip().lower()
    if modalita not in MODALITA_VALIDE:
        modalita = d["modalita"]

    tipo = raw.get("tipo_challenge", d["tipo_challenge"])
    if not isinstance(tipo, str):
        tipo = d["tipo_challenge"]
    tipo = tipo.strip().lower()
    if tipo not in TIPI_CHALLENGE_VALIDI:
        tipo = d["tipo_challenge"]

    total_tipo = raw.get("total_drawdown_tipo", d["total_drawdown_tipo"])
    if not isinstance(total_tipo, str):
        total_tipo = d["total_drawdown_tipo"]
    total_tipo = total_tipo.strip().lower()
    if total_tipo not in TIPI_DD_TOTALI_VALIDI:
        total_tipo = d["total_drawdown_tipo"]

    max_margine = raw.get("max_margine_pct", d["max_margine_pct"])
    max_margine_n = _num(max_margine)
    # None, "", 0 o negativo => nessun limite margine
    if max_margine is None or max_margine == "" or (max_margine_n is not None and max_margine_n <= 0):
        max_margine_out = None
    else:
        max_margine_out = max_margine_n

    max_pos = _int(raw.get("max_posizioni_aperte", d["max_posizioni_aperte"]))
    if max_pos is None or max_pos <= 0:
        max_pos = int(d["max_posizioni_aperte"])

    rischio = _pct(raw.get("rischio_per_operazione_pct"), d["rischio_per_operazione_pct"])
    if rischio is None or rischio <= 0:
        rischio = float(d["rischio_per_operazione_pct"])

    out = {
        "modalita": modalita,
        "tipo_challenge": tipo,
        "max_daily_drawdown_pct": _pct(raw.get("max_daily_drawdown_pct"), d["max_daily_drawdown_pct"]),
        "max_total_drawdown_pct": _pct(raw.get("max_total_drawdown_pct"), d["max_total_drawdown_pct"]),
        "total_drawdown_tipo": total_tipo,
        "target_profit_pct": _pct(raw.get("target_profit_pct"), d["target_profit_pct"]),
        "max_posizioni_aperte": max_pos,
        "max_margine_pct": max_margine_out,
        "rischio_per_operazione_pct": rischio,
    }
    # conserva chiavi extra utili ma non impone semantica
    for k in ("target_fase1_profit_pct", "target_fase2_profit_pct"):
        if k in raw:
            out[k] = _pct(raw.get(k), None)

    fasi_raw = raw.get("fasi")
    if isinstance(fasi_raw, list) and fasi_raw:
        out["fasi"] = [_normalizza_fase(f, out, i) for i, f in enumerate(fasi_raw)]
    else:
        out["fasi"] = _default_fasi(tipo, out)

    # sane defaults for DD limits
    if out["max_daily_drawdown_pct"] is None or out["max_daily_drawdown_pct"] <= 0:
        out["max_daily_drawdown_pct"] = float(d["max_daily_drawdown_pct"])
    if out["max_total_drawdown_pct"] is None or out["max_total_drawdown_pct"] <= 0:
        out["max_total_drawdown_pct"] = float(d["max_total_drawdown_pct"])
    for f in out["fasi"]:
        if f["max_daily_drawdown_pct"] is None or f["max_daily_drawdown_pct"] <= 0:
            f["max_daily_drawdown_pct"] = out["max_daily_drawdown_pct"]
        if f["max_total_drawdown_pct"] is None or f["max_total_drawdown_pct"] <= 0:
            f["max_total_drawdown_pct"] = out["max_total_drawdown_pct"]
        if f["target_profit_pct"] is None:
            f["target_profit_pct"] = out["target_profit_pct"]

    return out


def _stato_base(cfg: dict[str, Any]) -> dict[str, Any]:
    return {
        "modalita": cfg["modalita"],
        "tipo_challenge": cfg["tipo_challenge"],
        "stato": "libero" if cfg["modalita"] == "libero" else "in_corso",
        "fase_corrente": 0,
        "fase_nome": cfg["fasi"][0]["nome"] if cfg.get("fasi") else None,
        "motivo": None,
        "giorno_chiave": None,
        "equity_iniziale": None,
        "equity_start_giorno": None,
        "equity_picco": None,
        "dd_giornaliero_pct": 0.0,
        "dd_totale_pct": 0.0,
        "profit_pct": 0.0,
        "target_profit_pct": cfg["fasi"][0]["target_profit_pct"] if cfg.get("fasi") else None,
        "limite_daily_dd_pct": cfg["fasi"][0]["max_daily_drawdown_pct"] if cfg.get("fasi") else None,
        "limite_total_dd_pct": cfg["fasi"][0]["max_total_drawdown_pct"] if cfg.get("fasi") else None,
    }


def reset_challenge(
    stato_precedente: dict[str, Any] | None = None,
    equity_iniziale_nuovo: float | None = None,
    config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Resetta lo stato della challenge. Supporta ripartenza da capo dopo fallimento."""
    cfg = normalizza_config(config)
    stato = _stato_base(cfg)
    eq = _num(equity_iniziale_nuovo)
    if eq is None and isinstance(stato_precedente, dict):
        eq = _num(stato_precedente.get("equity_iniziale"))
    if eq is not None and eq > 0:
        stato["equity_iniziale"] = eq
        stato["equity_picco"] = eq
        stato["equity_start_giorno"] = eq
    stato["motivo"] = "reset"
    return stato


def _fase_corrente(cfg: dict[str, Any], stato: dict[str, Any]) -> tuple[int, dict[str, Any]]:
    fasi = cfg.get("fasi") or _default_fasi(cfg.get("tipo_challenge", "one_step"), cfg)
    idx = _int(stato.get("fase_corrente"))
    if idx is None or idx < 0:
        idx = 0
    if idx >= len(fasi):
        idx = len(fasi) - 1
    return idx, fasi[idx]


def valuta_stato_challenge(
    config: dict[str, Any] | None,
    equity_iniziale: Any,
    equity_corrente: Any,
    equity_picco: Any,
    equity_start_giorno: Any,
    giorno_corrente_chiave: Any = None,
    stato_precedente: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Valuta stato challenge/libero. Funzione pura.

    Ritorna dict con: stato, motivo, modalita, tipo_challenge, fase_corrente, fase_nome,
    dd_giornaliero_pct, dd_totale_pct, profit_pct, target_profit_pct, metriche.
    """
    cfg = normalizza_config(config)
    prev = copy.deepcopy(stato_precedente) if isinstance(stato_precedente, dict) else {}
    stato = _stato_base(cfg)
    # eredita progressione fase se coerente
    prev_fase = _int(prev.get("fase_corrente"))
    if prev_fase is not None and 0 <= prev_fase < len(cfg["fasi"]):
        stato["fase_corrente"] = prev_fase
        stato["fase_nome"] = cfg["fasi"][prev_fase]["nome"]
        stato["target_profit_pct"] = cfg["fasi"][prev_fase]["target_profit_pct"]
        stato["limite_daily_dd_pct"] = cfg["fasi"][prev_fase]["max_daily_drawdown_pct"]
        stato["limite_total_dd_pct"] = cfg["fasi"][prev_fase]["max_total_drawdown_pct"]

    eq_i = _num(equity_iniziale)
    eq_c = _num(equity_corrente)
    eq_p = _num(equity_picco)
    eq_g = _num(equity_start_giorno)

    # fallback da stato precedente se input mancanti
    if eq_i is None:
        eq_i = _num(prev.get("equity_iniziale"))
    if eq_p is None:
        eq_p = _num(prev.get("equity_picco"))
    if eq_g is None:
        eq_g = _num(prev.get("equity_start_giorno"))

    stato["equity_iniziale"] = eq_i
    stato["equity_corrente"] = eq_c
    stato["giorno_chiave"] = giorno_corrente_chiave

    if cfg["modalita"] == "libero":
        stato["stato"] = "libero"
        stato["motivo"] = "conto libero: nessun limite challenge applicato"
        stato["equity_picco"] = eq_p if eq_p is not None else eq_c
        stato["equity_start_giorno"] = eq_g if eq_g is not None else eq_c
        stato["metriche"] = {
            "dd_giornaliero_pct": 0.0,
            "dd_totale_pct": 0.0,
            "profit_pct": _profit_pct(eq_i, eq_c),
        }
        stato["profit_pct"] = stato["metriche"]["profit_pct"]
        return stato

    # Terminale: mantiene fallita/superata salvo reset esplicito
    prev_stato = prev.get("stato")
    if prev_stato in STATI_TERMINALI:
        stato["stato"] = prev_stato
        stato["motivo"] = prev.get("motivo") or f"stato terminale: {prev_stato}"
        stato["equity_picco"] = eq_p if eq_p is not None else prev.get("equity_picco")
        stato["equity_start_giorno"] = eq_g if eq_g is not None else prev.get("equity_start_giorno")
        stato["dd_giornaliero_pct"] = float(_num(prev.get("dd_giornaliero_pct")) or 0.0)
        stato["dd_totale_pct"] = float(_num(prev.get("dd_totale_pct")) or 0.0)
        stato["profit_pct"] = float(_num(prev.get("profit_pct")) or _profit_pct(eq_i, eq_c))
        stato["metriche"] = {
            "dd_giornaliero_pct": stato["dd_giornaliero_pct"],
            "dd_totale_pct": stato["dd_totale_pct"],
            "profit_pct": stato["profit_pct"],
        }
        return stato

    # Gestione cambio giorno: se la chiave giorno cambia, start giorno = equity corrente/preferita
    prev_giorno = prev.get("giorno_chiave")
    if giorno_corrente_chiave is not None and prev_giorno != giorno_corrente_chiave:
        # nuovo giorno: il caller dovrebbe passare equity_start_giorno; se no, usa equity_corrente
        if eq_g is None:
            eq_g = eq_c

    if eq_i is None or eq_i <= 0:
        stato["stato"] = "in_corso"
        stato["motivo"] = "equity iniziale non valida: stato non valutabile, nessun blocco automatico"
        stato["metriche"] = {"dd_giornaliero_pct": 0.0, "dd_totale_pct": 0.0, "profit_pct": 0.0}
        return stato
    if eq_c is None:
        eq_c = eq_i
        stato["equity_corrente"] = eq_c
    if eq_p is None:
        eq_p = max(eq_i, eq_c)
    eq_p = max(eq_p, eq_c, eq_i)
    if eq_g is None or eq_g <= 0:
        eq_g = eq_c

    stato["equity_picco"] = eq_p
    stato["equity_start_giorno"] = eq_g

    fase_idx, fase = _fase_corrente(cfg, stato)
    stato["fase_corrente"] = fase_idx
    stato["fase_nome"] = fase["nome"]
    stato["target_profit_pct"] = fase["target_profit_pct"]
    stato["limite_daily_dd_pct"] = fase["max_daily_drawdown_pct"]
    stato["limite_total_dd_pct"] = fase["max_total_drawdown_pct"]

    dd_giornaliero = max(0.0, (eq_g - eq_c) / eq_g * 100.0) if eq_g > 0 else 0.0
    if cfg["total_drawdown_tipo"] == "picco":
        base_tot = eq_p if eq_p > 0 else eq_i
        dd_totale = max(0.0, (base_tot - eq_c) / base_tot * 100.0) if base_tot > 0 else 0.0
    else:
        dd_totale = max(0.0, (eq_i - eq_c) / eq_i * 100.0) if eq_i > 0 else 0.0
    profit_pct = _profit_pct(eq_i, eq_c)

    stato["dd_giornaliero_pct"] = round(dd_giornaliero, 6)
    stato["dd_totale_pct"] = round(dd_totale, 6)
    stato["profit_pct"] = round(profit_pct, 6)
    stato["metriche"] = {
        "dd_giornaliero_pct": stato["dd_giornaliero_pct"],
        "dd_totale_pct": stato["dd_totale_pct"],
        "profit_pct": stato["profit_pct"],
        "equity_iniziale": eq_i,
        "equity_corrente": eq_c,
        "equity_picco": eq_p,
        "equity_start_giorno": eq_g,
    }

    limite_daily = float(fase["max_daily_drawdown_pct"])
    limite_total = float(fase["max_total_drawdown_pct"])
    target = float(fase["target_profit_pct"])

    if dd_giornaliero >= limite_daily - 1e-9:
        stato["stato"] = "fallita"
        stato["motivo"] = (
            f"drawdown giornaliero {dd_giornaliero:.4f}% >= limite {limite_daily:.4f}%"
        )
        return stato
    if dd_totale >= limite_total - 1e-9:
        stato["stato"] = "fallita"
        stato["motivo"] = f"drawdown totale {dd_totale:.4f}% >= limite {limite_total:.4f}%"
        return stato

    min_days = int(fase.get("min_days") or 0)
    giorni_fase = _int(prev.get("giorni_fase")) or 0
    # giorno_chiave cambia => conta giorno; semplice e tollerante
    if giorno_corrente_chiave is not None and prev_giorno != giorno_corrente_chiave:
        giorni_fase += 1
    stato["giorni_fase"] = giorni_fase

    if profit_pct >= target - 1e-9 and giorni_fase >= min_days:
        if fase_idx < len(cfg["fasi"]) - 1:
            stato["fase_corrente"] = fase_idx + 1
            nf = cfg["fasi"][fase_idx + 1]
            stato["fase_nome"] = nf["nome"]
            stato["target_profit_pct"] = nf["target_profit_pct"]
            stato["limite_daily_dd_pct"] = nf["max_daily_drawdown_pct"]
            stato["limite_total_dd_pct"] = nf["max_total_drawdown_pct"]
            stato["giorni_fase"] = 0
            stato["stato"] = "in_corso"
            stato["motivo"] = f"fase {fase['nome']} superata: avanzamento a {nf['nome']}"
            return stato
        stato["stato"] = "superata"
        stato["motivo"] = f"target profit {profit_pct:.4f}% >= {target:.4f}%: challenge superata"
        return stato

    stato["stato"] = "in_corso"
    stato["motivo"] = "challenge in corso"
    return stato


def _profit_pct(eq_i: float | None, eq_c: float | None) -> float:
    if eq_i is None or eq_i <= 0 or eq_c is None:
        return 0.0
    return (eq_c - eq_i) / eq_i * 100.0


def puo_aprire_nuova_posizione(
    config: dict[str, Any] | None,
    stato_challenge: dict[str, Any] | None,
    posizioni_aperte: Any,
    margine_usato_pct: Any = None,
    rischio_operazione_pct: Any = None,
) -> tuple[bool, str]:
    """Verifica se una nuova posizione è consentita dalle regole. Funzione pura."""
    cfg = normalizza_config(config)
    stato = stato_challenge if isinstance(stato_challenge, dict) else {}
    stato_val = stato.get("stato")

    if cfg["modalita"] == "libero":
        return True, "conto libero: nessun limite challenge"

    if stato_val == "fallita":
        return False, "challenge fallita: apertura bloccata fino a reset"
    if stato_val == "superata":
        return False, "challenge superata: nessuna nuova apertura richiesta dalla challenge"
    if stato_val not in {None, "in_corso"}:
        # stato sconosciuto: prudente
        return False, f"stato challenge non valido per apertura: {stato_val}"

    n_pos = _int(posizioni_aperte)
    if n_pos is None:
        n_pos = 0
    max_pos = int(cfg.get("max_posizioni_aperte") or 0)
    if max_pos > 0 and n_pos >= max_pos:
        return False, f"max posizioni aperte raggiunto: {n_pos} >= {max_pos}"

    max_margine = cfg.get("max_margine_pct")
    margine = _num(margine_usato_pct)
    if max_margine is not None and margine is not None and margine > float(max_margine) + 1e-9:
        return False, f"margine usato {margine:.4f}% > limite {float(max_margine):.4f}%"

    rischio_cfg = _num(cfg.get("rischio_per_operazione_pct"))
    rischio_op = _num(rischio_operazione_pct)
    if rischio_cfg is not None and rischio_op is not None and rischio_op > rischio_cfg + 1e-9:
        return False, (
            f"rischio operazione {rischio_op:.4f}% > limite {rischio_cfg:.4f}%"
        )

    return True, "apertura consentita"


def config_conto_da_impostazioni(dati: dict[str, Any] | None) -> dict[str, Any]:
    """Estrae e normalizza la config conto/challenge dalle impostazioni bot.

    Cerca ``dati["conto"]`` e, per compatibilita', ``dati["challenge"]``.
    Se manca o non e' un dict, default conto libero (nessun blocco).
    """
    if not isinstance(dati, dict):
        return normalizza_config(None)
    blocco = dati.get("conto")
    if not isinstance(blocco, dict):
        blocco = dati.get("challenge")
    if not isinstance(blocco, dict):
        return normalizza_config(None)
    return normalizza_config(blocco)
