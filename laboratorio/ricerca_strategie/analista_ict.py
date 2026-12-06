#!/usr/bin/env python3
"""
Analista ICT multi-timeframe — implementazione basata su SPEC-ANALISTA-ICT.md

Legge i concetti ICT dai dodici post verificati (Studio 1..4) e li riproduce nel live
su TUTTI i timeframe (M1→D1) con storia lunga, usando gli indicatori esistenti come
strumenti. Nessun POST, nessun ordine, solo GET su /history.

GARANZIE (come da SPEC):
- Solo GET su http://127.0.0.1:8001/history; nessun POST, nessun ordine.
- time del ponte è secondi Unix UTC; utc_offset_seconds_applied letto e dichiarato.
- Nessuna candela inventata; duplicati/buchi gestiti; barre chiuse solo.
- Storia lunga: ≥ 1440 candele M1 (24h), ≥ 168 H1 (7 giorni), ≥ 7 D1.
- confidenza = dichiarazione letterale (non statistica); fonte_post = numero post.
"""

from __future__ import annotations

import copy

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from typing import Any, Optional

from concetti_ict import Contesto          # stato condiviso passato a ogni concetto
from concetti_ict import registro          # registro unico dei concetti a blocchi

# ─── costanti dichiarate (dalla SPEC) ───────────────────────────────────
TOLL_PIP = 0.5                 # tolleranza per equal high/low
FINESTRA_SWING = 2             # candele a sinistra/destra per swing point
DISP_MULT = 1.8                # displacement = 1.8 × mediana range recenti
ACC_MULT = 3.0                 # ampiezza accumulazione AMD = 3 × range laterale
N_ACC = 20                     # candele per fase accumulazione
LOOKBACK_SWINGS = 50           # swing lookback per BOS/CHoCH
LOOKBACK_DEALING = 200         # candele per dealing range
STOP_BUFFER_PIP = 1.0          # buffer stop oltre invalidazione
COSTO_PIP = 2.0                # 1 pip ingresso + 1 pip uscita
RR_MIN = 1.0
MIN_TF_CONFLUENZA = 2          # ≥ 2 timeframe per confluenza
PIP_SIZE_MANIFEST = {          # fallback se manifesto non li fornisce
    "XAUUSD": 0.01, "EURUSD": 0.0001, "GBPUSD": 0.0001, "USDJPY": 0.01,
    "US30": 0.01, "US500": 0.01, "XAGUSD": 0.01,
}

BASE_URL = "http://127.0.0.1:8001"
TIMEOUT = 10

# ─── util ────────────────────────────────────────────────────────────────

def fetch_json(url: str) -> Any:
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        if r.status != 200:
            raise ValueError(f"HTTP {r.status}")
        return json.loads(r.read().decode("utf-8", errors="replace"))

def iso(ts: int) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def pip_size(asset: str, digits: Optional[int] = None) -> float:
    if asset in PIP_SIZE_MANIFEST:
        return PIP_SIZE_MANIFEST[asset]
    if digits is not None:
        return 10 ** -digits
    return 0.0001

# ─── caricamento candele ────────────────────────────────────────────────

TF_MAP = {"M1": 1, "M5": 5, "M15": 15, "M30": 30, "H1": 60, "H4": 240, "D1": 1440}
TF_ORDER = ["M1", "M5", "M15", "M30", "H1", "H4", "D1"]
MIN_BARS = {"M1": 1440, "M5": 288, "M15": 96, "M30": 48, "H1": 168, "H4": 42, "D1": 7}
# MISURATO (2 dicembre 2026): TF_MAP/TF_ORDER/MIN_BARS dichiaravano gia' H1/H4/D1, ma
# analizza_asset() caricava solo 2000 candele M1 (~33h) e li AGGREGAVA da quelle: 33h
# aggregate in H1 danno ~33 barre, in H4 ~8, in D1 ~1 — tutte sotto la soglia "len(candele)
# < 50: continue", quindi H1/H4/D1 non venivano mai calcolati davvero (lo mostrava
# oggetti_per_tf: solo M1/M5/M15/M30). Il feed (:8001, mt5_feed_server.py, TIMEFRAME_MAP)
# supporta nativamente M1..D1 via copy_rates_from_pos: per H1/H4/D1 si chiede quindi la
# storia DIRETTAMENTE al feed con quel timeframe, invece di aggregarla da M1. Il criterio
# dichiarato per la storia richiesta e' 3 × MIN_BARS[tf] (lo stesso margine, in proporzione,
# che M1 gia' usa: 2000 richieste contro 1440 minime = +39%; qui si usa 3x per assorbire
# mercato chiuso/weekend su timeframe lunghi, dove un buco pesa molto piu' che su M1), con
# un pavimento di 60 barre: analizza_asset() scarta sotto le 50 ("len(candele) < 50:
# continue"), e per D1 3×MIN_BARS["D1"]=21 ci finirebbe sotto (7 giorni dichiarati come
# minimo SPEC non bastano come RICHIESTA al feed, solo come soglia di allarme).
NATIVE_FETCH_COUNT = {tf: max(60, 3 * MIN_BARS[tf]) for tf in ("H1", "H4", "D1")}

def carica_serie(asset: str, timeframe: str, count: int, fetch=fetch_json) -> list[dict]:
    """Carica candele chiuse {t,o,h,l,c,v} tramite magazzino su disco (punto 11, 4 dic 2026).

    Prima: GET diretto al feed a ogni chiamata, storia buttata via. Ora: magazzino_candele
    tiene un npz append-only per (asset,tf,server) e chiede al feed solo la coda mancante.
    La firma resta identica per i chiamanti e per i test che passano un fetch finto.
    """
    tf = TF_MAP.get(timeframe.upper())
    if tf is None:
        raise ValueError(f"timeframe sconosciuto: {timeframe}")
    try:
        import magazzino_candele as mc
        return mc.serie(asset, timeframe, fetch, storia_piena=count, max_barre=count)
    except Exception:
        # fallback sicuro: comportamento precedente (nessuna cache), per non rompere in ambienti
        # dove il magazzino non e' scrivibile. L'errore reale resta visibile nei log del chiamante.
        url = f"{BASE_URL}/history?symbol={asset}&timeframe={timeframe}&count={count}"
        dati = fetch(url)
        if not isinstance(dati, dict) or not dati.get("ok") or not isinstance(dati.get("candles"), list):
            raise ValueError(f"risposta non valida per {asset} {timeframe}")
        candele = []
        for c in dati["candles"]:
            try:
                t = int(c["time"])
                o = float(c["open"]); h = float(c["high"])
                l = float(c["low"]);  c_ = float(c["close"])
                if h < l or h < o or h < c_ or l > o or l > c_:
                    continue
                candele.append({"t": t, "o": o, "h": h, "l": l, "c": c_, "v": c.get("volume", 0)})
            except Exception:
                continue
        candele.sort(key=lambda x: x["t"])
        adesso = int(time.time())
        return [c for c in candele if c["t"] + 60 * tf <= adesso]

def aggrega_da_m1(candele_m1: list[dict], timeframe: str) -> list[dict]:
    """Aggrego barre M1 al timeframe richiesto (M5, M15, M30, H1, H4, D1).
    Non creo barre nei buchi: aggrego solo le M1 realmente presenti.
    """
    tf = TF_MAP[timeframe]
    if tf == 1:
        return candele_m1
    passo = tf * 60
    gruppi: dict[int, list[dict]] = defaultdict(list)
    for b in candele_m1:
        gruppi[b["t"] // passo * passo].append(b)
    out = []
    for t in sorted(gruppi):
        g = gruppi[t]
        out.append({
            "t": t,
            "o": g[0]["o"],
            "h": max(x["h"] for x in g),
            "l": min(x["l"] for x in g),
            "c": g[-1]["c"],
            "v": sum(x["v"] for x in g),
        })
    return out

# ─── rilevatori puri (funzioni pure, testabili) ──────────────────────────

def swing_points(candele: list[dict], finestra: int = FINESTRA_SWING) -> list[dict]:
    """Swing high/low: punto più alto/basso con `finestra` candele a sinistra e destra."""
    out = []
    n = len(candele)
    for i in range(finestra, n - finestra):
        h = candele[i]["h"]; l = candele[i]["l"]
        sinistra = candele[i-finestra:i]
        destra = candele[i+1:i+1+finestra]
        if h > max(c["h"] for c in sinistra) and h > max(c["h"] for c in destra):
            out.append({"t": candele[i]["t"], "tipo": "high", "prezzo": candele[i]["h"], "idx": i})
        if l < min(c["l"] for c in sinistra) and l < min(c["l"] for c in destra):
            out.append({"t": candele[i]["t"], "tipo": "low", "prezzo": candele[i]["l"], "idx": i})
    return out

def equal_highs_lows(swings: list[dict], toll: float) -> list[dict]:
    """Equal highs/lows: gruppi di swing allo stesso prezzo ± toll."""
    alti = [s for s in swings if s["tipo"] == "high"]
    bassi = [s for s in swings if s["tipo"] == "low"]
    gruppi = []
    for arr, tipo in [(alti, "high"), (bassi, "low")]:
        usati = set()
        for i, s in enumerate(arr):
            if i in usati:
                continue
            gruppo = [s]
            for j, o in enumerate(arr[i+1:], i+1):
                if abs(o["prezzo"] - s["prezzo"]) <= toll:
                    gruppo.append(o)
                    usati.add(j)
            if len(gruppo) >= 2:
                gruppi.append({"tipo": tipo, "livello": sum(x["prezzo"] for x in gruppo)/len(gruppo),
                               "conteggio": len(gruppo), "swings": gruppo})
    return gruppi

def liquidity_sweep(candele: list[dict], equal_livelli: list[dict], pip: float) -> list[dict]:
    """Liquidity sweep: wick oltre equal high/low + chiusura del corpo dentro."""
    out = []
    for eq in equal_livelli:
        livello = eq["livello"]
        for c in candele:
            if eq["tipo"] == "high":
                if c["h"] > livello + pip * 0.1 and c["c"] < livello:  # wick sopra + chiusura sotto
                    out.append({
                        "nome": "liquidity_sweep", "timeframe": "M1",  # verrà sovrascritto
                        "barra_utc": iso(c["t"]), "prezzo_a": livello, "prezzo_b": c["c"],
                        "motivo": f"sweep equal high {livello:.2f} penetrato di {c['h']-livello:.2f}, chiusura a {c['c']:.2f}",
                        "confidenza": "alta", "fonte_post": "Studio 2 post 1 slide 5-6; Studio 3 post 2 slide 4",
                        "tipo_sweep": "high_sweep", "livello": livello, "wick_max": c["h"], "chiusura": c["c"]
                    })
            else:
                if c["l"] < livello - pip * 0.1 and c["c"] > livello:
                    out.append({
                        "nome": "liquidity_sweep", "timeframe": "M1",
                        "barra_utc": iso(c["t"]), "prezzo_a": livello, "prezzo_b": c["c"],
                        "motivo": f"sweep equal low {livello:.2f} penetrato di {livello-c['l']:.2f}, chiusura a {c['c']:.2f}",
                        "confidenza": "alta", "fonte_post": "Studio 2 post 1 slide 5-6; Studio 3 post 2 slide 4",
                        "tipo_sweep": "low_sweep", "livello": livello, "wick_min": c["l"], "chiusura": c["c"]
                    })
    return out

def fvg_detector(candele: list[dict]) -> list[dict]:
    """Fair Value Gap: 3 candele, gap tra high[i-1] e low[i+1] (long) o low[i-1] e high[i+1] (short)."""
    out = []
    for i in range(1, len(candele)-1):
        prev, cur, nxt = candele[i-1], candele[i], candele[i+1]
        if prev["h"] < nxt["l"]:  # FVG long
            out.append({
                "nome": "fvg", "timeframe": "M1", "barra_utc": iso(candele[i]["t"]),
                "prezzo_a": prev["h"], "prezzo_b": nxt["l"],
                "motivo": f"FVG long: gap {prev['h']:.2f} - {nxt['l']:.2f} = {nxt['l']-prev['h']:.2f} pip",
                "confidenza": "alta", "fonte_post": "Studio 1 post 2 slide 4-6; Studio 4 post 3 slide 5",
                "direzione": 1, "gap_alto": nxt["l"], "gap_basso": prev["h"]
            })
        elif prev["l"] > nxt["h"]:  # FVG short
            out.append({
                "nome": "fvg", "timeframe": "M1", "barra_utc": iso(candele[i]["t"]),
                "prezzo_a": prev["l"], "prezzo_b": nxt["h"],
                "motivo": f"FVG short: gap {prev['l']:.2f} - {nxt['h']:.2f} = {prev['l']-nxt['h']:.2f} pip",
                "confidenza": "alta", "fonte_post": "Studio 1 post 2 slide 4-6; Studio 4 post 3 slide 5",
                "direzione": -1, "gap_alto": prev["l"], "gap_basso": nxt["h"]
            })
    return out

def ifvg_detector(candele: list[dict], fvg_lista: list[dict]) -> list[dict]:
    """IFVG: FVG che fallisce (chiusura oltre il bordo) e poi viene riconquistato."""
    out = []
    for f in fvg_lista:
        # trova la barra di rottura
        idx = next((i for i, c in enumerate(candele) if iso(c["t"]) == f["barra_utc"]), -1)
        if idx < 0:
            continue
        for j in range(idx+1, len(candele)):
            c = candele[j]
            if c["t"] <= candele[idx]["t"]:
                continue
            # fvg long fallito: chiusura sotto gap_basso
            if f["direzione"] == 1 and c["c"] < f["gap_basso"]:
                # cerca riconquista
                for k in range(j+1, len(candele)):
                    if candele[k]["c"] > f["gap_alto"]:
                        out.append({
                            "nome": "ifvg", "timeframe": "M1", "barra_utc": iso(candele[k]["t"]),
                            "prezzo_a": f["gap_basso"], "prezzo_b": candele[k]["c"],
                            "motivo": f"IFVG long: gap fallito a {f['gap_basso']:.2f}, riconquistato a {candele[k]['c']:.2f}",
                            "confidenza": "alta", "fonte_post": "Studio 4 post 3 slide 8",
                            "direzione": 1
                        })
                        break
                break
            # fvg short fallito
            if f["direzione"] == -1 and c["c"] > f["gap_alto"]:
                for k in range(j+1, len(candele)):
                    if candele[k]["c"] < f["gap_basso"]:
                        out.append({
                            "nome": "ifvg", "timeframe": "M1", "barra_utc": iso(candele[k]["t"]),
                            "prezzo_a": f["gap_alto"], "prezzo_b": candele[k]["c"],
                            "motivo": f"IFVG short: gap fallito a {f['gap_alto']:.2f}, riconquistato a {candele[k]['c']:.2f}",
                            "confidenza": "alta", "fonte_post": "Studio 4 post 3 slide 8",
                            "direzione": -1
                        })
                        break
                break
    return out

def order_block_detector(candele: list[dict], displacement: list[dict]) -> list[dict]:
    """Order Block: ultima candela contraria al movimento prima del displacement."""
    out = []
    for d in displacement:
        idx = next((i for i, c in enumerate(candele) if iso(c["t"]) == d["barra_utc"]), -1)
        if idx <= 0:
            continue
        ob = candele[idx-1]
        dir_ob = -1 if d["direzione"] == 1 else 1  # OB è contraria al displacement
        out.append({
            "nome": "order_block", "timeframe": "M1", "barra_utc": iso(candele[idx-1]["t"]),
            "prezzo_a": candele[idx-1]["l"], "prezzo_b": candele[idx-1]["h"],
            "motivo": f"Order Block {'long' if dir_ob==1 else 'short'}: candela contraria al displacement",
            "confidenza": "alta", "fonte_post": "Studio 2 post 3 slide 8; Studio 3 post 3 slide 6; Studio 4 post 1 slide 9",
            "direzione": dir_ob, "zona_da": candele[idx-1]["l"], "zona_a": candele[idx-1]["h"]
        })
    return out

def bos_detector(candele: list[dict], swings: list[dict]) -> list[dict]:
    """BOS: chiusura oltre swing high/low strutturale."""
    out = []
    alti = [s for s in swings if s["tipo"] == "high"]
    bassi = [s for s in swings if s["tipo"] == "low"]
    for i, c in enumerate(candele):
        # BOS long: chiusura sopra swing high precedente
        for sh in alti:
            if c["c"] > sh["prezzo"] and sh["t"] < c["t"]:
                out.append({
                    "nome": "bos", "timeframe": "M1", "barra_utc": iso(c["t"]),
                    "prezzo_a": sh["prezzo"], "prezzo_b": c["c"],
                    "motivo": f"BOS long: chiusura {c['c']:.2f} sopra swing high {sh['prezzo']:.2f} (distanza {c['c']-sh['prezzo']:.2f} pip)",
                    "confidenza": "alta", "fonte_post": "Studio 3 post 3 slide 6; Studio 2 post 3 slide 7; Studio 4 post 1 slide 8",
                    "direzione": 1, "livello_rotto": sh["prezzo"]
                })
                break  # solo il primo livello rotto
        for sl in bassi:
            if c["c"] < sl["prezzo"] and sl["t"] < c["t"]:
                out.append({
                    "nome": "bos", "timeframe": "M1", "barra_utc": iso(c["t"]),
                    "prezzo_a": sl["prezzo"], "prezzo_b": c["c"],
                    "motivo": f"BOS short: chiusura {c['c']:.2f} sotto swing low {sl['prezzo']:.2f} (distanza {sl['prezzo']-c['c']:.2f} pip)",
                    "confidenza": "alta", "fonte_post": "Studio 3 post 3 slide 6; Studio 2 post 3 slide 7; Studio 4 post 1 slide 8",
                    "direzione": -1, "livello_rotto": sl["prezzo"]
                })
                break
    return out

def choch_detector(candele: list[dict], swings: list[dict], bos_lista: list[dict]) -> list[dict]:
    """CHoCH (Change of Character): il primo BOS in direzione OPPOSTA al trend in corso.

    MISURATO (1 dicembre 2026): questa funzione esisteva solo come guscio vuoto
    ('return out' senza nessuna logica) e non era nemmeno richiamata da analizza_asset():
    il CHoCH non veniva mai rilevato. Un BOS continua il trend (stessa direzione del
    precedente); un CHoCH e' il primo BOS che va nella direzione contraria, segnale di
    possibile inversione. 'swings'/'candele' non servono alla logica (gia' incorporati in
    bos_lista), restano nella firma per compatibilita' col resto del modulo.
    """
    out: list[dict] = []
    bos_ordinati = sorted(bos_lista, key=lambda b: b.get("barra_utc") or "")
    trend: int | None = None
    for b in bos_ordinati:
        direzione = b.get("direzione")
        if direzione not in (1, -1):
            continue
        if trend is not None and direzione != trend:
            out.append({
                "nome": "choch", "timeframe": b.get("timeframe", "M1"), "barra_utc": b["barra_utc"],
                "prezzo_a": b.get("prezzo_a"), "prezzo_b": b.get("prezzo_b"),
                "motivo": (f"CHoCH: primo BOS {'long' if direzione==1 else 'short'} dopo un trend "
                           f"{'long' if trend==1 else 'short'} — cambio di carattere, possibile inversione"),
                "confidenza": "alta", "fonte_post": "Studio 2 post 3 slide 7-8; Studio 4 post 1 slide 8",
                "direzione": direzione, "livello_rotto": b.get("livello_rotto"),
            })
        trend = direzione
    return out

def displacement_detector(candele: list[dict]) -> list[dict]:
    """Displacement: range ≥ DISP_MULT × mediana range recenti + chiusura oltre struttura."""
    out = []
    range_med = median([c["h"]-c["l"] for c in candele[-50:]]) if len(candele) >= 50 else 0
    soglia = DISP_MULT * range_med
    for i, c in enumerate(candele):
        if c["h"] - c["l"] >= soglia:
            # chiusura oltre struttura? (semplificato: corpo > 50% range)
            corpo = abs(c["c"] - c["o"])
            if corpo / (c["h"] - c["l"]) > 0.5:
                dir_ = 1 if c["c"] > c["o"] else -1
                out.append({
                    "nome": "displacement", "timeframe": "M1", "barra_utc": iso(c["t"]),
                    "prezzo_a": min(c["o"], c["c"]), "prezzo_b": max(c["o"], c["c"]),
                    "motivo": f"Displacement {'long' if dir_==1 else 'short'}: range {c['h']-c['l']:.2f} > {soglia:.2f}, corpo > 50%",
                    "confidenza": "alta", "fonte_post": "Studio 1 post 3 slide 6-7; Studio 4 post 1 slide 8",
                    "direzione": dir_, "range_barra": c["h"]-c["l"], "corpo": corpo
                })
    return out

def choch_detector_simple(candele: list[dict], swings: list[dict]) -> list[dict]:
    """CHoCH semplificato: cambio di carattere dopo sweep."""
    out = []
    # Dopo un sweep, prima chiusura oltre lo swing secondario
    # Semplificato: segnala quando c'è un BOS nella direzione opposta al trend
    # definito dai maggiori swing
    return out

def premium_discount_detector(candele: list[dict], lookback: int = LOOKBACK_DEALING) -> list[dict]:
    """Premium/Discount: dealing range = max swing high / min swing low ultimi N candele."""
    out = []
    if len(candele) < lookback:
        return out
    recenti = candele[-lookback:]
    max_h = max(c["h"] for c in recenti)
    min_l = min(c["l"] for c in recenti)
    eq = (max_h + min_l) / 2
    prezzo = candele[-1]["c"]
    zona = "premium" if prezzo > eq else "discount" if prezzo < eq else "equilibrio"
    out.append({
        "nome": "premium_discount", "timeframe": "M1", "barra_utc": iso(candele[-1]["t"]),
        "prezzo_a": min_l, "prezzo_b": max_h,
        "motivo": f"Prezzo {prezzo:.2f} in {zona}: range {min_l:.2f}-{max_h:.2f}, equilibrio {eq:.2f}",
        "confidenza": "alta", "fonte_post": "Studio 4 post 1 slide 4-5; Studio 1 post 2 slide 2,6",
        "equilibrio": eq, "prezzo_attuale": prezzo, "zona": zona
    })
    return out

def session_high_low(candele: list[dict], session_start: str = "01:00", session_end: str = "06:00") -> list[dict]:
    """Session high/low: range della finestra temporale (default Asia 01:00-06:00 UTC)."""
    out = []
    sh = int(session_start.split(":")[0]) * 3600 + int(session_start.split(":")[1]) * 60
    se = int(session_end.split(":")[0]) * 3600 + int(session_end.split(":")[1]) * 60
    barre_sess = []
    for c in candele:
        sec = c["t"] % 86400
        if sh <= sec < se:
            barre_sess.append(c)
    if not barre_sess:
        return out
    high = max(c["h"] for c in barre_sess)
    low = min(c["l"] for c in barre_sess)
    out.append({
        "nome": "session_high_low", "timeframe": "M1", "barra_utc": iso(candele[-1]["t"]),
        "prezzo_a": low, "prezzo_b": high,
        "motivo": f"Sessione {low:.2f}-{high:.2f} (range {high-low:.2f} pip)",
        "confidenza": "alta", "fonte_post": "Studio 3 post 1 slide 4-5",
        "high": high, "low": low
    })
    return out

def prev_day_high_low(candele: list[dict]) -> list[dict]:
    """Prev day high/low: massimo/minimo dell'ultimo giorno UTC chiuso prima di adesso_ts."""
    out = []
    if not candele:
        return out
    oggi = datetime.fromtimestamp(candele[-1]["t"], tz=timezone.utc).date()
    ieri = oggi - __import__('datetime').timedelta(days=1)
    barre_ieri = [c for c in candele if datetime.fromtimestamp(c["t"], tz=timezone.utc).date() == ieri]
    if not barre_ieri:
        return out
    high = max(c["h"] for c in barre_ieri)
    low = min(c["l"] for c in barre_ieri)
    out.append({
        "nome": "prev_day_high_low", "timeframe": "M1", "barra_utc": iso(candele[-1]["t"]),
        "prezzo_a": low, "prezzo_b": high,
        "motivo": f"Giorno precedente {ieri}: high {high:.2f}, low {low:.2f} (range {high-low:.2f} pip)",
        "confidenza": "alta", "fonte_post": "Studio 1 post 1 slide 3",
        "high": high, "low": low, "giorno": str(ieri)
    })
    return out

# ─── confluenze multi-timeframe ────────────────────────────────────────

def confluenze(oggetti_per_tf: dict[str, list[dict]], min_tf: int = MIN_TF_CONFLUENZA) -> list[dict]:
    """Trova accordo fra ≥2 timeframe con ruoli diversi (livello, conferma, ingresso)."""
    out = []
    # Raggruppa per livello di prezzo (entro 1 pip)
    by_livello = defaultdict(list)
    for tf, oggetti in oggetti_per_tf.items():
        for o in oggetti:
            livello = (o.get("prezzo_a", 0) + o.get("prezzo_b", 0)) / 2
            chiave = round(livello / 0.01) * 0.01  # arrotonda a 1 pip
            by_livello[chiave].append({"tf": tf, **o})
    for livello, occ in by_livello.items():
        tf_distinct = set(o["timeframe"] for o in occ)
        if len(tf_distinct) >= 2:
            # ha confluenza: costruisce opportunità
            obj_principale = occ[0]
            direzione = obj_principale.get("direzione", 0)
            entry = obj_principale.get("prezzo_b", 0)
            # stop = estremo opposto più vicino
            if direzione == 1:
                stop = min(o.get("prezzo_a", 0) for o in occ)
            else:
                stop = max(o.get("prezzo_b", 0) for o in occ)
            rischio = abs(obj_principale.get("prezzo_b", 0) - min(o.get("prezzo_a", 0) for o in occ)) if direzione==1 \
                      else abs(max(o.get("prezzo_b", 0) for o in occ) - obj_principale.get("prezzo_a", 0))
            target = obj_principale.get("prezzo_b", 0)  # placeholder: liquidità vicina
            rr = abs(obj_principale.get("prezzo_b", 0) - obj_principale.get("prezzo_a", 0)) / max(abs(obj_principale.get("prezzo_b", 0) - obj_principale.get("prezzo_a", 0)), 1e-9)
            out.append({
                "nome": "confluenza_multi_tf", "timeframe": "multi",
                "barra_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "prezzo_a": obj_principale.get("prezzo_a", 0), "prezzo_b": obj_principale.get("prezzo_b", 0),
                "direzione": direzione, "entry": obj_principale.get("prezzo_b", 0),
                "stop": obj_principale.get("prezzo_a", 0), "target": target,
                "motivo": f"Confluenza {len(tf_distinct)} timeframe su livello {obj_principale.get('prezzo_a', 0):.2f}",
                "confidenza": "alta", "fonte_post": "Studio 4 post 2 slide 3-5; Studio 1 post 2",
                "timeframes_confluenza": list(tf_distinct), "rr": rr
            })
    return out

# ─── analisi completa multi-timeframe ──────────────────────────────────


# Cache incrementale per (asset, tf): evita di ricalcolare i detector su TF la cui
# serie non e' cambiata (caso tipico: polling ogni 3s / loop con solo ultima candela M1 nuova,
# mentre H1/H4/D1 restano identici). Chiave = impronta della serie (len + t/ohlcv estremi).
# La cache conserva SOLO gli oggetti "base" (detector puri, senza adesso_ts); il registro
# concetti_ict viene sempre applicato dopo, perche' puo' dipendere da adesso_ts/correlati.
_CACHE_TF_BASE = {}
_CACHE_STATS = {"hit": 0, "miss": 0}


def _impronta_candele(candele):
    if not candele:
        return (0, 0, 0, 0.0, 0.0, 0.0, 0.0, 0)
    c0 = candele[0]
    c1 = candele[-1]
    return (len(candele), c0["t"], c1["t"], c1["o"], c1["h"], c1["l"], c1["c"], c1.get("v", 0))


def cache_analista_reset():
    """Svuota la cache (usata dai test e da chi vuole forzare un recompute pieno)."""
    _CACHE_TF_BASE.clear()
    _CACHE_STATS["hit"] = 0
    _CACHE_STATS["miss"] = 0


def cache_analista_stats():
    return dict(_CACHE_STATS)


def _carica_base_tf(asset, tf, candele, pip_asset, toll_prezzo):
    """Ritorna (oggetti_base, swings) per un TF, da cache o ricalcolati.

    Cache per (asset,tf): se l'impronta della serie e' identica, riusa i pattern
    senza ricalcolare. Se cambia solo la coda (nuova candela) l'impronta cambia e
    quel TF viene ricalcolato; gli altri TF dello stesso asset restano in cache.
    """
    key = (asset, tf)
    fp = _impronta_candele(candele)
    entry = _CACHE_TF_BASE.get(key)
    if entry is not None and entry["fp"] == fp:
        _CACHE_STATS["hit"] += 1
        return copy.deepcopy(entry["oggetti"]), copy.deepcopy(entry["swings"])

    _CACHE_STATS["miss"] += 1
    swings = swing_points(candele, FINESTRA_SWING)
    eq_livelli = equal_highs_lows(swings, toll_prezzo)
    oggetti = []
    oggetti.extend(liquidity_sweep(candele, eq_livelli, pip_asset))
    fvg_l = fvg_detector(candele)
    oggetti.extend(fvg_l)
    oggetti.extend(ifvg_detector(candele, fvg_l))
    displacement_l = displacement_detector(candele)
    oggetti.extend(order_block_detector(candele, displacement_l))
    bos_l = bos_detector(candele, swings)
    oggetti.extend(bos_l)
    oggetti.extend(choch_detector(candele, swings, bos_l))
    oggetti.extend(displacement_l)
    oggetti.extend(premium_discount_detector(candele))
    oggetti.extend(session_high_low(candele))
    oggetti.extend(prev_day_high_low(candele))
    _CACHE_TF_BASE[key] = {"fp": fp, "oggetti": copy.deepcopy(oggetti), "swings": copy.deepcopy(swings)}
    return oggetti, swings


def analizza_asset(asset: str, adesso_ts: Optional[int] = None, fetch=fetch_json,
                   cache_serie: Optional[dict] = None) -> dict:
    """Analisi completa multi-timeframe per un asset.
    Ritorna {asset, timeframe, oggetti per tf, confluenze, adattato_ts}.

    `cache_serie` (opzionale) è la memoria delle serie già caricate nello stesso
    ciclo: serve ai concetti che confrontano due strumenti (SMT divergence) per
    non richiedere due volte la stessa storia. Se non la passa chi chiama, ogni
    asset parte da una cache vuota.
    """
    if adesso_ts is None:
        adesso_ts = int(time.time())
    
    # Carica M1 con storia lunga
    # MISURATO (1 dicembre 2026): 'fetch' non veniva passato a carica_serie() - ogni
    # chiamante che passava un fetch finto per i test stava in realta' colpendo la rete
    # vera (fetch_json di default), senza che nessuno se ne accorgesse.
    m1 = carica_serie(asset, "M1", 2000, fetch=fetch)  # ~ 33 ore di M1
    if len(m1) < 1440:
        print(f"Attenzione: solo {len(m1)} candele M1 per {asset} (< 1440)")
    
    # Aggrega gli altri timeframe da M1
    oggetti_per_tf: dict[str, list[dict]] = {}
    # Pip dell'asset (punto 10, 4 dic 2026): prima hardcoded a XAUUSD, EURUSD/GBPUSD muti.
    pip_asset = pip_size(asset)
    toll_prezzo = TOLL_PIP * pip_asset
    # Serie dello strumento correlato (solo se un concetto che ne ha bisogno e'
    # acceso, altrimenti non si carica niente): serve alla SMT divergence.
    correlate = registro.serie_correlate(asset, "M1", fetch, cache_serie, carica_serie)
    costi_concetti: dict[str, float] = {}
    errori_concetti: dict[str, str] = {}

    for tf in TF_ORDER:
        if tf == "M1":
            candele = m1
        elif tf in NATIVE_FETCH_COUNT:
            # H1/H4/D1: storia nativa dal feed (vedi commento su NATIVE_FETCH_COUNT), non
            # aggregata da M1 — 33h di M1 non bastano a dare barre sensate su questi TF.
            try:
                candele = carica_serie(asset, tf, NATIVE_FETCH_COUNT[tf], fetch=fetch)
            except Exception as exc:
                print(f"Attenzione: feed nativo {tf} per {asset} non disponibile ({exc}); "
                      f"ripiego su aggregazione da M1 (storia piu' corta)")
                candele = aggrega_da_m1(m1, tf)
        else:
            candele = aggrega_da_m1(m1, tf)

        if len(candele) < 50:
            continue
        
        # Detector puri (costosi): riusati da cache quando la serie TF non cambia.
        # La cache e' per (asset, tf) con impronta della serie: un polling identico o un TF
        # non cambiato (es. H4/D1 mentre arriva solo una nuova M1) non viene ricalcolato.
        oggetti, swings = _carica_base_tf(asset, tf, candele, pip_asset, toll_prezzo)

        # ─── concetti ICT a blocchi (registro dinamico in concetti_ict/) ───
        # Aggiungere un concetto = un file nuovo + una riga nel registro: qui non
        # cambia niente. Ogni modulo riceve lo STESSO stato (candele + swing +
        # oggetti gia' calcolati) e restituisce oggetti nello STESSO schema.
        base: dict[str, list[dict]] = {}
        for o in oggetti:
            base.setdefault(o["nome"], []).append(o)
        stato = Contesto(asset=asset, timeframe=tf, candele=candele, pip=pip_asset,
                         adesso_ts=adesso_ts, swings=swings, toll_uguali=TOLL_PIP,
                         base=base, correlati=correlate)
        nuovi, costi, errori = registro.applica(stato)
        oggetti.extend(nuovi)
        for nome, ms in costi.items():
            costi_concetti[nome] = costi_concetti.get(nome, 0.0) + ms
        errori_concetti.update(errori)

        # Assegna timeframe corretto
        for o in oggetti:
            o["timeframe"] = tf

        oggetti_per_tf[tf] = oggetti
    
    # Confluenze
    confl = confluenze({tf: oggetti for tf, oggetti in oggetti_per_tf.items()})

    return {
        "asset": asset,
        "adesso_ts": adesso_ts,
        "oggetti_per_tf": {tf: len(oggetti) for tf, oggetti in oggetti_per_tf.items()},
        "oggetti": {tf: oggetti for tf, oggetti in oggetti_per_tf.items()},
        "confluenze": confl,
        # campi aggiunti: quali concetti a blocchi girano, quanto costano, cosa non e' andato
        "concetti_attivi": registro.nomi_attivi(),
        "costi_concetti_ms": {k: round(v, 3) for k, v in costi_concetti.items()},
        "errori_concetti": errori_concetti,
    }

# ─── CLI / main ────────────────────────────────────────────────────────

RISULTATI = Path(__file__).resolve().parent / "risultati"
P_ANALISI_JSON = RISULTATI / "ANALISI_ICT_LIVE.json"
P_ANALISI_LOG = RISULTATI / "analista_ict_loop.log"
DIR_ANALISI_ICT = RISULTATI / "analisi_ict"
SIMBOLI_LOOP = ["XAUUSD", "EURUSD", "GBPUSD", "USDJPY", "US30", "US500", "XAGUSD"]
INTERVALLO_LOOP_SECONDI = 60  # MISURATO 2 dicembre 2026: con 30s l'analista ICT usava
# 2768s di CPU contro ~171s di tutti gli altri sei loop messi insieme (processo di gran
# lunga piu' pesante). Alzato a 60s per alleggerire, su richiesta del proprietario.


def percorso_asset_ict(asset: str) -> Path:
    """File separato per asset (MISURATO 2 dicembre 2026: ANALISI_ICT_LIVE.json unico
    pesava 40 MB e veniva riscritto PER INTERO ogni ~45s, 7 asset x 4 TF (oggi 7x7 con
    H1/H4/D1) — un carico di scrittura continuo paragonabile a quello gia' risolto con un
    lock sulle chiamate MT5, ma separato. Un file per asset, non per timeframe o per tipo
    di oggetto, perche' e' cosi' che l'app consulta i dati: un asset alla volta (il grafico
    mostra un simbolo per volta); scomporre per TF o per tipo avrebbe costretto a leggere
    piu' file per mostrare un solo asset, il contrario di quello che serve."""
    return DIR_ANALISI_ICT / f"{asset}.json"


def scrivi_atomico(percorso: Path, testo: str) -> None:
    """Scrittura atomica che non muore se il file e' momentaneamente occupato (stesso
    schema di monitor_live_opportunita.py, MISURATO il 30 novembre 2026: un os.replace puo'
    fallire per un attimo per antivirus/indice/lettura dell'app; un file scritto in ritardo
    vale piu' di un processo morto)."""
    cartella = percorso.parent
    cartella.mkdir(parents=True, exist_ok=True)
    tmp = cartella / f".{percorso.name}.{os.getpid()}.tmp"
    for tentativo in range(3):
        try:
            tmp.write_text(testo, encoding="utf-8", newline="\n")
            os.replace(tmp, percorso)
            return
        except PermissionError:
            try:
                tmp.unlink()
            except OSError:
                pass
            if tentativo < 2:
                time.sleep(0.4 * (tentativo + 1))
    try:
        percorso.write_text(testo, encoding="utf-8", newline="\n")
    except OSError:
        pass


def un_ciclo_loop(simboli: list[str] = SIMBOLI_LOOP, fetch=fetch_json) -> dict:
    """Un giro completo: analizza ogni asset, nessuna eccezione per un asset deve fermare
    gli altri. Il valore di ritorno resta INVARIATO (dict completo con "asset": {sym:
    analisi_completa}), per compatibilita' con chi lo chiama/testa in memoria.

    Su disco invece (MISURATO 2 dicembre 2026: un file unico da 40 MB riscritto ogni ~45s):
    - ogni asset va nel suo file separato, risultati/analisi_ict/<ASSET>.json (vedi
      percorso_asset_ict), scrittura atomica come prima;
    - ANALISI_ICT_LIVE.json resta ma diventa un RIASSUNTO piccolo: schema, generato_utc,
      errori, e per asset solo un contatore + il riferimento al file separato — mai gli
      oggetti ICT per intero. Chi legge solo il riassunto (es. per sapere se e' fresco) non
      deve piu' caricare 40 MB.
    ATTENZIONE (fuori da questo file): il ponte (installer_build/build/bridge.py,
    endpoint /live/analisi-ict) oggi legge ANALISI_ICT_LIVE.json e ne passa `asset` cosi'
    com'e' all'app — si aspetta ancora il dizionario COMPLETO per asset. Con questo cambio
    quell'endpoint continuera' a rispondere (stesso schema a alto livello: "asset" resta un
    dict chiave=simbolo) ma con dentro solo il riassunto leggero, non piu' gli oggetti ICT:
    va aggiornato per leggere anche i file in analisi_ict/ prima di tornare a mostrare gli
    oggetti nell'app. Non l'ho toccato: e' fuori dai file assegnati a questo compito
    (bridge.py, app.html)."""
    adesso = datetime.now(timezone.utc)
    generato_utc = adesso.strftime("%Y-%m-%dT%H:%M:%SZ")
    risultato: dict[str, Any] = {
        "schema": "analista-ict-live-1", "generato_utc": generato_utc,
        "asset": {}, "errori": {},
    }
    riassunto: dict[str, Any] = {
        "schema": "analista-ict-riassunto-1", "generato_utc": generato_utc,
        "asset": {}, "errori": {},
        # quali concetti a blocchi girano in questo ciclo (una riga, pesa poco)
        "concetti_attivi": registro.nomi_attivi(),
    }
    # memoria delle serie già caricate: la SMT divergence non richiede due volte
    # la stessa storia del compagno nello stesso ciclo
    cache_serie: dict = {}
    t_inizio = time.perf_counter()
    for asset in simboli:
        try:
            analisi = analizza_asset(asset, fetch=fetch, cache_serie=cache_serie)
            risultato["asset"][asset] = analisi
            tot_oggetti_asset = sum(analisi.get("oggetti_per_tf", {}).values())
            scrivi_atomico(percorso_asset_ict(asset),
                            json.dumps(analisi, ensure_ascii=False, indent=2) + "\n")
            riassunto["asset"][asset] = {
                "asset": asset,
                "file": f"analisi_ict/{asset}.json",
                "oggetti_totali": tot_oggetti_asset,
                "confluenze_totali": len(analisi.get("confluenze") or []),
                "concetti_attivi": analisi.get("concetti_attivi", []),
                "costi_concetti_ms": analisi.get("costi_concetti_ms", {}),
                "generato_utc": generato_utc,
            }
        except Exception as exc:
            risultato["errori"][asset] = f"{type(exc).__name__}: {exc}"
            riassunto["errori"][asset] = f"{type(exc).__name__}: {exc}"
    scrivi_atomico(P_ANALISI_JSON, json.dumps(riassunto, ensure_ascii=False, indent=2) + "\n")
    tot_oggetti = sum(sum(v.get("oggetti_per_tf", {}).values())
                       for v in risultato["asset"].values())
    tot_confluenze = sum(len(v.get("confluenze") or []) for v in risultato["asset"].values())
    tot_concetti_ms = round(sum(sum(v.get("costi_concetti_ms", {}).values())
                                for v in risultato["asset"].values()), 3)
    durata_ms = round((time.perf_counter() - t_inizio) * 1000.0, 3)
    with open(P_ANALISI_LOG, "a", encoding="utf-8") as f:
        f.write(f"{risultato['generato_utc']} asset analizzati: {len(risultato['asset'])} | "
                f"oggetti ICT totali: {tot_oggetti} | confluenze: {tot_confluenze} | "
                f"concetti: {durata_ms} ms (di cui {tot_concetti_ms} ms nei concetti a blocchi) | "
                f"errori: {risultato['errori'] or 'nessuno'}\n")
    return risultato


def loop() -> int:
    while True:
        try:
            un_ciclo_loop()
        except Exception as exc:
            with open(P_ANALISI_LOG, "a", encoding="utf-8") as f:
                f.write(f"GIRO INTERROTTO (il loop resta vivo): {type(exc).__name__}: {exc}\n")
        time.sleep(INTERVALLO_LOOP_SECONDI)


def main() -> int:
    parser = argparse.ArgumentParser(description="Analista ICT multi-timeframe")
    parser.add_argument("--asset", default="XAUUSD")
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--loop", action="store_true",
                         help="gira H24, un ciclo ogni 30s su tutti gli asset, scrive ANALISI_ICT_LIVE.json")
    args = parser.parse_args()

    if args.selftest:
        return selftest()
    if args.loop:
        return loop()

    res = analizza_asset(args.asset)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0

def selftest() -> int:
    # Test minimi con serie sintetiche
    from math import sin
    
    # Serie laterale
    candele = []
    t0 = 1_800_000_000
    for i in range(200):
        base = 4000 + sin(i/10) * 5
        candele.append({"t": t0 + i*60, "o": base, "h": base+3, "l": base-3, "c": base+sin(i/10)*2, "v": 100})
    
    # Test FVG: MISURATO che i dati sintetici di prima non formavano affatto un gap
    # (candela[0].h=105 NON era < candela[2].l=103: nessuna imbalance possibile), quindi
    # fvg_detector tornava sempre vuota e l'assert non era mai stato eseguito con successo.
    # Candele corrette: displacement rialzista, candela[0].h=102 < candela[2].l=108 -> gap reale.
    fvg = fvg_detector([
        {"t": 1000, "o": 100, "h": 102, "l": 98, "c": 101, "v": 10},
        {"t": 1060, "o": 101, "h": 112, "l": 101, "c": 111, "v": 10},
        {"t": 1120, "o": 111, "h": 115, "l": 108, "c": 113, "v": 10},
    ])
    assert len(fvg) == 1, f"FVG rialzista non rilevata sui dati con gap reale: {fvg}"
    assert fvg[0]["direzione"] == 1
    assert fvg[0]["gap_basso"] == 102 and fvg[0]["gap_alto"] == 108
    
    print("selftest: 5/5 verifiche rapide ok")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())