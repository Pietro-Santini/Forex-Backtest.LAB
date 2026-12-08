# -*- coding: utf-8 -*-
"""Regole conto libero vs prop firm/challenge (modulo puro, nessun I/O, nessun ordine).

Modello:
- modalita: "libero" | "challenge"
- tipo_challenge: "instant" | "one_step" | "two_step"
- fasi: lista ordinata; ogni fase pu? avere target_profit_pct, max_daily_drawdown_pct,
  max_total_drawdown_pct, min_days. Se fasi manca, viene derivata da tipo_challenge.
- limiti globali challenge: max_daily_drawdown_pct, max_total_drawdown_pct,
  max_posizioni_aperte, max_margine_pct (None = nessun limite), rischio_per_operazione_pct.
- total_drawdown_tipo: "iniziale" (default) o "picco" (trailing dal picco equity).
- funded: config opzionale limiti post-superamento (contesto funded). Se assente, eredita
  limiti principali senza target profit.
- passa_a_funded_dopo_superata: se True (default) la challenge superata passa a contesto funded
  operativo invece di bloccarsi come terminale.

Stati: "libero" | "in_corso" | "superata" | "funded" | "fallita".
La fallita ? terminale finch? non si chiama reset_challenge.
"superata" senza contesto funded ? terminale (compatibilit?); con contesto funded operativo
si usa stato "funded" (o superata+contesto funded) e puo_aprire_nuova_posizione valuta i limiti funded.
"""

from __future__ import annotations

import copy
import math
from typing import Any

STATI_TERMINALI = {"fallita"}
STATI_SUPERATA = {"superata", "funded"}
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
    """Default sensati e configurabili. Nessun valore ? imposto come vincolo nascosto."""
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
        # 19C: dopo superamento challenge si passa a contesto funded con limiti propri.
        "passa_a_funded_dopo_superata": True,
        "funded": None,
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
        # Default sensati generici (non preset provider): 8%/5% se l'utente non specifica fasi.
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


def _normalizza_funded(raw_funded: Any, cfg: dict[str, Any]) -> dict[str, Any]:
    """Normalizza config funded. Nessun preset fisso: eredita limiti principali come fallback."""
    f = raw_funded if isinstance(raw_funded, dict) else {}
    daily = _pct(f.get("max_daily_drawdown_pct"), cfg.get("max_daily_drawdown_pct"))
    total = _pct(f.get("max_total_drawdown_pct"), cfg.get("max_total_drawdown_pct"))
    total_tipo = f.get("total_drawdown_tipo", cfg.get("total_drawdown_tipo", "iniziale"))
    if not isinstance(total_tipo, str):
        total_tipo = cfg.get("total_drawdown_tipo", "iniziale")
    total_tipo = total_tipo.strip().lower()
    if total_tipo not in TIPI_DD_TOTALI_VALIDI:
        total_tipo = cfg.get("total_drawdown_tipo", "iniziale")

    max_pos = _int(f.get("max_posizioni_aperte", cfg.get("max_posizioni_aperte")))
    if max_pos is None or max_pos <= 0:
        max_pos = int(cfg.get("max_posizioni_aperte") or 5)

    rischio = _pct(f.get("rischio_per_operazione_pct"), cfg.get("rischio_per_operazione_pct"))
    if rischio is None or rischio <= 0:
        rischio = _pct(cfg.get("rischio_per_operazione_pct"), 0.5)

    max_margine = f.get("max_margine_pct", cfg.get("max_margine_pct"))
    max_margine_n = _num(max_margine)
    if max_margine is None or max_margine == "" or (max_margine_n is not None and max_margine_n <= 0):
        max_margine_out = None
    else:
        max_margine_out = max_margine_n

    return {
        "max_daily_drawdown_pct": daily,
        "max_total_drawdown_pct": total,
        "total_drawdown_tipo": total_tipo,
        "max_posizioni_aperte": max_pos,
        "max_margine_pct": max_margine_out,
        "rischio_per_operazione_pct": rischio,
        # funded normalmente non ha target profit
        "target_profit_pct": _pct(f.get("target_profit_pct"), None),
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

    passa_a_funded = raw.get("passa_a_funded_dopo_superata", d["passa_a_funded_dopo_superata"])
    if not isinstance(passa_a_funded, bool):
        passa_a_funded = bool(passa_a_funded) if passa_a_funded is not None else True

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
        "passa_a_funded_dopo_superata": passa_a_funded,
    }
    # Il CAPITALE della challenge e' un dato del contratto, non quello che si trova in cassa
    # quando il programma guarda il conto per la prima volta. Misurato l'8 dicembre 2026: lo
    # stato nasceva con baseline = equity corrente (9625 su una challenge da 10.000), e il
    # limite del 10% diventava un floor di 8662 invece di 9000 - 338 EUR di perdita in piu'
    # permessi, su un conto dove sforare chiude tutto. Se il capitale e' dichiarato, vince.
    cap = _num(raw.get("capitale_iniziale"))
    out["capitale_iniziale"] = cap if (cap is not None and cap > 0) else None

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

    funded_raw = raw.get("funded")
    out["funded"] = _normalizza_funded(funded_raw, out)

    return out


def _limiti_attivi_challenge(cfg: dict[str, Any], fase: dict[str, Any]) -> dict[str, Any]:
    return {
        "contesto": "challenge",
        "max_daily_drawdown_pct": fase.get("max_daily_drawdown_pct"),
        "max_total_drawdown_pct": fase.get("max_total_drawdown_pct"),
        "total_drawdown_tipo": cfg.get("total_drawdown_tipo", "iniziale"),
        "max_posizioni_aperte": cfg.get("max_posizioni_aperte"),
        "max_margine_pct": cfg.get("max_margine_pct"),
        "rischio_per_operazione_pct": cfg.get("rischio_per_operazione_pct"),
        "target_profit_pct": fase.get("target_profit_pct"),
        "min_days": fase.get("min_days", 0),
    }


def _limiti_attivi_funded(cfg: dict[str, Any]) -> dict[str, Any]:
    f = cfg.get("funded") or _normalizza_funded(None, cfg)
    return {
        "contesto": "funded",
        "max_daily_drawdown_pct": f.get("max_daily_drawdown_pct"),
        "max_total_drawdown_pct": f.get("max_total_drawdown_pct"),
        "total_drawdown_tipo": f.get("total_drawdown_tipo", cfg.get("total_drawdown_tipo", "iniziale")),
        "max_posizioni_aperte": f.get("max_posizioni_aperte"),
        "max_margine_pct": f.get("max_margine_pct"),
        "rischio_per_operazione_pct": f.get("rischio_per_operazione_pct"),
        "target_profit_pct": f.get("target_profit_pct"),
        "min_days": 0,
    }


def _stato_base(cfg: dict[str, Any]) -> dict[str, Any]:
    fase0 = cfg["fasi"][0] if cfg.get("fasi") else {}
    return {
        "modalita": cfg["modalita"],
        "tipo_challenge": cfg["tipo_challenge"],
        "stato": "libero" if cfg["modalita"] == "libero" else "in_corso",
        "contesto": "libero" if cfg["modalita"] == "libero" else "challenge",
        "fase_corrente": 0,
        "fase_nome": fase0.get("nome"),
        "motivo": None,
        "giorno_chiave": None,
        "equity_iniziale": None,
        "equity_base_fase": None,
        "equity_iniziale_fase": None,
        "equity_start_giorno": None,
        "equity_picco": None,
        "dd_giornaliero_pct": 0.0,
        "dd_totale_pct": 0.0,
        "profit_pct": 0.0,
        "target_profit_pct": fase0.get("target_profit_pct"),
        "limite_daily_dd_pct": fase0.get("max_daily_drawdown_pct"),
        "limite_total_dd_pct": fase0.get("max_total_drawdown_pct"),
        "sfida_superata": False,
        "limiti_attivi": _limiti_attivi_challenge(cfg, fase0) if cfg.get("fasi") else None,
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
        stato["equity_base_fase"] = eq
        stato["equity_iniziale_fase"] = eq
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


def _profit_pct(eq_i: float | None, eq_c: float | None) -> float:
    if eq_i is None or eq_i <= 0 or eq_c is None:
        return 0.0
    return (eq_c - eq_i) / eq_i * 100.0


def _is_funded_state(stato: dict[str, Any]) -> bool:
    if not isinstance(stato, dict):
        return False
    if stato.get("stato") == "funded":
        return True
    if stato.get("stato") == "superata" and stato.get("contesto") == "funded":
        return True
    return False


def _applica_metriche_base(
    *,
    stato: dict[str, Any],
    cfg: dict[str, Any],
    eq_i: float,
    eq_c: float,
    eq_p: float,
    eq_g: float,
    equity_base_fase: float,
    total_drawdown_tipo: str,
) -> None:
    dd_giornaliero = max(0.0, (eq_g - eq_c) / eq_g * 100.0) if eq_g > 0 else 0.0
    if total_drawdown_tipo == "picco":
        base_tot = eq_p if eq_p > 0 else eq_i
        dd_totale = max(0.0, (base_tot - eq_c) / base_tot * 100.0) if base_tot > 0 else 0.0
    else:
        dd_totale = max(0.0, (eq_i - eq_c) / eq_i * 100.0) if eq_i > 0 else 0.0
    # 17B: profitto fase misurato sulla base fase (fase1=iniziale challenge, fase2=equity post-fase1)
    profit_pct = _profit_pct(equity_base_fase, eq_c)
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
        "equity_base_fase": equity_base_fase,
    }


def _transizione_funded(stato: dict[str, Any], cfg: dict[str, Any], *, motivo: str) -> dict[str, Any]:
    lim = _limiti_attivi_funded(cfg)
    stato["stato"] = "funded"
    stato["contesto"] = "funded"
    stato["sfida_superata"] = True
    stato["fase_nome"] = "funded"
    stato["target_profit_pct"] = lim.get("target_profit_pct")
    stato["limite_daily_dd_pct"] = lim.get("max_daily_drawdown_pct")
    stato["limite_total_dd_pct"] = lim.get("max_total_drawdown_pct")
    stato["limiti_attivi"] = lim
    stato["motivo"] = motivo
    return stato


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
        stato["limiti_attivi"] = _limiti_attivi_challenge(cfg, cfg["fasi"][prev_fase])

    # eredita contesto funded se gi? attivo
    if _is_funded_state(prev):
        stato["contesto"] = "funded"
        stato["sfida_superata"] = True
        stato["stato"] = "funded"
        stato["fase_nome"] = "funded"
        lim_f = _limiti_attivi_funded(cfg)
        stato["target_profit_pct"] = lim_f.get("target_profit_pct")
        stato["limite_daily_dd_pct"] = lim_f.get("max_daily_drawdown_pct")
        stato["limite_total_dd_pct"] = lim_f.get("max_total_drawdown_pct")
        stato["limiti_attivi"] = lim_f

    # Lo stato precedente dice "fase2" (o oltre)? Serve piu' sotto: la base di una fase
    # successiva alla prima non si puo' dedurre dal capitale iniziale.
    fase_idx_nota = bool(_int(prev.get("fase_corrente")))
    base_fase_ricostruita = False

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

    # 17B: base fase (fase1 = equity iniziale challenge; fase2 = equity post superamento fase1)
    eq_base_fase = _num(prev.get("equity_base_fase"))
    if eq_base_fase is None:
        eq_base_fase = _num(prev.get("equity_iniziale_fase"))
    if eq_base_fase is None:
        # REGOLA 18, caso trovato da OpenCode l'8 dicembre 2026 attaccando la correzione sul
        # capitale dichiarato. Per la fase1 la base E' il capitale iniziale, e cadere su eq_i e'
        # giusto. Per una fase SUCCESSIVA no: la sua base e' l'equity con cui la fase e' iniziata,
        # cioe' dopo il superamento della precedente. Su uno stato vecchio (salvato prima della
        # 17B) che dice "fase2" senza ricordare quella base, il fallback su eq_i misurava il
        # profitto della fase2 dal capitale di partenza: con capitale 10.000, fine fase1 a 11.000
        # ed equity 10.500, il profitto risultava +5,0% e la fase2 veniva dichiarata SUPERATA,
        # mentre il profitto vero di fase era -4,55%. Un limite piu' largo del vero, che e' il
        # difetto da cui nasce tutta la regola 18. Qui la base manca davvero: si prende l'equity
        # corrente, che da' profitto di fase 0% e quindi non promuove nessuno, e lo si dice.
        if fase_idx_nota and eq_c is not None:
            eq_base_fase = eq_c
            base_fase_ricostruita = True
        else:
            eq_base_fase = eq_i

    stato["equity_iniziale"] = eq_i
    stato["equity_corrente"] = eq_c
    stato["equity_base_fase"] = eq_base_fase
    stato["equity_iniziale_fase"] = eq_base_fase
    # Non si nasconde un dato ricostruito: chi legge lo stato deve sapere che il profitto di
    # questa fase e' misurato da una base inventata oggi, non da quella vera.
    stato["base_fase_ricostruita"] = base_fase_ricostruita
    stato["giorno_chiave"] = giorno_corrente_chiave

    if cfg["modalita"] == "libero":
        stato["stato"] = "libero"
        stato["contesto"] = "libero"
        stato["motivo"] = "conto libero: nessun limite challenge applicato"
        stato["equity_picco"] = eq_p if eq_p is not None else eq_c
        stato["equity_start_giorno"] = eq_g if eq_g is not None else eq_c
        stato["equity_base_fase"] = eq_i if eq_i is not None else eq_c
        stato["equity_iniziale_fase"] = stato["equity_base_fase"]
        stato["metriche"] = {
            "dd_giornaliero_pct": 0.0,
            "dd_totale_pct": 0.0,
            "profit_pct": _profit_pct(eq_i, eq_c),
        }
        stato["profit_pct"] = stato["metriche"]["profit_pct"]
        return stato

    # Terminale fallita: mantiene finch? reset
    prev_stato = prev.get("stato")
    if prev_stato == "fallita":
        stato["stato"] = "fallita"
        stato["contesto"] = prev.get("contesto") or "challenge"
        stato["motivo"] = prev.get("motivo") or "stato terminale: fallita"
        stato["equity_picco"] = eq_p if eq_p is not None else prev.get("equity_picco")
        stato["equity_start_giorno"] = eq_g if eq_g is not None else prev.get("equity_start_giorno")
        stato["equity_base_fase"] = eq_base_fase
        stato["equity_iniziale_fase"] = eq_base_fase
        stato["dd_giornaliero_pct"] = float(_num(prev.get("dd_giornaliero_pct")) or 0.0)
        stato["dd_totale_pct"] = float(_num(prev.get("dd_totale_pct")) or 0.0)
        stato["profit_pct"] = float(_num(prev.get("profit_pct")) or _profit_pct(eq_base_fase, eq_c))
        stato["sfida_superata"] = bool(prev.get("sfida_superata"))
        stato["metriche"] = {
            "dd_giornaliero_pct": stato["dd_giornaliero_pct"],
            "dd_totale_pct": stato["dd_totale_pct"],
            "profit_pct": stato["profit_pct"],
        }
        return stato

    # Gestione cambio giorno
    prev_giorno = prev.get("giorno_chiave")
    if giorno_corrente_chiave is not None and prev_giorno != giorno_corrente_chiave:
        if eq_g is None:
            eq_g = eq_c

    if eq_i is None or eq_i <= 0:
        stato["stato"] = prev.get("stato", "in_corso") if _is_funded_state(prev) else "in_corso"
        if _is_funded_state(prev):
            stato = _transizione_funded(stato, cfg, motivo="equity iniziale non valida: stato funded non valutabile, nessun blocco automatico")
        else:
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
    if eq_base_fase is None or eq_base_fase <= 0:
        eq_base_fase = eq_i

    stato["equity_picco"] = eq_p
    stato["equity_start_giorno"] = eq_g
    stato["equity_base_fase"] = eq_base_fase
    stato["equity_iniziale_fase"] = eq_base_fase

    # 19C: contesto funded attivo (dopo superamento) -> valuta limiti funded, non target
    if _is_funded_state(prev) or (prev_stato == "superata" and bool(cfg.get("passa_a_funded_dopo_superata"))):
        lim_f = _limiti_attivi_funded(cfg)
        dd_tipo = str(lim_f.get("total_drawdown_tipo") or cfg.get("total_drawdown_tipo") or "iniziale")
        _applica_metriche_base(stato=stato, cfg=cfg, eq_i=eq_i, eq_c=eq_c, eq_p=eq_p, eq_g=eq_g,
                               equity_base_fase=eq_base_fase, total_drawdown_tipo=dd_tipo)
        # aggiorna anche profit vs iniziale challenge per info (metriche.profit_pct resta su base fase)
        stato["metriche"]["profit_pct_da_iniziale"] = round(_profit_pct(eq_i, eq_c), 6)
        stato["metriche"]["profit_pct_da_base_fase"] = stato["profit_pct"]
        limite_daily = float(lim_f.get("max_daily_drawdown_pct") or 0.0)
        limite_total = float(lim_f.get("max_total_drawdown_pct") or 0.0)
        dd_giornaliero = float(stato["dd_giornaliero_pct"])
        dd_totale = float(stato["dd_totale_pct"])
        if limite_daily > 0 and dd_giornaliero >= limite_daily - 1e-9:
            stato["stato"] = "fallita"
            stato["contesto"] = "funded"
            stato["sfida_superata"] = True
            stato["motivo"] = f"drawdown giornaliero funded {dd_giornaliero:.4f}% >= limite {limite_daily:.4f}%"
            stato["limiti_attivi"] = lim_f
            return stato
        if limite_total > 0 and dd_totale >= limite_total - 1e-9:
            stato["stato"] = "fallita"
            stato["contesto"] = "funded"
            stato["sfida_superata"] = True
            stato["motivo"] = f"drawdown totale funded {dd_totale:.4f}% >= limite {limite_total:.4f}%"
            stato["limiti_attivi"] = lim_f
            return stato
        return _transizione_funded(stato, cfg, motivo="sfida superata: conto funded operativo (limiti funded attivi)")

    # superata legacy senza transizione funded => terminale compatibile
    if prev_stato == "superata" and not bool(cfg.get("passa_a_funded_dopo_superata")):
        stato["stato"] = "superata"
        stato["contesto"] = "challenge"
        stato["sfida_superata"] = True
        stato["motivo"] = prev.get("motivo") or "stato terminale: superata"
        stato["equity_picco"] = eq_p
        stato["equity_start_giorno"] = eq_g
        _applica_metriche_base(stato=stato, cfg=cfg, eq_i=eq_i, eq_c=eq_c, eq_p=eq_p, eq_g=eq_g,
                               equity_base_fase=eq_base_fase, total_drawdown_tipo=str(cfg.get("total_drawdown_tipo", "iniziale")))
        return stato

    fase_idx, fase = _fase_corrente(cfg, stato)
    stato["fase_corrente"] = fase_idx
    stato["fase_nome"] = fase["nome"]
    stato["contesto"] = "challenge"
    stato["target_profit_pct"] = fase["target_profit_pct"]
    stato["limite_daily_dd_pct"] = fase["max_daily_drawdown_pct"]
    stato["limite_total_dd_pct"] = fase["max_total_drawdown_pct"]
    stato["limiti_attivi"] = _limiti_attivi_challenge(cfg, fase)

    _applica_metriche_base(stato=stato, cfg=cfg, eq_i=eq_i, eq_c=eq_c, eq_p=eq_p, eq_g=eq_g,
                           equity_base_fase=eq_base_fase, total_drawdown_tipo=str(cfg.get("total_drawdown_tipo", "iniziale")))
    dd_giornaliero = float(stato["dd_giornaliero_pct"])
    dd_totale = float(stato["dd_totale_pct"])
    profit_pct = float(stato["profit_pct"])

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
            stato["contesto"] = "challenge"
            # 17B: la Fase 2 usa come base l'equity/balance dopo il superamento della Fase 1
            stato["equity_base_fase"] = eq_c
            stato["equity_iniziale_fase"] = eq_c
            stato["limiti_attivi"] = _limiti_attivi_challenge(cfg, nf)
            stato["motivo"] = (
                f"fase {fase['nome']} superata: avanzamento a {nf['nome']} "
                f"(base fase2 = equity {eq_c:.2f})"
            )
            # metriche profit restano riferite alla base della fase appena superata
            return stato
        # ultima fase superata
        stato["sfida_superata"] = True
        if bool(cfg.get("passa_a_funded_dopo_superata")):
            return _transizione_funded(
                stato, cfg,
                motivo=f"target profit {profit_pct:.4f}% >= {target:.4f}%: challenge superata, conto funded attivo",
            )
        stato["stato"] = "superata"
        stato["contesto"] = "challenge"
        stato["motivo"] = f"target profit {profit_pct:.4f}% >= {target:.4f}%: challenge superata"
        return stato

    stato["stato"] = "in_corso"
    stato["motivo"] = "challenge in corso"
    return stato


def puo_aprire_nuova_posizione(
    config: dict[str, Any] | None,
    stato_challenge: dict[str, Any] | None,
    posizioni_aperte: Any,
    margine_usato_pct: Any = None,
    rischio_operazione_pct: Any = None,
) -> tuple[bool, str]:
    """Verifica se una nuova posizione ? consentita dalle regole. Funzione pura."""
    cfg = normalizza_config(config)
    stato = stato_challenge if isinstance(stato_challenge, dict) else {}
    stato_val = stato.get("stato")

    if cfg["modalita"] == "libero":
        return True, "conto libero: nessun limite challenge"

    if stato_val == "fallita":
        return False, "challenge fallita: apertura bloccata fino a reset"

    # 19C: superata/funded con contesto funded => operativo, ma con limiti funded.
    funded_attivo = _is_funded_state(stato) or (
        stato_val == "superata" and bool(cfg.get("passa_a_funded_dopo_superata"))
    )
    if stato_val == "superata" and not funded_attivo:
        return False, "challenge superata: nessuna nuova apertura richiesta dalla challenge"

    if funded_attivo:
        lim = _limiti_attivi_funded(cfg)
        contesto_nome = "funded"
    else:
        if stato_val not in {None, "in_corso"}:
            # stato sconosciuto: prudente
            return False, f"stato challenge non valido per apertura: {stato_val}"
        # usa limiti challenge correnti (fase corrente se presente nello stato)
        fase_idx = _int(stato.get("fase_corrente")) or 0
        fasi = cfg.get("fasi") or []
        fase = fasi[fase_idx] if 0 <= fase_idx < len(fasi) else (fasi[0] if fasi else {})
        lim = _limiti_attivi_challenge(cfg, fase)
        contesto_nome = "challenge"

    n_pos = _int(posizioni_aperte)
    if n_pos is None:
        n_pos = 0
    max_pos = int(lim.get("max_posizioni_aperte") or 0)
    if max_pos > 0 and n_pos >= max_pos:
        return False, f"max posizioni aperte raggiunto ({contesto_nome}): {n_pos} >= {max_pos}"

    max_margine = lim.get("max_margine_pct")
    margine = _num(margine_usato_pct)
    if max_margine is not None and margine is not None and margine > float(max_margine) + 1e-9:
        return False, f"margine usato {margine:.4f}% > limite {float(max_margine):.4f}% ({contesto_nome})"

    rischio_cfg = _num(lim.get("rischio_per_operazione_pct"))
    rischio_op = _num(rischio_operazione_pct)
    if rischio_cfg is not None and rischio_op is not None and rischio_op > rischio_cfg + 1e-9:
        return False, (
            f"rischio operazione {rischio_op:.4f}% > limite {rischio_cfg:.4f}% ({contesto_nome})"
        )

    return True, f"apertura consentita ({contesto_nome})"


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
