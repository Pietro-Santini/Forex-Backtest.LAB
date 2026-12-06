"""Guardie pure per Capitolo 4.18-19 (misura CAP4_18_19_MISURA_PROPOSTA.md).

Regole applicate (decisione proprietario 5 dic 2026):
- 19.1 stop minimo per-asset (parametrico).
- 19.2 pavimento 0.10% distanza stop. NIENTE tetto 0.80% globale.
- P2 stop sotto minimo: blocca solo se rischio > 0.25% equity (eccezione rischio piccolo).
- P3 RR < 1.0 bloccato. Target < 10 pip NON bloccato.
- P1 backstop rischio: sizing 0.5% resta la regola; guardia esplicita se rischio effettivo > 0.5%.
- P5 attribuzione completa: strategia + timeframe + sessione + motivo numerico.
- P6 coerenza simbolo/prezzo.
- Gruppo C (spread, anti-chase): solo shadow/logging, nessun blocco qui.
"""
from __future__ import annotations

import math
from typing import Any

# Minimi pip per asset (misura P2/19.1). Default prudente 5 pip.
STOP_MIN_PIP_PER_ASSET: dict[str, float] = {
    "XAUUSD": 30.0,
    "XAGUSD": 20.0,
    "GBPUSD": 17.0,
    "USDJPY": 15.0,
    "EURUSD": 8.0,
}
STOP_MIN_PIP_DEFAULT = 5.0
STOP_MIN_PIP_ASSOLUTO = 3.0  # pavimento assoluto (mai sotto, neppure con rischio piccolo)
PAVIMENTO_DISTANZA_PCT = 0.10  # 19.2: sotto 0.10% = stop troppo vicino al prezzo
RISCHIO_PCT_BACKSTOP = 0.005    # P1/0A: 0.5%
RISCHIO_PCT_ECCEZIONE_STOP_CORTO = 0.0025  # P2: stop corto ok solo se rischio <=0.25%
RR_MIN_BLOCCANTE = 1.0          # P3: blocco duro sotto 1.0


def _num(x: Any) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(v):
        return None
    return v


def min_stop_pip_asset(asset: Any) -> float:
    a = str(asset or "").strip().upper()
    return float(STOP_MIN_PIP_PER_ASSET.get(a, STOP_MIN_PIP_DEFAULT))


def distanza_stop_pct(entry: Any, stop: Any) -> float | None:
    e = _num(entry)
    s = _num(stop)
    if e is None or s is None or e == 0:
        return None
    return abs(e - s) / abs(e) * 100.0


def valuta_distanza_stop(
    *,
    asset: Any,
    entry: Any,
    stop: Any,
    pip_size: Any,
    equity: Any = None,
    valore_unita_per_lotto: Any = None,
    frazione_rischio: float = RISCHIO_PCT_BACKSTOP,
) -> dict[str, Any]:
    """Valuta stop: pavimento 0.10%, minimo per-asset con eccezione rischio <=0.25%.

    Non applica tetto 0.80% (decisione: controproducente sui dati).
    """
    e = _num(entry)
    s = _num(stop)
    pip = _num(pip_size)
    eq = _num(equity)
    vlot = _num(valore_unita_per_lotto)
    dist = None if (e is None or s is None) else abs(e - s)
    dist_pct = distanza_stop_pct(e, s)
    dist_pip = (dist / pip) if (dist is not None and pip is not None and pip > 0) else None
    min_pip = min_stop_pip_asset(asset)

    rischio_euro = None
    rischio_pct = None
    # stima rischio con 1 lotto-equivalente grezzo? No: qui serve rischio rispetto al sizing reale.
    # Usiamo la formula: per un dato equity e frazione, il lotto max è eq*frac/(dist*vlot).
    # Il rischio "a lotto minimo" è lotto_min*dist*vlot; ma la decisione P2 parla di rischio del trade.
    # Quindi calcoliamo rischio obiettivo sizing (eq*frazione) solo per capire l'ordine di grandezza
    # quando il chiamante passa equity/valore_unita_per_lotto; il rischio effettivo reale viene dal sizing.
    # Per la guardia P2 usiamo il rischio_euro_obiettivo se lotti non noti: rischio = min(lotti_grezzi,...) non qui.
    # Meglio: il chiamante passa rischio_euro_effettivo quando lo conosce; altrimenti stimiamo da equity*0.5%.
    # Per essere utili qui: calcoliamo rischio_euro_per_lotto e anche rischio obiettivo.
    rischio_per_lotto = (dist * vlot) if (dist is not None and vlot is not None and dist > 0 and vlot > 0) else None
    rischio_obiettivo = (eq * frazione_rischio) if (eq is not None and eq > 0) else None

    out = {
        "ok": True,
        "motivo": None,
        "asset": str(asset or "").strip().upper(),
        "distanza_prezzo": dist,
        "distanza_pct": dist_pct,
        "distanza_pip": dist_pip,
        "min_pip_asset": min_pip,
        "rischio_euro_per_lotto": rischio_per_lotto,
        "rischio_euro_obiettivo": rischio_obiettivo,
        "eccezione_rischio_piccolo_applicabile": False,
    }

    if dist is None or dist <= 0:
        out.update({"ok": False, "motivo": "distanza stop non valida (entry/stop mancanti o uguali)"})
        return out
    if pip is None or pip <= 0:
        out.update({"ok": False, "motivo": "pip_size non valido per controllo stop"})
        return out

    # 19.2 pavimento percentuale
    if dist_pct is not None and dist_pct < PAVIMENTO_DISTANZA_PCT:
        out.update({
            "ok": False,
            "motivo": (
                f"stop troppo vicino: distanza {dist_pct:.4f}% sotto pavimento {PAVIMENTO_DISTANZA_PCT:.2f}% "
                f"({dist_pip:.2f} pip su {out['asset'] or 'asset'})"
            ),
        })
        return out

    # 19.1 / P2 minimo per-asset con eccezione rischio piccolo
    if dist_pip is not None and dist_pip < STOP_MIN_PIP_ASSOLUTO:
        out.update({
            "ok": False,
            "motivo": (
                f"stop sotto minimo assoluto {STOP_MIN_PIP_ASSOLUTO:g} pip: {dist_pip:.2f} pip su {out['asset']}"
            ),
        })
        return out

    if dist_pip is not None and dist_pip < min_pip:
        # P2 eccezione: consenti solo se rischio obiettivo <= 0.25% equity.
        # Usiamo il rischio obiettivo del sizing (eq*0.5%) come limite massimo normale;
        # l'eccezione "rischio piccolo" è valutata rispetto al rischio che si assumerebbe.
        # Se il chiamante non ha equity, non possiamo provare l'eccezione => fail-safe (blocca).
        rischio_piccolo = None
        if eq is not None and eq > 0 and rischio_obiettivo is not None:
            # rischio effettivo sarà circa rischio_obiettivo (sizing a 0.5%). Per P2 la condizione è:
            # "stop sotto minimo accettabile solo se rischio <= 0.25% saldo".
            # Quindi se l'obiettivo di rischio è già <=0.25% (es. frazione_rischio passata piccola) ok.
            rischio_piccolo = rischio_obiettivo <= (eq * RISCHIO_PCT_ECCEZIONE_STOP_CORTO + 1e-9)
            out["rischio_euro_obiettivo"] = round(rischio_obiettivo, 4)
            out["rischio_pct_obiettivo"] = round((rischio_obiettivo / eq) * 100, 6)
        out["eccezione_rischio_piccolo_applicabile"] = bool(rischio_piccolo)
        if rischio_piccolo:
            out["motivo"] = (
                f"stop corto {dist_pip:.2f} pip < minimo {min_pip:g} pip per {out['asset']}: "
                f"ammesso per eccezione P2 (rischio obiettivo {rischio_obiettivo:.2f} EUR <= 0.25% equity)"
            )
            return out
        out.update({
            "ok": False,
            "motivo": (
                f"stop troppo corto: {dist_pip:.2f} pip sotto minimo {min_pip:g} pip per {out['asset']} "
                f"(eccezione P2 non applicabile: rischio obiettivo non <= 0.25% equity o equity non nota)"
            ),
        })
        return out

    return out


def valuta_backstop_rischio(
    *,
    equity: Any,
    rischio_euro_effettivo: Any,
    frazione_massima: float = RISCHIO_PCT_BACKSTOP,
) -> dict[str, Any]:
    """P1 backstop: blocca se rischio effettivo supera la frazione massima."""
    eq = _num(equity)
    rischio = _num(rischio_euro_effettivo)
    if eq is None or eq <= 0:
        return {"ok": False, "motivo": "equity non valida per backstop rischio", "rischio_pct": None}
    if rischio is None or rischio < 0:
        return {"ok": False, "motivo": "rischio effettivo non valido per backstop", "rischio_pct": None}
    pct = rischio / eq
    ok = pct <= frazione_massima + 1e-9
    return {
        "ok": ok,
        "rischio_pct": round(pct * 100, 6),
        "rischio_euro_effettivo": round(rischio, 4),
        "equity": round(eq, 4),
        "frazione_massima": frazione_massima,
        "motivo": None if ok else (
            f"rischio effettivo {rischio:.2f} EUR ({pct*100:.4f}%) supera backstop {frazione_massima*100:.2f}% dell'equity {eq:.2f}"
        ),
    }


def valuta_rr(rr: Any, minimo_bloccante: float = RR_MIN_BLOCCANTE) -> dict[str, Any]:
    """P3: blocca solo RR < 1.0. Nessun blocco per target < 10 pip."""
    v = _num(rr)
    if v is None:
        return {"ok": False, "motivo": "RR non calcolabile", "rr": None, "minimo_bloccante": minimo_bloccante}
    ok = v >= minimo_bloccante
    return {
        "ok": ok,
        "rr": round(v, 6),
        "minimo_bloccante": minimo_bloccante,
        "motivo": None if ok else f"RR {v:.2f} sotto minimo bloccante {minimo_bloccante:.2f}",
    }


def _ha_motivo_numerico(opp: dict[str, Any]) -> bool:
    # accetta numeri espliciti in campi noti o un motivo che contiene un numero
    for k in ("motivo_numerico", "score", "punteggio", "confidenza_punteggio", "rr_segnale",
              "distanza_segnale", "distanza_stop_pip", "rischio_euro", "atr", "spread"):
        v = opp.get(k)
        n = _num(v)
        if n is not None and n != 0:
            return True
        if isinstance(v, str) and any(ch.isdigit() for ch in v):
            return True
    motivo = opp.get("motivo") or opp.get("motivo_segnale") or opp.get("note") or ""
    if isinstance(motivo, str) and any(ch.isdigit() for ch in motivo):
        return True
    checklist = opp.get("checklist")
    if isinstance(checklist, dict) and checklist:
        # checklist con esiti è una forma di motivo strutturato; consideriamo valido se ha contenuti
        return True
    return False


def valuta_attribuzione(opp: dict[str, Any] | None) -> dict[str, Any]:
    """P5: strategia + timeframe + sessione + motivo numerico obbligatori."""
    o = opp if isinstance(opp, dict) else {}
    strategia = str(o.get("strategia") or o.get("nome_formazione") or o.get("regola") or "").strip()
    timeframe = str(o.get("timeframe") or o.get("tf") or "").strip()
    sessione = str(o.get("sessione") or o.get("session") or "").strip()
    ha_motivo = _ha_motivo_numerico(o)
    mancanti = []
    if not strategia:
        mancanti.append("strategia")
    if not timeframe:
        mancanti.append("timeframe")
    if not sessione:
        mancanti.append("sessione")
    if not ha_motivo:
        mancanti.append("motivo_numerico")
    ok = len(mancanti) == 0
    return {
        "ok": ok,
        "mancanti": mancanti,
        "strategia": strategia or None,
        "timeframe": timeframe or None,
        "sessione": sessione or None,
        "motivo_numerico_presente": ha_motivo,
        "motivo": None if ok else "attribuzione incompleta: mancano " + ", ".join(mancanti),
    }


def valuta_coerenza_simbolo_prezzo(
    *,
    asset_atteso: Any,
    asset_tick: Any = None,
    prezzo_vivo: Any = None,
    entry: Any = None,
    stop: Any = None,
    direzione: Any = None,
    max_scarto_pct: float = 5.0,
) -> dict[str, Any]:
    """P6: fail-closed su incoerenza simbolo/prezzo evidente."""
    atteso = str(asset_atteso or "").strip().upper()
    tick_asset = str(asset_tick or "").strip().upper()
    pv = _num(prezzo_vivo)
    en = _num(entry)
    sl = _num(stop)
    problemi = []

    if tick_asset and atteso and tick_asset != atteso:
        problemi.append(f"simbolo tick {tick_asset} diverso da asset atteso {atteso}")

    # prezzo vivo deve essere plausibile rispetto a entry (scarto enorme = simbolo/prezzo fuori scala)
    if pv is not None and en is not None and en > 0:
        scarto_pct = abs(pv - en) / abs(en) * 100.0
        if scarto_pct > max_scarto_pct:
            problemi.append(
                f"prezzo vivo {pv} incoerente con entry {en} ({scarto_pct:.2f}% > {max_scarto_pct:.2f}%)"
            )

    # coerenza direzione/stop/prezzo
    dir_norm = str(direzione or "").strip().lower()
    if dir_norm in ("buy", "long", "1"):
        if pv is not None and sl is not None and not (sl < pv):
            problemi.append(f"LONG incoerente: stop {sl} non sotto prezzo vivo {pv}")
    elif dir_norm in ("sell", "short", "-1"):
        if pv is not None and sl is not None and not (sl > pv):
            problemi.append(f"SHORT incoerente: stop {sl} non sopra prezzo vivo {pv}")

    return {
        "ok": len(problemi) == 0,
        "motivo": None if not problemi else "coerenza simbolo/prezzo fallita: " + "; ".join(problemi),
        "problemi": problemi,
    }


def shadow_anti_chase(
    *,
    direzione: Any,
    prezzo_vivo: Any,
    entry: Any,
    distanza_stop: Any,
    spread: Any = None,
    soglia_frazione_stop: float = 0.5,
) -> dict[str, Any]:
    """Gruppo C: SOLO misura/logging, mai blocco.

    Proxy prudente: prezzo_vivo distante da entry oltre soglia * distanza_stop.
    """
    pv = _num(prezzo_vivo)
    en = _num(entry)
    dist = _num(distanza_stop)
    spr = _num(spread)
    dir_norm = str(direzione or "").strip().lower()
    out = {
        "shadow": True,
        "blocco": False,
        "anti_chase_rilevato": False,
        "motivo": None,
        "scarto_prezzo": None,
        "scarto_frazione_stop": None,
        "soglia_frazione_stop": soglia_frazione_stop,
        "spread": spr,
    }
    if pv is None or en is None or dist is None or dist <= 0:
        out["motivo"] = "dati insufficienti per anti-chase shadow"
        return out
    scarto = abs(pv - en)
    fraz = scarto / dist
    out["scarto_prezzo"] = round(scarto, 8)
    out["scarto_frazione_stop"] = round(fraz, 6)
    # chase = prezzo già scappato oltre metà distanza stop nella direzione del segnale
    chase = False
    if dir_norm in ("buy", "long", "1"):
        chase = pv > en + (soglia_frazione_stop * dist)
    elif dir_norm in ("sell", "short", "-1"):
        chase = pv < en - (soglia_frazione_stop * dist)
    out["anti_chase_rilevato"] = bool(chase)
    out["motivo"] = (
        f"shadow anti-chase: scarto {fraz:.3f}x distanza stop (soglia {soglia_frazione_stop:.2f}x)"
        + (" - RILEVATO (no blocco)" if chase else " - ok")
    )
    return out


def shadow_spread(*, spread: Any, asset: Any = None) -> dict[str, Any]:
    """Gruppo C: solo logging."""
    spr = _num(spread)
    return {
        "shadow": True,
        "blocco": False,
        "asset": str(asset or "").strip().upper() or None,
        "spread": spr,
        "spread_disponibile": spr is not None,
        "motivo": "spread non disponibile (shadow)" if spr is None else f"spread osservato {spr} (shadow, no blocco)",
    }
