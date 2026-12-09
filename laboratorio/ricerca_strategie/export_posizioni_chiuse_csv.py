#!/usr/bin/env python3
"""Esporta le posizioni CHIUSE in CSV (punto 0.B / lista main: export posizioni chiuse).

Fonte predefinita: risultati/ML_POST_TRADE.json (campo ``posizioni``).
Gestisce dati mancanti con "dato non disponibile" senza inventare valori.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Any

ND = "dato non disponibile"

try:
    from strategia_nome import etichetta_strategia, risolvi_strategia_info
except Exception:
    # fallback: import relativo se eseguito da root repo
    try:
        from laboratorio.ricerca_strategie.strategia_nome import etichetta_strategia, risolvi_strategia_info
    except Exception:
        etichetta_strategia = None
        risolvi_strategia_info = None

try:
    from didascalia_trade import genera_didascalia_trade
except Exception:
    try:
        from laboratorio.ricerca_strategie.didascalia_trade import genera_didascalia_trade
    except Exception:
        genera_didascalia_trade = None

# Colonne richieste dal punto + colonne utili per audit.
COLONNE = [
    "ticket",
    "asset",
    "direzione",
    "orario_apertura_utc",
    "orario_chiusura_utc",
    "durata_minuti",
    "sessione",
    "confidenza",
    "tecnica",
    "origine",
    "motivo_apertura",
    "entry",
    "sl",
    "tp",
    "prezzo_chiusura",
    "lotti",
    "motivo_chiusura",
    "stop_toccato",
    "target_toccato",
    "rr_realizzato",
    "pnl_eur",
    "esito",
    "stato",
    "fonte",
    "didascalia",
    "didascalia_dati_mancanti",
]


def _nd(valore: Any) -> Any:
    if valore is None:
        return ND
    if isinstance(valore, str) and not valore.strip():
        return ND
    return valore


def carica_posizioni_da_ml_post_trade(percorso: Path) -> list[dict[str, Any]]:
    dati = json.loads(percorso.read_text(encoding="utf-8"))
    if isinstance(dati, dict):
        pos = dati.get("posizioni", [])
    elif isinstance(dati, list):
        pos = dati
    else:
        raise ValueError(f"Formato ML_POST_TRADE non riconosciuto: {type(dati)!r}")
    if not isinstance(pos, list):
        raise ValueError("Campo 'posizioni' non è una lista")
    return [p for p in pos if isinstance(p, dict)]


def estrai_posizioni_chiuse(posizioni: list[dict[str, Any]]) -> list[dict[str, Any]]:
    chiuse: list[dict[str, Any]] = []
    for p in posizioni:
        stato = str(p.get("stato", "")).upper().strip()
        if stato == "CHIUSA":
            chiuse.append(p)
    return chiuse


def riga_csv(pos: dict[str, Any]) -> dict[str, Any]:
    # motivo apertura: preferisci stringa diretta, poi perche_aperta.motivazione
    motivo = pos.get("motivo_apertura")
    if not motivo or (isinstance(motivo, str) and not motivo.strip()):
        perche = pos.get("perche_aperta")
        if isinstance(perche, dict):
            motivo = perche.get("motivazione") or perche.get("motivo")
        elif isinstance(perche, str):
            motivo = perche
    motivo = _nd(motivo)

    orario_apertura = _nd(pos.get("orario_apertura_utc") or pos.get("apertura_utc") or pos.get("orario"))
    orario_chiusura = _nd(pos.get("orario_chiusura_utc") or pos.get("chiusura_utc"))

    rr = pos.get("rr_realizzato")
    if rr in (None, ""):
        rr = pos.get("r_multiple")
    rr = _nd(rr)

    pnl = pos.get("pnl_eur")
    if pnl is None:
        pnl = pos.get("pnl")
    pnl = _nd(pnl)

    # strategia: REGOLA UNICA (MSG-0104/0106/0108) - nome strategia != origine.
    # Rifiuta tipi ordine (market/...) e marcatori manuale (origine, non nome).
    # Se mancante: motivo esplicito (non determinabile / manuale).
    info = risolvi_strategia_info(pos) if risolvi_strategia_info else None
    if info is not None:
        tecnica = info["nome"] if info["nome"] else etichetta_strategia(pos)
        origine = info.get("origine") or ""
    else:
        # fallback legacy (non dovrebbe accadere)
        tecnica = pos.get("tecnica")
        if tecnica in (None, "", ND):
            strat = pos.get("strategia")
            if isinstance(strat, dict):
                tecnica = strat.get("nome_formazione") or strat.get("tecnica") or strat.get("name")
            elif isinstance(strat, str):
                tecnica = strat
        tecnica = _nd(tecnica)
        origine = ""

    motivo_chiusura = pos.get("motivo_chiusura")
    if motivo_chiusura in (None, "", ND):
        er = pos.get("esito_reale")
        if isinstance(er, dict):
            motivo_chiusura = er.get("motivo_chiusura") or er.get("motivo_broker")
        elif isinstance(er, str):
            motivo_chiusura = er
    motivo_chiusura = _nd(motivo_chiusura)

    r = {
        "ticket": _nd(pos.get("ticket")),
        "asset": _nd(pos.get("asset") or pos.get("simbolo")),
        "direzione": _nd(pos.get("direzione") or pos.get("direction")),
        "orario_apertura_utc": orario_apertura,
        "orario_chiusura_utc": orario_chiusura,
        "durata_minuti": _nd(pos.get("durata_minuti") or (pos.get("esito_reale") or {}).get("durata_minuti") if isinstance(pos.get("esito_reale"), dict) else pos.get("durata_minuti")),
        "sessione": _nd(pos.get("sessione")),
        "confidenza": _nd(pos.get("confidenza")),
        "tecnica": tecnica,
        "origine": _nd(origine) if origine else ND,
        "motivo_apertura": motivo,
        "entry": _nd(pos.get("entry") or pos.get("ingresso") or pos.get("prezzo_apertura")),
        "sl": _nd(pos.get("sl")),
        "tp": _nd(pos.get("tp")),
        "prezzo_chiusura": _nd(pos.get("prezzo_chiusura") or pos.get("uscita") or (pos.get("esito_reale") or {}).get("uscita") if isinstance(pos.get("esito_reale"), dict) else None),
        "lotti": _nd(pos.get("lotti") or pos.get("volume")),
        "motivo_chiusura": motivo_chiusura,
        "stop_toccato": _nd(pos.get("stop_toccato") if pos.get("stop_toccato") is not None else ((pos.get("esito_reale") or {}).get("stop_toccato") if isinstance(pos.get("esito_reale"), dict) else None)),
        "target_toccato": _nd(pos.get("target_toccato") if pos.get("target_toccato") is not None else ((pos.get("esito_reale") or {}).get("target_toccato") if isinstance(pos.get("esito_reale"), dict) else None)),
        "rr_realizzato": rr,
        "pnl_eur": pnl,
        "esito": _nd(pos.get("esito") or pos.get("esito_reale")),
        "stato": _nd(pos.get("stato")),
        "fonte": _nd(pos.get("fonte_posizione") or pos.get("fonte")),
    }
    if genera_didascalia_trade is not None:
        try:
            d = genera_didascalia_trade(pos)
            r["didascalia"] = d.get("didascalia") or d.get("testo") or ""
            r["didascalia_dati_mancanti"] = d.get("didascalia_dati_mancanti") or ""
        except Exception:
            r["didascalia"] = ""
            r["didascalia_dati_mancanti"] = "errore generazione didascalia"
    else:
        r["didascalia"] = ""
        r["didascalia_dati_mancanti"] = "modulo didascalia non disponibile"
    return r


def esporta_csv(posizioni: list[dict[str, Any]], percorso_output: Path) -> int:
    percorso_output.parent.mkdir(parents=True, exist_ok=True)
    righe = [riga_csv(p) for p in posizioni]
    with percorso_output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLONNE, extrasaction="ignore")
        writer.writeheader()
        for r in righe:
            writer.writerow(r)
    return len(righe)


def main() -> int:
    parser = argparse.ArgumentParser(description="Esporta posizioni chiuse in CSV")
    parser.add_argument(
        "--input",
        default="laboratorio/ricerca_strategie/risultati/ML_POST_TRADE.json",
        help="Percorso JSON sorgente (ML_POST_TRADE.json)",
    )
    parser.add_argument(
        "--output",
        default="laboratorio/ricerca_strategie/risultati/posizioni_chiuse_export.csv",
        help="Percorso CSV di output",
    )
    parser.add_argument(
        "--tutte",
        action="store_true",
        help="Esporta tutte le posizioni (non solo CHIUSA)",
    )
    args = parser.parse_args()

    inp = Path(args.input)
    out = Path(args.output)
    posizioni = carica_posizioni_da_ml_post_trade(inp)
    selezionate = posizioni if args.tutte else estrai_posizioni_chiuse(posizioni)
    n = esporta_csv(selezionate, out)
    print(f"OK esportate {n} posizioni su {len(posizioni)} (chiuse={len(estrai_posizioni_chiuse(posizioni))}) -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
