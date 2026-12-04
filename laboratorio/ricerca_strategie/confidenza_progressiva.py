# -*- coding: utf-8 -*-
"""Confidenza progressiva misurata (CAPITOLO 0C).

Obiettivo proprietario: 80 -> 85 -> 90 -> 95, con selettività crescente.
Regola: **mai alzare la soglia senza dati misurati**. Sotto i campioni minimi
o con prestazioni insufficienti la soglia resta al livello prudente misurato.

La funzione e' pura: prende statistiche aggregate gia' misurate e restituisce
la soglia consigliata con motivazione. Nessun ordine, nessuna rete, nessuna
scrittura.
"""

from __future__ import annotations

# Livelli ordinati dal piu' permissivo al piu' selettivo.
LIVELLI = (70.0, 80.0, 85.0, 90.0, 95.0)

# Requisiti minimi MISURATI per salire. Ogni livello richiede tutto il
# precedente piu' i suoi requisiti. Valori conservativi: meglio restare
# selettivi che alzare la soglia su rumore.
REQUISITI = {
    80.0: {"n_min": 30, "win_rate_min": 0.45, "profit_factor_min": 1.05, "expectancy_r_min": 0.0},
    85.0: {"n_min": 60, "win_rate_min": 0.48, "profit_factor_min": 1.15, "expectancy_r_min": 0.05},
    90.0: {"n_min": 100, "win_rate_min": 0.50, "profit_factor_min": 1.25, "expectancy_r_min": 0.10},
    95.0: {"n_min": 200, "win_rate_min": 0.53, "profit_factor_min": 1.40, "expectancy_r_min": 0.15},
}


def _num(v):
    try:
        n = float(v)
    except Exception:
        return None
    if n != n:  # NaN
        return None
    return n


def soglia_confidenza_progressiva(stats: dict | None = None) -> dict:
    """Calcola la soglia confidenza consigliata dai dati misurati.

    stats attese (tutte opzionali, mancanti = non misurato):
      - n_chiuse: numero trade chiusi misurati
      - win_rate: 0..1
      - profit_factor: lordo_vinti/lordo_persi
      - expectancy_r: media R per trade
      - max_drawdown_pct: opzionale, informativo

    Ritorna dict con soglia, livello, motivazione, misurato, requisiti_prossimo.
    """
    s = stats or {}
    n = _num(s.get("n_chiuse"))
    win_rate = _num(s.get("win_rate"))
    pf = _num(s.get("profit_factor"))
    exp_r = _num(s.get("expectancy_r"))

    misurato = {
        "n_chiuse": n,
        "win_rate": win_rate,
        "profit_factor": pf,
        "expectancy_r": exp_r,
        "max_drawdown_pct": _num(s.get("max_drawdown_pct")),
    }

    # Senza dati sufficienti: base prudente 70.
    if n is None or n <= 0:
        return {
            "soglia": 70.0,
            "livello": "base",
            "misurato": misurato,
            "motivazione": "nessun dato misurato: soglia base prudente 70",
            "requisiti_prossimo": REQUISITI[80.0],
        }

    soglia = 70.0
    motivi = []
    for livello in (80.0, 85.0, 90.0, 95.0):
        req = REQUISITI[livello]
        mancano = []
        if n < req["n_min"]:
            mancano.append(f"n_chiuse {int(n)}<{req['n_min']}")
        if win_rate is None or win_rate < req["win_rate_min"]:
            mancano.append(f"win_rate {win_rate}<{req['win_rate_min']}")
        if pf is None or pf < req["profit_factor_min"]:
            mancano.append(f"profit_factor {pf}<{req['profit_factor_min']}")
        if exp_r is None or exp_r < req["expectancy_r_min"]:
            mancano.append(f"expectancy_r {exp_r}<{req['expectancy_r_min']}")
        if mancano:
            motivi.append(f"bloccato a {soglia}: per {int(livello)} mancano {', '.join(mancano)}")
            prossimo = livello
            return {
                "soglia": soglia,
                "livello": f"{int(soglia)}",
                "misurato": misurato,
                "motivazione": "; ".join(motivi),
                "requisiti_prossimo": req,
            }
        soglia = livello
        motivi.append(f"{int(livello)} ok")

    return {
        "soglia": soglia,
        "livello": f"{int(soglia)}",
        "misurato": misurato,
        "motivazione": "; ".join(motivi),
        "requisiti_prossimo": None,
    }


def soglia_da_file_jsonl_percorsi(percorsi: list[str]) -> dict:
    """Helper comodo: legge trade chiusi da jsonl/json semplici e calcola stats.

    Formato tollerante: cerca campi pnl/r_multiple/win. Se non trova dati utili,
    restituisce soglia base 70 con motivazione.
    """
    import json, os

    chiusi = []
    for p in percorsi:
        if not p or not os.path.exists(p):
            continue
        try:
            with open(p, "r", encoding="utf-8") as f:
                txt = f.read().strip()
            if not txt:
                continue
            if txt.startswith("["):
                data = json.loads(txt)
                rows = data if isinstance(data, list) else data.get("posizioni", data.get("trades", []))
            else:
                rows = []
                for line in txt.splitlines():
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        rows.append(json.loads(line))
                    except Exception:
                        pass
                if not rows:
                    try:
                        obj = json.loads(txt)
                        if isinstance(obj, dict):
                            rows = obj.get("posizioni", obj.get("trades", []))
                    except Exception:
                        rows = []
            for r in rows:
                if isinstance(r, dict):
                    chiusi.append(r)
        except Exception:
            continue

    if not chiusi:
        return soglia_confidenza_progressiva(None)

    # Estrai metriche in modo tollerante
    wins = losses = 0
    gross_win = gross_loss = 0.0
    rs = []
    for r in chiusi:
        pnl = _num(r.get("pnl_eur", r.get("pnl", r.get("profitto_eur"))))
        rr = _num(r.get("r_multiple", r.get("R", r.get("rr_realizzato"))))
        if rr is not None:
            rs.append(rr)
            if rr > 0:
                wins += 1
                gross_win += rr
            elif rr < 0:
                losses += 1
                gross_loss += abs(rr)
        elif pnl is not None:
            if pnl > 0:
                wins += 1
                gross_win += pnl
            elif pnl < 0:
                losses += 1
                gross_loss += abs(pnl)
    n = wins + losses
    stats = {
        "n_chiuse": n,
        "win_rate": (wins / n) if n else None,
        "profit_factor": (gross_win / gross_loss) if gross_loss > 0 else (None if gross_win == 0 else 99.0),
        "expectancy_r": (sum(rs) / len(rs)) if rs else None,
    }
    return soglia_confidenza_progressiva(stats)
