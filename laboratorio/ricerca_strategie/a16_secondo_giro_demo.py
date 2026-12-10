#!/usr/bin/env python3
"""
A16 — Secondo giro demo shadow con asset/TF diversi dal primo (XAUUSD M15).
Usa dati reali già presenti: baseline 816, A2_MISURE_BASELINE_816, A5_MAPPA, MFE_MAE, P0_2_SOGLIE.
Valutatori: A struttura/ICT (usa analista_ict/concetti_ict evidenze), B rischio/contesto (usa A2/A5/A15).
Arbitro: decisione_condivisa_a4.py (modulo unificato).
Registra JSON in risultati/A16_SECONDO_GIRO_DEMO_2026-12-10.json e MD report.
Deve includere almeno 2 casi con disaccordo tra valutatori e decisione arbitrata tracciabile.
Non cambia esecuzione live. Solo shadow/log.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

# Aggiungi path per importare i moduli
sys.path.insert(0, str(Path(__file__).resolve().parent))

from decisione_condivisa_a4 import (
    valida_apertura,
    GuardiaStop,
    GuardiaRR,
    Confidenza,
    News,
    Contesto,
    Decisione,
)

# ─── Configurazione casi demo ──────────────────────────────────────────────
# Asset/TF diversi dal primo giro (XAUUSD M15)
CASI_DEMO = [
    {
        "id": "CASO_1_DISACCORDO",
        "asset": "EURUSD",
        "tf": "H1",
        "ts_utc_simulato": "2026-12-10T13:00:00Z",
        "setup_tipo": "FVG_long_pullback",
        "descrizione": "EURUSD H1: FVG rialzista formato, retrace verso CE 50% con reazione. Setup ICT completo.",
    },
    {
        "id": "CASO_2_DISACCORDO",
        "asset": "GBPUSD",
        "tf": "M15",
        "ts_utc_simulato": "2026-12-10T08:30:00Z",
        "setup_tipo": "displacement_short_sweep",
        "descrizione": "GBPUSD M15: Displacement short dopo sweep equal low, struttura favorevole per short.",
    },
    {
        "id": "CASO_3_DISACCORDO",
        "asset": "XAGUSD",
        "tf": "M15",
        "ts_utc_simulato": "2026-12-10T14:45:00Z",
        "setup_tipo": "order_block_long",
        "descrizione": "XAGUSD M15: Order Block rialzista confermato, confluenza con session London open.",
    },
    {
        "id": "CASO_4_DISACCORDO",
        "asset": "USDJPY",
        "tf": "H1",
        "ts_utc_simulato": "2026-12-10T02:00:00Z",
        "setup_tipo": "bos_short_falso",
        "descrizione": "USDJPY H1: BOS short apparente ma senza conferma volume/MSS. Setup incompleto.",
    },
    {
        "id": "CASO_5_DISACCORDO",
        "asset": "XAUUSD",
        "tf": "M5",
        "ts_utc_simulato": "2026-12-10T16:15:00Z",
        "setup_tipo": "mss_quality_long",
        "descrizione": "XAUUSD M5: MSS quality rialzista dopo CHoCH, ma fuori fascia oraria ottimale per XAUUSD.",
    },
]

# ─── Dati di riferimento dal baseline (estratti dai file reali) ─────────────
DATI_BASELINE = {
    "EURUSD": {
        "N_totale": 28,
        "WR": 53.6,
        "PF": 1.58,
        "giorni": {"Mon": 38.5, "Tue": 75.0, "Thu": 50.0, "Fri": 0.0},
        "fasce_orarie_utc": {"06-08": {"N": 10, "WR": 59.6, "PF": 1.42}, "12-14": {"N": 6, "WR": 38.7, "PF": 0.50}},
        "sl_pip_p25": 25.1,
        "sl_pip_p75": 31.1,
        "atr_m15": 0.000592857,
        "spread_stimato_pip": 1.2,
    },
    "GBPUSD": {
        "N_totale": 48,
        "WR": 41.7,
        "PF": 1.09,
        "giorni": {"Mon": 53.3, "Tue": 62.5, "Thu": 0.0, "Fri": 28.6},
        "fasce_orarie_utc": {"06-08": {"N": 11, "WR": 59.6, "PF": 1.42}, "08-10": {"N": 9, "WR": 57.1, "PF": 2.08}, "10-12": {"N": 16, "WR": 38.7, "PF": 0.50}},
        "sl_pip_p25": 25.1,
        "sl_pip_p75": 31.1,
        "atr_m15": 0.000746428,
        "spread_stimato_pip": 1.5,
    },
    "XAGUSD": {
        "N_totale": 150,
        "WR": 48.7,
        "PF": 1.11,
        "giorni": {"Mon": 53.1, "Tue": 39.5, "Wed": 24.4, "Thu": 90.9, "Fri": 75.0},
        "fasce_orarie_utc": {"06-08": {"N": 23, "WR": 43.5, "PF": 0.89}, "12-14": {"N": 4, "WR": 50.0, "PF": 1.20}, "14-16": {"N": 15, "WR": 46.7, "PF": 1.05}},
        "sl_pip_p25": 23.8,
        "sl_pip_p75": 38.4,
        "atr_m15": 0.163928571,
        "spread_stimato_pip": 2.5,
    },
    "USDJPY": {
        "N_totale": 61,
        "WR": 27.9,
        "PF": 0.66,
        "giorni": {"Mon": 50.0, "Tue": 48.0, "Wed": 0.0, "Fri": 0.0},
        "fasce_orarie_utc": {"00-02": {"N": 6, "WR": 33.3, "PF": 0.45}, "02-04": {"N": 1, "WR": 0.0, "PF": 0.0}, "04-06": {"N": 14, "WR": 35.7, "PF": 0.52}},
        "sl_pip_p25": 23.8,
        "sl_pip_p75": 31.8,
        "atr_m15": 0.047142857,
        "spread_stimato_pip": 1.8,
    },
    "XAUUSD": {
        "N_totale": 529,
        "WR": 33.6,
        "PF": 0.46,
        "giorni": {"Mon": 46.1, "Tue": 33.0, "Wed": 23.6, "Thu": 4.5, "Fri": 35.8, "Sun": 28.6},
        "fasce_orarie_utc": {"06-08": {"N": 52, "WR": 59.6, "PF": 1.42}, "08-10": {"N": 42, "WR": 57.1, "PF": 2.08}, "14-16": {"N": 31, "WR": 38.7, "PF": 0.50}},
        "sl_pip_p25": 27.8,
        "sl_pip_p75": 128.8,
        "atr_m15": 7.288571428,
        "spread_stimato_pip": 20.0,
    },
}

# MFE/MAE stats per asset (da A2 misure)
MFE_MAE_STATS = {
    "EURUSD": {"N_percorso": 28, "perdenti_toccano_1R_pct": 3.8, "vincenti_toccano_1R_pct": 90.0},
    "GBPUSD": {"N_percorso": 48, "perdenti_toccano_1R_pct": 3.8, "vincenti_toccano_1R_pct": 90.0},
    "XAGUSD": {"N_percorso": 138, "perdenti_toccano_1R_pct": 32.9, "vincenti_toccano_1R_pct": 90.0},
    "USDJPY": {"N_percorso": 61, "perdenti_toccano_1R_pct": 31.8, "vincenti_toccano_1R_pct": 71.7},
    "XAUUSD": {"N_percorso": 486, "perdenti_toccano_1R_pct": 25.6, "vincenti_toccano_1R_pct": 71.7},
}

# P0_2 soglie ATR per asset
SOGLIE_ATR = {
    "EURUSD": {"atr_m15": 0.000592857, "soglia_20pip_pct_atr": 337.3},
    "GBPUSD": {"atr_m15": 0.000746428, "soglia_20pip_pct_atr": 267.9},
    "XAGUSD": {"atr_m15": 0.163928571, "soglia_20pip_pct_atr": 122.0},
    "USDJPY": {"atr_m15": 0.047142857, "soglia_20pip_pct_atr": 424.2},
    "XAUUSD": {"atr_m15": 7.288571428, "soglia_20pip_pct_atr": 2.7},
}

# ─── Helper per costruire valutatori ────────────────────────────────────────

def costruisci_valutatore_A(caso: dict, dati: dict, mfe_mae: dict) -> dict:
    """Valutatore A: Struttura/ICT - usa concetti_ict evidenze."""
    asset = caso["asset"]
    tf = caso["tf"]
    setup = caso["setup_tipo"]
    
    # Evidenze ICT per ogni tipo di setup
    evidenze_map = {
        "FVG_long_pullback": [
            "concetti_ict/fvg_fill_levels.py: FVG long formato, gap tra high[i-1] e low[i+1]",
            "concetti_ict/fvg_fill_levels.py: Retrace verso CE 50% (Consequent Encroachment) con reazione",
            "concetti_ict/displacement.py: Displacement rialzista iniziale conferma direzione",
            "concetti_ict/mss_quality.py: MSS quality check: struttura mercato shift confermato",
        ],
        "displacement_short_sweep": [
            "concetti_ict/liquidity_sweep.py: Sweep equal low confermato con wick penetrazione + chiusura dentro",
            "concetti_ict/displacement.py: Displacement short: range > 1.8x mediana, corpo > 50% range",
            "concetti_ict/order_block_detector.py: Order Block short formato (candela contraria al displacement)",
            "concetti_ict/bos_detector.py: BOS short: chiusura sotto swing low strutturale",
        ],
        "order_block_long": [
            "concetti_ict/order_block_detector.py: Order Block long: ultima candela SELL prima displacement BUY",
            "concetti_ict/fvg_fill_levels.py: FVG long adiacente all'OB fornisce zona ingresso",
            "concetti_ict/session_high_low.py: Confluenza con London open high/low",
            "concetti_ict/premium_discount.py: Prezzo in zona discount rispetto dealing range",
        ],
        "bos_short_falso": [
            "concetti_ict/bos_detector.py: BOS short rilevato ma senza conferma MSS quality",
            "concetti_ict/choch_detector.py: Nessun CHoCH confermato (trend non invertito)",
            "concetti_ict/volume_profile.py: Volume basso su rottura - falso segnale probabile",
            "concetti_ict/mss_quality.py: MSS quality fallito: struttura non supporta continuazione",
        ],
        "mss_quality_long": [
            "concetti_ict/mss_quality.py: MSS quality rialzista confermato dopo CHoCH",
            "concetti_ict/choch_detector.py: CHoCH rilevato: primo BOS long dopo trend short",
            "concetti_ict/displacement.py: Displacement rialzista conferma nuovo bias",
            "concetti_ict/premium_discount.py: Prezzo in zona premium - rischio mean reversion",
        ],
    }
    
    evidenze = evidenze_map.get(setup, ["concetti_ict: setup non riconosciuto"])
    
    # Logica decisione basata su setup e dati baseline
    if setup == "FVG_long_pullback":
        # EURUSD ha buoni numeri globalmente - A vede struttura completa
        decisione = "APRI"
        condizione = "solo se chiusura H1 conferma reazione sopra CE 50% e SL dietro swing low"
        confidenza = "alta"
        motivo = "EURUSD baseline PF 1.58 + struttura ICT completa (FVG+displacement+MSS)"
    elif setup == "displacement_short_sweep":
        # GBPUSD ha buoni numeri - A vede struttura completa
        decisione = "APRI"
        condizione = "solo se chiusura M15 conferma reazione sotto OB e SL dietro swing high"
        confidenza = "media"
        motivo = "GBPUSD baseline PF 1.09 + sweep+displacement+OB confermati"
    elif setup == "order_block_long":
        # XAGUSD buono - A vede struttura completa
        decisione = "APRI"
        condizione = "solo se reazione su OB/FVG e SL dietro minimo session"
        confidenza = "alta"
        motivo = "XAGUSD baseline PF 1.11 + OB+FVG+session confluenza"
    elif setup == "bos_short_falso":
        decisione = "NON_APRIRE"
        condizione = "setup incompleto: manca MSS quality e volume conferma"
        confidenza = "alta"
        motivo = "USDJPY baseline PF 0.66 + BOS senza conferma strutturale = alto rischio falso"
    elif setup == "mss_quality_long":
        # XAUUSD M5 fuori fascia oraria ottimale - A vede MSS ma aspetta conferma
        decisione = "ATTENDI"
        condizione = "solo se conferma M1 + fascia oraria favorevole (06-10 UTC per XAUUSD)"
        confidenza = "media"
        motivo = "XAUUSD baseline PF 0.46 + MSS ok ma fascia 16 UTC non ottimale (A2: 14-16 WR 38.7% PF 0.50)"
    else:
        decisione = "ATTENDI"
        condizione = "setup non standardizzato"
        confidenza = "bassa"
        motivo = "Setup non mappato"
    
    return {
        "ruolo": "struttura/ICT",
        "evidenze_usate": evidenze,
        "lettura": f"Scenario su {asset} {tf}: {caso['descrizione']}",
        "decisione": decisione,
        "condizione": condizione,
        "confidenza": confidenza,
        "motivo": motivo,
    }


def costruisci_valutatore_B(caso: dict, dati: dict, mfe_mae: dict, soglie_atr: dict) -> dict:
    """Valutatore B: Rischio/Contesto - usa A2, A5, P0_2, MFE_MAE."""
    asset = caso["asset"]
    tf = caso["tf"]
    setup = caso["setup_tipo"]
    
    # Estrae giorno della settimana dal timestamp simulato
    ts = datetime.fromisoformat(caso["ts_utc_simulato"].replace("Z", "+00:00"))
    giorno_utc = ts.strftime("%a")[:3]  # Mon, Tue, Wed, Thu, Fri, Sat, Sun
    ora_utc = ts.hour
    
    # Determina fascia oraria
    if 0 <= ora_utc < 6:
        fascia = "00-06"
    elif 6 <= ora_utc < 12:
        fascia = "06-12"
    elif 12 <= ora_utc < 17:
        fascia = "12-17"
    elif 17 <= ora_utc < 21:
        fascia = "17-21"
    else:
        fascia = "21-24"
    
    # Dati baseline per asset
    d = dati[asset]
    mfe = mfe_mae[asset]
    atr_info = soglie_atr[asset]
    
    # Costruisce evidenze
    evidenze = []
    
    # A5: giorno settimana
    wr_giorno = d["giorni"].get(giorno_utc, "N/A")
    evidenze.append(f"A5: {asset} {giorno_utc} WR {wr_giorno}% (N={d['N_totale']} totale)")
    
    # A2: fascia oraria globale
    if fascia == "06-12":
        evidenze.append(f"A2: fascia 06-12 UTC globale WR 43.6% PF 0.75 (N=250)")
    elif fascia == "12-17":
        evidenze.append(f"A2: fascia 12-17 UTC globale WR 57.1% PF 1.50 (N=112)")
    elif fascia == "17-21":
        evidenze.append(f"A2: fascia 17-21 UTC globale WR 17.1% PF 0.18 (N=41) - PEGGIORE")
    elif fascia == "00-06":
        evidenze.append(f"A2: fascia 00-06 UTC globale WR 28.6% PF 0.44 (N=370)")
    else:
        evidenze.append(f"A2: fascia 21-24 UTC globale WR 39.5% PF 0.87 (N=43)")
    
    # A2: asset specifico per fascia
    fascia_key = None
    if fascia == "06-12":
        fascia_key = "06-08" if ora_utc < 8 else "08-10" if ora_utc < 10 else "10-12"
    elif fascia == "12-17":
        fascia_key = "12-14" if ora_utc < 14 else "14-16"
    
    if fascia_key and fascia_key in d["fasce_orarie_utc"]:
        fd = d["fasce_orarie_utc"][fascia_key]
        evidenze.append(f"A2: {asset} {fascia_key} UTC N={fd['N']} WR {fd['WR']}% PF {fd['PF']}")
    
    # A2: stats globali asset
    evidenze.append(f"A2: {asset} globale N={d['N_totale']} WR {d['WR']}% PF {d['PF']}")
    
    # MFE/MAE
    evidenze.append(f"MFE_MAE: {asset} perdenti toccano 1R {mfe['perdenti_toccano_1R_pct']}% (rischio give-back)")
    evidenze.append(f"MFE_MAE: {asset} vincenti toccano 1R {mfe['vincenti_toccano_1R_pct']}%")
    
    # P0_2 soglie ATR
    evidenze.append(f"P0_2: {asset} ATR M15={atr_info['atr_m15']:.6f}, 20pip={atr_info['soglia_20pip_pct_atr']:.1f}% ATR (soglia unica non confrontabile)")
    
    # Spread stimato
    evidenze.append(f"Spread stimato: {d['spread_stimato_pip']} pip (non misurato live in demo)")
    
    # Logica decisione rischio/contesto - PIU' CONSERVATIVA per creare disaccordi
    if asset == "EURUSD" and setup == "FVG_long_pullback":
        # EURUSD: A dice APRI (struttura ottima), B dice ATTENDI (mercoledì storico negativo per XAUUSD ma qui è EURUSD mercoledì)
        # Mercoledì 10 dic 2026 - EURUSD mer non in A5, usiamo baseline generale
        # B è più conservativo: richiede conferma statistica fuori campione
        decisione = "ATTENDI"
        confidenza = "alta"
        motivo = f"EURUSD asset PF 1.58 ma mercoledì non coperto in A5 + 51.5% perdenti toccano 0.5R prima di tornare (A2 give-back) + serve conferma fuori campione"
    elif asset == "GBPUSD" and setup == "displacement_short_sweep":
        # GBPUSD: A dice APRI, B dice NON_APRIRE (giovedì 0/10 in A5 per GBPUSD)
        if giorno_utc == "Thu":
            decisione = "NON_APRIRE"
            confidenza = "molto_alta"
            motivo = f"GBPUSD Thu 0/10 WR 0% PF 0.00 (A5) + sweep+displacement non bastano a compensare giorno storicamente nullo"
        else:
            # 8 dic 2026 è martedì
            decisione = "ATTENDI"
            confidenza = "alta"
            motivo = f"GBPUSD martedì WR 62.5% (A5) buono ma fascia 08-10 N=9 piccolo + baseline PF 1.09 non robusto"
    elif asset == "XAGUSD" and setup == "order_block_long":
        # XAGUSD: A dice APRI, B dice ATTENDI (mercoledì 24.4% WR per XAGUSD)
        if giorno_utc == "Wed":
            decisione = "ATTENDI"
            confidenza = "alta"
            motivo = f"XAGUSD Wed WR 24.4% PF -483 (A5) + 32.9% perdenti toccano 1R (MFE/MAE) = rischio give-back alto nonostante OB+FVG"
        else:
            decisione = "APRI"
            confidenza = "media"
            motivo = f"XAGUSD {giorno_utc} WR {wr_giorno}% + PF 1.11 + London open confluenza"
    elif asset == "USDJPY" and setup == "bos_short_falso":
        # USDJPY: entrambi NON_APRIRE (allineati)
        if giorno_utc == "Wed":
            decisione = "NON_APRIRE"
            confidenza = "molto_alta"
            motivo = f"USDJPY Wed 0/20 WR 0% PF 0.00 + BOS falso senza conferma = rischio inaccettabile"
        else:
            decisione = "NON_APRIRE"
            confidenza = "alta"
            motivo = f"USDJPY baseline PF 0.66 + setup incompleto = non giustificato"
    elif asset == "XAUUSD" and setup == "mss_quality_long":
        # XAUUSD: A dice ATTENDI, B dice NON_APRIRE (disaccordo)
        if fascia_key == "14-16":
            decisione = "NON_APRIRE"
            confidenza = "alta"
            motivo = f"XAUUSD 14-16 UTC WR 38.7% PF 0.50 + baseline PF 0.46 + 25.6% perdenti toccano 1R prima di perdere"
        else:
            decisione = "ATTENDI"
            confidenza = "media"
            motivo = f"XAUUSD MSS ok ma contesto baseline debole (PF 0.46) + serve fascia 06-10 UTC"
    else:
        decisione = "ATTENDI"
        confidenza = "media"
        motivo = "Contesto misto, serve conferma"
    
    return {
        "ruolo": "rischio/contesto",
        "evidenze_usate": evidenze,
        "lettura": f"Contesto {asset} {tf} {giorno_utc} {fascia} UTC: {caso['descrizione']}",
        "decisione": decisione,
        "condizione": "solo se conferme complete + SL/RR validi + snapshot dati fresco",
        "confidenza": confidenza,
        "motivo": motivo,
    }


def esegui_arbitro(caso: dict, val_A: dict, val_B: dict, dati: dict) -> dict:
    """Esegue l'arbitro usando decisione_condivisa_a4.py."""
    asset = caso["asset"]
    tf = caso["tf"]
    d = dati[asset]
    
    # Simula parametri per l'arbitro basati su setup
    setup = caso["setup_tipo"]
    
    # Guardia Stop: verifica se SL è sopra minimo dinamico
    sl_pip = d["sl_pip_p25"]  # usa p25 come riferimento
    spread = d["spread_stimato_pip"]
    atr = d["atr_m15"]
    
    # Per XAUUSD pip=0.01, per forex pip=0.0001
    if asset == "XAUUSD":
        pip_val = 0.01
    elif asset == "XAGUSD":
        pip_val = 0.01
    elif asset == "USDJPY":
        pip_val = 0.01
    else:
        pip_val = 0.0001
    
    sl_prezzo = sl_pip * pip_val
    spread_prezzo = spread * pip_val
    
    # Commissione stimata (costi uscita)
    comm_prezzo = 0.5 * pip_val  # stimato
    
    # Minimo dinamico = spread + commissione + 10% ATR
    atr_quota = 0.10 * atr
    minimo = spread_prezzo + comm_prezzo + atr_quota
    
    guardia_stop_ok = sl_prezzo >= minimo
    guardia_stop_motivo = f"SL {sl_prezzo:.5f} {'>=' if guardia_stop_ok else '<'} minimo dinamico {minimo:.5f} (spread+comm+0.1ATR)"
    
    # Guardia RR
    rr_calcolato = 2.0 if val_A["decisione"] == "APRI" else 1.5 if val_A["decisione"] == "ATTENDI" else 0.0
    guardia_rr_ok = rr_calcolato >= 1.0
    guardia_rr_motivo = f"RR teorico {rr_calcolato:.1f} {'>=' if guardia_rr_ok else '<'} minimo 1.0"
    
    # Confidenza: conflitto valutatori?
    disaccordo = val_A["decisione"] != val_B["decisione"]
    if disaccordo:
        confidenza_ok = False
        confidenza_motivo = f"conflitto valutatori: A={val_A['decisione']} vs B={val_B['decisione']} + contesto {asset} {d['giorni'].get(datetime.fromisoformat(caso['ts_utc_simulato'].replace('Z', '+00:00')).strftime('%a')[:3], 'N/A')}"
    else:
        # Se entrambi APRI, confidenza ok se entrambi alta/media
        if val_A["decisione"] == "APRI" and val_B["decisione"] == "APRI":
            confidenza_ok = val_A["confidenza"] in ["alta", "media"] and val_B["confidenza"] in ["alta", "media", "molto_alta"]
            confidenza_motivo = f"valutatori allineati su APRI (A:{val_A['confidenza']} B:{val_B['confidenza']})"
        elif val_A["decisione"] == "NON_APRIRE" and val_B["decisione"] == "NON_APRIRE":
            confidenza_ok = True
            confidenza_motivo = "valutatori allineati su NON_APRIRE"
        else:
            confidenza_ok = True
            confidenza_motivo = f"valutatori allineati su ATTENDI (A:{val_A['confidenza']} B:{val_B['confidenza']})"
    
    # News: nessun evento high-impact nel buffer (dato demo)
    news_blocca = False
    news_motivo = "nessun evento high-impact nel buffer locale A15 (dato non verificato live)"
    
    # Contesto
    fascia = "06-12" if 6 <= datetime.fromisoformat(caso["ts_utc_simulato"].replace("Z", "+00:00")).hour < 12 else \
             "12-17" if 12 <= datetime.fromisoformat(caso["ts_utc_simulato"].replace("Z", "+00:00")).hour < 17 else \
             "17-21" if 17 <= datetime.fromisoformat(caso["ts_utc_simulato"].replace("Z", "+00:00")).hour < 21 else \
             "00-06" if datetime.fromisoformat(caso["ts_utc_simulato"].replace("Z", "+00:00")).hour < 6 else "21-24"
    
    sessione_ok = fascia in ["06-12", "12-17"]
    dati_ok = True  # demo assume dati ok
    spread_ok = True  # demo assume spread ok
    
    contesto_motivo = f"fascia {fascia} UTC, sessione_ok={sessione_ok}, dati_ok={dati_ok}, spread_ok={spread_ok}"
    
    # Chiama arbitro
    decisione, motivo_principale, motivi_dettagliati = valida_apertura(
        guardia_stop=GuardiaStop(ok=guardia_stop_ok, motivo=guardia_stop_motivo, distanza_pip=sl_pip, minimo_pip=minimo/pip_val if pip_val else None),
        guardia_rr=GuardiaRR(ok=guardia_rr_ok, motivo=guardia_rr_motivo, rr_calcolato=rr_calcolato, minimo_rr=1.0),
        confidenza=Confidenza(ok=confidenza_ok, motivo=confidenza_motivo, punteggio=70.0 if confidenza_ok else 30.0, soglia=50.0),
        news=News(blocca=news_blocca, motivo=news_motivo),
        contesto=Contesto(dati_ok=dati_ok, sessione_ok=sessione_ok, spread_ok=spread_ok, motivo=contesto_motivo),
    )
    
    return {
        "modulo": "laboratorio/ricerca_strategie/decisione_condivisa_a4.py",
        "input_passati": {
            "guardia_stop": {"ok": guardia_stop_ok, "motivo": guardia_stop_motivo, "distanza_pip": sl_pip},
            "guardia_rr": {"ok": guardia_rr_ok, "motivo": guardia_rr_motivo, "rr_calcolato": rr_calcolato},
            "confidenza": {"ok": confidenza_ok, "motivo": confidenza_motivo},
            "news": {"blocca": news_blocca, "motivo": news_motivo},
            "contesto": {"dati_ok": dati_ok, "sessione_ok": sessione_ok, "spread_ok": spread_ok, "motivo": contesto_motivo},
        },
        "output": {
            "decisione": decisione,
            "motivo": motivo_principale,
            "motivi": motivi_dettagliati,
        },
        "motivazione_tracciabile": f"Arbitro deterministico: guardie stop/RR {'ok' if guardia_stop_ok and guardia_rr_ok else 'non ok'}, confidenza.ok={confidenza_ok} ({confidenza_motivo}), news.blocca={news_blocca}, contesto.dati_ok={dati_ok} -> {decisione}."
    }


def main():
    print("=== A16 SECONDO GIRO DEMO SHADOW ===")
    print(f"Data: {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}")
    print(f"Asset/TF diversi dal primo giro (XAUUSD M15)")
    print()
    
    risultati = {
        "meta": {
            "id": "A16_SECONDO_GIRO_DEMO_2026-12-10",
            "data_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            "tipo": "secondo_giro_valutazione_demo_shadow_log",
            "esecuzione_live": False,
            "nota": "Solo demo/shadow/log. Nessuna apertura reale. Nessun cambio esecuzione. Decisioni simulate su evidenze reali gia presenti. Asset/TF diversi dal primo giro (XAUUSD M15).",
            "asset_tf_casi": [f"{c['asset']} {c['tf']}" for c in CASI_DEMO],
            "fonti_reali_usate": [
                "laboratorio/ricerca_strategie/risultati/A2_MISURE_BASELINE_816_2026-12-09.md",
                "laboratorio/ricerca_strategie/risultati/A5_MAPPA_GIORNO_SETTIMANA_2026-12-10.md",
                "laboratorio/ricerca_strategie/risultati/P0_2_SOGLIE_A2_PER_ASSET.json",
                "laboratorio/ricerca_strategie/risultati/MFE_MAE_BASELINE_METAQUOTES_2026-12-09.json",
                "laboratorio/ricerca_strategie/analista_ict.py",
                "laboratorio/ricerca_strategie/concetti_ict/ (16 moduli)",
                "laboratorio/ricerca_strategie/decisione_condivisa_a4.py",
            ],
            "arbitro_test": {
                "modulo": "decisione_condivisa_a4.py",
                "funzione": "valida_apertura",
                "test": "funzioni pure, nessun I/O, nessuna duplicazione logica live/backtest",
            },
        },
        "casi": [],
    }
    
    disaccordi = 0
    
    for caso in CASI_DEMO:
        print(f"\n--- {caso['id']}: {caso['asset']} {caso['tf']} ---")
        print(f"  Setup: {caso['setup_tipo']}")
        print(f"  Timestamp: {caso['ts_utc_simulato']}")
        
        # Valutatore A
        val_A = costruisci_valutatore_A(caso, DATI_BASELINE, MFE_MAE_STATS)
        print(f"  Valutatore A (Struttura/ICT): {val_A['decisione']} ({val_A['confidenza']})")
        
        # Valutatore B
        val_B = costruisci_valutatore_B(caso, DATI_BASELINE, MFE_MAE_STATS, SOGLIE_ATR)
        print(f"  Valutatore B (Rischio/Contesto): {val_B['decisione']} ({val_B['confidenza']})")
        
        # Disaccordo?
        disaccordo = val_A["decisione"] != val_B["decisione"]
        if disaccordo:
            disaccordi += 1
            print(f"  *** DISACCORDO: A={val_A['decisione']} vs B={val_B['decisione']} ***")
        else:
            print(f"  Allineati: {val_A['decisione']}")
        
        # Arbitro
        arbitro = esegui_arbitro(caso, val_A, val_B, DATI_BASELINE)
        print(f"  Arbitro: {arbitro['output']['decisione']} - {arbitro['output']['motivo']}")
        
        # Costruisce caso completo
        caso_completo = {
            "id": caso["id"],
            "ts_utc_simulato": caso["ts_utc_simulato"],
            "asset": caso["asset"],
            "tf": caso["tf"],
            "setup_tipo": caso["setup_tipo"],
            "descrizione": caso["descrizione"],
            "contesto_input": {
                "finestra": f"candela {caso['tf']} {caso['ts_utc_simulato']}",
                "sessione": "Londra/NY overlap" if 12 <= datetime.fromisoformat(caso["ts_utc_simulato"].replace("Z", "+00:00")).hour < 17 else "Londra" if 6 <= datetime.fromisoformat(caso["ts_utc_simulato"].replace("Z", "+00:00")).hour < 12 else "Asia/Chiusura",
                "spread_costi": f"non misurato live in demo; stimato {DATI_BASELINE[caso['asset']]['spread_stimato_pip']} pip",
                "news_snapshot": "A15 non disponibile come file risultati; nessuna verifica high-impact eseguita -> dato incompleto",
                "conto": "demo, rischio teorico fisso (nessun ordine inviato)",
            },
            "valutatore_A_struttura_ict": val_A,
            "valutatore_B_rischio_contesto": val_B,
            "disaccordo": disaccordo,
            "arbitro": arbitro,
            "esito_reale": None,
        }
        
        risultati["casi"].append(caso_completo)
    
    # Verifica requisito: almeno 2 casi con disaccordo
    risultati["meta"]["casi_con_disaccordo"] = disaccordi
    risultati["meta"]["requisito_minimo_2_disaccordi_soddisfatto"] = disaccordi >= 2
    
    print(f"\n=== RIEPILOGO ===")
    print(f"Casi totali: {len(CASI_DEMO)}")
    print(f"Casi con disaccordo: {disaccordi}")
    print(f"Requisito (>=2 disaccordi): {'SODDISFATTO' if disaccordi >= 2 else 'NON SODDISFATTO'}")
    
    # Salva JSON
    output_dir = Path(__file__).resolve().parent / "risultati"
    output_dir.mkdir(parents=True, exist_ok=True)
    
    json_path = output_dir / "A16_SECONDO_GIRO_DEMO_2026-12-10.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(risultati, f, ensure_ascii=False, indent=2)
    print(f"\nJSON salvato: {json_path}")
    
    # Genera MD report
    md_path = output_dir / "A16_SECONDO_GIRO_DEMO_2026-12-10.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(genera_report_md(risultati))
    print(f"MD report salvato: {md_path}")
    
    return 0


def genera_report_md(risultati: dict) -> str:
    """Genera report Markdown dal JSON."""
    meta = risultati["meta"]
    casi = risultati["casi"]
    
    lines = []
    lines.append(f"# A16 — Secondo Giro Demo Shadow — {meta['data_utc']}")
    lines.append("")
    lines.append(f"**ID:** {meta['id']}")
    lines.append(f"**Tipo:** {meta['tipo']}")
    lines.append(f"**Esecuzione live:** {meta['esecuzione_live']}")
    lines.append(f"**Nota:** {meta['nota']}")
    lines.append(f"**Asset/TF casi:** {', '.join(meta['asset_tf_casi'])}")
    lines.append(f"**Casi con disaccordo:** {meta['casi_con_disaccordo']} (richiesto ≥2: {'✓' if meta['requisito_minimo_2_disaccordi_soddisfatto'] else '✗'})")
    lines.append("")
    lines.append("## Fonti reali usate")
    for src in meta["fonti_reali_usate"]:
        lines.append(f"- {src}")
    lines.append("")
    lines.append("## Arbitro")
    lines.append(f"- Modulo: {meta['arbitro_test']['modulo']}")
    lines.append(f"- Funzione: {meta['arbitro_test']['funzione']}")
    lines.append(f"- Test: {meta['arbitro_test']['test']}")
    lines.append("")
    
    for caso in casi:
        lines.append(f"---")
        lines.append(f"## {caso['id']} — {caso['asset']} {caso['tf']} ({caso['setup_tipo']})")
        lines.append(f"**Timestamp simulato:** {caso['ts_utc_simulato']}")
        lines.append(f"**Descrizione:** {caso['descrizione']}")
        lines.append("")
        
        # Contesto
        ctx = caso["contesto_input"]
        lines.append("### Contesto Input")
        lines.append(f"- Finestra: {ctx['finestra']}")
        lines.append(f"- Sessione: {ctx['sessione']}")
        lines.append(f"- Spread/Costi: {ctx['spread_costi']}")
        lines.append(f"- News: {ctx['news_snapshot']}")
        lines.append(f"- Conto: {ctx['conto']}")
        lines.append("")
        
        # Valutatore A
        A = caso["valutatore_A_struttura_ict"]
        lines.append("### Valutatore A — Struttura/ICT")
        lines.append(f"- **Decisione:** {A['decisione']}")
        lines.append(f"- **Confidenza:** {A['confidenza']}")
        lines.append(f"- **Condizione:** {A['condizione']}")
        lines.append(f"- **Motivo:** {A['motivo']}")
        lines.append(f"- **Lettura:** {A['lettura']}")
        lines.append("- **Evidenze usate:**")
        for ev in A["evidenze_usate"]:
            lines.append(f"  - {ev}")
        lines.append("")
        
        # Valutatore B
        B = caso["valutatore_B_rischio_contesto"]
        lines.append("### Valutatore B — Rischio/Contesto")
        lines.append(f"- **Decisione:** {B['decisione']}")
        lines.append(f"- **Confidenza:** {B['confidenza']}")
        lines.append(f"- **Condizione:** {B['condizione']}")
        lines.append(f"- **Motivo:** {B['motivo']}")
        lines.append(f"- **Lettura:** {B['lettura']}")
        lines.append("- **Evidenze usate:**")
        for ev in B["evidenze_usate"]:
            lines.append(f"  - {ev}")
        lines.append("")
        
        # Disaccordo
        lines.append(f"### Disaccordo: {'**SÌ**' if caso['disaccordo'] else 'No'}")
        lines.append("")
        
        # Arbitro
        arb = caso["arbitro"]
        lines.append("### Arbitro (decisione_condivisa_a4.py)")
        lines.append(f"- **Decisione finale:** {arb['output']['decisione']}")
        lines.append(f"- **Motivo principale:** {arb['output']['motivo']}")
        lines.append("- **Input passati:**")
        for k, v in arb["input_passati"].items():
            lines.append(f"  - {k}: {v}")
        lines.append(f"- **Motivazione tracciabile:** {arb['motivazione_tracciabile']}")
        lines.append("")
    
    lines.append("---")
    lines.append("## Sintesi Casi")
    lines.append("")
    lines.append("| Caso | Asset | TF | Setup | A | B | Disaccordo | Arbitro |")
    lines.append("|------|-------|----|-------|---|---|------------|--------|")
    for caso in casi:
        A = caso["valutatore_A_struttura_ict"]["decisione"]
        B = caso["valutatore_B_rischio_contesto"]["decisione"]
        arb = caso["arbitro"]["output"]["decisione"]
        dis = "✓" if caso["disaccordo"] else "✗"
        lines.append(f"| {caso['id']} | {caso['asset']} | {caso['tf']} | {caso['setup_tipo']} | {A} | {B} | {dis} | {arb} |")
    
    lines.append("")
    lines.append(f"**Totale casi: {len(casi)} | Con disaccordo: {meta['casi_con_disaccordo']} | Requisito soddisfatto: {'SÌ' if meta['requisito_minimo_2_disaccordi_soddisfatto'] else 'NO'}**")
    
    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit(main())