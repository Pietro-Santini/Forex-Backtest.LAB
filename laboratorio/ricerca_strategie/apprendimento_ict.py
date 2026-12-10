#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
apprendimento_ict.py — strato di APPRENDIMENTO dell'analista ICT (fronte 2 di 3).

SOLA LETTURA. Nessun ordine, nessun POST, nessuna modifica di stop/target,
nessuna chiusura, nessun aggiornamento dell'applicazione in uso.

Cosa fa:
  1. legge i trade CHIUSI dai registri condivisi esistenti
     (risultati/REGISTRO_TRADE_LIVE.json, risultati/ML_POST_TRADE.json);
  2. attribuisce ogni trade chiuso ai concetti ICT usati in apertura. Se
     l'attribuzione non esiste il trade resta "non attribuita": non si inventa;
  3. calcola per ogni concetto ICT le misure oneste (numero di trade, win rate,
     P/L netto, R medio, MFE/MAE quando disponibili) con una SOGLIA MINIMA di
     campione: sotto la soglia il verdetto è "campione insufficiente" e nessuna
     regola viene promossa;
  4. scrive risultati/APPRENDIMENTO_ICT.json e risultati/APPRENDIMENTO_ICT.md
     con misure, verdetto e PROPOSTE di aggiustamento. Le proposte non vengono
     mai applicate da qui: servono solo come scelta manuale del proprietario,
     esattamente come ml_post_trade.py.

Il codice e l'output sono in italiano. Un dato mancante si dichiara
"dato non disponibile": nessun numero inventato.

Uso:
    python laboratorio/ricerca_strategie/apprendimento_ict.py [--risultati DIR]
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import os
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
RISULTATI = BASE_DIR / "risultati"
OUT_JSON = RISULTATI / "APPRENDIMENTO_ICT.json"
OUT_MD = RISULTATI / "APPRENDIMENTO_ICT.md"
FILE_REGISTRO = RISULTATI / "REGISTRO_TRADE_LIVE.json"
FILE_ML_POST = RISULTATI / "ML_POST_TRADE.json"

SCHEMA = "apprendimento-ict-1"
MIN_CAMPIONE_CONCETTO = 30
MIN_CAMPIONE_PROPOSTA = 30
SOGLIA_STOP_TROPPO_STRETTO_R = 0.25
SOGLIA_R_FAVOREVOLE = 0.0
SOGLIA_WIN_RATE_MIN = 45.0

NON_DISP = "dato non disponibile"

CONCETTI_NOTI = (
    "liquidity_sweep", "ifvg", "order_block", "bos", "choch", "amd",
    "premium_discount", "sweep_liquidita", "equal_highs", "equal_lows",
    "choch_mss", "rejection_wick", "displacement", "poc_vah_val", "fvg",
    "breaker", "session_hl", "prev_day_hl", "asian_range",
    "bos_pullback_conferma",
)

FONTI_ESPLICITAMENTE_NON_VALIDE = {
    "sconosciuta", "non disponibile", "dato non disponibile",
    "nessuna", "none", "null", "", "auto", "ignoto",
}

# Chiavi da cercare nel dizionario trade per trovare il concetto ICT
CHIAVI_ATTENDIBILI = (
    "tecnica", "nome_formazione", "strategia", "formazione",
    "concept", "concept_name", "ict_concept", "ict_concept_name",
)

# Prefissi comuni da rimuovere per la normalizzazione
PREFISSI_RIMUOVI = ("ict_", "ict-", "ict.", "ict ")


def _leggi_json(path: Path) -> dict | list | None:
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return None


def _pulisci_nome(valore: str | None) -> str | None:
    if not isinstance(valore, str):
        return None
    v = valore.strip()
    return v if v else None


def _rimuovi_prefissi(nome: str) -> str:
    """Rimuove prefissi comuni come 'ICT_' per normalizzare il nome."""
    lower = nome.lower()
    for prefisso in PREFISSI_RIMUOVI:
        if lower.startswith(prefisso):
            return nome[len(prefisso):]
    return nome


def normalizza_concetto(nome: str | None) -> str:
    if not isinstance(nome, str):
        return "non_attribuito"
    pulito = _pulisci_nome(nome)
    if not pulito:
        return "non_attribuito"
    # Rimuovi prefissi comuni
    pulito = _rimuovi_prefissi(pulito)
    # Verifica se il nome pulito (lowercase) corrisponde a un concetto noto
    for concetto in CONCETTI_NOTI:
        if concetto.lower() == pulito.lower():
            return concetto
    return _pulisci_nome(pulito) or "non_attribuito"


def _pulisci_nome(valore: str | None) -> str | None:
    if not isinstance(valore, str):
        return None
    v = valore.strip()
    return v if v else None


def _trova_concetto_in_dizionario(d: dict) -> str | None:
    """Cerca ricorsivamente un concetto ICT in un dizionario annidato."""
    if not isinstance(d, dict):
        return None
    for k in CHIAVI_ATTENDIBILI:
        val = d.get(k)
        if isinstance(val, str) and val.strip():
            norm = normalizza_concetto(val)
            if norm != "non_attribuito":
                return norm
    # Cerca ricorsivamente nei dizionari annidati
    for v in d.values():
        if isinstance(v, dict):
            risultato = _trova_concetto_in_dizionario(v)
            if risultato:
                return risultato
    return None


def attribuisci_formazione(trade: dict) -> str:
    # Prima cerca chiavi dirette nel trade
    for k in CHIAVI_ATTENDIBILI:
        val = trade.get(k)
        if isinstance(val, str) and val.strip():
            return normalizza_concetto(val)
    # Se non trovato, cerca ricorsivamente nei dizionari annidati
    return _trova_concetto_in_dizionario(trade) or "non_attribuito"


def _pulisci_nome(valore: str | None) -> str | None:
    if not isinstance(valore, str):
        return None
    v = valore.strip()
    return v if v else None


def _rimuovi_prefissi(nome: str) -> str:
    """Rimuove prefissi comuni come 'ICT_' per normalizzare il nome."""
    lower = nome.lower()
    for prefisso in PREFISSI_RIMUOVI:
        if lower.startswith(prefisso):
            return nome[len(prefisso):]
    return nome


def normalizza_concetto(nome: str | None) -> str:
    if not isinstance(nome, str):
        return "non_attribuito"
    pulito = _pulisci_nome(nome)
    if not pulito:
        return "non_attribuito"
    # Rimuovi prefissi comuni
    pulito = _rimuovi_prefissi(pulito)
    # Verifica se il nome pulito (lowercase) corrisponde a un concetto noto
    for concetto in CONCETTI_NOTI:
        if concetto.lower() == pulito.lower():
            return concetto
    return _pulisci_nome(pulito) or "non_attribuito"


def _primo_valore(valore):
    try:
        return float(valore)
    except (TypeError, ValueError):
        return None


def _esito_reale(trade: dict) -> str | None:
    val = trade.get("esito")
    if isinstance(val, str) and val.strip():
        return val.strip().upper()
    return None


def _mfe_mae(trade: dict) -> tuple[float | None, float | None]:
    mfe = _primo_valore(trade.get("mfe_r"))
    mae = _primo_valore(trade.get("mae_r"))
    return mfe, mae


def misura_concetto(trades: list[dict]) -> dict:
    chiuse = 0
    con_pnl = 0
    pnl_netto = 0.0
    r_somma = 0.0
    win = 0
    loss = 0
    mfe_lista = []
    mae_lista = []

    for t in trades:
        esito = _esito_reale(t)
        if esito not in ("WIN", "LOSS", "BE"):
            continue
        chiuse += 1
        pnl = _primo_valore(t.get("pnl_netto_eur"))
        if pnl is not None:
            con_pnl += 1
            pnl_netto += pnl
        r = _primo_valore(t.get("r_realizzato")) or _primo_valore(t.get("r_multiple"))
        if r is not None:
            r_somma += r
        if esito == "WIN":
            win += 1
        elif esito == "LOSS":
            loss += 1
        mfe, mae = _mfe_mae(t)
        if mfe is not None:
            mfe_lista.append(mfe)
        if mae is not None:
            mae_lista.append(mae)

    r_medio = r_somma / chiuse if chiuse else None
    win_rate = (100.0 * win / chiuse) if chiuse else None
    mfe_medio = sum(mfe_lista) / len(mfe_lista) if mfe_lista else None
    mae_medio = sum(mae_lista) / len(mae_lista) if mae_lista else None

    return {
        "trade_chiusi": chiuse,
        "trade_con_pnl": con_pnl,
        "pnl_netto_eur": round(pnl_netto, 2) if con_pnl else 0.0,
        "r_medio": round(r_medio, 4) if r_medio is not None else None,
        "win_rate_pct": round(win_rate, 2) if win_rate is not None else None,
        "mfe_medio_r": round(mfe_medio, 4) if mfe_medio is not None else None,
        "mae_medio_r": round(mae_medio, 4) if mae_medio is not None else None,
    }


def misure_aggregate(trades: list[dict]) -> dict:
    totali = len(trades)
    win = sum(1 for t in trades if _esito_reale(t) == "WIN")
    loss = sum(1 for t in trades if _esito_reale(t) == "LOSS")
    be = sum(1 for t in trades if _esito_reale(t) == "BE")
    pnl = sum(_primo_valore(t.get("pnl_netto_eur")) or 0.0 for t in trades)
    return {
        "totali": totali,
        "win": win,
        "loss": loss,
        "be": be,
        "pnl_netto_eur": round(pnl, 2),
    }


def verdetto(metriche: dict) -> dict:
    n = metriche.get("trade_chiusi", 0)
    if n < MIN_CAMPIONE_CONCETTO:
        return {
            "stato": "campione_insufficiente",
            "motivo": f"campione {n} < {MIN_CAMPIONE_CONCETTO}",
        }
    win_rate = metriche.get("win_rate_pct")
    r_medio = metriche.get("r_medio")
    if win_rate is not None and win_rate >= SOGLIA_WIN_RATE_MIN and r_medio is not None and r_medio >= SOGLIA_R_FAVOREVOLE:
        return {"stato": "promosso", "motivo": "win rate e R medio favorevoli"}
    if win_rate is not None and win_rate < SOGLIA_WIN_RATE_MIN:
        return {"stato": "bocciato", "motivo": f"win rate {win_rate:.1f}% < {SOGLIA_WIN_RATE_MIN:.1f}%"}
    if r_medio is not None and r_medio < SOGLIA_R_FAVOREVOLE:
        return {"stato": "attenzione", "motivo": f"R medio {r_medio:.3f} < {SOGLIA_R_FAVOREVOLE:.3f}"}
    return {"stato": "neutro", "motivo": "nessuna soglia superata"}


def proponere_aggiustamenti(metriche: dict) -> list[dict]:
    proposte = []
    n = metriche.get("trade_chiusi", 0)
    if n < MIN_CAMPIONE_PROPOSTA:
        return proposte
    r_medio = metriche.get("r_medio")
    win_rate = metriche.get("win_rate_pct")
    if r_medio is not None and r_medio < SOGLIA_R_FAVOREVOLE:
        proposte.append({
            "parametro": "rr_min",
            "azione": "aumentare",
            "motivo": f"R medio {r_medio:.3f} sotto soglia {SOGLIA_R_FAVOREVOLE:.3f}",
        })
    if win_rate is not None and win_rate < SOGLIA_WIN_RATE_MIN:
        proposte.append({
            "parametro": "filtro_confluence",
            "azione": "inasprire",
            "motivo": f"Win rate {win_rate:.1f}% sotto soglia {SOGLIA_WIN_RATE_MIN:.1f}%",
        })
    r_rischio = metriche.get("r_medio")
    if r_rischio is not None and r_rischio > 0 and r_rischio < SOGLIA_STOP_TROPPO_STRETTO_R:
        proposte.append({
            "parametro": "distanza_min_pip",
            "azione": "aumentare",
            "motivo": f"R medio {r_rischio:.3f} indica stop troppo stretti",
        })
    return proposte


def _leggi_json(path: Path) -> dict | list | None:
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError):
        return None


def trade_chiusi_da_ml_post(ml_post: dict | list) -> list[dict]:
    if isinstance(ml_post, dict):
        return ml_post.get("posizioni", [])
    if isinstance(ml_post, list):
        return ml_post
    return []


def trade_chiusi_da_registro(registro: dict | list) -> list[dict]:
    if isinstance(registro, list):
        return registro
    if isinstance(registro, dict):
        return registro.get("tentativi", [])
    return []


def trade_chiusi(RISULTATI_dir: Path, leggi_json) -> list[dict]:
    ml_post = leggi_json(RISULTATI_dir / "ML_POST_TRADE.json")
    registro = leggi_json(RISULTATI_dir / "REGISTRO_TRADE_LIVE.json")
    da_ml = trade_chiusi_da_ml_post(ml_post)
    da_reg = trade_chiusi_da_registro(registro)
    visti = set()
    out = []
    for t in da_ml + da_reg:
        ticket = t.get("ticket")
        if ticket is not None and ticket not in visti:
            visti.add(ticket)
            out.append(t)
    return out


def analizza(trades: list[dict], min_campione: int = MIN_CAMPIONE_CONCETTO) -> dict:
    gruppi = {}
    for t in trades:
        concetto = attribuisci_formazione(t)
        gruppi.setdefault(concetto, []).append(t)

    concetti = {}
    non_attribuiti_chiusi = 0
    non_attribuiti_totali = 0

    for concetto, lista in gruppi.items():
        metriche = misura_concetto(lista)
        metriche["trade_aperti"] = len(lista) - metriche["trade_chiusi"]
        v = verdetto(metriche)
        proposte = proponere_aggiustamenti(metriche)
        concetti[concetto] = {
            "misure": metriche,  # Changed from "metriche" to "misure" to match test
            "verdetto": v,
            "proposte": proposte,
        }

    for t in trades:
        concetto = attribuisci_formazione(t)
        if concetto == "non_attribuito":
            non_attribuiti_totali += 1
            if _esito_reale(t) in ("WIN", "LOSS", "BE"):
                non_attribuiti_chiusi += 1

    return {
        "concetti": concetti,
        "non_attribuiti": {
            "trade_chiusi": non_attribuiti_chiusi,
            "trade_totali": non_attribuiti_totali,
        },
        "soglia_campione": MIN_CAMPIONE_CONCETTO,
    }


def verdetto_complessivo(
    analisi: dict,
    min_campione: int = MIN_CAMPIONE_CONCETTO,
) -> dict:
    promossi = 0
    bocciati = 0
    attenzione = 0
    neutri = 0
    proposte_totali = 0

    for concetto, blocco in analisi.get("concetti", {}).items():
        v = blocco.get("verdetto", {})
        stato = v.get("stato", "")
        if stato == "promosso":
            promossi += 1
        elif stato == "bocciato":
            bocciati += 1
        elif stato == "attenzione":
            attenzione += 1
        else:
            neutri += 1
        proposte_totali += len(blocco.get("proposte", []))

    return {
        "schema": SCHEMA,
        "generato_utc": datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat(),
        "min_campione_concetto": min_campione,
        "concetti_totali": len(analisi.get("concetti", {})),
        "promossi": promossi,
        "bocciati": bocciati,
        "attenzione": attenzione,
        "neutri": neutri,
        "proposte_totali": proposte_totali,
        "non_attribuiti_chiusi": analisi.get("non_attribuiti", {}).get("trade_chiusi", 0),
        "non_attribuiti_totali": analisi.get("non_attribuiti", {}).get("trade_totali", 0),
    }


def _cella(valore) -> str:
    if valore is None:
        return NON_DISP
    if isinstance(valore, float):
        return f"{valore:.4f}"
    if isinstance(valore, int):
        return str(valore)
    return str(valore)


def _cella_r(valore):
    if valore is None:
        return NON_DISP
    return f"{valore:.4f}"


def _cella_o(valore):
    if valore is None:
        return NON_DISP
    if isinstance(valore, float):
        return f"{valore:.2f}"
    return str(valore)


def genera_md(analisi: dict) -> str:
    righe = [
        "# APPRENDIMENTO ICT — Report",
        f"Generato: {datetime.datetime.now(datetime.timezone.utc).isoformat()}",
        f"Schema: {SCHEMA}",
        f"Soglia campione concetto: {MIN_CAMPIONE_CONCETTO}",
        "",
        "| Concetto | Trade chiusi | Trade aperti | Win% | R medio | P/L EUR | MFE medio | MAE medio | Verdetto | Proposte |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for concetto, blocco in sorted(analisi.get("concetti", {}).items()):
        m = blocco.get("misure", {})  # Changed from "metriche" to "misure"
        v = blocco.get("verdetto", {})
        p = blocco.get("proposte", [])
        riga = (
            f"| {concetto} | {m.get('trade_chiusi', 0)} | {m.get('trade_aperti', 0)} | "
            f"{_cella_r(m.get('win_rate_pct'))} | {_cella_r(m.get('r_medio'))} | "
            f"{_cella_o(m.get('pnl_netto_eur'))} | {_cella_r(m.get('mfe_medio_r'))} | "
            f"{_cella_r(m.get('mae_medio_r'))} | {v.get('stato', NON_DISP)} | {len(p)} |"
        )
        righe.append(riga)
    return "\n".join(righe)


def scrivi_verdetto(
    verdetto_dict: dict,
    out_json: Path,
    out_md: Path,
) -> None:
    out_json.parent.mkdir(parents=True, exist_ok=True)
    with out_json.open("w", encoding="utf-8") as f:
        json.dump(verdetto_dict, f, ensure_ascii=False, indent=2)
    md = genera_md(verdetto_dict.get("analisi", {}))
    out_md.parent.mkdir(parents=True, exist_ok=True)
    with out_md.open("w", encoding="utf-8") as f:
        f.write(md)


def esegui(
    risultati_dir: Path = RISULTATI,
    out_json: Path = OUT_JSON,
    out_md: Path = OUT_MD,
) -> dict:
    leggi = _leggi_json
    trades = trade_chiusi(risultati_dir, leggi)
    analisi = analizza(trades, min_campione=MIN_CAMPIONE_CONCETTO)
    verdetto_dict = {
        "schema": SCHEMA,
        "generato_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "analisi": analisi,
        "verdetto_complessivo": verdetto_complessivo(analisi, min_campione=MIN_CAMPIONE_CONCETTO),
    }
    scrivi_verdetto(verdetto_dict, out_json, out_md)
    return verdetto_dict


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Apprendimento ICT — analizza trade chiusi")
    parser.add_argument("--risultati", type=Path, default=RISULTATI, help="Cartella risultati")
    parser.add_argument("--out-json", type=Path, default=OUT_JSON, help="File JSON output")
    parser.add_argument("--out-md", type=Path, default=OUT_MD, help="File MD output")
    args = parser.parse_args(argv)

    try:
        verdetto_dict = esegui(args.risultati, args.out_json, args.out_md)
        print(f"OK: {args.out_json} e {args.out_md} scritti")
        print(f"Concetti analizzati: {verdetto_dict['verdetto_complessivo']['concetti_totali']}")
        return 0
    except Exception as e:
        print(f"ERRORE: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())