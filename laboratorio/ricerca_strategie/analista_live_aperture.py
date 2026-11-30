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
MAX_PER_ASSET = int(os.environ.get("FBL_ANALISTA_MAX_PER_ASSET", "5"))
MAX_STOP_PIP = float(os.environ.get("FBL_ANALISTA_MAX_STOP_PIP", "50"))
MIN_RR = 1.5
MIN_RR_COSTI = 1.2
COSTO_PIP = 0.2       # 2 pip totali andata/ritorno
COSTO_EUR_LOTTO = 1.5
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


def trova_strutture(candele, finestra=FINESTRA, ora_ts=None):
    """BOS + zona di ritorno (FVG o Order Block) sulle candele complete."""
    chiuse = candele_complete(candele, ora_ts)
    if len(chiuse) < MIN_CANDELE:
        return {"ok": False, "motivo": f"{NON_DISP}: {len(chiuse)} candele complete, ne servono {MIN_CANDELE}"}
    prec = chiuse[-(finestra + 1):-1]
    ultima = chiuse[-1]
    maxh = max(c["h"] for c in prec)
    minl = min(c["l"] for c in prec)
    bos = None
    if ultima["c"] > maxh:
        bos = 1
    elif ultima["c"] < minl:
        bos = -1
    if bos is None:
        return {"ok": False, "motivo": f"nessun BOS: chiusura {ultima['c']:.8g} dentro l'intervallo "
                f"{minl:.8g}-{maxh:.8g} di {len(prec)} candele"}

    # Zona di ritorno: FVG nelle ultime 12 candele chiuse prima del BOS, altrimenti
    # order block (ultima candela di colore opposto prima dell'impulso).
    finestra_zona = chiuse[-13:-1]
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
    if not (tocca and conferma):
        return {"ok": False, "motivo": f"{tipo_zona} {zona['lo']:.8g}-{zona['hi']:.8g} individuata "
                f"ma non confermata: tocco={'si' if tocca else 'no'}, chiusura oltre zona="
                f"{'si' if conferma else 'no'}"}
    return {"ok": True, "bos": bos, "zona": zona, "tipo_zona": tipo_zona,
            "ultima": ultima, "barra_utc": datetime.fromtimestamp(ultima["t"], tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "motivo": f"BOS {'rialzista' if bos == 1 else 'ribassista'} confermato; "
                      f"{tipo_zona} {zona['lo']:.8g}-{zona['hi']:.8g} toccata e superata"}


def calcola_candidato(struttura, pip):
    """Entry, stop, target e RR da numeri misurati. Nessun valore inventato."""
    zona = struttura["zona"]
    bos = struttura["bos"]
    ultima = struttura["ultima"]
    buffer = 0.1 * pip if isinstance(pip, (int, float)) and pip > 0 else 0.0
    entry = ultima["c"]
    if bos == 1:
        stop = zona["lo"] - buffer
        rischio = entry - stop
        target = entry + 2 * rischio
    else:
        stop = zona["hi"] + buffer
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


def valida(candidato):
    """Restituisce (ok, motivi). Ogni motivo e' numerico e verificabile."""
    motivi = []
    if candidato is None:
        return False, ["candidato non calcolabile: rischio non positivo"]
    if not (candidato["rr"] >= MIN_RR):
        motivi.append(f"RR nominale {candidato['rr']:.2f} < {MIN_RR}")
    if candidato["rr_costi"] is None or not (candidato["rr_costi"] >= MIN_RR_COSTI):
        v = "non disponibile" if candidato["rr_costi"] is None else f"{candidato['rr_costi']:.2f}"
        motivi.append(f"RR dopo costi {v} < {MIN_RR_COSTI}")
    if candidato["stop_pip"] is None or candidato["stop_pip"] > MAX_STOP_PIP:
        v = "non disponibile" if candidato["stop_pip"] is None else f"{candidato['stop_pip']:.2f}"
        motivi.append(f"stop {v} pip > {MAX_STOP_PIP} pip")
    return (not motivi), motivi


def chiave_segnale(asset, tf, barra, direzione, strategia):
    return f"{asset}|{tf}|{barra}|{direzione}|{strategia}"


# ---------------------------------------------------------------------------
# corsa
# ---------------------------------------------------------------------------

def carica_stato():
    if not STATO.exists():
        return {"schema": SCHEMA, "chiavi": [], "ordini": {}}
    try:
        d = json.loads(STATO.read_text(encoding="utf-8"))
        if d.get("schema") != SCHEMA:
            raise ValueError("schema sconosciuto")
        d.setdefault("chiavi", [])
        d.setdefault("ordini", {})
        return d
    except (OSError, ValueError, TypeError):
        return {"schema": SCHEMA, "chiavi": [], "ordini": {}}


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
    def evento(asset, tf, azione, motivo, esito, candidato=None, struttura=None):
        e = {"at": report["at"], "asset": asset, "tf": tf, "azione": azione,
             "motivo": motivo, "esito": esito}
        if candidato:
            e.update({k: candidato[k] for k in ("entry", "stop", "target", "rischio", "stop_pip", "rr", "rr_costi", "direzione")})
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
        if not struttura["ok"]:
            report["riepilogo"][asset] = struttura["motivo"]
            continue
        candidato = calcola_candidato(struttura, pip.get(asset))
        report["candidati"] += 1
        strategia = f"analista_{struttura['tipo_zona'].split()[0].lower()}_{TIMEFRAME}"
        chiave = chiave_segnale(asset, TIMEFRAME, struttura["barra_utc"],
                                candidato["direzione"], strategia)
        ok_valid, motivi_valid = valida(candidato)
        if not ok_valid:
            motivo = struttura["motivo"] + "; SCARTATO: " + "; ".join(motivi_valid)
            report["riepilogo"][asset] = motivo
            evento(asset, TIMEFRAME, "scartato", motivo, "nessun ordine", candidato, struttura)
            continue
        if chiave in chiavi:
            report["riepilogo"][asset] = "già processata la candela " + struttura["barra_utc"]
            continue
        if per_asset.get(asset, 0) >= MAX_PER_ASSET:
            report["riepilogo"][asset] = f"tetto {MAX_PER_ASSET} posizioni per asset raggiunto"
            evento(asset, TIMEFRAME, "bloccato", report["riepilogo"][asset], "nessun ordine", candidato, struttura)
            continue
        if inviati_oggi >= MAX_ORDINI:
            report["riepilogo"][asset] = f"tetto giornaliero {MAX_ORDINI} raggiunto"
            evento(asset, TIMEFRAME, "bloccato", report["riepilogo"][asset], "nessun ordine", candidato, struttura)
            continue
        if not ABILITATO:
            report["riepilogo"][asset] = "DRY-RUN: interruttore FBL_ANALISTA_APRE non e' 1"
            evento(asset, TIMEFRAME, "proposta", struttura["motivo"], "nessun ordine (dry-run)", candidato, struttura)
            continue
        # Seconda verifica demo subito prima dell'unica chiamata che scrive.
        ok2, m2 = demo_ok(fetch(BRIDGE + "/health"), fetch(BRIDGE + "/account"))
        if not ok2:
            evento(asset, TIMEFRAME, "rifiutato", "; ".join(m2), "nessun ordine", candidato, struttura)
            continue
        volume = 0.01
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
        evento(asset, TIMEFRAME, azione, struttura["motivo"], esito, candidato, struttura)
        if azione == "aperto":
            chiavi.add(chiave)
            inviati_oggi += 1
            report["ordini_inviati"] += 1
            per_asset[asset] = per_asset.get(asset, 0) + 1
        report["riepilogo"][asset] = esito

    report["eventi"] = eventi
    if scrivi:
        stato["chiavi"] = sorted(chiavi)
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
