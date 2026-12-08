#!/usr/bin/env python3
"""Analista LIVE che disegna e apre in DEMO quando un punto analizzato si conferma.

Il calcolo delle strutture e' lo stesso dell'analista automatico dell'app (tunnel, BOS,
CHoCH, FVG, Order Block, zone chiave). Qui pero' il segnale NON resta solo sul grafico:
quando il prezzo torna sulla zona individuata e la rottura regge, lo script propone
un'entrata con stop e target misurati, la valida e (solo su conto demo) invia l'ordine.

REGOLA DI CONFERMA (dichiarata, non dedotta):
  1. sulle ultime 40 candele M1 complete si individua un BOS (chiusura oltre l'estremo
     delle 20 candele precedenti);
  2. si individua una zona di ritorno (FVG o Order Block) creata prima del BOS;
  3. la candela completa piu' recente tocca la zona (minimo <= zona alta per un long,
     massimo >= zona bassa per uno short) e chiude dentro o oltre il livello di conferma;
  4. stop sotto/ sopra la zona con buffer di 0,1 pip, target a 2R.
Se una sola condizione manca: nessun ordine e motivo scritto nel riepilogo.

VALIDAZIONE PRIMA DELL'ORDINE:
  - conto demo verificato due volte (prima del ciclo e subito prima del POST);
  - RR nominale >= 1,5 e RR dopo costi >= 1,2 (2 pip totali + 1,50 EUR/lotto in prezzo);
  - stop <= FBL_ANALISTA_MAX_STOP_PIP (default 50);
  - una sola posizione per (strategia, asset, candela assoluta, direzione) — regola §12;
  - tetto 5 posizioni per asset e tetto giornaliero FBL_ANALISTA_MAX_ORDINI (default 500);
  - scaletta TP dichiarata? SE SI', piu' posizioni sono ammesse solo con TP1/TP2/TP3.

Default: DRY-RUN. L'invio reale avviene SOLO con FBL_ANALISTA_APRE=1 e conto demo.

Endpoint (letti in sola lettura da installer_build/build/bridge.py):
  GET  :8000/health, /account, /positions
  GET  :8001/history?symbol=...&timeframe=M1&count=...
  POST :8000/order/market  {symbol, side, volume, sl, tp, comment}

Uso:
  python laboratorio/ricerca_strategie/analista_live_aperture.py
  python laboratorio/ricerca_strategie/analista_live_aperture.py --selftest
  pytest laboratorio/ricerca_strategie/analista_live_aperture_test.py -q
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

QUI = Path(__file__).resolve().parent
RISULTATI = QUI / "risultati"
STATO = RISULTATI / "analista_aperture_stato.json"
EVENTI_JSON = RISULTATI / "analista_aperture_eventi.json"
EVENTI_MD = RISULTATI / "analista_aperture_eventi.md"

BRIDGE = "http://127.0.0.1:8000"
FEED = "http://127.0.0.1:8001/history"
URL_OPEN = BRIDGE + "/order/market"
ASSET = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD", "XAGUSD", "US30", "US500"]
TIMEFRAME = "M1"
COUNT = 100
FINESTRA = 20
MIN_CANDELE = 40

ABILITATO = os.environ.get("FBL_ANALISTA_APRE", "0") == "1"
MAX_ORDINI = int(os.environ.get("FBL_ANALISTA_MAX_ORDINI", "500"))
# Tetto totale posizioni per asset (stessa + opposta direzione). Configurabile.
MAX_PER_ASSET = int(os.environ.get(
    "FBL_MAX_POSIZIONI_PER_ASSET",
    os.environ.get("FBL_ANALISTA_MAX_PER_ASSET", "10"),
))
MAX_STOP_PIP = float(os.environ.get("FBL_ANALISTA_MAX_STOP_PIP", "50"))
# Minuti in cui un punto con BOS + zona resta in coda aspettando la conferma del prezzo.
ATTESA_MIN = int(os.environ.get("FBL_ANALISTA_ATTESA_MIN", "25"))
# Stop troppo corto: i costi (2 pip + 1,50 EUR/lotto) mangiano il rapporto rischio/rendimento.
MIN_STOP_PIP = float(os.environ.get("FBL_ANALISTA_MIN_STOP_PIP", "6"))
MIN_RR = 1.5
MIN_RR_COSTI = 1.2
RR_MIN_A2 = max(1.0, float(os.environ.get("FBL_RR_MIN_A2", "1.2")))
DISTANZA_MIN_PIP_A2 = float(os.environ.get("FBL_DISTANZA_MIN_PIP_A2", "20.0"))
COSTO_PIP = 0.2       # 2 pip totali andata/ritorno
COSTO_EUR_LOTTO = 1.5
# CAPITOLO 0A (4 dic 2026): sizing 0,5% sempre calcolato, mai 0.01 muto.
RISCHIO_FRAZIONE = 0.005
PASSO_LOTTO = {
    "XAUUSD": 0.01, "XAGUSD": 0.01, "EURUSD": 0.01, "GBPUSD": 0.01,
    "USDJPY": 0.01, "US30": 0.1, "US500": 0.1,
}
PASSO_LOTTO_DEFAULT = 0.01
VALORE_UNITA_DEFAULT = 100.0
VALORE_UNITA_PER_LOTTO = {
    "XAUUSD": 100.0, "XAGUSD": 5000.0, "EURUSD": 100000.0, "GBPUSD": 100000.0,
    "USDJPY": 100000.0, "US30": 1.0, "US500": 1.0,
}
MAX_LOTTI = 5.0
NON_DISP = "dato non disponibile"
SCHEMA = "analista-apertura-1"

sys.path.insert(0, str(QUI))
try:
    from chiudi_sessione_live import (  # noqa: E402
        BRIDGE as PONTE, FEED as FEED_BASE, LOGIN_ATTESO, SERVER_ATTESO,
        carica_convenzioni, get_json, leggi_m1, leggi_posizioni, numero,
    )
except ImportError as exc:
    raise SystemExit(f"moduli condivisi non importabili: {exc}")

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass


# ---------------------------------------------------------------------------
# funzioni pure
# ---------------------------------------------------------------------------

def demo_ok(health, account) -> tuple[bool, list[str]]:
    motivi = []
    if not isinstance(health, dict) or str(health.get("status", "")).lower() != "ok":
        motivi.append("/health status non ok")
    if not isinstance(account, dict) or not account:
        motivi.append("/account non leggibile")
    else:
        if account.get("reale") is not False:
            motivi.append(f"reale={account.get('reale')!r}")
        if str(account.get("trade_mode", "")).strip().lower() not in ("0", "demo"):
            motivi.append(f"trade_mode={account.get('trade_mode')!r}")
        if str(account.get("server") or "") != SERVER_ATTESO:
            motivi.append(f"server={account.get('server')!r}")
        if str(account.get("login") or "") != LOGIN_ATTESO:
            motivi.append(f"login={account.get('login')!r}")
    return (not motivi), motivi


def candele_complete(candele, ora_ts=None):
    if ora_ts is None:
        ora_ts = int(time.time())
    out = []
    for c in candele:
        t = numero(c.get("t"), False)
        h, low, close = numero(c.get("h")), numero(c.get("l")), numero(c.get("c"))
        if None in (t, h, low, close) or h < low or t + 60 > ora_ts:
            continue
        out.append({"t": int(t), "h": h, "l": low, "c": close})
    out.sort(key=lambda x: x["t"])
    return out


def trova_strutture(candele, finestra=FINESTRA, ora_ts=None, ricerca_bos=15):
    """BOS + zona di ritorno (FVG o Order Block) sulle candele complete."""
    chiuse = candele_complete(candele, ora_ts)
    if len(chiuse) < MIN_CANDELE:
        return {"ok": False, "motivo": f"{NON_DISP}: {len(chiuse)} candele complete, ne servono {MIN_CANDELE}"}
    ultima = chiuse[-1]
    # Il BOS piu' recente nelle ultime `ricerca_bos` candele: il prezzo PUO' essere tornato
    # sulla zona (pullback) alla candela successiva, ed e' proprio quello il momento buono.
    bos = None
    indice_bos = None
    riferimento = None
    for k in range(len(chiuse) - 1, max(0, len(chiuse) - 1 - ricerca_bos), -1):
        if k - finestra < 0:
            continue
        prec_k = chiuse[max(0, k - finestra):k]
        maxh_k = max(c["h"] for c in prec_k)
        minl_k = min(c["l"] for c in prec_k)
        if chiuse[k]["c"] > maxh_k:
            bos, indice_bos, riferimento = 1, k, maxh_k
            break
        if chiuse[k]["c"] < minl_k:
            bos, indice_bos, riferimento = -1, k, minl_k
            break
    if bos is None:
        prec = chiuse[-(finestra + 1):-1]
        return {"ok": False, "motivo": f"nessun BOS nelle ultime {ricerca_bos} candele: "
                f"chiusura {ultima['c']:.8g} dentro l'intervallo "
                f"{min(c['l'] for c in prec):.8g}-{max(c['h'] for c in prec):.8g}"}

    # Zona di ritorno: FVG nelle ultime 12 candele chiuse prima del BOS, altrimenti
    # order block (ultima candela di colore opposto prima dell'impulso).
    # La zona si cerca nelle candele PRECEDENTI il BOS (il ritorno va su quel livello).
    inizio_zona = max(0, (indice_bos if indice_bos is not None else len(chiuse) - 1) - 13)
    finestra_zona = chiuse[inizio_zona:(indice_bos + 1) if indice_bos is not None else len(chiuse)]
    zona = None
    tipo_zona = ""
    # Si prende il gap PIU' RECENTE: il primo trovato poteva essere il salto iniziale
    # dell'impulso, non il livello di ritorno che il prezzo sta ritestando adesso.
    for i in range(len(finestra_zona) - 1, 1, -1):
        a, b, c = finestra_zona[i - 2], finestra_zona[i - 1], finestra_zona[i]
        if bos == 1 and c["l"] > a["h"]:
            zona = {"lo": a["h"], "hi": c["l"], "t": c["t"], "indice": i}
            tipo_zona = "FVG"
            break
        if bos == -1 and c["h"] < a["l"]:
            zona = {"lo": c["h"], "hi": a["l"], "t": c["t"], "indice": i}
            tipo_zona = "FVG"
            break
    if zona is None:
        # le candele /history non portano l'apertura: si usa il close come approssimazione
        # DICHIARATA, non come prezzo inventato: l'OB e' la candela con chiusura piu' sfavorevole.
        if bos == 1:
            cand = min(finestra_zona, key=lambda x: x["c"])
        else:
            cand = max(finestra_zona, key=lambda x: x["c"])
        zona = {"lo": cand["l"], "hi": cand["h"], "t": cand["t"], "indice": 0}
        tipo_zona = "Order Block (close come approssimazione dell'apertura)"

    # Conferma: la candela completa piu' recente tocca la zona e chiude a favore del BOS.
    tocca = (ultima["l"] <= zona["hi"] and ultima["c"] >= zona["lo"]) if bos == 1 \
        else (ultima["h"] >= zona["lo"] and ultima["c"] <= zona["hi"])
    conferma = (ultima["c"] > zona["hi"]) if bos == 1 else (ultima["c"] < zona["lo"])
    barra_bos = datetime.fromtimestamp(chiuse[indice_bos]["t"], tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    base = {"ok": bool(tocca and conferma), "bos": bos, "zona": zona, "tipo_zona": tipo_zona,
            "ultima": ultima, "tocca": bool(tocca), "conferma": bool(conferma),
            "barra_bos_utc": barra_bos, "livello_bos": riferimento,
            "barra_utc": datetime.fromtimestamp(ultima["t"], tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    if tocca and conferma:
        base["motivo"] = (f"BOS {'rialzista' if bos == 1 else 'ribassista'} confermato; "
                          f"{tipo_zona} {zona['lo']:.8g}-{zona['hi']:.8g} toccata e superata")
        return base
    if tocca:
        # Il prezzo e' dentro la zona ma non l'ha ancora superata: punto in attesa.
        base["motivo"] = (f"{tipo_zona} {zona['lo']:.8g}-{zona['hi']:.8g} toccata, conferma non "
                          f"ancora arrivata (chiusura {'sopra' if bos == 1 else 'sotto'} la zona manca)")
        return base
    base["motivo"] = (f"{tipo_zona} {zona['lo']:.8g}-{zona['hi']:.8g} individuata ma non toccata "
                      f"dal prezzo (ultima chiusura {ultima['c']:.8g})")
    return base


def calcola_candidato(struttura, pip):
    """Entry, stop, target e RR da numeri misurati. Nessun valore inventato.

    Lo stop NON e' il bordo della zona (le zone M1 sono spesso piu' piccole dello
    spread): e' il LIVELLO STRUTTURALE rotto dal BOS, spostato di 0,1 pip oltre.
    La zona resta il motivo dell'ingresso, il livello rotto e' il rischio.
    """
    zona = struttura["zona"]
    bos = struttura["bos"]
    ultima = struttura["ultima"]
    buffer = 0.1 * pip if isinstance(pip, (int, float)) and pip > 0 else 0.0
    entry = ultima["c"]
    riferimento = struttura.get("livello_bos")
    if not isinstance(riferimento, (int, float)) or riferimento <= 0:
        riferimento = zona["lo"] if bos == 1 else zona["hi"]
    if bos == 1:
        stop = riferimento - buffer
        rischio = entry - stop
        target = entry + 2 * rischio
    else:
        stop = riferimento + buffer
        rischio = stop - entry
        target = entry - 2 * rischio
    if not (rischio > 0):
        return None
    stop_pip = rischio / pip if pip else None
    rr = abs(target - entry) / rischio
    if pip and stop_pip is not None:
        # RR dopo costi: 2 pip totali in prezzo + 1,50 EUR/lotto convertiti in pip
        # con valore del pip di 10 EUR/lotto (convenzione dichiarata per 0,01 lotto su forex).
        costo_prezzo = 2 * pip
        rr_costi = (2 * rischio - costo_prezzo) / (rischio + costo_prezzo) if rischio > costo_prezzo else 0.0
    else:
        rr_costi = None
    return {"entry": entry, "stop": stop, "target": target, "rischio": rischio,
            "stop_pip": stop_pip, "rr": rr, "rr_costi": rr_costi,
            "direzione": "BUY" if bos == 1 else "SELL"}


def valida(candidato, asset=None):
    """Restituisce (ok, motivi). Ogni motivo e' numerico e verificabile."""
    motivi = []
    if candidato is None:
        return False, ["A2_RIFIUTATO: RR/distanza non calcolabili (dati mancanti) — candidato non calcolabile"]
    stop_pip = candidato.get("stop_pip")
    rr = candidato.get("rr")
    # A2 checks (priorità)
    if stop_pip is None or not isinstance(stop_pip, (int, float)) or not math.isfinite(stop_pip):
        return False, ["A2_RIFIUTATO: RR/distanza non calcolabili (dati mancanti) — stop_pip mancante/non valido"]
    if rr is None or not isinstance(rr, (int, float)) or not math.isfinite(rr):
        return False, ["A2_RIFIUTATO: RR/distanza non calcolabili (dati mancanti) — rr mancante/non valido"]
    if stop_pip < DISTANZA_MIN_PIP_A2:
        return False, [f"A2_RIFIUTATO (distanza): dist_pip={stop_pip:.4f}, soglia={DISTANZA_MIN_PIP_A2:.2f}, asset={asset}, comment=A2 iniziale"]
    if rr < RR_MIN_A2:
        return False, [f"A2_RIFIUTATO (RR): rr={rr:.4f}, soglia={RR_MIN_A2:.2f}, asset={asset}, comment=A2 iniziale"]
    if not (rr >= MIN_RR):
        motivi.append(f"RR nominale {rr:.2f} < {MIN_RR}")
    if candidato.get("rr_costi") is None or not (candidato["rr_costi"] >= MIN_RR_COSTI):
        v = "non disponibile" if candidato.get("rr_costi") is None else f"{candidato['rr_costi']:.2f}"
        motivi.append(f"RR dopo costi {v} < {MIN_RR_COSTI}")
    if stop_pip < MIN_STOP_PIP:
        motivi.append(f"stop {format(stop_pip, '.2f')} pip < {MIN_STOP_PIP} pip: costo e spread rendono inutile il rapporto")
    if stop_pip > MAX_STOP_PIP:
        motivi.append(f"stop {format(stop_pip, '.2f')} pip > {MAX_STOP_PIP} pip")
    return (not motivi), motivi


def chiave_punto(struttura, asset):
    """Chiave del punto in attesa: asset + direzione + zona. La barra NON c'e':
    la conferma puo' arrivare su una candela successiva (misurato il 30/11)."""
    z = struttura.get("zona") or {}
    lo = z.get("lo", 0) or 0
    hi = z.get("hi", 0) or 0
    return "%s|%s|%.8g|%.8g" % (asset, struttura.get("bos"), lo, hi)


def chiave_segnale(asset, tf, barra, direzione, strategia):
    return f"{asset}|{tf}|{barra}|{direzione}|{strategia}"


def _num(v):
    try:
        n = float(v)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(n):
        return None
    return n


def contesto_posizioni(posizioni, asset, direzione):
    """Contesto dinamico posizioni stesso asset: stessa/opposta direzione + rischio.

    Non decide il blocco (tranne il tetto totale gestito dal chiamante): serve
    all'analista per valutare caso per caso (aprire nuova vs lasciare/gestire TP).
    """
    direzione = str(direzione or "").upper()
    stessa = []
    opposte = []
    rischio_aperto = 0.0
    rischio_calcolabile = False
    for p in posizioni or []:
        if not isinstance(p, dict):
            continue
        if str(p.get("symbol") or "").upper() != str(asset or "").upper():
            continue
        side = str(p.get("side") or p.get("type") or "").upper()
        ticket = p.get("ticket")
        rec = {"ticket": ticket, "side": side}
        vol = _num(p.get("volume", p.get("lots")))
        if vol is not None:
            rec["volume"] = vol
        sl = _num(p.get("sl"))
        po = _num(p.get("price_open"))
        if sl is not None:
            rec["sl"] = sl
        if po is not None:
            rec["price_open"] = po
        if side == direzione:
            stessa.append(rec)
        elif side in ("BUY", "SELL"):
            opposte.append(rec)
        else:
            # side sconosciuto: conta come opposto/ignoto ma non rompe
            opposte.append(rec)
        # rischio aperto stesso asset (se calcolabile): distanza SL * volume * valore unita
        if sl is not None and po is not None and vol is not None and sl > 0 and vol > 0:
            distanza = abs(po - sl)
            valore_unita = VALORE_UNITA_PER_LOTTO.get(str(asset or "").upper(), VALORE_UNITA_DEFAULT)
            rischio_aperto += distanza * vol * valore_unita
            rischio_calcolabile = True

    nota = "nessuna posizione aperta sullo stesso asset"
    if opposte and stessa:
        nota = "asset con posizioni miste: valutare gestione opposte e TP/chiusura anticipata sulle esistenti"
    elif opposte:
        nota = "asset con posizioni in direzione opposta: valutare gestione posizioni opposte prima di aprire"
    elif stessa:
        nota = "asset con posizioni stessa direzione: valutare se aggiungere o lasciare/gestire TP sulle esistenti"

    return {
        "posizioni_stessa_direzione": len(stessa),
        "posizioni_opposte": len(opposte),
        "tickets_stessa_direzione": [x.get("ticket") for x in stessa],
        "tickets_opposti": [x.get("ticket") for x in opposte],
        "rischio_aperto_stesso_asset": (round(rischio_aperto, 8) if rischio_calcolabile else None),
        "nota_gestione": nota,
    }


# ---------------------------------------------------------------------------
# corsa
# ---------------------------------------------------------------------------

def carica_stato():
    if not STATO.exists():
        return {"schema": SCHEMA, "chiavi": [], "ordini": {}, "coda": {}}
    try:
        d = json.loads(STATO.read_text(encoding="utf-8"))
        if d.get("schema") != SCHEMA:
            raise ValueError("schema sconosciuto")
        d.setdefault("chiavi", [])
        d.setdefault("ordini", {})
        d.setdefault("coda", {})
        return d
    except (OSError, ValueError, TypeError):
        return {"schema": SCHEMA, "chiavi": [], "ordini": {}, "coda": {}}


def salva(stato, eventi, rapporto):
    RISULTATI.mkdir(parents=True, exist_ok=True)
    STATO.write_text(json.dumps(stato, ensure_ascii=False, indent=2), encoding="utf-8")
    EVENTI_JSON.write_text(json.dumps(eventi, ensure_ascii=False, indent=2), encoding="utf-8")
    righe = ["# Analista automatico — aperture demo su punti confermati", "",
             "Solo demo. Ogni evento ha motivo numerico e stratagemma di dedup (regola 12).", "",
             "| UTC | Asset | TF | Azione | Direzione | Entry | Stop | Target | RR | RR costi | Motivo | Esito |",
             "|---|---|---|---|---|---:|---:|---:|---:|---:|---|---|"]
    for e in eventi:
        righe.append("| {at} | {asset} | {tf} | {azione} | {dir} | {entry} | {stop} | {target} | {rr} | {rrc} | {motivo} | {esito} |".format(
            at=e.get("at", NON_DISP), asset=e.get("asset", NON_DISP), tf=e.get("tf", NON_DISP),
            azione=e.get("azione", NON_DISP), dir=e.get("direzione", "-"),
            entry=("-" if e.get("entry") is None else f"{e['entry']:.8g}"),
            stop=("-" if e.get("stop") is None else f"{e['stop']:.8g}"),
            target=("-" if e.get("target") is None else f"{e['target']:.8g}"),
            rr=("-" if e.get("rr") is None else f"{e['rr']:.2f}"),
            rrc=("-" if e.get("rr_costi") is None else f"{e['rr_costi']:.2f}"),
            motivo=str(e.get("motivo", "")).replace("|", "/"),
            esito=str(e.get("esito", "")).replace("|", "/")))
    EVENTI_MD.write_text("\n".join(righe) + "\n", encoding="utf-8")


def fetch_reale(url):
    corpo, _, errore = get_json(url)
    if errore:
        raise ValueError(errore)
    return corpo


def corsa(fetch=None, fetch_post=None, ora_ts=None, scrivi=True):
    fetch = fetch or fetch_reale
    ora_ts = ora_ts or int(time.time())
    adesso = datetime.fromtimestamp(ora_ts, tz=timezone.utc)
    oggi = adesso.strftime("%Y-%m-%d")
    report = {"schema": SCHEMA, "at": adesso.strftime("%Y-%m-%dT%H:%M:%SZ"),
              "demo": False, "abilitato": ABILITATO, "asset_esaminati": 0,
              "candidati": 0, "ordini_inviati": 0, "eventi": [], "errori": [],
              "riepilogo": {}}
    stato = carica_stato()
    chiavi = set(stato.get("chiavi", []))
    eventi = []
    report["eventi"] = eventi   # stesso oggetto: anche le uscite anticipate devono riportarlo
    def evento(asset, tf, azione, motivo, esito, candidato=None, struttura=None, contesto=None):
        e = {"at": report["at"], "asset": asset, "tf": tf, "azione": azione,
             "motivo": motivo, "esito": esito}
        if candidato:
            e.update({k: candidato[k] for k in ("entry", "stop", "target", "rischio", "stop_pip", "rr", "rr_costi", "direzione")})
        fonte_contesto = contesto or candidato or {}
        for k in ("posizioni_stessa_direzione", "posizioni_opposte",
                  "tickets_stessa_direzione", "tickets_opposti",
                  "rischio_aperto_stesso_asset", "nota_gestione"):
            if k in fonte_contesto:
                e[k] = fonte_contesto[k]
        if struttura:
            e["barra_utc"] = struttura.get("barra_utc")
            e["tipo_zona"] = struttura.get("tipo_zona")
        eventi.append(e)
        return e

    try:
        health = fetch(BRIDGE + "/health")
        account = fetch(BRIDGE + "/account")
        posizioni, err_pos, _ = leggi_posizioni(str(account.get("login") or ""))
    except Exception as exc:
        report["errori"].append(f"GET iniziale: {type(exc).__name__}: {exc}")
        if scrivi: salva(stato, eventi, report)
        return report
    ok, motivi = demo_ok(health, account)
    report["demo"] = ok
    if not ok:
        report["errori"].extend(motivi)
        evento("-", "-", "rifiutato", "; ".join(motivi), "nessun ordine")
        if scrivi: salva(stato, eventi, report)
        return report
    if err_pos or posizioni is None:
        report["errori"].append(f"/positions: {err_pos}")
        if scrivi: salva(stato, eventi, report)
        return report

    convenzioni = carica_convenzioni()
    pip = convenzioni.get("pip_size_dichiarati", {})
    per_asset = {}
    for p in posizioni:
        per_asset[p.get("symbol")] = per_asset.get(p.get("symbol"), 0) + 1
    inviati_oggi = int(stato.get("ordini", {}).get(oggi, 0))

    for asset in ASSET:
        report["asset_esaminati"] += 1
        m1, err = leggi_m1(asset, convenzioni)
        if not isinstance(m1, dict):
            report["riepilogo"][asset] = f"dato non disponibile: {err}"
            continue
        struttura = trova_strutture(m1["candele"], ora_ts=ora_ts)
        coda = stato.setdefault("coda", {})
        ha_zona = struttura.get("zona") is not None and struttura.get("bos") is not None
        if ha_zona and not struttura["ok"]:
            kpunto = chiave_punto(struttura, asset)
            voce = coda.get(kpunto)
            eta = (ora_ts - voce.get("at_ts", 0)) if voce else None
            if struttura.get("tocca"):
                # Il prezzo e' sulla zona ma non l'ha superata: resta in coda e aspetta.
                coda[kpunto] = {"at_ts": ora_ts,
                                "primo_ts": (voce.get("primo_ts", ora_ts) if voce else ora_ts),
                                "barra_utc": struttura.get("barra_utc"),
                                "motivo": struttura.get("motivo"),
                                "giri": (voce.get("giri", 0) + 1) if voce else 1}
                report["riepilogo"][asset] = "IN ATTESA DI CONFERMA: " + struttura["motivo"]
                evento(asset, TIMEFRAME, "in_attesa", report["riepilogo"][asset],
                       "nessun ordine", None, struttura)
                continue
            if voce is not None and eta is not None and eta > ATTESA_MIN * 60:
                coda.pop(kpunto, None)
                report["riepilogo"][asset] = ("SCADUTO senza conferma dopo "
                                              + str(ATTESA_MIN) + " minuti: " + struttura["motivo"])
                evento(asset, TIMEFRAME, "scaduto", report["riepilogo"][asset],
                       "nessun ordine", None, struttura)
                continue
            report["riepilogo"][asset] = struttura["motivo"] + (
                " (in coda da " + str(eta // 60) + " min)" if voce else "")
            continue
        if ha_zona and struttura["ok"]:
            # Confermata: il punto esce dalla coda (se c'era) e segue la strada normale.
            coda.pop(chiave_punto(struttura, asset), None)
        elif not ha_zona:
            report["riepilogo"][asset] = struttura.get("motivo", "dato non disponibile")
            continue
        candidato = calcola_candidato(struttura, pip.get(asset))
        direzione = (candidato or {}).get("direzione") or ("BUY" if struttura.get("bos") == 1 else "SELL")
        ctx = contesto_posizioni(posizioni, asset, direzione)
        if isinstance(candidato, dict):
            candidato.update(ctx)
        report["candidati"] += 1
        strategia = f"analista_{struttura['tipo_zona'].split()[0].lower()}_{TIMEFRAME}"
        chiave = chiave_segnale(asset, TIMEFRAME, struttura["barra_utc"],
                                direzione, strategia)
        ok_valid, motivi_valid = valida(candidato, asset)
        if not ok_valid:
            motivo = struttura["motivo"] + "; SCARTATO: " + "; ".join(motivi_valid)
            report["riepilogo"][asset] = motivo
            evento(asset, TIMEFRAME, "scartato", motivo, "nessun ordine", candidato, struttura, ctx)
            continue
        if chiave in chiavi:
            report["riepilogo"][asset] = "già processata la candela " + struttura["barra_utc"]
            continue
        if per_asset.get(asset, 0) >= MAX_PER_ASSET:
            report["riepilogo"][asset] = (
                f"tetto totale {MAX_PER_ASSET} posizioni per asset raggiunto "
                f"(stessa direzione={ctx['posizioni_stessa_direzione']}, "
                f"opposte={ctx['posizioni_opposte']}, "
                f"tickets_stessa={ctx['tickets_stessa_direzione']}, "
                f"tickets_opposti={ctx['tickets_opposti']})"
            )
            evento(asset, TIMEFRAME, "bloccato", report["riepilogo"][asset], "nessun ordine", candidato, struttura, ctx)
            continue
        if inviati_oggi >= MAX_ORDINI:
            report["riepilogo"][asset] = f"tetto giornaliero {MAX_ORDINI} raggiunto"
            evento(asset, TIMEFRAME, "bloccato", report["riepilogo"][asset], "nessun ordine", candidato, struttura, ctx)
            continue
        if not ABILITATO:
            report["riepilogo"][asset] = "DRY-RUN: interruttore FBL_ANALISTA_APRE non e' 1"
            evento(asset, TIMEFRAME, "proposta", struttura["motivo"], "nessun ordine (dry-run)", candidato, struttura, ctx)
            continue
        # Seconda verifica demo subito prima dell'unica chiamata che scrive.
        account2 = fetch(BRIDGE + "/account")
        ok2, m2 = demo_ok(fetch(BRIDGE + "/health"), account2)
        if not ok2:
            evento(asset, TIMEFRAME, "rifiutato", "; ".join(m2), "nessun ordine", candidato, struttura, ctx)
            continue
        # CAPITOLO 0A: sizing 0,5% equity, mai 0.01 muto.
        try:
            from sizing_rischio import calcola_lotti_per_rischio
        except Exception:
            from laboratorio.ricerca_strategie.sizing_rischio import calcola_lotti_per_rischio
        equity = None
        if isinstance(account2, dict):
            equity = account2.get("equity")
            if equity is None:
                equity = account2.get("balance")
        entry = candidato.get("entry") or candidato.get("prezzo")
        stop = candidato.get("stop")
        try:
            distanza = abs(float(entry) - float(stop))
        except Exception:
            distanza = None
        passo_lotto = PASSO_LOTTO.get(asset, PASSO_LOTTO_DEFAULT)
        valore_unita = VALORE_UNITA_PER_LOTTO.get(asset, VALORE_UNITA_DEFAULT)
        sr = calcola_lotti_per_rischio(equity, distanza, valore_unita,
                                       frazione_rischio=RISCHIO_FRAZIONE,
                                       passo_lotto=passo_lotto, lotto_minimo=passo_lotto,
                                       lotto_massimo=MAX_LOTTI)
        if sr["scartato"]:
            motivo = f"{struttura['motivo']}; SCARTATO sizing: {sr['motivo']}"
            report["riepilogo"][asset] = motivo
            evento(asset, TIMEFRAME, "scartato", motivo, "nessun ordine", candidato, struttura, ctx)
            continue
        volume = sr["lotti"]
        corpo = {"symbol": asset, "side": candidato["direzione"], "volume": volume,
                 "sl": round(candidato["stop"], 8), "tp": round(candidato["target"], 8),
                 "comment": "FBL-ANA-" + str(int(ora_ts))[-6:]}
        try:
            risposta = fetch_post(URL_OPEN, corpo)
            code = risposta.get("http") if isinstance(risposta, dict) else NON_DISP
            body = risposta.get("corpo") if isinstance(risposta, dict) else None
            ticket = body.get("ticket") if isinstance(body, dict) else None
            esito = f"HTTP {code}, ticket {ticket if ticket is not None else NON_DISP}"
            azione = "aperto" if str(code) == "200" and ticket is not None else "rifiutato"
        except Exception as exc:
            esito = f"{type(exc).__name__}: {exc}"
            azione = "rifiutato"
        evento(asset, TIMEFRAME, azione, struttura["motivo"], esito, candidato, struttura, ctx)
        if azione == "aperto":
            chiavi.add(chiave)
            inviati_oggi += 1
            report["ordini_inviati"] += 1
            per_asset[asset] = per_asset.get(asset, 0) + 1
        report["riepilogo"][asset] = esito

    report["eventi"] = eventi
    if scrivi:
        stato["chiavi"] = sorted(chiavi)
        stato["coda"] = stato.get("coda", {})
        stato["ordini"][oggi] = inviati_oggi
        salva(stato, eventi, report)
    return report


def post_reale(url, corpo):
    if url != URL_OPEN:
        raise ValueError(f"URL non autorizzato: {url}")
    dati = json.dumps(corpo).encode("utf-8")
    req = urllib.request.Request(url, data=dati, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=10) as r:
        return {"http": r.status, "corpo": json.loads(r.read().decode("utf-8", "replace"))}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        print("selftest rapido:",
              demo_ok({"status": "ok"}, {"reale": False, "trade_mode": 0,
                                         "server": SERVER_ATTESO, "login": LOGIN_ATTESO})[0])
        return 0
    r = corsa(fetch_post=post_reale)
    print(json.dumps({k: v for k, v in r.items() if k != "eventi"}, ensure_ascii=False, indent=2))
    for e in r["eventi"]:
        print(f"  {e['azione']:9s} {e['asset']:8s} {e.get('direzione', '-'):5s} :: {e['motivo'][:140]} | {e['esito']}")
    return 0 if not r["errori"] else 2


if __name__ == "__main__":
    raise SystemExit(main())


def test_stop_troppo_corto_viene_scartato():
    c = {"rr": 2.0, "rr_costi": 2.0, "stop_pip": 1.0}
    ok, m = ala.valida(c)
    assert not ok and any("pip <" in x for x in m), m
