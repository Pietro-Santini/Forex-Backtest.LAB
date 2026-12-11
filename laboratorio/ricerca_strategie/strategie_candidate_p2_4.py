from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA = "strategie-candidate-p2-4-1"
RR_MINIMO_TARGET = 2.0
ASSET_DISPONIBILI = ["EURUSD", "GBPUSD", "US30", "US500", "USDJPY", "XAGUSD", "XAUUSD"]
TIMEFRAME_DISPONIBILI = ["M1", "H1", "H4", "D1"]
FORMAZIONI = ["choch_mss", "equal_highs", "equal_lows", "order_block", "poc_vah_val", "premium_discount", "rejection_wick", "sweep_liquidita"]


def _cand(id_, strategia, asset, n, pnl, tesi, contesto, invalidazione, indicatori, limiti):
    return {
        "id": id_, "strategia": strategia, "asset": asset, "stato": "provvisoria",
        "tesi": tesi, "contesto": contesto, "invalidazione": invalidazione,
        "indicatori": indicatori, "limiti": limiti,
        "campione_attuale_n": n, "campione_minimo_raccolta": 30,
        "rr_minimo_target": RR_MINIMO_TARGET,
        "nota_campione": f"n={n} < 30: ipotesi provvisoria, non conclusione.",
    }


def costruisci_registro() -> dict[str, Any]:
    """Strategie candidate PROVVISORIE (P2-4, decisione owner MSG-0389/0394/0396)."""
    candidate = [
        _cand("CAND-01","equal_highs","GBPUSD",3,-13.05,
              "Liquidity sweep/equal highs su GBPUSD: cattura rottura dopo accumulo di liquidità sopra massimi uguali.",
              "Solo quando struttura H1/H4 coerente e sessione Londra/NY; evitare news High imminente.",
              "Chiusura oltre il livello invalidante o time-stop sessione.",
              ["equal_highs","struttura H1/H4","sessione","news filter"],
              "Campione storico n=3, WR 33.3%, pnl -13.05 EUR: nessuna evidenza statistica; solo raccolta dati."),
        _cand("CAND-02","premium_discount","XAGUSD",1,-18.25,
              "Entrate premium/discount su XAGUSD solo in zona sconto/premium con conferma struttura.",
              "Range/impulso definito; usare solo con RR >= 1:2 e conferma candela/struttura.",
              "Rottura struttura o ritorno oltre zona di ingresso senza conferma.",
              ["premium_discount","range H1/H4","conferma struttura"],
              "Campione storico n=1, pnl -18.25 EUR: evidenza insufficiente."),
        _cand("CAND-03","equal_lows","EURUSD",2,-35.55,
              "Equal lows su EURUSD: sweep liquidità sotto minimi uguali con reazione rapida.",
              "Preferire Londra/NY overlap; evitare range asiatico stretto e news High.",
              "Chiusura oltre minimo sweep senza reazione o SL strutturale colpito.",
              ["equal_lows","liquidity sweep","sessione","news filter"],
              "Campione storico n=2, pnl -35.55 EUR: evidenza insufficiente."),
        _cand("CAND-04","equal_lows","GBPUSD",2,-50.06,
              "Equal lows su GBPUSD: setup simmetrico a CAND-03 su asset più volatile.",
              "Solo con volatilità normale (no spike news) e conferma struttura M15/H1.",
              "Perdita del livello di sweep / struttura invalida.",
              ["equal_lows","M15/H1 struttura","ATR/volatilità","news filter"],
              "Campione storico n=2, pnl -50.06 EUR: evidenza insufficiente."),
        _cand("CAND-05","order_block","XAUUSD",2,-150.60,
              "Order block su XAUUSD solo in direzione HTF e con distanza stop valida per classe asset.",
              "HTF bias chiaro, nessun news High vicino, RR >= 1:2, rispetto soglie minime XAUUSD.",
              "Order block violato con chiusura decisa o bias HTF negato.",
              ["order_block","HTF bias","soglie minime asset","news/macro veto","RR>=1:2"],
              "Campione storico n=2, pnl -150.60 EUR: evidenza insufficiente; XAUUSD ad alta varianza."),
        _cand("CAND-06","choch_mss","XAUUSD",2,-62.14,
              "CHoCH/MSS su XAUUSD: cambio struttura dopo sweep, solo con conferma displacement.",
              "HTF bias + conferma M15/M5; evitare news High e spread anomalo.",
              "Fallimento displacement / ritorno sopra-sotto zona CHoCH.",
              ["choch_mss","HTF bias","displacement","news filter"],
              "Campione storico n=2, pnl -62.14 EUR: evidenza insufficiente."),
        _cand("CAND-07","choch_mss","EURUSD",3,-125.58,
              "CHoCH/MSS su EURUSD: setup struttura su FX liquido, bassa varianza.",
              "Londra/NY, conferma struttura, RR>=1:2.",
              "Invalidazione struttura / SL.",
              ["choch_mss","sessione","struttura"],
              "Campione storico n=3, WR 0%, pnl -125.58 EUR: evidenza insufficiente/negativa."),
        _cand("CAND-08","sweep_liquidita","XAUUSD",1,-122.90,
              "Sweep liquidità XAUUSD con reazione: solo dopo presa liquidità evidente.",
              "Dopo sweep chiaro, conferma ritorno; no news High.",
              "Nessuna reazione dopo sweep / continuazione impulsiva.",
              ["sweep_liquidita","liquidity","news filter"],
              "Campione storico n=1, pnl -122.90 EUR: evidenza insufficiente."),
        _cand("CAND-09","rejection_wick","XAUUSD",1,-21.96,
              "Rejection wick XAUUSD su livello chiave con candela di rifiuto.",
              "Livello HTF/VA/sessione; conferma chiusura candela.",
              "Wick violata / chiusura oltre livello.",
              ["rejection_wick","livelli HTF","candela conferma"],
              "Campione storico n=1, pnl -21.96 EUR: evidenza insufficiente."),
        _cand("CAND-10","equal_highs","XAUUSD",1,-64.96,
              "Equal highs XAUUSD: sweep sopra massimi uguali con conferma short/long secondo contesto.",
              "Solo con contesto HTF chiaro e RR>=1:2.",
              "Livello invalidato senza reazione.",
              ["equal_highs","liquidity","HTF bias"],
              "Campione storico n=1, pnl -64.96 EUR: evidenza insufficiente."),
    ]

    # Estensione (MSG-0394): tutte le formazioni x tutti gli asset x tutti i timeframe disponibili.
    estensione = []
    for asset in ASSET_DISPONIBILI:
        for tf in TIMEFRAME_DISPONIBILI:
            for formazione in FORMAZIONI:
                estensione.append({
                    "id": f"EXT-{formazione}-{asset}-{tf}",
                    "strategia": formazione,
                    "asset": asset,
                    "timeframe": tf,
                    "stato": "provvisoria",
                    "rr_minimo_target": RR_MINIMO_TARGET,
                    "campione_minimo_raccolta": 30,
                    "nota_campione": "n<30 (o non osservato): ipotesi provvisoria, raccogliere dati.",
                })

    return {
        "schema": SCHEMA,
        "generato_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "stato_registro": "provvisorio",
        "rr_minimo_target": RR_MINIMO_TARGET,
        "avvertenza": "TUTTE le candidate sono IPOTESI provvisorie (campione massimo n=3). Nessuna è definitiva. Obiettivo: raccolta campione -> misura -> miglioramento -> nuova misura.",
        "obiettivo_owner": "Ciclo continuo campiona-migliora-campiona-migliora; target rischio/rendimento minimo 1:2 per operazione.",
        "candidate": candidate,
        "estensione_tutti_asset_tf": estensione,
        "asset_disponibili": ASSET_DISPONIBILI,
        "timeframe_disponibili": TIMEFRAME_DISPONIBILI,
        "formazioni": FORMAZIONI,
    }


def salva_registro(percorso: str | Path | None = None) -> str:
    base = Path(__file__).resolve().parent / "risultati"
    path = Path(percorso) if percorso else (base / "STRATEGIE_CANDIDATE_P2_4.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    reg = costruisci_registro()
    path.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(path)


if __name__ == "__main__":
    print(salva_registro())
