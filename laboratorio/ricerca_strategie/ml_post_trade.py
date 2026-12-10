#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ml_post_trade.py — comprensione post-apertura / post-chiusura delle posizioni demo.

SOLA LETTURA. Tutte le chiamate HTTP usano METODO GET. Nessun ordine, nessuna
modifica di stop/target, nessuna chiusura, nessuna pubblicazione, nessun
aggiornamento dell'applicazione in uso.

Fonti lette:
  GET http://127.0.0.1:8000/positions
  GET http://127.0.0.1:8000/account
  GET http://127.0.0.1:8001/history?symbol=...&timeframe=M1|M5|M15&count=...
  risultati/ESITI_TRADE_CONDIVISI.json
  risultati/OPPORTUNITA_LIVE.json
  risultati/REGISTRO_TRADE_LIVE.json
  risultati/uscita2_regole.json
  risultati/mercato1_*.json / mercato2_*.json (se presenti)

Uscite (scritte SOLO qui):
  risultati/ML_POST_TRADE.json
  risultati/ML_POST_TRADE.md

Il codice e l'output sono in italiano. Ogni dato mancante e' dichiarato come
"dato non disponibile": nessun prezzo, esito o probabilita' inventata.
"""

import argparse
import collections
import datetime
import hashlib
import json
import math
import os
import re
import statistics
import sys
import urllib.parse
import urllib.request

METODO_HTTP = "GET"          # unico metodo usato da questo modulo
NON_DISP = "dato non disponibile"
SCHEMA = "ml-post-trade-1"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RISULTATI = os.path.join(BASE_DIR, "risultati")
OUT_JSON = os.path.join(RISULTATI, "ML_POST_TRADE.json")
OUT_MD = os.path.join(RISULTATI, "ML_POST_TRADE.md")

FILE_SORGENTI = {
    "esiti": "ESITI_TRADE_CONDIVISI.json",
    "opportunita": "OPPORTUNITA_LIVE.json",
    "registro": "REGISTRO_TRADE_LIVE.json",
    "uscita2": "uscita2_regole.json",
}
MERCATO_PREFISSI = ("mercato1_", "mercato2_")

TIMEFRAME = ("M1", "M5", "M15")
CONTEGGIO_CANDELE = {"M1": 10000, "M5": 2000, "M15": 2000}
BARRE_POST = {"M1": 60, "M5": 20, "M15": 10}
BARRE_PRE = {"M1": 60, "M5": 24, "M15": 12}
MIN_BARRE_POST = 3
MIN_BARRE_PRE = 6

# Costi dichiarati nel modello del progetto (REGISTRO_TRADE_LIVE.costi e
# OPPORTUNITA_LIVE.checklist.passo_07). Non sono misure del broker.
COSTO_PIP_PER_LATO = 1.0
COSTO_COMM_EUR_PER_LOTTO = 1.5
MIN_CAMPIONE_SL = 5          # sotto questa soglia la stima SL non e' dichiarata
CAMPIONE_SL_BASE_MIN = 5     # per la frequenza globale

# Convenzione oraria dichiarata (UTC), non ora del broker e non DST ricalcolato.
# Coerente con le convenzioni riportate in uscita2_regole.json.fonti.sessioni.
# FONTE UNICA (punto 13 scaletta, 4 dicembre 2026): i confini non sono più
# riscritti qui ma letti da `sessioni_mercato.py` (`SESSIONI_POST_TRADE_UTC`),
# dove stanno anche le altre convenzioni di sessione del progetto.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    from sessioni_mercato import SESSIONI_POST_TRADE_UTC as SESSIONI_UTC
except Exception:  # pragma: no cover - ripiego coi valori MISURATI sugli stessi confini
    SESSIONI_UTC = (
        (23, "Sydney (23-00 UTC)"),
        (0, "Tokyo (00-08 UTC)"),
        (8, "Londra (08-13 UTC)"),
        (13, "New York (13-23 UTC)"),
        (22, "Sydney (22-23 UTC)"),
    )

try:
    from normalizza_record_apprendimento import normalizza_motivo_chiusura as _normalizza_motivo_chiusura
except Exception:
    def _normalizza_motivo_chiusura(valore):
        return None

# Traduzione dichiarata dei trigger del progetto in concetti ICT/strutture.
FORMAZIONI_ICT = {
    "sweep_liquidita": ["sweep di liquidità", "zona toccata", "liquidità pari/pregressa"],
    "equal_highs": ["equal highs", "liquidità buy-side", "zona toccata"],
    "equal_lows": ["equal lows", "liquidità sell-side", "zona toccata"],
    "choch_mss": ["ChoCH", "MSS", "rottura di struttura"],
    "premium_discount": ["premium/discount", "zona di valore"],
    "order_block": ["Order Block", "zona toccata", "conferma di ritorno"],
    "fvg": ["FVG", "gap di valore", "conferma"],
    "ifvg": ["IFVG", "gap di valore invertito", "conferma"],
    "rejection_wick": ["ombra di rifiuto", "spike", "zona toccata"],
    "displacement": ["displacement", "impulso", "rottura di struttura"],
    "poc_vah_val": ["POC/VAH/VAL", "value area", "premium/discount"],
    "session_hl": ["session high/low", "liquidità di sessione"],
    "prev_day_hl": ["previous day high/low", "liquidità del giorno precedente"],
    "asian_range": [" Asian range", "liquidità di sessione"],
    "bos_pullback_conferma": ["BOS", "pullback", "conferma"],
    "breaker": ["Breaker", "zona toccata", "inversione confermata"],
    "liquidity_sweep": ["sweep di liquidità", "zona toccata"],
}


# ---------------------------------------------------------------------------
# Utility
# ---------------------------------------------------------------------------

def ora_utc():
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def iso_utc(ts):
    if not isinstance(ts, (int, float)) or not math.isfinite(ts):
        return NON_DISP
    try:
        return datetime.datetime.fromtimestamp(ts, datetime.timezone.utc).isoformat().replace("+00:00", "Z")
    except (ValueError, OverflowError, OSError):
        return NON_DISP


def ts_iso(valore):
    """Epoch secondi o stringa ISO -> epoch secondi. None se non valido."""
    if isinstance(valore, bool) or valore is None:
        return None
    if isinstance(valore, (int, float)):
        return float(valore) if math.isfinite(valore) else None
    if not isinstance(valore, str) or not valore.strip():
        return None
    s = valore.strip()
    try:
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        dt = datetime.datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
        return dt.timestamp()
    except ValueError:
        return None


def num(valore, positivo=False):
    if isinstance(valore, bool) or valore is None:
        return None
    try:
        v = float(valore)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(v):
        return None
    if positivo and v <= 0:
        return None
    return v


def n(x, digits=2):
    v = num(x)
    return NON_DISP if v is None else ("%.*f" % (digits, v))


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def get_json(url, opener=None, timeout=20):
    """Unica forma di accesso HTTP del modulo: GET, con hash dei byte letti."""
    if opener is None:
        opener = urllib.request.urlopen
    req = urllib.request.Request(url, method=METODO_HTTP)
    with opener(req, timeout=timeout) as risp:
        raw = risp.read()
    return json.loads(raw.decode("utf-8")), sha256_bytes(raw), len(raw)


def carica_json_file(percorso):
    try:
        with open(percorso, "rb") as fh:
            raw = fh.read()
        return json.loads(raw.decode("utf-8")), sha256_bytes(raw), len(raw), "ok"
    except FileNotFoundError:
        return None, None, 0, "assente"
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        return None, None, 0, "errore: %s" % type(exc).__name__


def verifica_demo(account):
    """Fail closed: solo demo confermata. Restituisce (bool, motivo)."""
    if not isinstance(account, dict):
        return False, "account non leggibile"
    reale = account.get("reale")
    mode = num(account.get("trade_mode"))
    if reale is not False:
        return False, "campo 'reale' non falso"
    if mode != 0:
        return False, "trade_mode diverso da 0 (demo)"
    if not account.get("login") or not account.get("server"):
        return False, "login/server non dichiarati"
    return True, "demo confermata: login=%s, server=%s, trade_mode=0, reale=false" % (
        account.get("login"), account.get("server"))


def sessione_da_utc(ts, opp_sessione=None, esiti_sessione=None):
    if opp_sessione and opp_sessione != NON_DISP:
        return opp_sessione, "dichiarata dall'opportunità associata"
    if esiti_sessione and esiti_sessione != NON_DISP:
        return esiti_sessione, "dichiarata dallo storico esiti"
    t = num(ts)
    if t is None:
        return NON_DISP, NON_DISP
    ora = datetime.datetime.fromtimestamp(t, datetime.timezone.utc).hour
    precedente = SESSIONI_UTC[0][1]
    for confine, nome in SESSIONI_UTC:
        if ora >= confine:
            precedente = nome
    return precedente, "stimata da orario UTC con convenzione dichiarata (non ora broker)"


def concetti_da_formazione(nome):
    if not nome:
        return [NON_DISP]
    return list(FORMAZIONI_ICT.get(str(nome).strip().lower(), ["formazione non catalogata: %s" % nome]))


def arrotonda_price(valore, digits):
    v = num(valore)
    if v is None:
        return NON_DISP
    d = int(num(digits) or 2)
    return round(v, max(0, min(d, 8)))


def media(valori):
    puliti = [v for v in valori if num(v) is not None]
    return statistics.median(puliti) if puliti else None


def normalizza_lato(valore):
    """BUY/LONG/1 e SELL/SHORT/-1 convergono in BUY/SELL; il resto resta dichiarato."""
    v = str(valore or NON_DISP).strip().upper()
    if v in ("BUY", "LONG", "1"):
        return "BUY"
    if v in ("SELL", "SHORT", "-1"):
        return "SELL"
    return v


# ---------------------------------------------------------------------------
# Caricamento sorgenti (sola lettura) e firma di idempotenza
# ---------------------------------------------------------------------------

def carica_sorgenti(base=None, opener=None, giorni=7, includi_controllo_posizioni=True):
    base = base or BASE_DIR
    risultati = os.path.join(base, "risultati")
    fonti = {}
    dettaglio = []

    for chiave, nome in FILE_SORGENTI.items():
        obj, digest, byte, stato = carica_json_file(os.path.join(risultati, nome))
        fonti[chiave] = obj if isinstance(obj, (dict, list)) else ({} if chiave != "opportunita" else [])
        dettaglio.append({"fonte": nome, "tipo": "file", "stato": stato, "byte": byte, "sha256": digest})

    # Punto 13: journal controllo_posizioni_* (sola lettura). Serve al flusso reale
    # per popolare sl_spostamenti/be_spostamenti/trailing_spostamenti nei record.
    eventi_controllo_posizioni = []
    if includi_controllo_posizioni:
        try:
            nomi_ctrl = sorted(n for n in os.listdir(risultati)
                               if n.startswith("controllo_posizioni_eventi_") and n.endswith(".json"))
        except OSError:
            nomi_ctrl = []
        for nome in nomi_ctrl:
            obj, digest, byte, stato = carica_json_file(os.path.join(risultati, nome))
            dettaglio.append({"fonte": nome, "tipo": "file", "stato": stato, "byte": byte, "sha256": digest})
            if stato == "ok" and isinstance(obj, list):
                eventi_controllo_posizioni.extend(e for e in obj if isinstance(e, dict))

    try:
        nomi_mercato = sorted(n for n in os.listdir(risultati)
                              if n.startswith(MERCATO_PREFISSI) and n.lower().endswith(".json"))
    except OSError:
        nomi_mercato = []
    fonti["mercato"] = {}
    for nome in nomi_mercato:
        obj, digest, byte, stato = carica_json_file(os.path.join(risultati, nome))
        dettaglio.append({"fonte": nome, "tipo": "file", "stato": stato, "byte": byte, "sha256": digest})
        if isinstance(obj, dict):
            fonti["mercato"][nome] = obj

    posizioni_raw = None
    account = None
    account_history = []
    for url, etichetta in (("http://127.0.0.1:8000/positions", "GET /positions"),
                           ("http://127.0.0.1:8000/account", "GET /account"),
                           ("http://127.0.0.1:8000/account_history", "GET /account_history")):
        try:
            obj, digest, byte = get_json(url, opener=opener)
            dettaglio.append({"fonte": etichetta, "tipo": "http-get", "stato": "ok", "byte": byte, "sha256": digest})
            if "positions" in url:
                posizioni_raw = obj
            elif "account_history" in url:
                account_history = obj.get("closed", []) if isinstance(obj, dict) else \
                    (obj if isinstance(obj, list) else [])
            else:
                account = obj
        except Exception as exc:  # errore di rete: dichiarato, non inventato
            dettaglio.append({"fonte": etichetta, "tipo": "http-get",
                              "stato": "errore: %s" % type(exc).__name__, "byte": 0, "sha256": None})

    posizioni_aperte = [p for p in posizioni_raw if isinstance(p, dict)] if isinstance(posizioni_raw, list) else []

    # Determinazione delle posizioni chiuse recenti prima di scaricare le candele.
    esiti = fonti.get("esiti") or {}
    chiuse_recenti = []
    now_ts = datetime.datetime.now(datetime.timezone.utc).timestamp()
    soglia = now_ts - giorni * 86400.0
    for t in (esiti.get("trade") or []):
        if not isinstance(t, dict):
            continue
        ap = ts_iso(t.get("apertura_utc"))
        if ap is not None and ap >= soglia:
            chiuse_recenti.append(t)

    simboli = sorted({str(p.get("symbol") or p.get("asset") or "") for p in posizioni_aperte} |
                     {str(t.get("asset") or t.get("simbolo") or "") for t in chiuse_recenti} - {""})

    candele = {}
    for simbolo in simboli:
        candele[simbolo] = {}
        for tf in TIMEFRAME:
            url = ("http://127.0.0.1:8001/history?symbol=%s&timeframe=%s&count=%d"
                   % (urllib.parse.quote(simbolo), tf, CONTEGGIO_CANDELE[tf]))
            try:
                obj, digest, byte = get_json(url, opener=opener, timeout=40)
                lista = obj.get("candles") if isinstance(obj, dict) else None
                lista = [c for c in lista if isinstance(c, dict)] if isinstance(lista, list) else []
                candele[simbolo][tf] = {
                    "candele": lista,
                    "utc_offset_seconds_applied": obj.get("utc_offset_seconds_applied"),
                    "digits": obj.get("digits"),
                    "sha256": digest,
                    "byte": byte,
                    "stato": "ok" if obj.get("ok") else "risposta senza ok=true",
                }
                dettaglio.append({"fonte": "GET /history %s %s" % (simbolo, tf), "tipo": "http-get",
                                  "stato": candele[simbolo][tf]["stato"], "byte": byte, "sha256": digest,
                                  "utc_offset_seconds_applied": obj.get("utc_offset_seconds_applied")})
            except Exception as exc:
                candele[simbolo][tf] = {"candele": [], "utc_offset_seconds_applied": None, "digits": None,
                                        "sha256": None, "byte": 0, "stato": "errore: %s" % type(exc).__name__}
                dettaglio.append({"fonte": "GET /history %s %s" % (simbolo, tf), "tipo": "http-get",
                                  "stato": "errore: %s" % type(exc).__name__, "byte": 0, "sha256": None})

    firma_sorgenti = sha256_bytes(json.dumps(
        sorted([(d["fonte"], d["sha256"], d["byte"]) for d in dettaglio], key=lambda x: x[0]),
        ensure_ascii=False, sort_keys=True).encode("utf-8"))

    ok_demo, motivo_demo = verifica_demo(account)
    snapshot = {
        "generato_utc": ora_utc(),
        "dichiarazione": ("Snapshot dichiarato: solo GET in sola lettura; nessun ordine, nessuna modifica, "
                          "nessuna chiusura, nessuna pubblicazione. L'analisi post-apertura usa le prime 60 barre M1 "
                          "(20 M5, 10 M15) dopo l'entry, anche oltre la chiusura: è un esame post-mortem dichiarato, "
                          "non una ricostruzione del segnale. Le candele sono quelle del ponte, senza interpolazione."),
        "metodo_http": METODO_HTTP,
        "firma_sorgenti": firma_sorgenti,
        "verifica_demo": ok_demo,
        "motivo_verifica_demo": motivo_demo,
        "conto": {
            "login": (account or {}).get("login") if isinstance(account, dict) else NON_DISP,
            "server": (account or {}).get("server") if isinstance(account, dict) else NON_DISP,
            "valuta": (account or {}).get("currency") if isinstance(account, dict) else NON_DISP,
            "saldo": num((account or {}).get("balance")) if isinstance(account, dict) else None,
            "equity": num((account or {}).get("equity")) if isinstance(account, dict) else None,
            "reale": (account or {}).get("reale") if isinstance(account, dict) else NON_DISP,
            "trade_mode": (account or {}).get("trade_mode") if isinstance(account, dict) else NON_DISP,
        },
        "posizioni_aperte": len(posizioni_aperte),
        "posizioni_chiuse_recenti": len(chiuse_recenti),
        "giorni_finestra": giorni,
        "simboli": simboli,
        "utc_offset_seconds_applied": {s: {tf: candele[s][tf]["utc_offset_seconds_applied"] for tf in TIMEFRAME}
                                       for s in simboli},
        "fonti": dettaglio,
    }
    return {
        "snapshot": snapshot,
        "posizioni_raw": posizioni_aperte,
        "account": account,
        "account_history": account_history,
        "fonti": fonti,
        "candele": candele,
        # Punto 13 (cablaggio end-to-end): eventi controllo posizioni disponibili al
        # costruttore record; risultati_dir espone anche il percorso per fallback esplicito.
        "controllo_posizioni_eventi": eventi_controllo_posizioni,
        "controllo_posizioni_risultati_dir": risultati,
    }


# ---------------------------------------------------------------------------
# Normalizzazione posizioni
# ---------------------------------------------------------------------------

def normalizza_posizioni(sorgenti, giorni=7, now_ts=None):
    now_ts = now_ts or datetime.datetime.now(datetime.timezone.utc).timestamp()
    soglia = now_ts - giorni * 86400.0
    out = []
    uscita2 = (sorgenti["fonti"].get("uscita2") or {}).get("trade") or []
    by_ticket_u2 = {str(t.get("ticket")): t for t in uscita2 if isinstance(t, dict)}

    for p in sorgenti["posizioni_raw"]:
        simbolo = str(p.get("symbol") or p.get("asset") or NON_DISP)
        lato = normalizza_lato(p.get("side"))
        lotti = num(p.get("volume"), positivo=True)
        ingresso = num(p.get("price_open"), positivo=True)
        sl = num(p.get("sl"), positivo=True)
        tp = num(p.get("tp"), positivo=True)
        corrente = num(p.get("price_current"), positivo=True)
        prof = num(p.get("profit")) or 0.0
        swap = num(p.get("swap")) or 0.0
        comm = num(p.get("commission")) or 0.0
        digits = int(num(p.get("digits")) or 2)
        point = num(p.get("point"), positivo=True)
        out.append({
            "ticket": p.get("ticket"),
            "asset": simbolo,
            "lato": lato,
            "lotti": lotti,
            "ingresso": ingresso,
            "sl": sl,
            "tp": tp,
            "prezzo_corrente": corrente,
            "profitto_eur": prof,
            "swap_eur": swap,
            "commissioni_eur": comm,
            "valore_unita_eur": num(p.get("valore_punto"), positivo=True),
            "digits": digits,
            "point": point,
            "apertura_ts": num(p.get("time")),
            "apertura_utc": iso_utc(num(p.get("time"))),
            "chiusura_ts": None,
            "chiusura_utc": NON_DISP,
            "uscita": None,
            "stato": "APERTA",
            "esito_broker": NON_DISP,
            "pnl_netto_eur": prof + swap + comm,
            "fonte": "GET /positions",
            "extra": {},
        })

    esiti = (sorgenti["fonti"].get("esiti") or {}).get("trade") or []
    for t in esiti:
        if not isinstance(t, dict):
            continue
        ap = ts_iso(t.get("apertura_utc"))
        if ap is None or ap < soglia:
            continue
        lato = normalizza_lato(t.get("direzione"))
        ingresso = num(t.get("ingresso"), positivo=True)
        uscita = num(t.get("uscita"), positivo=True)
        motiv = str(t.get("motivo_broker") or NON_DISP)
        # SL/TP non sono esposti dallo storico: sono ultimi valori noti / proxy.
        sl = num(t.get("sl"), positivo=True) or (uscita if motiv == "SL" else None)
        tp = num(t.get("tp"), positivo=True) or (uscita if motiv == "TP" else None)
        u2 = by_ticket_u2.get(str(t.get("ticket"))) or {}
        if tp is None:
            tp = num(u2.get("target_usato"), positivo=True)
        lordo = num(t.get("pnl_lordo_eur"))
        direzione_segno = 1 if lato == "BUY" else -1 if lato == "SELL" else 0
        delta = None
        if ingresso is not None and uscita is not None and direzione_segno:
            delta = direzione_segno * (uscita - ingresso)
        valore = (lordo / delta) if (lordo is not None and delta is not None and abs(delta) > 1e-12) else None
        if valore is not None and valore <= 0:
            valore = None
        out.append({
            "ticket": t.get("ticket"),
            "asset": str(t.get("asset") or NON_DISP),
            "lato": lato,
            "lotti": num(t.get("lotti"), positivo=True),
            "ingresso": ingresso,
            "sl": sl,
            "tp": tp,
            "prezzo_corrente": uscita,
            "profitto_eur": lordo,
            "swap_eur": num(t.get("swap_eur")) or 0.0,
            "commissioni_eur": num(t.get("commissioni_eur")) or 0.0,
            "valore_unita_eur": valore,
            "digits": 5 if "JPY" not in str(t.get("asset") or "") and "XAU" not in str(t.get("asset") or "") and "XAG" not in str(t.get("asset") or "") else 3,
            "point": None,
            "apertura_ts": ap,
            "apertura_utc": iso_utc(ap),
            "chiusura_ts": ts_iso(t.get("chiusura_utc")),
            "chiusura_utc": t.get("chiusura_utc"),
            "uscita": uscita,
            "stato": "CHIUSA",
            "esito_broker": motiv,
            "pnl_netto_eur": num(t.get("pnl_netto_eur")),
            "fonte": "ESITI_TRADE_CONDIVISI.json",
            "extra": {
                "esito": t.get("esito"),
                "rr_affidabilita": t.get("rr_affidabilita"),
                "durata_minuti": t.get("durata_minuti"),
                "sessione_apertura": t.get("sessione_apertura"),
                "concetti_strutture": t.get("concetti_strutture") or {},
                "classifica_validazione": t.get("classifica_validazione"),
                "ragioni": t.get("ragioni") or [],
                "nota": t.get("nota"),
                "uscita2": {k: u2.get(k) for k in ("r_realizzato", "rischio_eur", "costi_eur", "classifica",
                                                  "rr_dopo_costi", "esito_be", "esito_stop_profit", "motivo_classifica")},
            },
        })

    # I tentativi con ticket reale (oggi nessuno) sono inclusi se non duplicati.
    visti = {str(x["ticket"]) for x in out if x.get("ticket") is not None}
    for t in ((sorgenti["fonti"].get("registro") or {}).get("tentativi") or []):
        if not isinstance(t, dict) or not t.get("ticket") or str(t["ticket"]) in visti:
            continue
        ap = ts_iso(t.get("timestamp_riprezzo_utc") or t.get("timestamp_rilevamento_utc") or t.get("orario_apertura_utc") or t.get("apertura_utc"))
        if ap is None or ap < soglia:
            continue
        esito_finale = str(t.get("esito_finale") or "")
        stato_finale = esito_finale.upper().strip()
        stato = "CHIUSA" if stato_finale and stato_finale not in ("APERTO", "OPEN", "NESSUNO", "NONE") else "APERTA"
        stop_toccato = t.get("stop_toccato")
        target_toccato = t.get("target_toccato")
        motivo_esito = t.get("motivo_esito")
        # Motivo broker specifico: preferisci SL/TP misurato, poi il testo del registro, poi lo stato generico.
        if stop_toccato is True:
            esito_broker = "SL"
        elif target_toccato is True:
            esito_broker = "TP"
        elif motivo_esito not in (None, "", NON_DISP):
            esito_broker = str(motivo_esito)
        else:
            esito_broker = esito_finale or NON_DISP
        durata_secondi = num(t.get("durata_secondi"), positivo=True)
        durata_minuti = round(durata_secondi / 60.0, 2) if durata_secondi is not None else None
        prezzo_chiusura = num(t.get("prezzo_chiusura"), positivo=True)
        chiusura_ts = ts_iso(t.get("chiusura_utc") or t.get("orario_chiusura_utc") or t.get("timestamp_chiusura_utc"))
        chiusura_utc = iso_utc(chiusura_ts) if chiusura_ts is not None else NON_DISP
        pnl = num(t.get("pl"))
        rischio = num(t.get("rischio_euro_effettivo"), positivo=True) or num(t.get("rischio_euro"), positivo=True)
        rr_realizzato = round(pnl / rischio, 4) if (pnl is not None and rischio) else None
        out.append({
            "ticket": t["ticket"],
            "asset": t.get("asset") or NON_DISP,
            "lato": normalizza_lato(t.get("direzione_testo")),
            "lotti": num(t.get("lotti"), positivo=True),
            "ingresso": num(t.get("prezzo_eseguito") or t.get("entry_riprezzato") or t.get("prezzo_segnale"), positivo=True),
            "sl": num(t.get("stop_riprezzato") or t.get("stop_segnale"), positivo=True),
            "tp": num(t.get("tp_riprezzato") or t.get("target_segnale"), positivo=True),
            "prezzo_corrente": num(t.get("prezzo_vivo"), positivo=True),
            "profitto_eur": pnl,
            "swap_eur": None,
            "commissioni_eur": None,
            "valore_unita_eur": num(t.get("valore_unita_euro"), positivo=True),
            "digits": 3 if "JPY" in str(t.get("asset")) else 2,
            "point": None,
            "apertura_ts": ap,
            "apertura_utc": iso_utc(ap),
            "chiusura_ts": chiusura_ts,
            "chiusura_utc": chiusura_utc,
            "uscita": prezzo_chiusura,
            "stato": stato,
            "esito_broker": esito_broker,
            # 4 dicembre 2026: il motivo della chiusura (stop colpito / target raggiunto /
            # stop out del broker) e i due flag erano solo nel registro dell'esecutore: chi
            # imparava dall'esito non vedeva PERCHE' era chiusa. Ora viaggiano qui accanto.
            "perche_chiusa": motivo_esito,
            "stop_toccato": stop_toccato,
            "target_toccato": target_toccato,
            "durata_secondi": durata_secondi,
            "pnl_netto_eur": pnl,
            "fonte": "REGISTRO_TRADE_LIVE.json",
            "extra": {
                "nome_formazione": t.get("nome_formazione"),
                "motivo_esito": motivo_esito,
                "durata_minuti": durata_minuti,
                "durata_secondi": durata_secondi,
                "prezzo_eseguito": num(t.get("prezzo_eseguito"), positivo=True),
                "prezzo_chiusura": prezzo_chiusura,
                "stop_toccato": stop_toccato,
                "target_toccato": target_toccato,
                "rr_realizzato": rr_realizzato,
                "rischio_euro": rischio,
                "confidenza": t.get("confidenza_etichetta") or t.get("confidenza"),
                "strategia": t.get("strategia"),
            },
        })
        visti.add(str(t["ticket"]))

    out.sort(key=lambda x: x.get("apertura_ts") or 0, reverse=True)
    return out


# ---------------------------------------------------------------------------
# attribuzione della strategia
# ---------------------------------------------------------------------------

def _norm_nome_formazione(v):
    s = str(v).strip() if v is not None else ""
    if s.lower() in ("", "dato non disponibile", "n/d", "none", "null", "nan", "sconosciuta", "unknown", "-"):
        return ""
    return s


def _dir_testo(v):
    s = str(v).strip().upper()
    if s in ("BUY", "LONG", "1", "+1"):
        return "BUY"
    if s in ("SELL", "SHORT", "-1"):
        return "SELL"
    return ""


def attribuisci_strategia(pos, sorgenti, max_minuti=180):
    """Restituisce (nome_formazione, dettaglio, fonte). Mai inventa un trigger."""
    ticket = str(pos.get("ticket"))
    registro = (sorgenti["fonti"].get("registro") or {})
    # supporta entrambi gli schemi reali del registro: tentativi e aperture
    for chiave_lista in ("tentativi", "aperture"):
        for t in (registro.get(chiave_lista) or []):
            if not isinstance(t, dict) or not t.get("ticket") or str(t["ticket"]) != ticket:
                continue
            nome = t.get("nome_formazione") or t.get("strategia")
            if nome:
                return str(nome), {
                    "ticket": t["ticket"],
                    "timestamp_opportunita_utc": t.get("timestamp_opportunita_utc") or t.get("timestamp_segnale_utc"),
                    "rr_segnale": t.get("rr_segnale"),
                    "confidenza": t.get("confidenza_etichetta") or t.get("confidenza"),
                    "direzione": t.get("direzione_testo") or t.get("direzione"),
                    "prezzo_segnale": t.get("prezzo_segnale") or t.get("entry"),
                    "stop_segnale": t.get("stop_segnale") or t.get("sl"),
                    "target_segnale": t.get("target_segnale") or t.get("tp"),
                    "motivo": t.get("motivazione") or t.get("motivo") or t.get("motivo_apertura"),
                }, "REGISTRO_TRADE_LIVE.json (ticket esatto, %s)" % chiave_lista

    # Fallback prudente: ticket mancante/non trovato nel registro ma tentativo unico
    # coerente per asset+direzione+tempo+prezzo eseguito. NON attribuisce se i candidati
    # coerenti puntano a formazioni diverse (ambiguità reale: meglio NON_DISP che inventare).
    ap = num(pos.get("apertura_ts"))
    ingresso = num(pos.get("ingresso"), positivo=True)
    lato = pos.get("lato")
    dir_pos = "BUY" if lato == "BUY" else "SELL" if lato == "SELL" else _dir_testo(pos.get("direzione"))
    asset = str(pos.get("asset") or "").strip().upper()
    candidati_registro = []
    if ap is not None and ingresso is not None and dir_pos and asset:
        for chiave_lista in ("tentativi", "aperture"):
            for t in (registro.get(chiave_lista) or []):
                if not isinstance(t, dict):
                    continue
                # solo candidati senza ticket o con ticket diverso: qui il ticket esatto è già fallito
                nome = _norm_nome_formazione(t.get("nome_formazione") or t.get("strategia"))
                if not nome:
                    continue
                asset_t = str(t.get("asset") or t.get("simbolo") or "").strip().upper()
                if asset_t != asset:
                    continue
                dir_t = _dir_testo(t.get("direzione_testo") or t.get("direzione"))
                if dir_t != dir_pos:
                    continue
                tseg = ts_iso(t.get("timestamp_opportunita_utc") or t.get("timestamp_segnale_utc") or t.get("barra_utc"))
                if tseg is None:
                    continue
                minuti = (ap - tseg) / 60.0
                if minuti < -5 or minuti > min(max_minuti, 15):
                    continue
                prezzo_t = num(t.get("prezzo_eseguito") or t.get("entry_riprezzato") or t.get("prezzo_segnale") or t.get("entry"), positivo=True)
                if prezzo_t is None:
                    continue
                err = abs(prezzo_t - ingresso) / ingresso
                if err > 0.0015:
                    continue
                candidati_registro.append({
                    "chiave_lista": chiave_lista,
                    "nome": nome,
                    "minuti": round(minuti, 3),
                    "err_prezzo": round(err, 6),
                    "timestamp": t.get("timestamp_opportunita_utc") or t.get("timestamp_segnale_utc") or t.get("barra_utc"),
                    "prezzo": prezzo_t,
                    "ticket_registro": t.get("ticket"),
                })
    dettaglio_ambig = None
    if candidati_registro:
        nomi = sorted({c["nome"] for c in candidati_registro})
        candidati_registro.sort(key=lambda x: (abs(x["minuti"]), x["err_prezzo"]))
        if len(nomi) == 1:
            scelto = candidati_registro[0]
            return nomi[0], {
                "motivo": "ticket posizione non trovato nel registro; match unico per asset/direzione/tempo/prezzo",
                "ticket_posizione": pos.get("ticket"),
                "ticket_registro": scelto.get("ticket_registro"),
                "timestamp_opportunita_utc": scelto.get("timestamp"),
                "distanza_dall_apertura_minuti": scelto.get("minuti"),
                "err_prezzo": scelto.get("err_prezzo"),
                "candidati_coerenti": len(candidati_registro),
                "nomi_candidati": nomi,
            }, "REGISTRO_TRADE_LIVE.json (match unico senza ticket, %s)" % scelto["chiave_lista"]
        # ambiguità reale: più formazioni possibili
        dettaglio_ambig = {
            "motivo": "ticket posizione non trovato nel registro; candidati coerenti ma formazioni diverse (ambiguità)",
            "ticket_posizione": pos.get("ticket"),
            "candidati_coerenti": len(candidati_registro),
            "nomi_candidati": nomi,
            "candidati_top": candidati_registro[:5],
        }

    ap = num(pos.get("apertura_ts"))
    ingresso, sl, tp = (num(pos.get(k), positivo=True) for k in ("ingresso", "sl", "tp"))
    lato = pos.get("lato")
    dir_segnale = 1 if lato == "BUY" else -1 if lato == "SELL" else None
    if ap is None or ingresso is None or dir_segnale is None:
        return NON_DISP, {"motivo": "dati di apertura insufficienti per l'attribuzione"}, NON_DISP

    migliori = []
    for o in (sorgenti["fonti"].get("opportunita") or []):
        if not isinstance(o, dict):
            continue
        if o.get("asset") != pos.get("asset") or num(o.get("direzione")) != dir_segnale:
            continue
        tseg = ts_iso(o.get("timestamp_utc"))
        if tseg is None or tseg > ap + 60:
            continue
        minuti = (ap - tseg) / 60.0
        if minuti < -1 or minuti > max_minuti:
            continue
        e, s, p = (num(o.get(k), positivo=True) for k in ("entry", "sl", "tp"))
        if not (e and s and p):
            continue
        err_e = abs(e - ingresso) / ingresso
        err_s = abs(s - sl) / sl if sl else None
        err_p = abs(p - tp) / tp if tp else None
        punteggio = err_e + (err_s if err_s is not None else 0.05) + (err_p if err_p is not None else 0.05)
        if err_e > 0.01 or (err_s is not None and err_s > 0.02) or (err_p is not None and err_p > 0.02):
            continue
        migliori.append((punteggio, minuti, o))

    if not migliori:
        if dettaglio_ambig:
            return NON_DISP, dettaglio_ambig, NON_DISP
        return NON_DISP, {
            "motivo": "nessuna opportunità con asset/direzione/prezzi coerenti nei %d minuti precedenti l'apertura" % max_minuti,
            "opportunita_esaminate": len(sorgenti["fonti"].get("opportunita") or []),
            "ticket_posizione": pos.get("ticket"),
            "ticket_trovato_in_registro": False,
        }, NON_DISP

    migliori.sort(key=lambda x: x[0])
    score, minuti, o = migliori[0]
    dettaglio = {
        "timestamp_opportunita_utc": o.get("timestamp_utc"),
        "barra_utc": o.get("barra_utc"),
        "distanza_dall_apertura_minuti": round(minuti, 2),
        "punteggio_coerenza_prezzi": round(score, 6),
        "timeframe_segnale": o.get("timeframe"),
        "sessione": o.get("sessione"),
        "stato": o.get("stato"),
        "motivo_opportunita": o.get("motivo"),
        "confidenza": o.get("confidenza"),
        "livelli": o.get("livelli"),
        "checklist": o.get("checklist"),
        "provenienza": o.get("provenienza"),
        "entry_sl_tp_segnale": {"entry": o.get("entry"), "sl": o.get("sl"), "tp": o.get("tp")},
        "candidati_coerenti": len(migliori),
    }
    return str(o.get("nome_formazione") or NON_DISP), dettaglio, "OPPORTUNITA_LIVE.json (prezzi coerenti)"


def motivo_apertura(pos, formazione, dettaglio, attribuzione_fonte):
    if formazione == NON_DISP:
        extra = pos.get("extra") or {}
        nota = extra.get("nota")
        cs = extra.get("concetti_strutture") or {}
        parti = []
        if nota:
            parti.append(str(nota))
        for k in ("zona_liquidita_toccata_prima", "inversione_confermata", "prima_rottura",
                  "struttura_valida_fino_uscita"):
            if k in cs:
                parti.append("%s: %s" % (k, cs[k]))
        if parti:
            return "ricostruzione post-hoc dallo storico esiti: " + "; ".join(parti)
        return NON_DISP + ": " + (dettaglio.get("motivo") or "nessuna fonte con motivazione di apertura")
    righe = []
    righe.append("segnale registrato: %s" % formazione)
    if dettaglio.get("timestamp_opportunita_utc"):
        righe.append("rilevato alle %s" % dettaglio["timestamp_opportunita_utc"])
    if dettaglio.get("distanza_dall_apertura_minuti") is not None:
        righe.append("%s minuti prima dell'apertura" % dettaglio["distanza_dall_apertura_minuti"])
    if dettaglio.get("livelli"):
        righe.append("livelli: %s" % json.dumps(dettaglio["livelli"], ensure_ascii=False)[:400])
    if dettaglio.get("motivo_opportunita"):
        righe.append("nota del segnale: %s" % dettaglio["motivo_opportunita"])
    if dettaglio.get("confidenza"):
        righe.append("confidenza dichiarata: %s" % json.dumps(dettaglio["confidenza"], ensure_ascii=False)[:300])
    if attribuzione_fonte and attribuzione_fonte != NON_DISP:
        righe.append("fonte: %s" % attribuzione_fonte)
    return "; ".join(righe)


# ---------------------------------------------------------------------------
# analisi delle candele successive all'apertura
# ---------------------------------------------------------------------------

def analizza_timeframe(candele, tf, pos, digits=2):
    ingresso = num(pos.get("ingresso"), positivo=True)
    lato = pos.get("lato")
    apertura = num(pos.get("apertura_ts"))
    chiusura = num(pos.get("chiusura_ts"))
    base = {
        "candele_disponibili": len(candele),
        "barre_usate": 0,
        "prima_barra_utc": NON_DISP,
        "ultima_barra_utc": NON_DISP,
        "utc_offset_seconds_applied": NON_DISP,
        "liquidita_toccata": NON_DISP,
        "ombre_spike": [], "ombre_totali": 0,
        "rottura_struttura": NON_DISP,
        "validazione": NON_DISP,
        "mfe_price": NON_DISP, "mfe_r": NON_DISP,
        "mae_price": NON_DISP, "mae_r": NON_DISP,
        "mfe_price_post_mortem": NON_DISP, "mfe_r_post_mortem": NON_DISP,
        "mae_price_post_mortem": NON_DISP, "mae_r_post_mortem": NON_DISP,
        "tp_toccato": NON_DISP, "sl_toccato": NON_DISP,
        "tp_prima_chiusura": NON_DISP, "sl_prima_chiusura": NON_DISP,
        "barre_prima_chiusura": 0,
        "barre_dopo_chiusura": 0, "ombre_dopo_chiusura": 0,
        "finestra": "prime %d barre %s dopo l'apertura (analisi post-mortem, non ricostruzione del segnale)" %
                    (BARRE_POST[tf], tf),
        "atr14_pre": NON_DISP,
    }
    if not candele or ingresso is None or apertura is None or lato not in ("BUY", "SELL"):
        base["validazione"] = NON_DISP
        return base

    pre = [c for c in candele if num(c.get("time")) is not None and num(c.get("time")) < apertura][-BARRE_PRE[tf]:]
    post = [c for c in candele if num(c.get("time")) is not None and num(c.get("time")) >= apertura]
    post = post[:BARRE_POST[tf]]
    if chiusura:
        base["barre_dopo_chiusura"] = sum(1 for c in post if num(c.get("time")) > chiusura)
    prima_chiusura = [c for c in post if not chiusura or num(c.get("time")) <= chiusura]
    base["barre_prima_chiusura"] = len(prima_chiusura)
    base["barre_usate"] = len(post)
    if post:
        base["prima_barra_utc"] = iso_utc(num(post[0].get("time")))
        base["ultima_barra_utc"] = iso_utc(num(post[-1].get("time")))
    if len(post) < MIN_BARRE_POST or len(pre) < MIN_BARRE_PRE:
        base["validazione"] = NON_DISP + ": barre sufficienti non disponibili"
        return base

    # ATR14 misurato sulle barre PRIMA dell'apertura (nessun look-ahead).
    trs = []
    for i, c in enumerate(pre):
        h, l = num(c.get("high")), num(c.get("low"))
        if h is None or l is None:
            continue
        prev = num(pre[i - 1].get("close")) if i > 0 else None
        trs.append(max(h - l, abs(h - prev) if prev is not None else 0.0, abs(l - prev) if prev is not None else 0.0))
    atr = statistics.median(trs[len(trs) // 2:]) if len(trs) >= 7 else None
    base["atr14_pre"] = round(atr, 5) if atr else NON_DISP

    alto_pre = max(num(c.get("high")) for c in pre if num(c.get("high")) is not None)
    basso_pre = min(num(c.get("low")) for c in pre if num(c.get("low")) is not None)
    favorevole = alto_pre if lato == "BUY" else basso_pre
    avverso = basso_pre if lato == "BUY" else alto_pre

    def eventi(lista):
        out = {"sweep_fav": None, "sweep_avv": None, "choch_fav": None, "choch_avv": None}
        for c in lista:
            t = num(c.get("time"))
            h, l, cl = num(c.get("high")), num(c.get("low")), num(c.get("close"))
            if None in (t, h, l, cl):
                continue
            if out["sweep_fav"] is None and ((lato == "BUY" and h > favorevole) or (lato == "SELL" and l < favorevole)):
                out["sweep_fav"] = {"utc": iso_utc(t), "prezzo": round(h if lato == "BUY" else l, digits),
                                    "livello_pre_entry": round(favorevole, digits), "lato": "target"}
            if out["sweep_avv"] is None and ((lato == "BUY" and l < avverso) or (lato == "SELL" and h > avverso)):
                out["sweep_avv"] = {"utc": iso_utc(t), "prezzo": round(l if lato == "BUY" else h, digits),
                                    "livello_pre_entry": round(avverso, digits), "lato": "avverso"}
            if out["choch_fav"] is None and ((lato == "BUY" and cl > alto_pre) or (lato == "SELL" and cl < basso_pre)):
                out["choch_fav"] = {"utc": iso_utc(t), "chiusura": round(cl, digits),
                                    "livello_rotto": round(alto_pre if lato == "BUY" else basso_pre, digits)}
            if out["choch_avv"] is None and ((lato == "BUY" and cl < basso_pre) or (lato == "SELL" and cl > alto_pre)):
                out["choch_avv"] = {"utc": iso_utc(t), "chiusura": round(cl, digits),
                                    "livello_rotto": round(basso_pre if lato == "BUY" else alto_pre, digits)}
        return out

    # Eventi MENTRE la posizione era aperta: sono quelli che contano per la validazione.
    events = eventi(prima_chiusura)
    dopo = [c for c in post if chiusura and num(c.get("time")) > chiusura] if chiusura else []
    events_dopo = eventi(dopo)

    base["liquidita_toccata"] = {
        "sweep_lato_target": events["sweep_fav"] or "non rilevato",
        "sweep_lato_avverso": events["sweep_avv"] or "non rilevato",
        "livelli_pre_entry": {"favorevole": round(favorevole, digits), "avverso": round(avverso, digits)},
        "metodo": "massimo/minimo delle %d barre prima dell'apertura, confrontato con le barre mentre "
                  "la posizione era aperta" % len(pre),
        "dopo_chiusura": {"sweep_lato_target": events_dopo["sweep_fav"] or "non rilevato",
                          "sweep_lato_avverso": events_dopo["sweep_avv"] or "non rilevato",
                          "barre": len(dopo)},
    }
    base["rottura_struttura"] = {
        "mss_o_bos_a_favore": events["choch_fav"] or "non rilevato",
        "choch_avverso": events["choch_avv"] or "non rilevato",
        "metodo": "prima chiusura oltre il livello pre-entry, solo fino alla chiusura; non e' un giudizio sul broker",
        "dopo_chiusura": {"mss_o_bos_a_favore": events_dopo["choch_fav"] or "non rilevato",
                          "choch_avverso": events_dopo["choch_avv"] or "non rilevato"},
    }

    ombre = []
    for c in post:
        t, h, l = num(c.get("time")), num(c.get("high")), num(c.get("low"))
        o, cl = num(c.get("open")), num(c.get("close"))
        if None in (t, h, l, o, cl):
            continue
        body = abs(cl - o)
        up = h - max(o, cl)
        dn = min(o, cl) - l
        soglia = atr if atr else max((h - l) * 0.5, 1e-9)
        for lato_wick, ampiezza in (("superiore", up), ("inferiore", dn)):
            if ampiezza >= soglia and ampiezza >= 1.5 * body and ampiezza > 0:
                ombre.append({"utc": iso_utc(t), "lato": lato_wick, "ampiezza_price": round(ampiezza, digits),
                              "ampiezza_atr_ratio": (round(ampiezza / atr, 2) if atr else NON_DISP),
                              "high": round(h, digits), "low": round(l, digits),
                              "corpo": round(body, digits),
                              "dopo_chiusura": bool(chiusura and t > chiusura)})
    ombre.sort(key=lambda x: (x["ampiezza_atr_ratio"] if isinstance(x["ampiezza_atr_ratio"], (int, float)) else 0),
               reverse=True)
    base["ombre_spike"] = ombre[:3]
    base["ombre_totali"] = len(ombre)
    base["ombre_dopo_chiusura"] = sum(1 for w in ombre if w["dopo_chiusura"])

    r_price = abs(ingresso - num(pos.get("sl"), positivo=True)) if num(pos.get("sl"), positivo=True) else None

    def escursioni(lista):
        highs = [num(c.get("high")) for c in lista if num(c.get("high")) is not None]
        lows = [num(c.get("low")) for c in lista if num(c.get("low")) is not None]
        if not highs or not lows:
            return 0.0, 0.0
        if lato == "BUY":
            return max(highs) - ingresso, ingresso - min(lows)
        return ingresso - min(lows), max(highs) - ingresso

    mfe, mae = escursioni(prima_chiusura)
    mfe_pm, mae_pm = escursioni(post)
    base["mfe_price"] = round(max(0.0, mfe), digits)
    base["mae_price"] = round(max(0.0, mae), digits)
    base["mfe_price_post_mortem"] = round(max(0.0, mfe_pm), digits)
    base["mae_price_post_mortem"] = round(max(0.0, mae_pm), digits)
    if r_price and r_price > 0:
        base["mfe_r"] = round(max(0.0, mfe) / r_price, 2)
        base["mae_r"] = round(max(0.0, mae) / r_price, 2)
        base["mfe_r_post_mortem"] = round(max(0.0, mfe_pm) / r_price, 2)
        base["mae_r_post_mortem"] = round(max(0.0, mae_pm) / r_price, 2)
    tp, sl = num(pos.get("tp"), positivo=True), num(pos.get("sl"), positivo=True)
    if tp:
        toccato = next((c for c in post if (lato == "BUY" and num(c.get("high")) is not None and num(c.get("high")) >= tp)
                        or (lato == "SELL" and num(c.get("low")) is not None and num(c.get("low")) <= tp)), None)
        base["tp_toccato"] = {"utc": iso_utc(num(toccato.get("time"))), "prezzo": tp} if toccato else False
    if sl:
        toccato = next((c for c in post if (lato == "BUY" and num(c.get("low")) is not None and num(c.get("low")) <= sl)
                        or (lato == "SELL" and num(c.get("high")) is not None and num(c.get("high")) >= sl)), None)
        base["sl_toccato"] = {"utc": iso_utc(num(toccato.get("time"))), "prezzo": sl} if toccato else False
    if tp:
        toccato = next((c for c in prima_chiusura if (lato == "BUY" and num(c.get("high")) is not None and num(c.get("high")) >= tp)
                        or (lato == "SELL" and num(c.get("low")) is not None and num(c.get("low")) <= tp)), None)
        base["tp_prima_chiusura"] = {"utc": iso_utc(num(toccato.get("time"))), "prezzo": tp} if toccato else False
    if sl:
        toccato = next((c for c in prima_chiusura if (lato == "BUY" and num(c.get("low")) is not None and num(c.get("low")) <= sl)
                        or (lato == "SELL" and num(c.get("high")) is not None and num(c.get("high")) >= sl)), None)
        base["sl_prima_chiusura"] = {"utc": iso_utc(num(toccato.get("time"))), "prezzo": sl} if toccato else False

    if not prima_chiusura:
        base["validazione"] = NON_DISP + ": nessuna barra mentre la posizione era aperta"
    else:
        avv = events["choch_avv"] is not None or (base["mae_r"] != NON_DISP and base["mae_r"] >= 1.0)
        fav = events["choch_fav"] is not None or (base["mfe_r"] != NON_DISP and base["mfe_r"] >= 1.0)
        base["validazione"] = "non regge" if avv else ("regge" if fav else "inconclusivo")
    return base


def analisi_post_apertura(pos, sorgenti):
    def lista_candele(tf):
        blocco = sorgenti["candele"].get(pos.get("asset"), {}).get(tf, {})
        return blocco.get("candele", []) if isinstance(blocco, dict) else []

    esito = {tf: analizza_timeframe(lista_candele(tf), tf, pos,
                                    int(num(pos.get("digits")) or 2)) for tf in TIMEFRAME}
    validi = [tf for tf in TIMEFRAME if esito[tf]["barre_usate"] >= MIN_BARRE_POST]
    sintesi = {
        "timeframe_validi": validi,
        "sweep_lato_target": [tf for tf in validi if isinstance(esito[tf]["liquidita_toccata"], dict)
                              and esito[tf]["liquidita_toccata"]["sweep_lato_target"] != "non rilevato"],
        "sweep_lato_avverso": [tf for tf in validi if isinstance(esito[tf]["liquidita_toccata"], dict)
                               and esito[tf]["liquidita_toccata"]["sweep_lato_avverso"] != "non rilevato"],
        "choch_avverso": [tf for tf in validi if isinstance(esito[tf]["rottura_struttura"], dict)
                          and esito[tf]["rottura_struttura"]["choch_avverso"] != "non rilevato"],
        "ombre_spike": sum(int(esito[tf].get("ombre_totali") or 0) for tf in validi),
        "validazioni": {tf: esito[tf]["validazione"] for tf in validi},
        "mfe_r_massimo": NON_DISP, "mae_r_massimo": NON_DISP,
        "mfe_r_prima_chiusura_massimo": NON_DISP, "mae_r_prima_chiusura_massimo": NON_DISP,
        "tp_toccato": any(bool(esito[tf]["tp_toccato"]) for tf in validi),
        "sl_toccato": any(bool(esito[tf]["sl_toccato"]) for tf in validi),
        "tp_prima_chiusura": any(bool(esito[tf]["tp_prima_chiusura"]) for tf in validi),
        "sl_prima_chiusura": any(bool(esito[tf]["sl_prima_chiusura"]) for tf in validi),
        "barre_dopo_chiusura_totali": sum(int(esito[tf]["barre_dopo_chiusura"]) for tf in validi),
        "analisi_post_mortem": ("sì: la finestra può includere barre successive alla chiusura; "
                                "serve a capire cosa è accaduto dopo, non a ricostruire il segnale"),
    }
    mfe = [esito[tf]["mfe_r_post_mortem"] for tf in validi if isinstance(esito[tf]["mfe_r_post_mortem"], (int, float))]
    mae = [esito[tf]["mae_r_post_mortem"] for tf in validi if isinstance(esito[tf]["mae_r_post_mortem"], (int, float))]
    mfe_pre = [esito[tf]["mfe_r"] for tf in validi if isinstance(esito[tf]["mfe_r"], (int, float))]
    mae_pre = [esito[tf]["mae_r"] for tf in validi if isinstance(esito[tf]["mae_r"], (int, float))]
    if mfe:
        sintesi["mfe_r_massimo"] = round(max(mfe), 2)
    if mae:
        sintesi["mae_r_massimo"] = round(max(mae), 2)
    if mfe_pre:
        sintesi["mfe_r_prima_chiusura_massimo"] = round(max(mfe_pre), 2)
    if mae_pre:
        sintesi["mae_r_prima_chiusura_massimo"] = round(max(mae_pre), 2)
    if not validi:
        sintesi["validazione_globale"] = NON_DISP + ": nessun timeframe con barre sufficienti"
    elif sintesi["mae_r_prima_chiusura_massimo"] != NON_DISP and sintesi["mae_r_prima_chiusura_massimo"] >= 1 \
            or any(isinstance(esito[tf]["rottura_struttura"], dict) and
                   esito[tf]["rottura_struttura"]["choch_avverso"] != "non rilevato" for tf in validi):
        sintesi["validazione_globale"] = "non regge (misurato mentre la posizione era aperta)"
    elif sintesi["mfe_r_prima_chiusura_massimo"] != NON_DISP and sintesi["mfe_r_prima_chiusura_massimo"] >= 1:
        sintesi["validazione_globale"] = "regge (escursione favorevole >= 1R prima della chiusura)"
    else:
        sintesi["validazione_globale"] = "inconclusivo"
    return {"per_timeframe": esito, "sintesi": sintesi}


# ---------------------------------------------------------------------------
# apprendimento empirico (statistiche descrittive, non previsioni)
# ---------------------------------------------------------------------------

def statistiche_apprese(sorgenti):
    esiti = (sorgenti["fonti"].get("esiti") or {}).get("trade") or []
    tutte = [t for t in esiti if isinstance(t, dict)]
    # Guardia (MSG-0020): il win rate si calcola SOLO su posizioni chiuse.
    # Una riga APERTA non ha esito: contarla falserebbe il denominatore.
    righe = []
    escluse_aperte = 0
    for t in tutte:
        stato = str(t.get("stato") or "").upper().strip()
        if stato in ("APERTA", "OPEN", "APERTO"):
            escluse_aperte += 1
            continue
        righe.append(t)
    piu = [num(t.get("pnl_netto_eur")) for t in righe]
    piu = [p for p in piu if p is not None]
    sl = sum(1 for t in righe if str(t.get("motivo_broker")) == "SL")
    tp = sum(1 for t in righe if str(t.get("motivo_broker")) == "TP")
    grouped = collections.defaultdict(list)
    for t in righe:
        k = (str(t.get("asset")), str(t.get("direzione")), str(t.get("sessione_apertura")))
        grouped[k].append(t)

    u2 = sorgenti["fonti"].get("uscita2") or {}
    regole = []
    for r in (u2.get("tabella_regole") or []):
        if isinstance(r, dict):
            regole.append({k: r.get(k) for k in ("id", "condizione", "quanti_trade", "pl_netto_medio_eur",
                                                 "win_rate_pct", "confronto", "se_regge_fuori_campione")})

    classifica = {}
    for nome, obj in (sorgenti["fonti"].get("mercato") or {}).items():
        if nome.startswith("mercato1_") and isinstance(obj.get("classifica"), dict):
            for asset, classi in obj["classifica"].items():
                if isinstance(classi, dict):
                    classifica[asset] = {k: classi.get(k) for k in ("in_forma", "in_declino", "morte")}
    regimi = {}
    for nome, obj in (sorgenti["fonti"].get("mercato") or {}).items():
        if nome.startswith("mercato2_") and isinstance(obj.get("asset"), list):
            for a in obj["asset"]:
                if isinstance(a, dict) and a.get("asset"):
                    regimi[a["asset"]] = {"regime": a.get("regime"), "fase": a.get("fase"),
                                          "ultima_barra_m15_utc": a.get("ultima_barra_m15_utc")}

    return {
        "campione_chiuse": len(righe),
        "campione_tutte_righe": len(tutte),
        "escluse_aperte": escluse_aperte,
        "pnl_netto_medio_eur": round(statistics.median(piu), 2) if piu else NON_DISP,
        "win_rate_pct": (round(100.0 * sum(1 for p in piu if p > 0) / len(piu), 2) if piu else NON_DISP),
        "sl_count": sl, "tp_count": tp,
        "frequenza_sl_pct": round(100.0 * sl / len(righe), 2) if righe else NON_DISP,
        "frequenza_sl_campione": len(righe),
        "regole_uscita2": regole,
        "regola_migliore_dichiarata": u2.get("regola_migliore"),
        "classifica_tecniche_mercato1": classifica,
        "regimi_mercato2": regimi,
        "per_asset_direzione_sessione": {str(k): len(v) for k, v in grouped.items()},
        "nota_guardia_esito": "win rate e campione calcolati solo su righe chiuse; le APERTE sono escluse dal denominatore",
        "_righe": righe,
    }


def stima_sl(pos, stats):
    """Frequenza empirica di SL su campioni dichiarati. NON e' una previsione."""
    if stats["frequenza_sl_campione"] < CAMPIONE_SL_BASE_MIN:
        return {"stima_pct": NON_DISP, "campione": 0, "livello": NON_DISP,
                "metodo": "campione globale troppo piccolo", "affidabilita": NON_DISP}
    chiavi = [
        ("asset+direzione+sessione", str(pos.get("asset")), str(pos.get("lato")), str((pos.get("extra") or {}).get("sessione_apertura"))),
        ("asset+direzione", str(pos.get("asset")), str(pos.get("lato"))),
        ("asset", str(pos.get("asset"))),
    ]
    righe = stats["_righe"]
    for livello, *valori in chiavi:
        sotto = []
        for t in righe:
            k = (str(t.get("asset")), normalizza_lato(t.get("direzione")), str(t.get("sessione_apertura")))
            if livello == "asset+direzione+sessione" and k == tuple(valori):
                sotto.append(t)
            elif livello == "asset+direzione" and k[:2] == tuple(valori):
                sotto.append(t)
            elif livello == "asset" and k[0] == valori[0]:
                sotto.append(t)
        if len(sotto) >= MIN_CAMPIONE_SL:
            n_sl = sum(1 for t in sotto if str(t.get("motivo_broker")) == "SL")
            return {
                "stima_pct": round(100.0 * n_sl / len(sotto), 2),
                "campione": len(sotto),
                "sl_nel_campione": n_sl,
                "livello": livello,
                "metodo": "frequenza storica di chiusure SL su trade chiusi con lo stesso %s; "
                          "non e' una previsione del futuro" % livello,
                "affidabilita": "bassa (campione breve)" if len(sotto) < 20 else "descrittiva",
            }
    return {
        "stima_pct": round(float(stats["frequenza_sl_pct"]), 2),
        "campione": int(stats["frequenza_sl_campione"]),
        "sl_nel_campione": int(stats["sl_count"]),
        "livello": "globale",
        "metodo": "frequenza storica globale di chiusure SL; non e' una previsione del futuro",
        "affidabilita": "bassa (campione breve, 27-30 novembre 2026)",
    }


# ---------------------------------------------------------------------------
# proposte numeriche dichiarate
# ---------------------------------------------------------------------------

def pip_size_asset(pos, sorgenti):
    valori = []
    for o in (sorgenti["fonti"].get("opportunita") or []):
        if isinstance(o, dict) and o.get("asset") == pos.get("asset"):
            v = num(o.get("pip_size"), positivo=True)
            if v:
                valori.append(v)
    for t in ((sorgenti["fonti"].get("registro") or {}).get("tentativi") or []):
        if isinstance(t, dict) and t.get("asset") == pos.get("asset"):
            v = num(t.get("pip_size"), positivo=True)
            if v:
                valori.append(v)
    return media(valori)


def costo_round_trip(pos, sorgenti):
    pip = pip_size_asset(pos, sorgenti)
    valore = num(pos.get("valore_unita_eur"), positivo=True)
    lotti = num(pos.get("lotti"), positivo=True)
    if pip is None or valore is None or lotti is None:
        return {"costo_price": NON_DISP, "costo_eur": NON_DISP, "componenti": NON_DISP}
    slippage = 2.0 * COSTO_PIP_PER_LATO * pip
    commissione_eur = 2.0 * COSTO_COMM_EUR_PER_LOTTO * lotti
    commissione_price = commissione_eur / valore
    return {
        "costo_price": round(slippage + commissione_price, 8),
        "costo_eur": round((slippage + commissione_price) * valore, 4),
        "componenti": {"slippage_price_2_pip": round(slippage, 8),
                       "commissione_eur_2_x_1_50_per_lotto": round(commissione_eur, 4),
                       "commissione_price": round(commissione_price, 8),
                       "pip_size_usato": pip, "valore_unita_eur_usato": valore},
        "dichiarazione": "modello dichiarato: 1 pip per lato + 1,50 EUR per lotto per lato; "
                         "non e' il costo reale del broker",
    }


def rr_dopo_costi(ingresso, sl, tp, lato, costo):
    ingresso, sl, tp, costo = (num(v) for v in (ingresso, sl, tp, costo))
    if None in (ingresso, sl, tp, costo) or lato not in ("BUY", "SELL"):
        return NON_DISP
    # Stop già a BE (o dal lato sbagliato): rischio iniziale nullo -> RR non definibile.
    if (lato == "BUY" and sl >= ingresso) or (lato == "SELL" and sl <= ingresso):
        return NON_DISP
    if lato == "BUY":
        guadagno, rischio = tp - ingresso - costo, ingresso - sl + costo
    else:
        guadagno, rischio = ingresso - tp - costo, sl - ingresso + costo
    if rischio <= 0:
        return NON_DISP
    return round(guadagno / rischio, 3)


def proposte_miglioramento(pos, analisi, stats, formazione, costo):
    digits = int(num(pos.get("digits")) or 2)
    ingresso, sl, tp = (num(pos.get(k), positivo=True) for k in ("ingresso", "sl", "tp"))
    lato = pos.get("lato")
    valore = num(pos.get("valore_unita_eur"), positivo=True)
    lotti = num(pos.get("lotti"), positivo=True)
    costo_price = num(costo.get("costo_price"))
    r_price = abs(ingresso - sl) if (ingresso and sl) else None
    segno = 1 if lato == "BUY" else -1
    sint = analisi["sintesi"]
    # Proposte: solo escursioni misurate FINO ALLA CHIUSURA (per le aperte, fino all'ultima candela).
    # Le escursioni post-mortem restano in analisi ma non calcolano stop/TP.
    mfe_r = sint["mfe_r_prima_chiusura_massimo"]
    mae_r = sint["mae_r_prima_chiusura_massimo"]
    mfe_valid = isinstance(mfe_r, (int, float))
    mae_valid = isinstance(mae_r, (int, float))
    be = False
    if ingresso and sl:
        soglia_be = max(2 * (num(pos.get("point")) or 0), 1e-6 * ingresso)
        be = abs(sl - ingresso) <= soglia_be

    base = {
        "stop_gia_a_break_even": be,
        "rischio_iniziale_price": round(r_price, 5) if r_price else NON_DISP,
        "rischio_iniziale_eur": (round(r_price * valore, 2) if (r_price and valore) else NON_DISP),
        "rr_dopo_costi_attuale": (rr_dopo_costi(ingresso, sl, tp, lato, costo_price)
                                  if not be else NON_DISP + ": stop a BE, rischio iniziale nullo"),
        "costo_round_trip": costo,
        "stop_piu_stretto": {"proposta": "non applicabile", "motivo": "dati insufficienti"},
        "stop_piu_largo": {"proposta": "non applicabile", "motivo": "dati insufficienti"},
        "tp_piu_vicino": {"proposta": "non applicabile", "motivo": "dati insufficienti"},
        "tp_piu_lontano": {"proposta": "non applicabile", "motivo": "dati insufficienti"},
        "rr_dopo_costi_proposto": NON_DISP,
        "sessione": {"nome": NON_DISP, "dati_misurati": NON_DISP},
        "stima_rischio_fine_a_sl": stima_sl(pos, stats),
        "riferimento_R": ("per le posizioni aperte: SL/TP correnti di MT5; per le chiuse: SL/TP ultimi noti "
                          "nello storico, non il rischio iniziale (vedi esito_reale.rr_affidabilita)"),
        "confronto_chiusura_anticipata": [],
        "metodo": ("proposte calcolate solo da MFE/MAE misurate fino alla chiusura (per le aperte fino all'ultima candela) "
                   "e dal rischio iniziale; le barre dopo la chiusura sono escluse dalle proposte; "
                   "nessuna raccomandazione operativa e nessun ordine"),
    }

    if r_price and ingresso and lato_valido(lato):
        if mae_valid and mae_r <= 0.4 and sint["validazione_globale"].startswith("regge"):
            nuovo = ingresso - segno * max(0.5 * r_price, 1e-9)
            base["stop_piu_stretto"] = {
                "proposta": "stop a %s" % arrotonda_price(nuovo, digits),
                "distanza_da_entry_price": round(abs(nuovo - ingresso), 5),
                "rischio_eur": (round(abs(nuovo - ingresso) * valore, 2) if valore else NON_DISP),
                "motivo": "MAE massima misurata %sR (soglia dichiarata 0,4R) e validazione %s" %
                          (mae_r, sint["validazione_globale"]),
            }
        elif mae_valid:
            base["stop_piu_stretto"] = {"proposta": "non applicabile",
                                        "motivo": "MAE massima misurata %sR > 0,4R: stringere esporrebbe a stop"
                                                  % mae_r}
        if mae_valid and mae_r >= 0.8:
            mae_price = max([analisi["per_timeframe"][tf]["mae_price"] for tf in TIMEFRAME
                             if isinstance(analisi["per_timeframe"][tf]["mae_price"], (int, float))] or [0])
            dist = mae_price + 0.25 * r_price
            nuovo = ingresso - segno * dist
            base["stop_piu_largo"] = {
                "proposta": "stop a %s" % arrotonda_price(nuovo, digits),
                "distanza_da_entry_price": round(dist, 5),
                "rischio_eur": (round(dist * valore, 2) if valore_valido(valore) else NON_DISP),
                "motivo": "MAE massima misurata %sR (soglia dichiarata 0,8R) + 0,25R di margine" % mae_r,
            }
        elif mae_valid:
            base["stop_piu_largo"] = {"proposta": "non applicabile",
                                      "motivo": "MAE massima %sR < 0,8R: allargare aumenterebbe il rischio senza misura" % mae_r}

        if mfe_valid and mfe_r >= 0.8 and not sint["tp_prima_chiusura"]:
            nuovo = ingresso + segno * 0.8 * r_price
            base["tp_piu_vicino"] = {
                "proposta": "target a %s" % arrotonda_price(nuovo, digits),
                "motivo": "MFE massima misurata %sR, target attuale non toccato; soglia 0,8R dichiarata" % mfe_r,
            }
        elif sint["tp_prima_chiusura"]:
            base["tp_piu_vicino"] = {"proposta": NON_DISP,
                                     "motivo": "target già toccato: non misurabile se fosse stato più vicino"}
        mfe_price_max = max([analisi["per_timeframe"][tf]["mfe_price"] for tf in TIMEFRAME
                             if isinstance(analisi["per_timeframe"][tf]["mfe_price"], (int, float))] or [0])
        if mfe_valid and mfe_r >= 1.0 and tp and mfe_price_max > abs(tp - ingresso):
            base["tp_piu_lontano"] = {
                "proposta": "target a %s" % arrotonda_price(ingresso + segno * mfe_price_max, digits),
                "distanza_da_entry_price": round(mfe_price_max, 5),
                "motivo": "escursione favorevole massima misurata %sR, oltre il target attuale" % mfe_r,
            }
        elif sint["tp_prima_chiusura"]:
            base["tp_piu_lontano"] = {"proposta": NON_DISP,
                                      "motivo": "dopo il tocco del target la serie si ferma: prosecuzione non misurabile"}
        else:
            base["tp_piu_lontano"] = {"proposta": "non applicabile",
                                      "motivo": "MFE misurata non superiore al target attuale"}

        if base["stop_piu_largo"]["proposta"] != "non applicabile":
            prova_sl = num(base["stop_piu_largo"]["proposta"].split()[-1])
            if isinstance(prova_sl, float):
                base["rr_dopo_costi_proposto"] = rr_dopo_costi(ingresso, prova_sl, tp, lato, costo_price)

    sessione = (pos.get("extra") or {}).get("sessione_apertura")
    if sessione:
        righe = [t for t in stats["_righe"] if str(t.get("sessione_apertura")) == str(sessione)]
        if righe:
            pnl = [num(t.get("pnl_netto_eur")) for t in righe]
            pnl = [p for p in pnl if p is not None]
            base["sessione"] = {
                "nome": sessione,
                "dati_misurati": {"trade_nel_campione": len(righe),
                                  "win_rate_pct": round(100.0 * sum(1 for p in pnl if p > 0) / len(pnl), 2) if pnl else NON_DISP,
                                  "pnl_netto_medio_eur": round(statistics.median(pnl), 2) if pnl else NON_DISP},
                "nota": "statistica descrittiva del campione dichiarato, non raccomandazione",
            }
    base["confronto_chiusura_anticipata"] = [
        "ChoCH avverso mentre la posizione era aperta: %s" % (sint["choch_avverso"] or "nessuno"),
        "MAE massima fino alla chiusura: %sR" % mae_r,
        "MAE massima includendo le barre dopo la chiusura (solo informativa): %sR" % sint["mae_r_massimo"],
        "stop già a break-even: %s" % be,
        "target toccato prima della chiusura: %s" % sint["tp_prima_chiusura"],
        "esito: confronto descrittivo; la decisione resta del proprietario, nessun ordine inviato",
    ]
    return base


# Alias di guardia usati nelle proposte (definiti per chiarezza, non importati).
def lato_valido(lato):
    return lato in ("BUY", "SELL")


def valore_valido(valore):
    v = num(valore)
    return v is not None and v > 0


# ---------------------------------------------------------------------------
# esito reale e lezione
# ---------------------------------------------------------------------------

def esito_e_lezione(pos, analisi, stats):
    extra = pos.get("extra") or {}
    chiusa = pos.get("stato") == "CHIUSA"
    sint = analisi["sintesi"]
    lezione = []
    if chiusa:
        durata_minuti = extra.get("durata_minuti")
        if durata_minuti in (None, "", NON_DISP):
            durata_sec = num(pos.get("durata_secondi"), positivo=True)
            if durata_sec is not None:
                durata_minuti = round(durata_sec / 60.0, 2)
        r_realizzato = (extra.get("uscita2") or {}).get("r_realizzato")
        if r_realizzato in (None, "", NON_DISP):
            r_realizzato = extra.get("rr_realizzato")
        if r_realizzato in (None, "", NON_DISP):
            pnl = num(pos.get("pnl_netto_eur"))
            rischio = num(extra.get("rischio_euro"), positivo=True) or num(pos.get("rischio_euro"), positivo=True)
            if pnl is not None and rischio:
                r_realizzato = round(pnl / rischio, 4)
        motivo_broker = pos.get("esito_broker")
        # se il broker e' generico ("CHIUSO") ma abbiamo un motivo specifico, usa quello
        if str(motivo_broker).upper() in ("CHIUSO", "CLOSED", "DONE", NON_DISP.upper()):
            for candidato in (pos.get("perche_chiusa"), extra.get("motivo_esito")):
                if candidato not in (None, "", NON_DISP):
                    motivo_broker = candidato
                    break
        stop_toccato = pos.get("stop_toccato") if pos.get("stop_toccato") is not None else extra.get("stop_toccato")
        target_toccato = pos.get("target_toccato") if pos.get("target_toccato") is not None else extra.get("target_toccato")
        esito = {
            "stato": "CHIUSA",
            "uscita": pos.get("uscita"),
            "pnl_netto_eur": pos.get("pnl_netto_eur"),
            "motivo_broker": motivo_broker,
            "motivo_chiusura": pos.get("perche_chiusa") or extra.get("motivo_esito") or motivo_broker,
            "esito_dichiarato": extra.get("esito"),
            "rr_affidabilita": extra.get("rr_affidabilita") or ("calcolato da P/L e rischio dichiarato" if r_realizzato not in (None, "", NON_DISP) and extra.get("rr_affidabilita") in (None, "", NON_DISP) else NON_DISP),
            "durata_minuti": durata_minuti,
            "r_realizzato": r_realizzato,
            "stop_toccato": stop_toccato,
            "target_toccato": target_toccato,
            "classifica_validazione": extra.get("classifica_validazione"),
            "ragioni": extra.get("ragioni"),
        }
        if str(motivo_broker) == "SL" or stop_toccato is True:
            lezione.append("chiusura a SL: il livello registro %s e' stato toccato" %
                           (n(pos.get("sl"), int(num(pos.get("digits")) or 2))))
        if str(motivo_broker) == "TP" or target_toccato is True:
            lezione.append("chiusura a TP: il target %s e' stato raggiunto" %
                           (n(pos.get("tp"), int(num(pos.get("digits")) or 2))))
        if stop_toccato is False and target_toccato is False and pos.get("perche_chiusa"):
            lezione.append("chiusura manuale/broker: %s" % pos.get("perche_chiusa"))
        if sint["choch_avverso"]:
            lezione.append("rottura di struttura avversa misurata su %s" % ", ".join(sint["choch_avverso"]))
        if isinstance(sint["mae_r_prima_chiusura_massimo"], (int, float)):
            lezione.append("MAE massima %sR prima della chiusura" % sint["mae_r_prima_chiusura_massimo"])
        if extra.get("nota"):
            lezione.append("nota dello studio esiti: %s" % extra["nota"])
        if (extra.get("uscita2") or {}).get("esito_be") not in (None, NON_DISP):
            lezione.append("esito se stop a BE (dichiarato): %s" % (extra["uscita2"].get("esito_be")))
        best = stats.get("regola_migliore_dichiarata") or {}
        if isinstance(best, dict) and best.get("id"):
            lezione.append("regola con miglior media dichiarata in uscita2: %s (%s) - %.2f EUR medi, win rate %s%%" %
                           (best.get("id"), best.get("condizione"), num(best.get("pl_netto_medio_eur")) or 0.0,
                            best.get("win_rate_pct")))
        if not lezione:
            lezione.append(NON_DISP + ": nessuna evidenza misurata per una lezione")
    else:
        esito = {
            "stato": "APERTA",
            "pnl_non_realizzato_eur": pos.get("pnl_netto_eur"),
            "prezzo_corrente": pos.get("prezzo_corrente"),
            "motivo_broker": NON_DISP,
        }
        lezione.append("posizione ancora aperta: esito reale non disponibile, solo P/L non realizzato")
        if sint["validazione_globale"] != NON_DISP:
            lezione.append("validazione strutturale al momento dello snapshot: %s" % sint["validazione_globale"])
    return esito, lezione


# ---------------------------------------------------------------------------
# costruzione_record e report
# ---------------------------------------------------------------------------

def _numero_da_testo_sl(testo):
    """Estrae un numero dopo 'SL spostato a ...' / 'spostato ... a ...' (formato journal reale)."""
    if not isinstance(testo, str) or not testo:
        return None
    m = re.search(r"SL\s+spostato\s+a\s+(-?\d+(?:[.,]\d+)?)", testo, re.IGNORECASE)
    if not m:
        m = re.search(r"spostato\s+(?:allo\s+sl\s+del\s+gruppo\s*)?(?:a|\()\s*(-?\d+(?:[.,]\d+)?)", testo, re.IGNORECASE)
    if not m:
        return None
    try:
        return float(m.group(1).replace(",", "."))
    except Exception:
        return None


def estrai_spostamenti_da_eventi_controllo(eventi, ticket):
    """Estrae storico SL/BE/trailing per ticket dai journal di controllo_posizioni.
    Puro (no I/O). Registra solo eventi che portano un movimento SL dichiarato.
    Formati supportati (compatibilità flusso reale):
    - nuovo: `prima.sl`/`dopo.sl` numerici espliciti (journal live corrente);
    - reale storico: esito `HTTP 200: SL spostato a <prezzo>` (journal senza prima/dopo).
    Deduplica per chiave evento."""
    out = {"sl_spostamenti": [], "be_spostamenti": [], "trailing_spostamenti": []}
    if not isinstance(eventi, list):
        return out
    azioni_be = {"break_even"}
    azioni_trailing = {"trailing_stop"}
    azioni_sl = {"sl_allineato", "break_even", "trailing_stop", "stop_profit"}
    for ev in eventi:
        if not isinstance(ev, dict) or ev.get("ticket") != ticket:
            continue
        azione = str(ev.get("azione") or "")
        if azione not in azioni_sl:
            continue
        prima = ev.get("prima") if isinstance(ev.get("prima"), dict) else {}
        dopo = ev.get("dopo") if isinstance(ev.get("dopo"), dict) else {}
        sl_prima = prima.get("sl") if isinstance(prima.get("sl"), (int, float)) else None
        sl_dopo = dopo.get("sl") if isinstance(dopo.get("sl"), (int, float)) else None
        esito = ev.get("esito")
        # Fallback formato reale: movimento confermato da HTTP 200 + numero SL nel testo.
        if sl_dopo is None:
            esito_s = str(esito or "")
            if esito_s.startswith("HTTP 200"):
                sl_dopo = _numero_da_testo_sl(esito_s)
                if sl_dopo is None:
                    sl_dopo = _numero_da_testo_sl(str(ev.get("motivo") or ""))
        if not isinstance(sl_dopo, (int, float)):
            continue
        if sl_prima is not None and sl_prima == sl_dopo:
            continue
        voce = {
            "at": ev.get("at"),
            "azione": azione,
            "sl_prima": sl_prima,
            "sl_dopo": sl_dopo,
            "motivo": ev.get("motivo"),
            "esito": ev.get("esito"),
        }
        if ev.get("chiave"):
            voce["chiave"] = ev.get("chiave")
        out["sl_spostamenti"].append(voce)
        if azione in azioni_be:
            out["be_spostamenti"].append(dict(voce))
        if azione in azioni_trailing:
            out["trailing_spostamenti"].append(dict(voce))
    for k in ("sl_spostamenti", "be_spostamenti", "trailing_spostamenti"):
        viste = set()
        dedup = []
        for v in out[k]:
            ck = v.get("chiave") or (v.get("at"), v.get("azione"), v.get("sl_dopo"), v.get("sl_prima"))
            if ck in viste:
                continue
            viste.add(ck)
            dedup.append(v)
        out[k] = dedup
    return out


def carica_spostamenti_sl_da_controllo(ticket, risultati_dir=None):
    """Carica spostamenti SL/BE/trailing per ticket dai journal controllo_posizioni_*.
    Fail-safe: file assenti/illeggibili => liste vuote, mai eccezione."""
    base = risultati_dir or RISULTATI
    out = {"sl_spostamenti": [], "be_spostamenti": [], "trailing_spostamenti": []}
    try:
        nomi = sorted(n for n in os.listdir(base)
                      if n.startswith("controllo_posizioni_eventi_") and n.endswith(".json"))
    except Exception:
        return out
    eventi = []
    for nome in nomi:
        obj, _, _, stato = carica_json_file(os.path.join(base, nome))
        if stato != "ok" or not isinstance(obj, list):
            continue
        eventi.extend(obj)
    estratti = estrai_spostamenti_da_eventi_controllo(eventi, ticket)
    for k in out:
        out[k] = estratti.get(k, [])
    return out


def costruisci_record(pos, sorgenti, stats):
    formazione, dettaglio, fonte = attribuisci_strategia(pos, sorgenti)
    sessione, sessione_fonte = sessione_da_utc(
        pos.get("apertura_ts"), dettaglio.get("sessione"), (pos.get("extra") or {}).get("sessione_apertura"))
    pos_eff = dict(pos)
    pos_eff["extra"] = dict(pos.get("extra") or {})
    pos_eff["extra"]["sessione_apertura"] = sessione
    analisi = analisi_post_apertura(pos_eff, sorgenti)
    costo = costo_round_trip(pos_eff, sorgenti)
    proposte = proposte_miglioramento(pos_eff, analisi, stats, formazione, costo)
    esito, lezione = esito_e_lezione(pos_eff, analisi, stats)
    concetti = concetti_da_formazione(formazione) if formazione != NON_DISP else \
        [NON_DISP + ": strategia non attribuita"]
    confidenza = NON_DISP
    if isinstance(dettaglio, dict):
        confidenza = dettaglio.get("confidenza") or dettaglio.get("confidenza_etichetta") or NON_DISP
    if confidenza == NON_DISP and isinstance(formazione, dict):
        confidenza = formazione.get("confidenza") or NON_DISP
    motivo_chiusura = NON_DISP
    if isinstance(esito, dict):
        motivo_chiusura = (
            esito.get("motivo_chiusura")
            or esito.get("motivo")
            or esito.get("motivo_broker")
            or esito.get("esito")
            or NON_DISP
        )
    elif isinstance(esito, str):
        motivo_chiusura = esito
    # fallback campi grezzi della posizione (registro/storico): non inventa, usa solo valori presenti
    if motivo_chiusura == NON_DISP:
        for candidato in (
            pos.get("esito_broker"),
            pos.get("perche_chiusa"),
            (pos.get("extra") or {}).get("motivo_esito"),
            (pos.get("extra") or {}).get("motivo_broker"),
        ):
            if candidato not in (None, "", NON_DISP):
                motivo_chiusura = candidato
                break
    motivo_chiusura_normalizzato = _normalizza_motivo_chiusura(motivo_chiusura)
    # evidenza da esito strutturato quando il testo e' assente/ambiguo
    if not motivo_chiusura_normalizzato and isinstance(esito, dict):
        if esito.get("sl_toccato") is True or esito.get("stop_toccato") is True:
            motivo_chiusura_normalizzato = "SL"
        elif esito.get("tp_toccato") is True or esito.get("target_toccato") is True:
            motivo_chiusura_normalizzato = "TP"
        elif str(esito.get("motivo_broker") or "").upper() == "SL":
            motivo_chiusura_normalizzato = "SL"
        elif str(esito.get("motivo_broker") or "").upper() == "TP":
            motivo_chiusura_normalizzato = "TP"
    # fallback finale dal broker/registro grezzo
    if not motivo_chiusura_normalizzato:
        for candidato in (
            pos.get("esito_broker"),
            pos.get("perche_chiusa"),
            (pos.get("extra") or {}).get("motivo_esito"),
        ):
            motivo_chiusura_normalizzato = _normalizza_motivo_chiusura(candidato)
            if motivo_chiusura_normalizzato:
                if motivo_chiusura == NON_DISP:
                    motivo_chiusura = candidato
                break
    r_multiple = NON_DISP
    if isinstance(esito, dict):
        for _k in ("r_multiple", "R", "rr_realizzato", "r_realizzato"):
            _v = esito.get(_k)
            if _v is not None and _v != NON_DISP:
                r_multiple = _v
                break
        if r_multiple == NON_DISP:
            # ultimo fallback: valore esplicito ma nullo/non presente -> resta NON_DISP
            pass
    # normalizzazione esplicita (0.B / Cap.3.15-16): alias e campi sempre presenti
    tecnica = NON_DISP
    if isinstance(dettaglio, dict):
        tecnica = dettaglio.get("tecnica") or dettaglio.get("tipo") or dettaglio.get("setup") or NON_DISP
    if tecnica == NON_DISP and isinstance(formazione, str) and formazione != NON_DISP:
        tecnica = formazione
    esito_norm = NON_DISP
    esito_provvisorio = NON_DISP
    stato_pos = str(pos.get("stato") or "").upper().strip()
    posizione_aperta = stato_pos in ("APERTA", "OPEN", "APERTO")
    if isinstance(esito, dict):
        esito_norm = esito.get("esito") or esito.get("risultato") or esito.get("outcome") or NON_DISP
        if esito_norm == NON_DISP:
            pnl = pos.get("pnl_netto_eur")
            if pnl is None:
                # Posizione aperta senza P/L: nessun esito, solo stato aperto dichiarato.
                esito_norm = NON_DISP if posizione_aperta else NON_DISP
                if posizione_aperta:
                    esito_provvisorio = "OPEN"
            else:
                try:
                    pnl_f = float(pnl)
                    calcolato = "WIN" if pnl_f > 0 else ("LOSS" if pnl_f < 0 else "BE")
                    if posizione_aperta:
                        # Guardia (MSG-0020, 8 dic 2026): una posizione APERTA non ha esito.
                        # Il P/L è non realizzato: separato, mai conteggiato come WIN/LOSS.
                        esito_norm = NON_DISP
                        esito_provvisorio = calcolato
                    else:
                        esito_norm = calcolato
                except Exception:
                    esito_norm = NON_DISP
        elif posizione_aperta and str(esito_norm).upper().strip() in ("WIN", "LOSS", "BE"):
            # Anche se la fonte dichiara WIN/LOSS, una riga APERTA non può averlo.
            esito_provvisorio = str(esito_norm).upper().strip()
            esito_norm = NON_DISP
    elif isinstance(esito, str) and esito:
        if posizione_aperta and str(esito).upper().strip() in ("WIN", "LOSS", "BE"):
            esito_provvisorio = str(esito).upper().strip()
            esito_norm = NON_DISP
        else:
            esito_norm = esito
    rr_realizzato = r_multiple
    storico_sl = pos.get("sl_spostamenti") if isinstance(pos.get("sl_spostamenti"), list) else []
    storico_be = pos.get("be_spostamenti") if isinstance(pos.get("be_spostamenti"), list) else []
    storico_trailing = pos.get("trailing_spostamenti") if isinstance(pos.get("trailing_spostamenti"), list) else []
    # Collegamento Cap 0.B / punto 13: se il record trade non porta già lo storico,
    # arricchisci dai journal controllo_posizioni (sorgente esplicita o dir esplicita).
    if not (storico_sl or storico_be or storico_trailing):
        eventi_ctrl = sorgenti.get("controllo_posizioni_eventi") if isinstance(sorgenti, dict) else None
        risultati_ctrl = sorgenti.get("controllo_posizioni_risultati_dir") if isinstance(sorgenti, dict) else None
        estratti = None
        if isinstance(eventi_ctrl, list):
            estratti = estrai_spostamenti_da_eventi_controllo(eventi_ctrl, pos.get("ticket"))
        elif isinstance(risultati_ctrl, str) and risultati_ctrl:
            estratti = carica_spostamenti_sl_da_controllo(pos.get("ticket"), risultati_ctrl)
        if isinstance(estratti, dict):
            storico_sl = estratti.get("sl_spostamenti", []) or storico_sl
            storico_be = estratti.get("be_spostamenti", []) or storico_be
            storico_trailing = estratti.get("trailing_spostamenti", []) or storico_trailing
    durata_minuti = None
    if isinstance(esito, dict):
        durata_minuti = esito.get("durata_minuti")
    if durata_minuti in (None, "", NON_DISP):
        ds = num(pos.get("durata_secondi"), positivo=True)
        if ds is not None:
            durata_minuti = round(ds / 60.0, 2)
    stop_toccato = pos.get("stop_toccato") if pos.get("stop_toccato") is not None else (esito.get("stop_toccato") if isinstance(esito, dict) else None)
    target_toccato = pos.get("target_toccato") if pos.get("target_toccato") is not None else (esito.get("target_toccato") if isinstance(esito, dict) else None)
    pnl_val = pos.get("pnl_netto_eur")
    record = {
        "ticket": pos.get("ticket"),
        "asset": pos.get("asset"),
        "direzione": pos.get("lato"),
        "lotti": pos.get("lotti"),
        "entry": pos.get("ingresso"),
        "sl": pos.get("sl"),
        "tp": pos.get("tp"),
        "prezzo_chiusura": pos.get("uscita"),
        "pnl_eur": pnl_val,
        "pnl_netto_eur": pnl_val,
        "pnl_non_realizzato_eur": (pnl_val if posizione_aperta else NON_DISP),
        "r_multiple": r_multiple,
        "r": r_multiple,
        "rr_realizzato": rr_realizzato,
        "stato": pos.get("stato"),
        "esito": esito_norm,
        "esito_provvisorio_non_chiuso": (esito_provvisorio if posizione_aperta else NON_DISP),
        "apertura_utc": pos.get("apertura_utc"),
        "chiusura_utc": pos.get("chiusura_utc"),
        "orario_apertura_utc": pos.get("apertura_utc"),
        "orario": pos.get("apertura_utc"),
        "durata_minuti": durata_minuti,
        "sessione": sessione,
        "confidenza": confidenza,
        "tecnica": tecnica,
        "candela_apertura": pos.get("candela_apertura") or NON_DISP,
        "motivo_apertura": motivo_apertura(pos_eff, formazione, dettaglio, fonte),
        "motivo_chiusura": motivo_chiusura,
        "motivo_chiusura_normalizzato": motivo_chiusura_normalizzato or NON_DISP,
        "stop_toccato": stop_toccato,
        "target_toccato": target_toccato,
        "sl_spostamenti": storico_sl,
        "be_spostamenti": storico_be,
        "trailing_spostamenti": storico_trailing,
        "storico_sl_be_trailing_disponibile": bool(storico_sl or storico_be or storico_trailing),
        "strategia": {"nome_formazione": formazione, "fonte_attribuzione": fonte,
                      "tecnica": tecnica,
                      "dettaglio": dettaglio, "affidabilita": ("coerente con prezzi" if formazione != NON_DISP
                                                              else NON_DISP)},
        "perche_aperta": {"motivazione": motivo_apertura(pos_eff, formazione, dettaglio, fonte),
                          "concetti_ict_strutture": concetti,
                          "sessione": sessione, "sessione_fonte": sessione_fonte},
        "analisi_post_apertura": analisi,
        "proposte_miglioramento": proposte,
        "esito_reale": esito,
        "lezione_appresa": lezione,
        "fonte_posizione": pos.get("fonte"),
    }
    return record


# ---------------------------------------------------------------------------
# Studio No-Wick: tre TP vincenti contro sei doppioni perdenti + controcampione
# ---------------------------------------------------------------------------

# SL/TP dei tre vincenti e SL dei sei perdenti sono dati MISURATI DAL PROPRIETARIO
# nel prompt di aggiornamento. Entry, uscita, lotti, P/L e orari sono riletti da
# GET /account_history; le candele da GET /history. Le inodeità sono verificate
# sulle candele dove possibile e dichiarate altrimenti.
NW_VINCENTI_SLTP = {
    152982204958: {"sl": 3660.40, "tp": 3671.47},
    152982205102: {"sl": 3660.69, "tp": 3670.78},
    152982205595: {"sl": 3660.41, "tp": 3671.45},
}
NW_PERDENTI_TICKET = (152982106003, 152982106429, 152982109706,
                      152982132691, 152982132768, 152982133286)
NW_SL_PERDENTI = 3669.87
NW_CONTROCAMPIONE = (152982244271, 152982261372)


def barra_pre_entry(lista, apertura, tf):
    """Ultima barra completata prima dell'ingresso + posizione del prezzo nel range."""
    pre = [c for c in lista if num(c.get("time")) is not None and num(c.get("time")) < apertura]
    if not pre:
        return NON_DISP
    b = pre[-1]
    h, l = num(b.get("high")), num(b.get("low"))
    o, cl = num(b.get("open")), num(b.get("close"))
    return {
        "tf": tf, "utc": iso_utc(num(b.get("time"))),
        "open": o, "high": h, "low": l, "close": cl,
        "body_price": (round(abs(cl - o), 4) if None not in (o, cl) else NON_DISP),
        "upper_wick_price": (round(h - max(o, cl), 4) if None not in (o, cl, h) else NON_DISP),
        "lower_wick_price": (round(min(o, cl) - l, 4) if None not in (o, cl, l) else NON_DISP),
        "tick_volume": b.get("tick_volume"),
    }


def posizione_nel_range(pre_barra, ingresso):
    if not isinstance(pre_barra, dict) or None in (pre_barra.get("high"), pre_barra.get("low")):
        return NON_DISP
    ampiezza = pre_barra["high"] - pre_barra["low"]
    if ampiezza <= 0 or ingresso is None:
        return NON_DISP
    return round((ingresso - pre_barra["low"]) / ampiezza, 3)


def metriche_no_wick(entry, uscita, volume, profitto, apertura_ts, chiusura_ts,
                     lato, sl, tp, sorgenti):
    """Tutti i numeri sono calcolati, non ricopiati dal prompt."""
    ingresso, uscita = num(entry), num(uscita)
    volume, profitto = num(volume), num(profitto)
    dist_sl = abs(ingresso - sl) if (ingresso is not None and sl) else None
    dist_tp = abs(tp - ingresso) if (ingresso is not None and tp) else None
    rr_nom = (round(dist_tp / dist_sl, 3) if dist_sl and dist_tp and dist_sl > 0 else NON_DISP)
    segno = 1 if lato == "BUY" else -1
    delta = (uscita - ingresso) * segno if (ingresso is not None and uscita is not None) else None
    valore = (profitto / delta) if (profitto is not None and delta not in (None, 0)) else None
    if valore is not None and valore <= 0:
        valore = None
    costo = costo_round_trip({"asset": "XAUUSD", "lotti": volume, "valore_unita_eur": valore}, sorgenti)
    rr_costi = rr_dopo_costi(ingresso, sl, tp, lato, num(costo.get("costo_price"))) if tp else NON_DISP
    durata = (chiusura_ts - apertura_ts) / 60.0 if (apertura_ts and chiusura_ts) else None

    pos_sint = {"asset": "XAUUSD", "lato": lato, "ingresso": ingresso, "sl": sl, "tp": tp,
                "apertura_ts": apertura_ts, "chiusura_ts": chiusura_ts, "digits": 2}
    blocco = {"candele": {"XAUUSD": sorgenti["candele"].get("XAUUSD", {})}}
    analisi = analisi_post_apertura(pos_sint, blocco)

    tf_dati = {}
    m15_pre = barra_pre_entry(sorgenti["candele"].get("XAUUSD", {}).get("M15", {}).get("candele", []),
                              apertura_ts, "M15")
    m5_pre = barra_pre_entry(sorgenti["candele"].get("XAUUSD", {}).get("M5", {}).get("candele", []),
                             apertura_ts, "M5")
    for tf in TIMEFRAME:
        d = analisi["per_timeframe"][tf]
        tf_dati[tf] = {
            "barre_usate": d["barre_usate"],
            "liquidita_toccata": d["liquidita_toccata"],
            "ombre_spike": d["ombre_spike"],
            "ombre_totali": d["ombre_totali"],
            "rottura_struttura": d["rottura_struttura"],
            "mfe_price": d["mfe_price"], "mae_price": d["mae_price"],
            "mfe_r": d["mfe_r"], "mae_r": d["mae_r"],
            "tp_prima_chiusura": d["tp_prima_chiusura"], "sl_prima_chiusura": d["sl_prima_chiusura"],
            "validazione": d["validazione"],
        }
    m1 = tf_dati["M1"]
    min_after = m1["mae_price"] if lato == "BUY" else m1["mfe_price"]
    max_after = m1["mfe_price"] if lato == "BUY" else m1["mae_price"]

    return {
        "distanza_entry_sl_price": round(dist_sl, 4) if dist_sl is not None else NON_DISP,
        "distanza_entry_tp_price": round(dist_tp, 4) if dist_tp is not None else NON_DISP,
        "rr_nominale": rr_nom,
        "rr_dopo_costi": rr_costi,
        "rischio_eur": (round(dist_sl * valore, 2) if (dist_sl and valore) else NON_DISP),
        "rischio_eur_per_lotto": (round(dist_sl * valore / volume, 2)
                                  if (dist_sl and valore and volume) else NON_DISP),
        "margine_eur_per_lotto": (round(profitto / volume, 2) if (profitto is not None and volume) else NON_DISP),
        "valore_eur_per_1_price": (round(valore, 3) if valore else NON_DISP),
        "costo_round_trip": costo,
        "permaneza_minuti": round(durata, 2) if durata is not None else NON_DISP,
        "apertura_utc": iso_utc(apertura_ts), "chiusura_utc": iso_utc(chiusura_ts) if chiusura_ts else NON_DISP,
        "ingresso": ingresso, "uscita": uscita, "sl": sl, "tp": tp or NON_DISP,
        "lotti": volume, "pnl_eur": profitto, "direzione": lato,
        "m15_ultima_barra_prima_entry": m15_pre,
        "m5_ultima_barra_prima_entry": m5_pre,
        "posizione_ingresso_nel_range_m15": posizione_nel_range(m15_pre, ingresso),
        "minimo_o_massimo_dopo_entry_m1": {"min_low": min_after, "max_high": max_after},
        "candele": tf_dati,
        "validazione_globale": analisi["sintesi"]["validazione_globale"],
    }


def studio_no_wick(sorgenti):
    chiusi = {}
    for r in (sorgenti.get("account_history") or []):
        if isinstance(r, dict) and r.get("positionId") is not None:
            chiusi[int(r["positionId"])] = r

    vincitori = []
    for ticket, sltp in sorted(NW_VINCENTI_SLTP.items()):
        r = chiusi.get(ticket)
        if not r:
            vincitori.append({"ticket": ticket, "stato": NON_DISP + ": ticket assente da /account_history"})
            continue
        m = metriche_no_wick(r.get("priceOpen"), r.get("priceClose"), r.get("volume"), r.get("profit"),
                             num(r.get("timeOpen")), num(r.get("timeClose")), "BUY",
                             sltp["sl"], sltp["tp"], sorgenti)
        m["ticket"] = ticket
        m["fonte"] = "/account_history per prezzi/P.L.; SL/TP misurati dal proprietario, verificati sulle candele"
        vincitori.append(m)

    perdenti = []
    for ticket in NW_PERDENTI_TICKET:
        r = chiusi.get(ticket)
        if not r:
            perdenti.append({"ticket": ticket, "stato": NON_DISP + ": ticket assente da /account_history"})
            continue
        m = metriche_no_wick(r.get("priceOpen"), r.get("priceClose"), r.get("volume"), r.get("profit"),
                             num(r.get("timeOpen")), num(r.get("timeClose")), "BUY",
                             NW_SL_PERDENTI, None, sorgenti)
        m["ticket"] = ticket
        m["sl_fonte"] = "SL comune 3669.87 = prezzo di chiusura registrato, misurato dal proprietario"
        perdenti.append(m)

    controcampione = []
    for p in sorgenti["posizioni_raw"]:
        if int(p.get("ticket") or 0) not in NW_CONTROCAMPIONE:
            continue
        ingresso = num(p.get("price_open"), positivo=True)
        m = metriche_no_wick(ingresso, num(p.get("price_current"), positivo=True), p.get("volume"),
                             (num(p.get("profit")) or 0.0) + (num(p.get("swap")) or 0.0),
                             num(p.get("time")), None, "SELL",
                             num(p.get("sl"), positivo=True), num(p.get("tp"), positivo=True), sorgenti)
        m["ticket"] = p.get("ticket")
        m["pnl_eur"] = num(p.get("profit"))
        m["stato"] = "APERTA (controcampione)"
        m["fonte"] = "GET /positions (sola lettura)"
        controcampione.append(m)

    def media_valori(righe, campo):
        v = [num(r.get(campo)) for r in righe]
        v = [x for x in v if x is not None]
        return round(statistics.mean(v), 3) if v else NON_DISP

    win_ok = [x for x in vincitori if "ingresso" in x]
    lose_ok = [x for x in perdenti if "ingresso" in x]
    entry_win, entry_lose = media_valori(win_ok, "ingresso"), media_valori(lose_ok, "ingresso")
    diff_entry = (round(entry_lose - entry_win, 3)
                  if isinstance(entry_win, (int, float)) and isinstance(entry_lose, (int, float)) else NON_DISP)
    residui = []
    for x in win_ok:
        mae_m1, dist_sl = num(x["candele"]["M1"]["mae_price"]), num(x["distanza_entry_sl_price"])
        if mae_m1 is not None and dist_sl is not None:
            residui.append(round(dist_sl - mae_m1, 2))
    pl_win = round(sum(num(x.get("pnl_eur")) or 0 for x in win_ok), 2)
    pl_lose = round(sum(num(x.get("pnl_eur")) or 0 for x in lose_ok), 2)
    mae_win = max([num(x["candele"]["M1"]["mae_price"]) for x in win_ok
                   if isinstance(x["candele"]["M1"]["mae_price"], (int, float))] or [0])

    confronto = {
        "n_vincitori": len(win_ok), "n_perdenti": len(lose_ok),
        "entry_media_vincitori": entry_win, "entry_media_perdenti": entry_lose,
        "differenza_entry_media_price": diff_entry,
        "pl_totale_vincitori_eur": pl_win, "pl_totale_perdenti_eur": pl_lose,
        "differenza_pl_totale_eur": round(pl_win - pl_lose, 2),
        "posizione_media_range_m15_vincitori": media_valori(win_ok, "posizione_ingresso_nel_range_m15"),
        "posizione_media_range_m15_perdenti": media_valori(lose_ok, "posizione_ingresso_nel_range_m15"),
        "distanza_sl_media_vincitori": media_valori(win_ok, "distanza_entry_sl_price"),
        "rr_dopo_costi_minimo_vincitori": (min([num(x["rr_dopo_costi"]) for x in win_ok
                                                if isinstance(x["rr_dopo_costi"], (int, float))] or [NON_DISP])
                                           if any(isinstance(x["rr_dopo_costi"], (int, float)) for x in win_ok)
                                           else NON_DISP),
        "permaneza_media_vincitori_min": media_valori(win_ok, "permaneza_minuti"),
        "permaneza_media_perdenti_min": media_valori(lose_ok, "permaneza_minuti"),
        "mae_massima_vincitori_price": mae_win,
        "osservazioni_misurate": [
            "I tre vincenti sono entrati fra %s e %s (media %s); i sei perdenti fra %s e %s (media %s): "
            "differenza media %s USD più in basso per i vincenti." %
            (min([x["ingresso"] for x in win_ok], default=NON_DISP),
             max([x["ingresso"] for x in win_ok], default=NON_DISP), entry_win,
             min([x["ingresso"] for x in lose_ok], default=NON_DISP),
             max([x["ingresso"] for x in lose_ok], default=NON_DISP), entry_lose,
             diff_entry) if (win_ok and lose_ok) else NON_DISP,
            "Ultima barra M15 prima degli ingressi perdenti: %s" %
            json.dumps(lose_ok[0]["m15_ultima_barra_prima_entry"], ensure_ascii=False)[:400] if lose_ok else NON_DISP,
            "Dopo gli ingressi vincenti l'escursione avversa massima misurata su M1 e' %s USD "
            "(non un prezzo assoluto); la distanza residua dallo stop e' %s-%s USD: gli stop non sono "
            "stati toccati prima dei TP." %
            (mae_win, min(residui) if residui else NON_DISP,
             max(residui) if residui else NON_DISP) if win_ok else NON_DISP,
            "I sei perdenti avevano SL comune %s e sono stati chiusi tutti alle %s: tempo medio %s minuti." %
            (NW_SL_PERDENTI, (lose_ok[0]["chiusura_utc"] if lose_ok else NON_DISP),
             media_valori(lose_ok, "permaneza_minuti")),
            "Correlazioni misurate su 9 trade: non dimostrano causalità e non sostituiscono una validazione fuori campione.",
        ],
        "distanza_residua_da_sl_minima_price": min(residui) if residui else NON_DISP,
        "distanza_residua_da_sl_massima_price": max(residui) if residui else NON_DISP,
    }

    proposte = {
        "fascia_di_prezzo_preferita": {
            "regola": "BUY XAUUSD solo con ingresso non più alto della fascia misurata dei tre TP "
                      "e nella parte bassa dell'ultima barra M15 disponibile prima dell'ingresso",
            "fascia_misurata_price": "%s - %s" % (min([x["ingresso"] for x in win_ok], default=NON_DISP),
                                                  max([x["ingresso"] for x in win_ok], default=NON_DISP)),
            "posizione_media_range_m15_vincitori": confronto["posizione_media_range_m15_vincitori"],
            "posizione_media_range_m15_perdenti": confronto["posizione_media_range_m15_perdenti"],
            "soglia_consigliata": "posizione nel range M15 non superiore a %s (media misurata dei vincenti, "
                                  "quarto inferiore); i perdenti erano a %s (oltre la metà)" %
            (confronto["posizione_media_range_m15_vincitori"], confronto["posizione_media_range_m15_perdenti"]),
        },
        "distanza_stop_consigliata": {
            "regola": "distanza stop ≥ max(MAE massima misurata prima del TP + 0,50 USD, distanza media dei vincenti)",
            "mae_massima_vincitori_price": mae_win,
            "distanza_media_stop_vincitori_price": confronto["distanza_sl_media_vincitori"],
            "valore_consigliato_price": round(max(mae_win + 0.5,
                                                  num(confronto["distanza_sl_media_vincitori"]) or 0), 2),
        },
        "rr_target": {
            "rr_nominale_vincitori": [x["rr_nominale"] for x in win_ok],
            "rr_dopo_costi_vincitori": [x["rr_dopo_costi"] for x in win_ok],
            "soglia_consigliata_dopo_costi": confronto["rr_dopo_costi_minimo_vincitori"],
            "nota": "soglia pari al peggiore dei tre vincenti, non una media ottimistica",
        },
        "regola_anti_doppioni": {
            "misurato": "%d ticket perdenti in %s minuti, ingressi fra %s e %s (ampiezza %s USD), SL comune %s" %
            (len(lose_ok),
             round((max([ts_iso(x["apertura_utc"]) or 0 for x in lose_ok], default=0) -
                    min([ts_iso(x["apertura_utc"]) or 0 for x in lose_ok], default=0)) / 60.0, 2),
             min([x["ingresso"] for x in lose_ok], default=NON_DISP),
             max([x["ingresso"] for x in lose_ok], default=NON_DISP),
             round((max([x["ingresso"] for x in lose_ok], default=0) -
                    min([x["ingresso"] for x in lose_ok], default=0)), 2), NW_SL_PERDENTI),
            "proposta": "al massimo un ingresso per asset/direzione in 15 minuti quando gli ingressi distano meno di 3 USD",
            "nota": "i tre vincenti erano anch'essi tre ticket in 12 secondi ma con ingressi entro 0,34 USD e in fascia bassa: "
                    "il numero di ticket da solo non spiega l'esito; il fix dell'app è in corso e NON è stato toccato",
        },
        "quando_non_aprire": [
            "Non aprire BUY se l'ultima barra M15 prima dell'ingresso ha ombra superiore maggiore del corpo "
            "e il prezzo è nella metà alta del range (misurato: upper wick %s > body %s; perdenti a posizione %s del range)." %
            ((lose_ok[0]["m15_ultima_barra_prima_entry"] or {}).get("upper_wick_price", NON_DISP)
             if lose_ok and isinstance(lose_ok[0]["m15_ultima_barra_prima_entry"], dict) else NON_DISP,
             ((lose_ok[0]["m15_ultima_barra_prima_entry"] or {}).get("body_price", NON_DISP)
              if lose_ok and isinstance(lose_ok[0]["m15_ultima_barra_prima_entry"], dict) else NON_DISP),
             confronto["posizione_media_range_m15_perdenti"]),
            "Non aprire SELL controcampione se l'ultima barra M15 è in discount e le M1 hanno appena fatto un nuovo minimo "
            "seguito da recupero: i SELL aperti a %s sono in perdita dopo che il massimo M1 è salito a %s." %
            (", ".join(str(x.get("ingresso")) for x in controcampione),
             max([num(x["candele"]["M1"]["mae_price"]) for x in controcampione
                  if isinstance(x["candele"]["M1"]["mae_price"], (int, float))] or [NON_DISP])),
        ],
    }

    vocabolario = [
        {"campo": "no_wick.vincitori[].distanza_entry_sl_price", "significato": "prezzo entry meno SL (XAUUSD, USD/oz)"},
        {"campo": "no_wick.vincitori[].distanza_entry_tp_price", "significato": "TP meno entry"},
        {"campo": "no_wick.vincitori[].rr_nominale", "significato": "distanza TP / distanza SL"},
        {"campo": "no_wick.vincitori[].rr_dopo_costi", "significato": "RR con 1 pip/lato e 1,50 EUR/lotto per lato"},
        {"campo": "no_wick.vincitori[].rischio_eur", "significato": "distanza SL × valore EUR di 1.00 di prezzo"},
        {"campo": "no_wick.vincitori[].margine_eur_per_lotto", "significato": "P/L diviso lotti"},
        {"campo": "no_wick.vincitori[].permaneza_minuti", "significato": "timeClose meno timeOpen in minuti"},
        {"campo": "no_wick.vincitori[].candele.M1|M5|M15", "significato": "liquidità, ombre/spike, rotture e MFE/MAE fino alla chiusura"},
        {"campo": "no_wick.vincitori[].posizione_ingresso_nel_range_m15", "significato": "0=minimo, 1=massimo dell'ultima barra M15 prima dell'ingresso; negativo = sotto il minimo"},
        {"campo": "no_wick.confronto.differenza_entry_media_price", "significato": "entry media perdenti meno entry media vincenti"},
        {"campo": "no_wick.confronto.differenza_pl_totale_eur", "significato": "P/L totale vincenti meno P/L totale perdenti"},
        {"campo": "no_wick.controcampione[]", "significato": "posizioni SELL aperte lette da /positions, con le stesse misure"},
        {"campo": "no_wick.proposte", "significato": "numeri calcolati dal campione; nessun ordine inviato"},
    ]

    limiti = [
        "Campione di 9 trade chiusi (3 vincenti + 6 doppioni) più 2 posizioni aperte: non è una validazione fuori campione.",
        "SL dei tre vincenti e dei sei perdenti e TP dei vincenti sono valori misurati dal proprietario; entry, uscita, lotti, P/L e orari vengono da GET /account_history.",
        "Il proprietario ha indicato chiusure dei vincenti alle 04:44Z e dei perdenti alle 03:40:15Z; GET /account_history restituisce rispettivamente 04:04:38-04:05:07Z e 03:26:55Z: si riportano i valori misurati sull'endpoint e si dichiara la discrepanza.",
        "Correlazioni su prezzo, range M15 e ombre sono misurate, ma non provano causalità.",
        "Nessun ordine, nessuna modifica di stop/target, nessuna chiusura: il fix anti-doppioni dell'app è in corso e non è stato toccato.",
    ]

    return {
        "titolo": "No-Wick — studio dei tre TP e confronto con i sei doppioni",
        "dichiarazione": ("Studio simultaneo su posizioni aperte e chiuse, in sola lettura. Ogni numero è "
                          "ricalcolato da /account_history, /positions e /history; nessun valore è inventato."),
        "campione": {"vincenti": len(win_ok), "perdenti": len(lose_ok), "controcampione_aperti": len(controcampione)},
        "vincitori": vincitori,
        "perdenti": perdenti,
        "confronto": confronto,
        "controcampione": controcampione,
        "proposte": proposte,
        "vocabolario_per_altri_agenti": vocabolario,
        "limiti": limiti,
    }


SCHEMA_CAMPI = {
    "schema": "identificativo del formato, non della versione dell'app",
    "no_wick": "studio dei tre TP e dei sei doppioni: metriche per ticket, confronto misurato, controcampione aperto e proposte numeriche",
    "snapshot": "firma SHA-256 di tutte le fonti, verifica demo, offset UTC dichiarati dal ponte, elenco fonti",
    "apprendimento": "statistiche descrittive su trade chiusi e regole dichiarate da uscita2/mercato1/mercato2",
    "posizioni[].strategia": "formazione attribuita da opportunità/registro con prezzi coerenti, altrimenti 'dato non disponibile'",
    "posizioni[].perche_aperta": "motivazione, concetti ICT, sessione e relativa fonte",
    "posizioni[].analisi_post_apertura.per_timeframe": "M1/M5/M15: liquidità, ombre/spike, rotture, MFE/MAE entro la chiusura (campi senza suffisso) e post-mortem (campi *_post_mortem), validazione, barre dopo la chiusura",
    "posizioni[].proposte_miglioramento": "numeri calcolati da MFE/MAE entro la chiusura e costi dichiarati; `riferimento_R` dice quale SL/TP è stato usato; nessun ordine",
    "posizioni[].proposte_miglioramento.stima_rischio_fine_a_sl": "frequenza storica SL su campione dichiarato, non previsione",
    "posizioni[].esito_reale": "esito del broker per le chiuse; P/L non realizzato per le aperte",
    "posizioni[].lezione_appresa": "frasi collegiate a misure presenti nel record",
    "indicazioni_per_altri_agenti": "come rileggere e aggiornare il file senza inventare dati",
}


def genera_md(payload):
    L = []
    A = L.append
    snap = payload["snapshot"]
    learn = payload["apprendimento"]
    A("# ML POST TRADE — comprensione aperture/chiusure")
    A("")
    A("> %s" % payload["dichiarazione"])
    A("")
    A("- **Schema**: `%s`" % payload["schema"])
    A("- **Generato**: %s" % payload["generato_utc"])
    A("- **Firma sorgenti**: `%s`" % snap["firma_sorgenti"])
    A("- **Idempotenza**: %s" % payload["idempotenza"]["stato"])
    A("- **Posizioni analizzate**: %d (aperte %d, chiuse recenti %d, finestra %d giorni)" %
      (len(payload["posizioni"]), payload["ambito"]["aperte"], payload["ambito"]["chiuse"], payload["ambito"]["giorni"]))
    A("- **Strategia nota**: %d / %d" % (payload["ambito"]["con_strategia_nota"], len(payload["posizioni"])))
    A("- **Conto**: %s / %s — demo: %s (%s)" %
      (n(snap["conto"]["login"]) if snap["conto"]["login"] != NON_DISP else NON_DISP,
       snap["conto"]["server"], snap["verifica_demo"], snap["motivo_verifica_demo"]))
    A("- **Ordini inviati da questo modulo**: %d" % payload["ordini_inviati"])
    A("")
    A("## Snapshot dichiarato")
    A("")
    A("| fonte | stato | byte | sha256 (12) | offset UTC applicato |")
    A("|---|---|---:|---|---|")
    for f in snap["fonti"]:
        A("| %s | %s | %d | %s | %s |" %
          (f["fonte"], f["stato"], f.get("byte") or 0, (f.get("sha256") or NON_DISP)[:12],
           f.get("utc_offset_seconds_applied") if f.get("utc_offset_seconds_applied") is not None else "—"))
    A("")
    A("Le candele sono state lette con GET e usate così come restituite: nessuna candela inventata, "
      "nessun riempimento dei buchi, nessun fuso ricalcolato a mano.")
    A("")
    A("## Apprendimento (statistiche descrittive)")
    A("")
    A("- Trade chiusi nel campione: **%s**; P/L netto medio **%s EUR**; win rate **%s%%**; "
      "SL **%d**, TP **%d**; frequenza SL **%s%%**." %
      (learn["campione_chiuse"], n(learn["pnl_netto_medio_eur"]), n(learn["win_rate_pct"]),
       learn["sl_count"], learn["tp_count"], n(learn["frequenza_sl_pct"])))
    A("- Regole dichiarate in `uscita2_regole.json`:")
    A("")
    A("| id | condizione | trade | P/L medio EUR | win rate % |")
    A("|---|---|---:|---:|---:|")
    for r in learn["regole_uscita2"]:
        A("| %s | %s | %s | %s | %s |" % (r.get("id"), r.get("condizione"), r.get("quanti_trade"),
                                           n(r.get("pl_netto_medio_eur")), n(r.get("win_rate_pct"))))
    if learn["classifica_tecniche_mercato1"]:
        A("")
        A("- Classifica tecniche da `mercato1_*` (studio pregresso, non ricalcolato in questa corsa):")
        for asset, classi in sorted(learn["classifica_tecniche_mercato1"].items()):
            A("  - %s: in forma=%s; in declino=%s; morte=%s" %
              (asset, classi.get("in_forma"), classi.get("in_declino"), classi.get("morte")))
    if learn["regimi_mercato2"]:
        A("- Regimi da `mercato2_*` (studio pregresso): %s" %
          "; ".join("%s=%s (%s)" % (a, v.get("regime"), v.get("fase"))
                    for a, v in sorted(learn["regimi_mercato2"].items())))
    A("")
    A("## Posizioni")
    A("")
    for p in payload["posizioni"]:
        A("### %s — %s %s — %s" % (p["ticket"], p["asset"], p["direzione"], p["stato"]))
        A("")
        A("- **Lotti**: %s — **entry**: %s — **SL**: %s — **TP**: %s — **P/L EUR**: %s" %
          (n(p["lotti"], 4), n(p["entry"]), n(p["sl"]), n(p["tp"]), n(p["pnl_eur"])))
        A("- **Apertura**: %s — **Chiusura**: %s — **Fonte**: %s" %
          (p["apertura_utc"], p["chiusura_utc"], p["fonte_posizione"]))
        A("- **Strategia**: %s (%s)" % (p["strategia"]["nome_formazione"], p["strategia"]["fonte_attribuzione"]))
        A("- **Perché aperta**: %s" % p["perche_aperta"]["motivazione"])
        A("- **Concetti ICT/strutture**: %s" % ", ".join(p["perche_aperta"]["concetti_ict_strutture"]))
        A("- **Sessione**: %s (%s)" % (p["perche_aperta"]["sessione"], p["perche_aperta"]["sessione_fonte"]))
        if p["strategia"]["dettaglio"].get("checklist"):
            chk = p["strategia"]["dettaglio"]["checklist"]
            attenzione = [k for k, v in chk.items() if isinstance(v, dict) and v.get("esito") in ("attenzione", "non_verificabile", "fallito")]
            if attenzione:
                A("- **Controlli da confermare nel segnale**: %s" % ", ".join(attenzione))
        A("")
        A("#### Analisi post-apertura per timeframe")
        A("")
        A("| TF | barre | liquidità target | liquidità avversa | ChoCH avverso | ombre/spike | MFE R (entro chiusura) | MAE R (entro chiusura) | validazione | TP/SL in finestra | TP/SL prima chiusura | barre dopo chiusura |")
        A("|---|---:|---|---|---|---|---:|---:|---|---|---|---:|")
        for tf in TIMEFRAME:
            d = p["analisi_post_apertura"]["per_timeframe"][tf]
            liq = d["liquidita_toccata"]
            rot = d["rottura_struttura"]
            if isinstance(liq, dict):
                lt = "sì" if liq["sweep_lato_target"] != "non rilevato" else "no"
                la = "sì" if liq["sweep_lato_avverso"] != "non rilevato" else "no"
            else:
                lt = la = NON_DISP
            ca = "sì" if isinstance(rot, dict) and rot["choch_avverso"] != "non rilevato" else ("no" if isinstance(rot, dict) else NON_DISP)
            A("| %s | %s | %s | %s | %s | %s | %s | %s | %s | TP=%s / SL=%s | TP=%s / SL=%s | %s |" %
              (tf, d["barre_usate"], lt, la, ca, d.get("ombre_totali", 0), n(d["mfe_r"]), n(d["mae_r"]),
               d["validazione"], bool(d["tp_toccato"]), bool(d["sl_toccato"]),
               bool(d["tp_prima_chiusura"]), bool(d["sl_prima_chiusura"]), d["barre_dopo_chiusura"]))
        A("")
        A("- **Validazione globale**: %s" % p["analisi_post_apertura"]["sintesi"]["validazione_globale"])
        ombre = [(tf, w) for tf in TIMEFRAME for w in p["analisi_post_apertura"]["per_timeframe"][tf]["ombre_spike"]]
        if ombre:
            A("- **Ombre/spike rilevate**: %s" % "; ".join(
                "%s %s %s %s (%.2f ATR)" % (tf, w["utc"], w["lato"], w["ampiezza_price"],
                                            w["ampiezza_atr_ratio"]) if isinstance(w["ampiezza_atr_ratio"], (int, float))
                else "%s %s %s" % (tf, w["utc"], w["lato"]) for tf, w in ombre[:6]))
        A("")
        A("#### Proposte numeriche (nessun ordine)")
        A("")
        pr = p["proposte_miglioramento"]
        A("- Rischio iniziale: %s price / %s EUR; RR dopo costi attuale: %s; stop già a BE: %s" %
          (pr["rischio_iniziale_price"], pr["rischio_iniziale_eur"], pr["rr_dopo_costi_attuale"],
           pr["stop_gia_a_break_even"]))
        A("- Riferimento per R: %s" % pr["riferimento_R"])
        A("- Stop più stretto: %s — %s" % (pr["stop_piu_stretto"]["proposta"], pr["stop_piu_stretto"]["motivo"]))
        A("- Stop più largo: %s — %s" % (pr["stop_piu_largo"]["proposta"], pr["stop_piu_largo"]["motivo"]))
        A("- TP più vicino: %s — %s" % (pr["tp_piu_vicino"]["proposta"], pr["tp_piu_vicino"]["motivo"]))
        A("- TP più lontano: %s — %s" % (pr["tp_piu_lontano"]["proposta"], pr["tp_piu_lontano"]["motivo"]))
        A("- RR dopo costi con stop proposto: %s" % pr["rr_dopo_costi_proposto"])
        A("- Costi dichiarati: %s" % json.dumps(pr["costo_round_trip"], ensure_ascii=False))
        st = pr["stima_rischio_fine_a_sl"]
        A("- Rischio di finire a SL (frequenza storica, **non previsione**): %s — campione %s, livello %s — %s" %
          (n(st["stima_pct"]) if isinstance(st["stima_pct"], (int, float)) else st["stima_pct"],
           st["campione"], st["livello"], st["metodo"]))
        A("- Sessione: %s — %s" % (pr["sessione"]["nome"], json.dumps(pr["sessione"]["dati_misurati"], ensure_ascii=False)))
        A("- Confronto chiusura anticipata: %s" % " | ".join(pr["confronto_chiusura_anticipata"]))
        A("")
        A("- **Esito reale**: %s" % json.dumps(p["esito_reale"], ensure_ascii=False))
        A("- **Lezione appresa**: %s" % " ".join(p["lezione_appresa"]))
        A("")
    nw = payload.get("no_wick") or {}
    if nw:
        A("## No-Wick — studio dei tre TP e confronto con i sei doppioni")
        A("")
        A("> %s" % nw["dichiarazione"])
        A("")
        A("- **Snapshot**: %s — firma fonti `%s` (include `/account_history`)." %
          (payload["snapshot"]["generato_utc"], payload["snapshot"]["firma_sorgenti"]))
        A("- **Fonti**: GET `/positions`, `/account`, `/account_history`, `/history` (M1/M5/M15, offset %s); "
          "SL/TP dei vincenti e SL dei perdenti misurati dal proprietario." %
          payload["snapshot"]["utc_offset_seconds_applied"].get("XAUUSD", {}).get("M1", NON_DISP))
        A("- **Campione**: %s vincenti, %s perdenti, %s posizioni aperte come controcampione. "
          "Nessun nuovo ciclo inseguito: una sola lettura." %
          (nw["campione"]["vincenti"], nw["campione"]["perdenti"], nw["campione"]["controcampione_aperti"]))
        A("")
        A("### I tre TP vincenti")
        A("")
        A("| ticket | entry | SL | TP | lotti | dist.SL | dist.TP | RR nom. | RR dopo costi | rischio EUR | margine EUR/lotto | minuti | P/L EUR |")
        A("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for r in nw["vincitori"]:
            if "ingresso" not in r:
                A("| %s | %s | | | | | | | | | | | |" % (r.get("ticket"), r.get("stato")))
                continue
            A("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" %
              (r["ticket"], n(r["ingresso"]), n(r["sl"]), n(r["tp"]), n(r["lotti"], 2),
               n(r["distanza_entry_sl_price"]), n(r["distanza_entry_tp_price"]), n(r["rr_nominale"]),
               n(r["rr_dopo_costi"]), n(r["rischio_eur"]), n(r["margine_eur_per_lotto"]),
               n(r["permaneza_minuti"]), n(r["pnl_eur"])))
        A("")
        for r in nw["vincitori"]:
            if "ingresso" not in r:
                continue
            sess, sfonte = sessione_da_utc(ts_iso(r["apertura_utc"]))
            A("- **Ticket %s** — aperto %s, chiuso %s, sessione %s (%s)." %
              (r["ticket"], r["apertura_utc"], r["chiusura_utc"], sess, sfonte))
            for tf in TIMEFRAME:
                d = r["candele"][tf]
                liq = d["liquidita_toccata"]
                rot = d["rottura_struttura"]
                A("  - %s: barre %s; liquidità target=%s; ombre/spike=%s; rotture=%s; MFE/MAE=%s/%s; "
                  "TP=%s SL=%s." %
                  (tf, d["barre_usate"],
                   (liq["sweep_lato_target"] if isinstance(liq, dict) else liq),
                   d["ombre_totali"],
                   (rot["choch_avverso"] if isinstance(rot, dict) else rot),
                   n(d["mfe_price"]), n(d["mae_price"]), bool(d["tp_prima_chiusura"]), bool(d["sl_prima_chiusura"])))
            A("  - Ultima barra M15 prima dell'entry: %s; posizione ingresso nel range: %s." %
              (json.dumps(r["m15_ultima_barra_prima_entry"], ensure_ascii=False)[:350],
               n(r["posizione_ingresso_nel_range_m15"], 3)))
        A("")
        A("### I sei doppioni perdenti")
        A("")
        A("| ticket | entry | uscita=SL | lotti | dist.SL | rischio EUR | margine EUR/lotto | minuti | P/L EUR | posiz.range M15 |")
        A("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for r in nw["perdenti"]:
            if "ingresso" not in r:
                A("| %s | %s | | | | | | | | |" % (r.get("ticket"), r.get("stato")))
                continue
            A("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" %
              (r["ticket"], n(r["ingresso"]), n(r["uscita"]), n(r["lotti"], 2),
               n(r["distanza_entry_sl_price"]), n(r["rischio_eur"]), n(r["margine_eur_per_lotto"]),
               n(r["permaneza_minuti"]), n(r["pnl_eur"]), n(r["posizione_ingresso_nel_range_m15"], 3)))
        A("")
        A("### Differenze misurate")
        A("")
        for riga in nw["confronto"]["osservazioni_misurate"]:
            A("- %s" % riga)
        A("")
        A("### Controcampione — posizioni SELL aperte")
        A("")
        A("| ticket | entry | SL | TP | lotti | P/L EUR | dist.SL | RR dopo costi | MAE M1 USD | posiz.range M15 |")
        A("|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        for r in nw["controcampione"]:
            A("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" %
              (r.get("ticket"), n(r.get("ingresso")), n(r.get("sl")), n(r.get("tp")),
               n(r.get("lotti"), 2), n(r.get("pnl_eur")), n(r.get("distanza_entry_sl_price")),
               n(r.get("rr_dopo_costi")), n(r["candele"]["M1"]["mae_price"]),
               n(r.get("posizione_ingresso_nel_range_m15"), 3)))
        A("")
        A("### Proposte per le entrate successive (numeri a supporto)")
        A("")
        for chiave, valore in nw["proposte"].items():
            if isinstance(valore, dict):
                A("- **%s**: %s" % (chiave, json.dumps(valore, ensure_ascii=False)))
            else:
                A("- **%s**: %s" % (chiave, "; ".join(str(v) for v in valore)))
        A("")
        A("### Limiti dello studio No-Wick")
        A("")
        for riga in nw["limiti"]:
            A("- %s" % riga)
        A("")
        A("## Osservazioni condivise per le altre intelligenze")
        A("")
        A("Vocabolario di stato e campi da usare nei prossimi trade (nessun campo è un ordine):")
        A("")
        A("| campo | significato |")
        A("|---|---|")
        for voce in nw["vocabolario_per_altri_agenti"]:
            A("| `%s` | %s |" % (voce["campo"], voce["significato"]))
        A("")
        A("- Usare `no_wick.campione` e `no_wick.limiti` prima di citare qualsiasi numero: il campione è di 9 trade.")
        A("- Per aggiornare: rileggere le fonti, rieseguire il modulo; con firma identica i file non vengono riscritti.")
        A("")
    A("## Schema esplicito")
    A("")
    A("| campo | significato |")
    A("|---|---|")
    for k, v in SCHEMA_CAMPI.items():
        A("| `%s` | %s |" % (k, v))
    A("")
    A("## INDICAZIONI PER ALTRI AGENTI")
    A("")
    for riga in payload["indicazioni_per_altri_agenti"]:
        A("- %s" % riga)
    A("")
    A("## Limiti dichiarati")
    A("")
    for riga in payload["limiti"]:
        A("- %s" % riga)
    A("")
    return "\n".join(L)


INDICAZIONI = [
    "Questo file è uno snapshot: rileggere le fonti e rieseguire `python laboratorio/ricerca_strategie/ml_post_trade.py`; se la firma delle fonti non cambia il file non viene riscritto.",
    "Usare `snapshot.firma_sorgenti` per capire se i numeri sono aggiornati; non fidarsi dell'orario del file se la firma è vecchia.",
    "Le motivazioni di apertura sono attribuzioni con prezzi coerenti oppure ricostruzioni dichiarate: controllare sempre `strategia.fonte_attribuzione` prima di usarle.",
    "Le analisi M1/M5/M15 usano solo candele reali lette dal ponte. Eventi, MFE/MAE e validazione sono misurati fino alla chiusura; i campi `*_post_mortem` e `barre_dopo_chiusura` descrivono cosa è accaduto dopo, senza influenzare le proposte di stop/TP.",
    "La stima di finire a SL è una frequenza su trade chiusi, non una previsione: leggere sempre `campione` e `livello`.",
    "Nessun numero in questo file è un ordine: il proprietario decide; questo modulo non scrive su /order, non modifica stop/target e non chiude posizioni.",
    "Per aggiungere una nuova prova, aggiungere un caso a `--selftest` e misurare il comportamento, non cercare una stringa nel sorgente.",
]

LIMITI = [
    "Campione di trade chiusi breve (fine novembre 2026): le frequenze sono descrittive, non statisticamente robuste.",
    "SL/TP dei trade chiusi non sono esposti dallo storico: dove presenti sono ultimi valori noti o proxy dichiarati, non i valori iniziali.",
    "OPPORTUNITA_LIVE.json copre una finestra limitata: per molte posizioni la strategia resta 'dato non disponibile'.",
    "I costi sono il modello dichiarato del progetto (1 pip/lato + 1,50 EUR/lotto per lato), non il costo effettivo del broker.",
    "Molti trade chiusi sono durati meno di 3 minuti: la finestra post-mortem di 60 barre M1 serve proprio a vedere cosa è accaduto dopo; `barre_dopo_chiusura` dichiara quante barre sono successive all'uscita.",
    "Le classifiche mercato1_* e i regimi mercato2_* sono studi pregressi con data dichiarata, non misure prese in questa corsa.",
    "Nessun orario del broker viene mostrato come orario delle candele: si usa quanto restituisce /history con `utc_offset_seconds_applied` dichiarato.",
]


def deve_scrivere(firma, out_json=OUT_JSON, out_md=OUT_MD):
    """Idempotenza: con fonti identiche non riscrive nessuno dei due file."""
    if not (os.path.isfile(out_json) and os.path.isfile(out_md)):
        return True, "prima scrittura"
    try:
        with open(out_json, "r", encoding="utf-8") as fh:
            vecchio = json.load(fh)
    except (OSError, ValueError):
        return True, "output precedente non leggibile"
    if vecchio.get("snapshot", {}).get("firma_sorgenti") == firma:
        return False, "fonti identiche: nessuna riscrittura"
    return True, "fonti cambiate"


def esegui(base=None, giorni=7, opener=None, includi_controllo_posizioni=True):
    sorgenti = carica_sorgenti(base=base, giorni=giorni, opener=opener,
                               includi_controllo_posizioni=includi_controllo_posizioni)
    snap = sorgenti["snapshot"]
    if not snap["verifica_demo"]:
        return {"stato": "BLOCCATO", "motivo": snap["motivo_verifica_demo"],
                "posizioni_analizzate": 0, "ordini_inviati": 0}

    stats = statistiche_apprese(sorgenti)
    studio_wick = studio_no_wick(sorgenti)
    posizioni = normalizza_posizioni(sorgenti, giorni=giorni)
    records = [costruisci_record(p, sorgenti, stats) for p in posizioni]
    nota_nota = sum(1 for r in records if r["strategia"]["nome_formazione"] != NON_DISP)
    payload = {
        "schema": SCHEMA,
        "generato_utc": ora_utc(),
        "dichiarazione": ("Sola lettura: nessun ordine, nessuna modifica di stop/target, nessuna chiusura, "
                          "nessuna pubblicazione. Ogni dato mancante è dichiarato."),
        "modalita": "analisi descrittiva su conto demo verificato",
        "snapshot": snap,
        "idempotenza": {},
        "ambito": {
            "giorni": giorni,
            "aperte": sum(1 for r in records if r["stato"] == "APERTA"),
            "chiuse": sum(1 for r in records if r["stato"] == "CHIUSA"),
            "totale": len(records),
            "con_strategia_nota": nota_nota,
        },
        "apprendimento": {k: v for k, v in stats.items() if k != "_righe"},
        "no_wick": studio_wick,
        "posizioni": records,
        "indicazioni_per_altri_agenti": INDICAZIONI,
        "limiti": LIMITI,
        "stato": "OK",
        "ordini_inviati": 0,
    }
    scrivi, motivo = deve_scrivere(snap["firma_sorgenti"])
    payload["idempotenza"] = {"firma_sorgenti": snap["firma_sorgenti"], "stato": motivo, "scritto": scrivi}
    if scrivi:
        os.makedirs(RISULTATI, exist_ok=True)
        with open(OUT_JSON, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        with open(OUT_MD, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(genera_md(payload))
    return payload


# ---------------------------------------------------------------------------
# Selftest: 16 casi, nessuna rete, nessuna scrittura
# ---------------------------------------------------------------------------

def selftest():
    risultati = []

    def caso(nome, fn):
        try:
            fn()
            risultati.append((nome, True, ""))
        except Exception as exc:
            risultati.append((nome, False, "%s: %s" % (type(exc).__name__, exc)))

    def sorgente_vuota():
        return {"snapshot": {"firma_sorgenti": "x"}, "posizioni_raw": [], "account": {},
                "fonti": {"esiti": {}, "opportunita": [], "registro": {}, "uscita2": {}, "mercato": {}},
                "candele": {}}

    # 1 — conto reale: blocco
    def c1():
        ok, _ = verifica_demo({"reale": True, "trade_mode": 0, "login": "1", "server": "X"})
        assert ok is False
    caso("01 conto reale -> blocco", c1)

    # 2 — trade_mode diverso da 0: blocco
    def c2():
        ok, _ = verifica_demo({"reale": False, "trade_mode": 1, "login": "1", "server": "X"})
        assert ok is False
    caso("02 trade_mode non demo -> blocco", c2)

    # 3 — account mancante: fail closed
    def c3():
        ok, _ = verifica_demo(None)
        assert ok is False
    caso("03 account non leggibile -> blocco", c3)

    # 4 — demo valida: passa
    def c4():
        ok, _ = verifica_demo({"reale": False, "trade_mode": 0, "login": "100", "server": "Demo"})
        assert ok is True
    caso("04 demo confermata -> analisi consentita", c4)

    # 5 — dati mancanti: nessuna posizione, nessun crash
    def c5():
        s = sorgente_vuota()
        assert normalizza_posizioni(s) == []
    caso("05 posizioni mancanti -> lista vuota", c5)

    # 6 — candele mancanti: ogni TF dichiara dato non disponibile
    def c6():
        s = sorgente_vuota()
        p = {"asset": "XAUUSD", "lato": "BUY", "ingresso": 100.0, "sl": 99.0, "tp": 102.0,
             "apertura_ts": ts_iso("2026-11-30T00:00:00Z"), "chiusura_ts": None, "digits": 2}
        a = analisi_post_apertura(p, s)
        assert all(a["per_timeframe"][tf]["validazione"].startswith(NON_DISP) for tf in TIMEFRAME)
        assert a["sintesi"]["validazione_globale"].startswith(NON_DISP)
    caso("06 candele mancanti -> dato non disponibile", c6)

    # 7 — posizione aperta: P/L non realizzato, esito non inventato
    def c7():
        s = sorgente_vuota()
        s["posizioni_raw"] = [{"ticket": 1, "symbol": "EURUSD", "side": "SELL", "volume": 0.1,
                               "price_open": 1.1, "sl": 1.11, "tp": 1.08, "price_current": 1.09,
                               "profit": 10.0, "swap": 0.0, "commission": 0.0, "valore_punto": 10000.0,
                               "digits": 5, "point": 0.00001, "time": ts_iso("2026-11-30T03:00:00Z")}]
        p = normalizza_posizioni(s)[0]
        r = costruisci_record(p, s, statistiche_apprese(s))
        assert r["stato"] == "APERTA"
        assert r["esito_reale"]["pnl_non_realizzato_eur"] == 10.0
        assert r["esito_reale"]["motivo_broker"] == NON_DISP
    caso("07 posizione aperta -> esito non inventato", c7)

    # 8 — posizione chiusa: esito reale e lezione
    def c8():
        s = sorgente_vuota()
        s["fonti"]["esiti"] = {"trade": [{"ticket": 9, "asset": "XAUUSD", "direzione": "SHORT",
                                          "lotti": 0.04, "apertura_utc": "2026-11-30T00:00:00Z",
                                          "chiusura_utc": "2026-11-30T00:05:00Z", "ingresso": 100.0,
                                          "uscita": 101.0, "pnl_lordo_eur": -40.0, "pnl_netto_eur": -40.0,
                                          "commissioni_eur": 0.0, "swap_eur": 0.0, "esito": "LOSS",
                                          "motivo_broker": "SL", "sessione_apertura": "Tokyo (00-08)"}]}
        p = normalizza_posizioni(s)[0]
        r = costruisci_record(p, s, statistiche_apprese(s))
        assert r["stato"] == "CHIUSA" and r["esito_reale"]["motivo_broker"] == "SL"
        assert any("SL" in x for x in r["lezione_appresa"])
    caso("08 posizione chiusa -> esito e lezione", c8)

    # 9 — stop già a BE: RR non calcolabile
    def c9():
        s = sorgente_vuota()
        p = {"ticket": 2, "asset": "EURUSD", "lato": "BUY", "lotti": 0.1, "ingresso": 1.1, "sl": 1.1,
             "tp": 1.12, "prezzo_corrente": 1.105, "pnl_netto_eur": 5.0, "valore_unita_eur": 10000.0,
             "digits": 5, "point": 0.00001, "apertura_ts": ts_iso("2026-11-30T03:00:00Z"),
             "chiusura_ts": None, "extra": {}}
        r = costruisci_record(p, s, statistiche_apprese(s))
        pr = r["proposte_miglioramento"]
        assert pr["stop_gia_a_break_even"] is True
        assert isinstance(pr["rr_dopo_costi_attuale"], str) and pr["rr_dopo_costi_attuale"].startswith(NON_DISP)
    caso("09 stop già a BE -> RR dato non disponibile", c9)

    # 10 — attribuzione strategia da opportunità coerente
    def c10():
        s = sorgente_vuota()
        ap = ts_iso("2026-11-30T03:42:00Z")
        s["fonti"]["opportunita"] = [{"timestamp_utc": "2026-11-30T03:30:00Z", "asset": "XAUUSD",
                                      "direzione": 1, "nome_formazione": "sweep_liquidita", "entry": 100.0,
                                      "sl": 99.0, "tp": 102.0, "sessione": "Tokyo (00-08 UTC)"}]
        p = {"ticket": 3, "asset": "XAUUSD", "lato": "BUY", "ingresso": 100.0, "sl": 99.0, "tp": 102.0,
             "apertura_ts": ap, "extra": {}}
        nome, det, fonte = attribuisci_strategia(p, s)
        assert nome == "sweep_liquidita" and "sweep" in " ".join(concetti_da_formazione(nome))
        assert det["distanza_dall_apertura_minuti"] == 12.0
    caso("10 opportunità coerente -> strategia nota", c10)

    # 11 — sweep e ombra misurati sulle candele
    def c11():
        t0 = int(ts_iso("2026-11-30T00:00:00Z"))
        pre = [{"time": t0 + 60 * i, "open": 100.0, "high": 100.5, "low": 99.5, "close": 100.0,
                "tick_volume": 10} for i in range(10)]
        post = [{"time": t0 + 600 + 60 * i, "open": 100.0, "high": 102.0, "low": 100.0, "close": 100.5,
                 "tick_volume": 10} for i in range(5)]
        p = {"asset": "XAUUSD", "lato": "BUY", "ingresso": 100.0, "sl": 99.0, "tp": 103.0,
             "apertura_ts": t0 + 600, "chiusura_ts": t0 + 900, "digits": 2}
        d = analizza_timeframe(pre + post, "M1", p, 2)
        assert isinstance(d["liquidita_toccata"], dict)
        assert d["liquidita_toccata"]["sweep_lato_target"] != "non rilevato"
        assert d["ombre_spike"], "ombra non rilevata"
    caso("11 sweep + ombra -> numeri misurati", c11)

    # 12 — ChoCH avverso -> validazione non regge
    def c12():
        t0 = int(ts_iso("2026-11-30T00:00:00Z"))
        pre = [{"time": t0 + 60 * i, "open": 100.0, "high": 101.0, "low": 99.0, "close": 100.0,
                "tick_volume": 10} for i in range(10)]
        post = [{"time": t0 + 600 + 60 * i, "open": 100.0, "high": 100.2, "low": 98.0, "close": 98.5,
                 "tick_volume": 10} for i in range(5)]
        p = {"asset": "XAUUSD", "lato": "BUY", "ingresso": 100.0, "sl": 99.0, "tp": 103.0,
             "apertura_ts": t0 + 600, "chiusura_ts": t0 + 900, "digits": 2}
        d = analizza_timeframe(pre + post, "M1", p, 2)
        assert isinstance(d["rottura_struttura"], dict)
        assert d["rottura_struttura"]["choch_avverso"] != "non rilevato"
        assert d["validazione"] == "non regge"
    caso("12 ChoCH avverso -> validazione non regge", c12)

    # 13 — stima SL con campione piccolo: dato non disponibile
    def c13():
        s = sorgente_vuota()
        st = statistiche_apprese(s)
        r = stima_sl({"asset": "XAUUSD", "lato": "BUY", "extra": {}}, st)
        assert r["stima_pct"] == NON_DISP
    caso("13 campione assente -> stima SL non disponibile", c13)

    # 14 — stima SL con campione sufficiente: frequenza dichiarata
    def c14():
        s = sorgente_vuota()
        righe = []
        for i in range(10):
            righe.append({"asset": "XAUUSD", "direzione": "BUY", "sessione_apertura": "Tokyo (00-08)",
                          "motivo_broker": "SL" if i < 7 else "TP", "pnl_netto_eur": -10.0 if i < 7 else 20.0})
        s["fonti"]["esiti"] = {"trade": righe}
        st = statistiche_apprese(s)
        r = stima_sl({"asset": "XAUUSD", "lato": "BUY", "extra": {"sessione_apertura": "Tokyo (00-08)"}}, st)
        assert r["stima_pct"] == 70.0 and r["campione"] == 10 and r["livello"] == "asset+direzione+sessione"
    caso("14 campione sufficiente -> frequenza SL 70%", c14)

    # 15 — RR dopo costi numerico
    def c15():
        atteso = (103.0 - 100.0 - 0.05) / (100.0 - 99.0 + 0.05)
        v = rr_dopo_costi(100.0, 99.0, 103.0, "BUY", 0.05)
        assert abs(v - atteso) < 1e-3, v
        assert rr_dopo_costi(100.0, 100.0, 103.0, "BUY", 0.05) == NON_DISP
    caso("15 RR dopo costi -> calcolo e guardia", c15)

    # 16 — idempotenza con fonti identiche
    def c16():
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            j = os.path.join(tmp, "ML_POST_TRADE.json")
            m = os.path.join(tmp, "ML_POST_TRADE.md")
            for p in (j, m):
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write("{}" if p == j else "x")
            with open(j, "w", encoding="utf-8") as fh:
                json.dump({"snapshot": {"firma_sorgenti": "uguale"}}, fh)
            scrivi, _ = deve_scrivere("uguale", j, m)
            assert scrivi is False
            scrivi, _ = deve_scrivere("diverso", j, m)
            assert scrivi is True
    caso("16 idempotenza -> non duplica", c16)

    # 17 — sessione da UTC con convenzione dichiarata
    def c17():
        nome, fonte = sessione_da_utc(ts_iso("2026-11-30T09:00:00Z"))
        assert "Londra" in nome and "convenzione" in fonte
    caso("17 sessione UTC -> convenzione dichiarata", c17)

    # 18 — sola lettura: tutte le richieste HTTP sono GET
    def c18():
        richieste = []

        def fake(req, timeout=None):
            richieste.append(req.get_method())
            class Risp:
                def __enter__(self): return self
                def __exit__(self, *a): return False
                def read(self): return b'[]'
            return Risp()

        s = sorgente_vuota()
        carica_sorgenti(base=None, opener=fake)
        assert richieste and all(m == "GET" for m in richieste), richieste
    caso("18 accessi HTTP -> solo GET", c18)

    # 19 — direzione SHORT/LONG convertita: la chiusa viene analizzata come SELL/BUY
    def c19():
        s = sorgente_vuota()
        t0 = int(ts_iso("2026-11-30T00:00:00Z"))
        candele = [{"time": t0 + 60 * i, "open": 100.0, "high": 100.5, "low": 99.5, "close": 100.0,
                    "tick_volume": 10} for i in range(20)]
        s["candele"]["XAUUSD"] = {tf: {"candele": candele, "utc_offset_seconds_applied": 7200} for tf in TIMEFRAME}
        s["fonti"]["esiti"] = {"trade": [{"ticket": 77, "asset": "XAUUSD", "direzione": "SHORT",
                                          "lotti": 0.1, "apertura_utc": "2026-11-30T00:10:00Z",
                                          "chiusura_utc": "2026-11-30T00:11:00Z", "ingresso": 100.0,
                                          "uscita": 99.5, "pnl_lordo_eur": 5.0, "pnl_netto_eur": 5.0,
                                          "commissioni_eur": 0.0, "swap_eur": 0.0, "esito": "WIN",
                                          "motivo_broker": "TP", "sessione_apertura": "Tokyo (00-08)"}]}
        p = normalizza_posizioni(s)[0]
        assert p["lato"] == "SELL"
        a = analisi_post_apertura(p, s)
        assert "M1" in a["sintesi"]["timeframe_validi"]
    caso("19 SHORT -> SELL -> analisi M1 attiva", c19)

    # 20 — escursioni dopo la chiusura non devono gonfiare stop/TP proposti
    def c20():
        s = sorgente_vuota()
        t0 = int(ts_iso("2026-11-30T00:00:00Z"))
        candele = []
        for i in range(10):
            candele.append({"time": t0 + 60 * i, "open": 100.0, "high": 100.5, "low": 99.5,
                            "close": 100.0, "tick_volume": 10})
        for i in range(10, 12):
            candele.append({"time": t0 + 60 * i, "open": 100.0, "high": 100.0, "low": 100.0,
                            "close": 100.0, "tick_volume": 10})
        for i in range(12, 22):
            candele.append({"time": t0 + 60 * i, "open": 100.0, "high": 120.0, "low": 100.0,
                            "close": 100.0, "tick_volume": 10})
        s["candele"]["XAUUSD"] = {tf: {"candele": candele, "utc_offset_seconds_applied": 7200} for tf in TIMEFRAME}
        s["fonti"]["esiti"] = {"trade": [{"ticket": 88, "asset": "XAUUSD", "direzione": "SHORT",
                                          "lotti": 0.1, "apertura_utc": "2026-11-30T00:10:00Z",
                                          "chiusura_utc": "2026-11-30T00:11:00Z", "ingresso": 100.0,
                                          "uscita": 100.0, "sl": 99.0, "tp": 102.0,
                                          "pnl_lordo_eur": 0.0, "pnl_netto_eur": 0.0,
                                          "commissioni_eur": 0.0, "swap_eur": 0.0, "esito": "WIN",
                                          "motivo_broker": "EA", "sessione_apertura": "Tokyo (00-08)"}]}
        p = normalizza_posizioni(s)[0]
        r = costruisci_record(p, s, statistiche_apprese(s))
        sint = r["analisi_post_apertura"]["sintesi"]
        assert sint["mae_r_prima_chiusura_massimo"] == 0.0
        assert sint["mae_r_massimo"] >= 5
        assert r["proposte_miglioramento"]["stop_piu_largo"]["proposta"] == "non applicabile"
    caso("20 post-chiusura escluso dalle proposte", c20)

    # 21 — studio No-Wick: numeri ricalcolati e campione dichiarato
    def c21():
        s = sorgente_vuota()
        chiusi = []
        for ticket, ingresso, uscita, volume, profitto, apertura, chiusura in (
                (152982204958, 3663.26, 3671.47, 0.13, 97.76, "2026-11-30T03:42:02Z", "2026-11-30T04:05:07Z"),
                (152982205102, 3663.60, 3670.78, 0.14, 92.07, "2026-11-30T03:42:04Z", "2026-11-30T04:04:38Z"),
                (152982205595, 3663.49, 3671.45, 0.13, 94.78, "2026-11-30T03:42:14Z", "2026-11-30T04:05:07Z")):
            chiusi.append({"positionId": ticket, "symbol": "XAUUSD", "side": "BUY", "volume": volume,
                           "priceOpen": ingresso, "priceClose": uscita, "profit": profitto,
                           "timeOpen": ts_iso(apertura), "timeClose": ts_iso(chiusura)})
        for ticket, ingresso, profitto in ((152982106003, 3674.04, -42.03), (152982106429, 3674.14, -43.04),
                                           (152982109706, 3675.16, -38.78), (152982132691, 3672.61, -40.17),
                                           (152982132768, 3672.79, -42.81), (152982133286, 3672.46, -42.72)):
            chiusi.append({"positionId": ticket, "symbol": "XAUUSD", "side": "BUY", "volume": 0.11,
                           "priceOpen": ingresso, "priceClose": 3669.87, "profit": profitto,
                           "timeOpen": ts_iso("2026-11-30T03:19:12Z"), "timeClose": ts_iso("2026-11-30T03:26:55Z")})
        s["account_history"] = chiusi
        nw = studio_no_wick(s)
        assert nw["campione"]["vincenti"] == 3 and nw["campione"]["perdenti"] == 6
        w = nw["vincitori"][0]
        assert abs(w["distanza_entry_sl_price"] - 2.86) < 0.01
        assert abs(w["distanza_entry_tp_price"] - 8.21) < 0.01
        assert abs(w["rr_nominale"] - 2.87) < 0.02
        assert abs(w["margine_eur_per_lotto"] - 751.99) < 0.02
        assert nw["confronto"]["differenza_entry_media_price"] > 10.0
        assert nw["vocabolario_per_altri_agenti"] and nw["proposte"]["rr_target"]
    caso("21 No-Wick -> RR, margine e campione misurati", c21)

    ok = sum(1 for _, esito, _ in risultati if esito)
    for nome, esito, errore in risultati:
        print("%s  %s%s" % ("PASS" if esito else "FAIL", nome, ("  -> " + errore) if errore else ""))
    print("SELFTEST: %d/%d passati" % (ok, len(risultati)))
    return 0 if ok == len(risultati) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--selftest", action="store_true", help="esegue i casi di prova, senza rete e senza scritture")
    ap.add_argument("--giorni", type=int, default=7, help="finestra delle posizioni chiuse recenti (default 7)")
    ap.add_argument("--no-controllo-posizioni", action="store_true",
                    help="non caricare i journal controllo_posizioni_* (default: li carica)")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    esito = esegui(giorni=args.giorni, includi_controllo_posizioni=not args.no_controllo_posizioni)
    if esito.get("stato") == "BLOCCATO":
        print("BLOCCO: %s. Nessuna analisi, nessun ordine." % esito["motivo"])
        return 2
    print("Schema: %s" % esito["schema"])
    print("Firma sorgenti: %s" % esito["snapshot"]["firma_sorgenti"])
    print("Conto demo: %s" % esito["snapshot"]["verifica_demo"])
    print("Posizioni analizzate: %d (aperte %d, chiuse %d)" %
          (esito["ambito"]["totale"], esito["ambito"]["aperte"], esito["ambito"]["chiuse"]))
    print("Con strategia nota: %d / %d" % (esito["ambito"]["con_strategia_nota"], esito["ambito"]["totale"]))
    print("Idempotenza: %s" % esito["idempotenza"]["stato"])
    print("Ordini inviati: %d" % esito["ordini_inviati"])
    print("File: %s ; %s" % (OUT_JSON, OUT_MD))
    return 0


if __name__ == "__main__":
    sys.exit(main())
