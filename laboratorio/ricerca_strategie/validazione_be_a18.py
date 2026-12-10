"""A18 — Validazione Break-Even su M1 (puro, solo misura).

Confronta stop_di_pareggio calcolato da costi_uscita con esiti trade reali.
NON invia ordini, NON modifica live. Produce metriche per report.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from laboratorio.ricerca_strategie.costi_uscita import stop_di_pareggio, distanza_pareggio_netto, guadagno_oltre_pareggio


@dataclass
class TradePerValidazione:
    ticket: int
    asset: str
    direzione: str          # "buy" | "sell"
    prezzo_apertura: float
    prezzo_chiusura: float
    stop_iniziale: float | None
    tp_iniziale: float | None
    profit_eur: float
    commissione_eur: float
    swap_eur: float
    timeframe: str | None
    durata_secondi: int | None
    pip_value: float | None = None
    cambi: dict | float | None = None
    movimento_favore_max: float | None = None  # max excursion a favore in prezzo


def valida_be_su_trade(trade: TradePerValidazione) -> dict[str, Any]:
    """Valida se il BE calcolato avrebbe protetto o chiuso prematuramente."""
    asset = trade.asset.upper()
    direzione = trade.direzione.lower()
    pip = trade.pip_value
    cambi = trade.cambi

    pareggio_netto = distanza_pareggio_netto(asset, cambi)
    if pareggio_netto is None:
        return {"ok": False, "motivo": f"pareggio non calcolabile per {asset}", "trade": trade.ticket}

    # Calcola stop di pareggio
    be = stop_di_pareggio(
        asset=asset,
        lato=direzione,
        prezzo_apertura=trade.prezzo_apertura,
        pip=pip,
        cambi=cambi,
        con_guadagno=True,
        timeframe=trade.timeframe,
        movimento_percorso=trade.movimento_favore_max,
    )
    if be is None:
        return {"ok": False, "motivo": "stop_di_pareggio None", "trade": trade.ticket}

    stop_be = be["stop"]
    pareggio = be["pareggio"]
    guadagno = be["guadagno"]
    motivo_be = be["motivo"]

    # Verifica: se trade ha chiuso in profitto, il BE avrebbe dovuto essere <= prezzo_chiusura (per BUY) o >= (per SELL)
    # per non chiudere prima del tempo
    chiusura_prematura = False
    if direzione == "buy":
        if trade.profit_eur > 0 and stop_be > trade.prezzo_chiusura + 1e-10:
            chiusura_prematura = True
    else:  # sell
        if trade.profit_eur > 0 and stop_be < trade.prezzo_chiusura - 1e-10:
            chiusura_prematura = True

    # Se trade ha chiuso in perdita, verifica se BE avrebbe limitato la perdita
    perdita_limitata = False
    if trade.profit_eur < 0:
        if direzione == "buy" and stop_be > trade.prezzo_apertura:
            # BE avrebbe spostato stop in profitto prima della chiusura in perdita
            # verifica se prezzo ha toccato stop_be prima di andare contro
            if trade.movimento_favore_max is not None and trade.movimento_favore_max >= (stop_be - trade.prezzo_apertura):
                perdita_limitata = True
        elif direzione == "sell" and stop_be < trade.prezzo_apertura:
            if trade.movimento_favore_max is not None and trade.movimento_favore_max >= (trade.prezzo_apertura - stop_be):
                perdita_limitata = True

    return {
        "ok": True,
        "trade": trade.ticket,
        "asset": asset,
        "direzione": direzione,
        "pareggio_netto_prezzo": pareggio_netto,
        "stop_be_calcolato": stop_be,
        "pareggio_parte": pareggio,
        "guadagno_parte": guadagno,
        "motivo_be": motivo_be,
        "chiusura_prematura": chiusura_prematura,
        "perdita_limitata": perdita_limitata,
        "profit_eur_reale": trade.profit_eur,
        "prezzo_chiusura": trade.prezzo_chiusura,
    }


def metriche_validazione(risultati: list[dict]) -> dict[str, Any]:
    """Aggrega metriche da validazione multi-trade."""
    validi = [r for r in risultati if r.get("ok")]
    if not validi:
        return {"N": 0, "motivo": "nessun trade validabile"}

    totali = len(validi)
    prematura = sum(1 for r in validi if r.get("chiusura_prematura"))
    limitata = sum(1 for r in validi if r.get("perdita_limitata"))

    # Profitto medio trade con BE vs senza (simulato: se chiusura prematura, profitto perso)
    profitto_reale = sum(r["profit_eur_reale"] for r in validi)
    profitto_se_be = profitto_reale
    for r in validi:
        if r.get("chiusura_prematura"):
            # Se BE ha chiuso prematuramente, assumiamo che il trade avrebbe fatto il profitto reale
            # ma BE l'ha interrotto. Non possiamo sapere quanto, segnamolo.
            profitto_se_be -= r["profit_eur_reale"]  # approssimazione conservativa

    return {
        "N_totali": totali,
        "chiusure_premature": prematura,
        "pct_premature": round(100 * prematura / totali, 2),
        "perdite_limitates": limitata,
        "pct_perdite_limitates": round(100 * limitata / totali, 2),
        "profitto_reale_totale": round(profitto_reale, 2),
        "profitto_se_be_approssimato": round(profitto_se_be, 2),
        "asset_coperti": sorted(set(r["asset"] for r in validi)),
    }
