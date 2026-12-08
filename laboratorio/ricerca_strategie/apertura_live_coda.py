"""Apre le posizioni DEMO della strategia attiva in coda, una sola strategia alla volta.

FONTE UNICA DELLA STRATEGIA ATTIVA: ``risultati/val_live_stato.json`` (``coda[0]`` e
``prossima_strategia``). Oggi la strategia attiva e' ``valid_bos_pullback`` e l'unico
metodo ammesso e' il **metodo A di pb5_report.md**: primo ritest M15 in Londra 07-16 UTC,
stop e target struttura, tetto stop 50 pip, rischio 0,50% dell'equity, una posizione per
segnale, nessun break-even/stop-profit. Il vecchio pb1-0586 a lotti fissi e stop 154 pip
NON viene usato: resta solo come regola di ingresso del primo ritest.

REGOLA NON NEGOZIABILE: default DRY-RUN. Nessuna POST finche' ``FBL_VAL_LIVE`` non e' "1";
anche allora si invia solo dopo verifica DEMO rifatta subito prima di OGNI POST. Se il
ponte non risponde, se il conto non e' demo, se la strategia di coda non e' quella che
questo script implementa o se un segnale non dimostra il metodo A: tutto bloccato e motivo
scritto nei file. Nessun ordine reale, nessuna chiusura, nessuna modifica ad app/ponte.

Scrive SOLO file con prefisso ``apertura_live_`` in ``risultati/``:
  apertura_live_trade.json / .csv / .md
Legge in sola lettura: /health, /account, /positions, /live/opportunita (:8000), /history
(:8001), val_live_stato.json, OPPORTUNITA_LIVE.json, pb5_report.md, pb1_report.md,
bridge.py, esecutore_demo_live.py.

Uso:
    python laboratorio/ricerca_strategie/apertura_live_coda.py                 # DRY-RUN
    $env:FBL_VAL_LIVE="1"; python ...; Remove-Item Env:FBL_VAL_LIVE           # UNA corsa
"""
from __future__ import annotations

import collections
import csv
import datetime as dt
import hashlib
import json
import math
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

try:
    from normalizza_record_apprendimento import normalizza_motivo_chiusura as _normalizza_motivo_chiusura
except Exception:
    def _normalizza_motivo_chiusura(valore):
        return None

QUI = os.path.dirname(os.path.abspath(__file__))
RISULTATI = os.path.join(QUI, "risultati")
if QUI not in sys.path:
    sys.path.insert(0, QUI)
try:
    from sizing_rischio import calcola_lotti_per_rischio
except Exception:
    from laboratorio.ricerca_strategie.sizing_rischio import calcola_lotti_per_rischio

P_STATO = os.path.join(RISULTATI, "val_live_stato.json")
P_SEGNALI = os.path.join(RISULTATI, "OPPORTUNITA_LIVE.json")
P_PB5 = os.path.join(QUI, "sperimentazione_pullback", "pb5_report.md")
P_PB1 = os.path.join(QUI, "sperimentazione_pullback", "pb1_report.md")
P_TRADE_JSON = os.path.join(RISULTATI, "apertura_live_trade.json")
P_TRADE_CSV = os.path.join(RISULTATI, "apertura_live_trade.csv")
P_TRADE_MD = os.path.join(RISULTATI, "apertura_live_trade.md")

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

BRIDGE = "http://127.0.0.1:8000"
FEED = "http://127.0.0.1:8001/history"

CHIAVE_ATTESA = "valid_bos_pullback"
STRATEGIA = "valid_bos_pullback_pb5A"
METODO = "A"
# Login e server NON piu' scritti a mano (8 dicembre 2026). Erano i soli due valori del
# progetto che un cambio di conto non poteva raggiungere: gli altri script leggevano gia'
# FBL_LOGIN_DEMO / FBL_SERVER_DEMO, questo no. Misurato il giorno in cui il terminale e'
# passato a FTMO-Demo e tutto si e' fermato. Stessi difetti di esecutore_demo_live.py, cosi'
# i due non possono divergere senza che qualcuno se ne accorga.
LOGIN_ATTESO = str(os.environ.get("FBL_LOGIN_DEMO", "10013846026,1515430247")).split(",")[0].strip()
SERVER_ATTESO = str(os.environ.get("FBL_SERVER_DEMO", "MetaQuotes-Demo,FTMO-Demo")).split(",")[0].strip()
# L'elenco completo, per chi deve accettare piu' di un conto demo.
LOGIN_ATTESI = tuple(x.strip() for x in str(os.environ.get("FBL_LOGIN_DEMO", "10013846026,1515430247")).split(",") if x.strip())
SERVER_ATTESI = tuple(x.strip() for x in str(os.environ.get("FBL_SERVER_DEMO", "MetaQuotes-Demo,FTMO-Demo")).split(",") if x.strip())
MAX_POSIZIONI_STRATEGIA = 5       # tetto del protocollo val_live
MAX_TRADE_CHIUSI = 30             # numero fisso, non si abbassa
RISCHIO_FRAZIONE = 0.005          # 0,50% dell'equity (pb5)
CAP_STOP_PIP = 50.0               # tetto stop del metodo A scelto
RR_MIN_A2 = max(1.0, float(os.environ.get("FBL_RR_MIN_A2", "1.2")))
DISTANZA_MIN_PIP_A2 = float(os.environ.get("FBL_DISTANZA_MIN_PIP_A2", "20.0"))
COMMISSIONE_EUR_LOTTO = 1.50      # per lato
PIP_PER_LATO = 1.0                # slippage per lato
TIMEOUT_GET = float(os.environ.get("FBL_TIMEOUT_GET", "10"))
MODALITA = "LIVE" if os.environ.get("FBL_VAL_LIVE") == "1" else "DRY-RUN"

PASSO_LOTTO = {
    "XAUUSD": 0.01, "XAGUSD": 0.01, "EURUSD": 0.01, "GBPUSD": 0.01,
    "USDJPY": 0.01, "US30": 0.1, "US500": 0.1,
}
PASSO_LOTTO_DEFAULT = 0.01
PIP_SIZE_DEFAULT = 0.0001
VALORE_UNITA_DEFAULT = 100.0

# pb5_report.md §1, §2, §4 — valori che il segnale deve dichiarare per essere idoneo.
METODO_A_ATTESO = {
    "tf": "M15",
    "metodo": "A",
    "sessione": "londra",
    "sessione_utc_da": 7,
    "sessione_utc_a": 16,
    "primo_ritest": True,
    "stop_tipo": "struttura",
    "target_tipo": "struttura",
    "tp1modo": "app",
    "cap_stop_pip": 50.0,
    "rischio_pct": 0.5,
    "gestione": "nessuna",        # nessun BE / stop-profit
    "lotti_fissi": False,         # il vecchio pb1 a lotti fissi e' scartato
}

CAMPI_CSV = [
    "ticket", "strategia", "asset", "ora_apertura_utc", "ora_chiusura_utc",
    "entry", "sl", "tp", "rr_nominale", "rr_dopo_costi", "esito",
    "pl_netto_euro", "motivo_apertura", "motivo_chiusura",
    "direzione", "lotti", "rischio_euro", "sessione", "timeframe",
    "stop_pip", "cap_stop_pip", "metodo", "prezzo_eseguito",
    "fonte_segnali", "id_segnale", "verifica_demo_prima_post",
]

POST_CHIAMATE = 0


# ------------------------------------------------------------------ utilita'

def ora_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def iso_ts(valore) -> str | None:
    try:
        return dt.datetime.fromtimestamp(int(valore), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError, OSError, OverflowError):
        return None


def scrivi_atomico(percorso: str, testo: str) -> None:
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    tmp = os.path.join(os.path.dirname(percorso), ".%s.%d.tmp" % (os.path.basename(percorso), os.getpid()))
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        f.write(testo)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, percorso)


def scrivi_json(percorso: str, oggetto: object) -> None:
    scrivi_atomico(percorso, json.dumps(oggetto, ensure_ascii=False, indent=2) + "\n")


def leggi_json(percorso: str, ripiego):
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError, UnicodeDecodeError):
        return ripiego


def leggi_testo(percorso: str) -> str:
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            return f.read()
    except (OSError, UnicodeDecodeError):
        return ""


def numero(valore) -> float | None:
    if valore is None or isinstance(valore, bool):
        return None
    try:
        n = float(valore)
    except (TypeError, ValueError):
        return None
    if n != n or n in (float("inf"), float("-inf")):
        return None
    return n


def get_json(url: str) -> tuple[object | None, dict, str | None]:
    """Una sola GET; qui non si scrive mai sul conto."""
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_GET) as risposta:
            return json.load(risposta), dict(risposta.headers), None
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError, ValueError) as exc:
        return None, {}, "%s: %s" % (type(exc).__name__, exc)


def post_json(url: str, corpo: dict) -> tuple[dict | None, str | None]:
    """L'UNICO punto che puo' toccare il conto; chiamato solo in modalita' LIVE."""
    global POST_CHIAMATE
    if MODALITA != "LIVE":
        raise RuntimeError("POST bloccata: FBL_VAL_LIVE non e' 1 (DRY-RUN)")
    dati = json.dumps(corpo).encode("utf-8")
    richiesta = urllib.request.Request(
        url, data=dati, headers={"Content-Type": "application/json"}, method="POST"
    )
    POST_CHIAMATE += 1
    try:
        with urllib.request.urlopen(richiesta, timeout=TIMEOUT_GET) as risposta:
            return json.load(risposta), None
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError, ValueError) as exc:
        return None, "%s: %s" % (type(exc).__name__, exc)


def id_segnale(seg: dict) -> str:
    seme = "|".join([
        str(seg.get("asset") or ""), str(seg.get("timeframe") or ""),
        str(seg.get("barra_utc") or ""), str(seg.get("nome_formazione") or ""),
        str(seg.get("timestamp_utc") or ""),
    ])
    return hashlib.sha1(seme.encode("utf-8")).hexdigest()[:12]


# --------------------------------------------------------- fonte unica / strategia

def carica_strategia_attiva() -> tuple[dict, list[str]]:
    """Legge SOLO val_live_stato.json: coda[0] e prossima_strategia devono coincidere."""
    dati = leggi_json(P_STATO, None)
    problemi: list[str] = []
    if not isinstance(dati, dict):
        return {}, ["val_live_stato.json non leggibile: strategia attiva sconosciuta, tutto bloccato"]
    coda = dati.get("coda")
    prossima = str(dati.get("prossima_strategia") or "")
    primo = str(coda[0] or "") if isinstance(coda, list) and coda else ""
    if primo != CHIAVE_ATTESA:
        problemi.append("coda[0]=%r, atteso %r: non si apre una strategia fuori coda" % (primo, CHIAVE_ATTESA))
    if prossima != CHIAVE_ATTESA:
        problemi.append("prossima_strategia=%r, atteso %r" % (prossima, CHIAVE_ATTESA))
    info = {"coda_0": primo, "prossima_strategia": prossima}
    voci = [s for s in (dati.get("strategie") or []) if isinstance(s, dict)
            and s.get("strategia") == CHIAVE_ATTESA] if isinstance(dati.get("strategie"), list) else []
    if voci:
        info["voce_coda"] = voci[0]
    else:
        problemi.append("nessuna voce '%s' in val_live_stato.json" % CHIAVE_ATTESA)
    regole = dati.get("regole") or {}
    if isinstance(regole, dict):
        info["regole"] = regole
    return info, problemi


def carica_metodo_a() -> tuple[dict, list[str]]:
    """Verifica che le sorgenti dichiarino ancora il metodo A con tetto 50 pip."""
    pb5 = leggi_testo(P_PB5)
    pb1 = leggi_testo(P_PB1)
    problemi: list[str] = []
    richiesti_pb5 = [
        "Scelto: metodo A, tetto stop 50 pip",
        "TF M15",
        "sessione Londra 07-16 UTC",
        "primo ritest",
        "stop e target struttura",
        "0.5% dell'equity corrente",
        "una posizione alla volta",
    ]
    for token in richiesti_pb5:
        if token not in pb5:
            problemi.append("pb5_report.md non dichiara piu' %r" % token)
    if "pb1-0586" not in pb1 or "tp1modo | app" not in pb1:
        problemi.append("pb1_report.md non conferma la regola di ingresso pb1-0586 con tp1modo=app")
    return dict(METODO_A_ATTESO), problemi


def verifica_conto() -> dict:
    """Verifica DEMO fail-closed: /health + /account + /positions, tutti GET."""
    esito = {
        "ok": False, "health": None, "account": None, "positions": None,
        "motivi": [], "controlli": {}, "verificato_utc": ora_utc(),
        "urls": {"health": BRIDGE + "/health", "account": BRIDGE + "/account",
                 "positions": BRIDGE + "/positions"},
    }
    health, _, err_h = get_json(BRIDGE + "/health")
    account, _, err_a = get_json(BRIDGE + "/account")
    positions, header_p, err_p = get_json(BRIDGE + "/positions")
    esito["health"], esito["account"], esito["positions"] = health, account, positions

    if err_h:
        esito["motivi"].append("/health non leggibile: " + err_h)
    if err_a:
        esito["motivi"].append("/account non leggibile: " + err_a)
    if err_p:
        esito["motivi"].append("/positions non leggibile: " + err_p)
    if isinstance(health, dict) and health.get("status") != "ok":
        esito["motivi"].append("health.status non e' 'ok'")

    login = ""
    server = ""
    if isinstance(account, dict):
        login = str(account.get("login") or "")
        server = str(account.get("server") or "")
        trade_mode = account.get("trade_mode")
        reale = account.get("reale")
        esito["controlli"] = {
            "login": login, "server": server, "trade_mode": trade_mode,
            "reale": reale, "login_atteso": LOGIN_ATTESO, "server_atteso": SERVER_ATTESO,
            "equity": account.get("equity"), "balance": account.get("balance"),
            "valuta": account.get("currency"),
        }
        if login != LOGIN_ATTESO:
            esito["motivi"].append("login %r diverso da quello demo atteso %s" % (login, LOGIN_ATTESO))
        if server != SERVER_ATTESO:
            esito["motivi"].append("server %r diverso da quello demo atteso %s" % (server, SERVER_ATTESO))
        if trade_mode != 0:
            esito["motivi"].append("trade_mode=%r non e' 0 (DEMO)" % (trade_mode,))
        if reale is not False:
            esito["motivi"].append("reale=%r non e' False" % (reale,))
        if isinstance(health, dict) and isinstance(health.get("mt5_account"), dict):
            h = health["mt5_account"]
            if h.get("login") and str(h["login"]) != login:
                esito["motivi"].append("/health e /account dichiarano login diversi")
            if h.get("server") and str(h["server"]) != server:
                esito["motivi"].append("/health e /account dichiarano server diversi")
    else:
        esito["motivi"].append("/account non ha restituito un oggetto")

    if not isinstance(positions, list):
        esito["motivi"].append("/positions non ha restituito un array")
    else:
        h_login = str(header_p.get("X-MT5-Login") or "")
        if h_login and login and h_login != login:
            esito["motivi"].append("/positions appartiene al login %s, non a %s" % (h_login, login))
        h_server = str(header_p.get("X-MT5-Server") or "")
        if h_server and server and h_server != server:
            esito["motivi"].append("/positions appartiene al server %s, non a %s" % (h_server, server))

    esito["ok"] = not esito["motivi"]
    return esito


def carica_segnali() -> tuple[list[dict], str, dict]:
    """Prima /live/opportunita; se non risponde ok:true, il file. Fonte sempre dichiarata."""
    corpo, _, errore = get_json(BRIDGE + "/live/opportunita")
    if (not errore and isinstance(corpo, dict) and corpo.get("ok") is True
            and isinstance(corpo.get("opportunita"), list)):
        info = {
            "endpoint": BRIDGE + "/live/opportunita", "ok": True,
            "aggiornato_utc": corpo.get("aggiornato_utc"),
            "conteggio_dichiarato": corpo.get("conteggio"),
        }
        return [x for x in corpo["opportunita"] if isinstance(x, dict)], \
            "GET /live/opportunita (ok:true)", info
    info = {
        "endpoint": BRIDGE + "/live/opportunita", "ok": False,
        "errore": errore or ("risposta senza ok:true: %s" % str(corpo)[:200]),
        "file": os.path.relpath(P_SEGNALI, QUI),
    }
    dati = leggi_json(P_SEGNALI, None)
    if not isinstance(dati, list):
        return [], "risultati/OPPORTUNITA_LIVE.json (fallback, NON leggibile)", info
    return [x for x in dati if isinstance(x, dict)], \
        "risultati/OPPORTUNITA_LIVE.json (fallback: /live/opportunita non ok:true)", info


def prezzo_vivo(asset: str, cache: dict) -> tuple[dict | None, str | None]:
    """Ultima close M1 da :8001 con offset UTC dichiarato. Nessun prezzo inventato."""
    if asset in cache:
        return cache[asset]
    url = FEED + "?" + urllib.parse.urlencode({"symbol": asset, "timeframe": "M1", "count": 3})
    corpo, _, errore = get_json(url)
    if errore:
        return None, errore
    if not isinstance(corpo, dict) or corpo.get("ok") is not True or not isinstance(corpo.get("candles"), list):
        return None, "risposta /history non valida"
    offset = corpo.get("utc_offset_seconds_applied")
    if not isinstance(offset, (int, float)) or not (-43200 <= offset <= 50400):
        return None, "utc_offset_seconds_applied non plausibile: %r" % (offset,)
    candele = []
    for c in corpo["candles"]:
        if not isinstance(c, dict):
            continue
        close = numero(c.get("close"))
        try:
            t = int(c.get("time"))
        except (TypeError, ValueError):
            continue
        if close is not None and close > 0:
            candele.append((t, close))
    if not candele:
        return None, "nessuna candela M1 valida"
    candele.sort(key=lambda x: x[0])
    t, close = candele[-1]
    out = {
        "prezzo": close, "timestamp_utc": iso_ts(t), "fonte": url,
        "utc_offset_seconds_applied": offset, "candele_valide": len(candele),
    }
    cache[asset] = (out, None)
    return out, None


# ------------------------------------------------------------------ registro

def carica_registro() -> dict:
    reg = leggi_json(P_TRADE_JSON, None)
    if not isinstance(reg, dict) or not isinstance(reg.get("aperture"), list):
        return {
            "schema": "apertura-live-coda-1", "strategia": STRATEGIA,
            "creato_utc": ora_utc(), "aggiornato_utc": ora_utc(),
            "corsa": {}, "aperture": [], "valutazioni": [],
        }
    return reg


def ticket_gia_registrati(reg: dict) -> set[str]:
    return {str(t.get("ticket")) for t in reg["aperture"]
            if isinstance(t, dict) and t.get("ticket")}


def id_gia_registrati(reg: dict) -> set[str]:
    """Solo segnali gia' aperti davvero: un candidato DRY-RUN resta riutilizzabile."""
    insiemi = {str(t.get("id_segnale")) for t in reg["aperture"] if isinstance(t, dict)}
    insiemi |= {str(v.get("id_segnale")) for v in reg.get("valutazioni", [])
                if isinstance(v, dict) and v.get("esito") == "INVIATO"}
    return insiemi


def posizioni_strategia_aperte(positions: list, reg: dict) -> list[dict]:
    """Solo posizioni attribuibili a STRATEGIA: ticket del registro o commento FBL-PB5A."""
    per_ticket = {str(p.get("ticket")): p for p in positions if isinstance(p, dict)}
    out = []
    for t in reg["aperture"]:
        if (not isinstance(t, dict) or not t.get("ticket")
                or t.get("strategia") != STRATEGIA
                or t.get("esito_finale") in ("CHIUSO", "CHIUSO_SENZA_PL")):
            continue
        if str(t["ticket"]) in per_ticket:
            out.append(t)
    for p in positions:
        if not isinstance(p, dict):
            continue
        if str(p.get("comment") or "").startswith("FBL-PB5A") and not any(
            str(x.get("ticket")) == str(p.get("ticket")) for x in out
        ):
            out.append({"ticket": p.get("ticket"), "sorgente_attribuzione": "comment.posizione"})
    return out


def trade_chiusi_con_pl(reg: dict) -> list[dict]:
    """Solo trade CHIUSI della strategia attiva con P/L leggibile: entrano nei 30."""
    return [t for t in reg["aperture"] if isinstance(t, dict)
            and t.get("strategia") == STRATEGIA and t.get("esito_finale") == "CHIUSO"
            and t.get("pl_netto_euro") is not None]


# ----------------------------------------------------------------- valutazione

def valuta_segnale(seg: dict, metodo: dict, equity: float | None, cache_prezzi: dict) -> dict:
    """Verifica il metodo A pb5 e calcola sizing/RR. Nessun prezzo o segnale inventato."""
    asset = str(seg.get("asset") or "")
    tf = str(seg.get("timeframe") or "")
    formazione = str(seg.get("nome_formazione") or "")
    via = str((seg.get("provenienza") or {}).get("formazione_via") or "")
    val = {
        "id_segnale": id_segnale(seg), "asset": asset, "timeframe": tf,
        "timestamp_utc": seg.get("timestamp_utc"), "barra_utc": seg.get("barra_utc"),
        "nome_formazione": formazione, "sessione": seg.get("sessione"),
        "stato_monitor": seg.get("stato"), "provenienza_via": via,
        "idoneo": False, "motivo": "", "note": [],
        "entry": None, "sl": None, "tp": None, "direzione": None, "stop_pip": None,
        "rr_nominale": None, "rr_dopo_costi": None, "lotti": None,
        "rischio_euro": None, "passo_lotto": PASSO_LOTTO.get(asset, PASSO_LOTTO_DEFAULT),
        "prezzo_vivo": None, "prezzo_vivo_timestamp_utc": None, "prezzo_vivo_fonte": None,
        "scarto_percentuale": None, "esito": "SCARTATO",
    }
    motivi: list[str] = []

    # 1) Il segnale deve DICHIARARE il metodo A: non si deduce da una formazione simile.
    dichiarati = seg.get("parametri")
    config_id = str(seg.get("config_id") or seg.get("configurazione") or seg.get("metodo_id") or "")
    if not isinstance(dichiarati, dict):
        motivi.append(
            "parametri del metodo A NON dichiarati nel segnale (campo 'parametri' assente): "
            "impossibile verificare M15, primo ritest, stop/target struttura, sessione "
            "Londra 07-16 UTC, tetto stop 50 pip, rischio 0,5%, gestione nessuna"
        )
    else:
        for chiave, atteso in metodo.items():
            if chiave not in dichiarati:
                motivi.append("parametro %s del metodo A non dichiarato" % chiave)
            elif dichiarati[chiave] != atteso:
                motivi.append("parametro %s=%r nel segnale, atteso %r" % (chiave, dichiarati[chiave], atteso))
        if str(dichiarati.get("config_ingresso") or "") not in ("", "pb1-0586"):
            motivi.append("config_ingresso=%r diversa da pb1-0586 (sola regola del primo ritest)"
                          % dichiarati.get("config_ingresso"))
        if numero(dichiarati.get("stop_pip_vecchio")) == 154:
            motivi.append("dichiarato stop 154 pip del vecchio metodo: non e' piu' ammesso")
    if config_id and config_id.upper() not in ("PB5A", "PB5-A", "A", "PB5_METODO_A"):
        motivi.append("metodo_id=%r diverso dal metodo A di pb5" % config_id)
    if not config_id:
        motivi.append("metodo_id del metodo A pb5 non dichiarato nel segnale")

    if tf != "M15":
        motivi.append("timeframe %r diverso da M15 richiesto dal metodo A" % tf)
    sessione = str(seg.get("sessione") or "")
    sessione_lower = sessione.lower()
    if "londra" not in sessione_lower and "london" not in sessione_lower:
        motivi.append("sessione %r: il metodo A richiede Londra 07-16 UTC" % sessione)
    ts = str(seg.get("timestamp_utc") or seg.get("barra_utc") or "")
    try:
        ora_barra = dt.datetime.strptime(ts[:16], "%Y-%m-%dT%H:%M").hour
        if not (7 <= ora_barra < 16):
            motivi.append("ora UTC %s fuori dalla finestra Londra 07-16 UTC" % ts)
    except (ValueError, TypeError):
        motivi.append("timestamp UTC del segnale non leggibile: finestra Londra non verificabile")
    if (seg.get("stato") or "") == "scartata":
        motivi.append("gia' scartata dal monitor: %s" % (seg.get("motivo") or "motivo non dichiarato"))
    if formazione not in ("bos_pullback", "pb5_a", "primo_ritest"):
        val["note"].append(
            "formazione %r non etichettata come primo ritest pb5A: serve la dichiarazione "
            "dei parametri, non una formazione simile" % formazione
        )

    # 2) Livelli reali del segnale; stop/target dalla struttura dichiarata, non da RR.
    entry = numero(seg.get("entry"))
    sl = numero(seg.get("sl"))
    tp = numero(seg.get("tp"))
    direzione = seg.get("direzione")
    val.update({"entry": entry, "sl": sl, "tp": tp, "direzione": direzione})
    if entry is None or sl is None or tp is None or direzione not in (1, -1):
        motivi.append("entry/SL/TP o direzione mancanti o non validi")
    else:
        if direzione == 1 and not (sl < entry < tp):
            motivi.append("livelli non coerenti per LONG")
        if direzione == -1 and not (sl > entry > tp):
            motivi.append("livelli non coerenti per SHORT")
        pip_raw = numero(seg.get("pip_size"))
        if pip_raw is None or pip_raw <= 0:
            motivi.append(f"A2_RIFIUTATO: RR/distanza non calcolabili (dati mancanti) — asset={asset} (pip_size mancante/non valido)")
            pip = None
        else:
            pip = pip_raw
        valore = numero(seg.get("valore_unita_euro")) or VALORE_UNITA_DEFAULT
        distanza = abs(entry - sl)
        reward = abs(tp - entry)
        stop_pip = distanza / pip if pip and pip > 0 else None
        val["stop_pip"] = round(stop_pip, 2) if stop_pip is not None else None
        # A2 checks
        if pip is None or pip <= 0 or distanza <= 0 or stop_pip is None:
            if not any("A2_RIFIUTATO" in m for m in motivi):
                motivi.append(f"A2_RIFIUTATO: RR/distanza non calcolabili (dati mancanti) — asset={asset}")
        else:
            if stop_pip < DISTANZA_MIN_PIP_A2:
                motivi.append(
                    f"A2_RIFIUTATO (distanza): dist_pip={stop_pip:.4f}, soglia={DISTANZA_MIN_PIP_A2:.2f}, "
                    f"asset={asset}, comment=A2 iniziale"
                )
        # REGOLA ESPLICITA: tetto stop 50 pip
        if stop_pip is not None and stop_pip > CAP_STOP_PIP:
            motivi.append("STOP %.2f pip OLTRE il tetto di %.0f pip del metodo A: NON APRIRE; "
                          "il vecchio stop 154 pip non e' ammesso" % (stop_pip, CAP_STOP_PIP))
        if distanza <= 0:
            motivi.append("distanza entry-stop non positiva")
        if pip and pip > 0 and distanza > 0 and stop_pip is not None and stop_pip >= DISTANZA_MIN_PIP_A2:
            # Only compute RR/sizing if A2 distance passed (or at least distance is ok); but we already added A2 distance reason if <20
            pass  # fall through
        if pip and pip > 0 and distanza > 0:
            costo_price = 2.0 * PIP_PER_LATO * pip + 2.0 * COMMISSIONE_EUR_LOTTO / valore
            val["rr_nominale"] = round(reward / distanza, 4)
            val["rr_dopo_costi"] = round((reward - costo_price) / (distanza + costo_price), 4)
            rr_nominale = val["rr_nominale"]
            import math as _math
            if rr_nominale is None or not _math.isfinite(rr_nominale):
                if not any("A2_RIFIUTATO" in m for m in motivi):
                    motivi.append(f"A2_RIFIUTATO: RR/distanza non calcolabili (dati mancanti) — asset={asset}")
            elif rr_nominale < RR_MIN_A2:
                motivi.append(
                    f"A2_RIFIUTATO (RR): rr={rr_nominale:.4f}, soglia={RR_MIN_A2:.2f}, "
                    f"asset={asset}, comment=A2 iniziale"
                )
            passo = val["passo_lotto"]
            sr = calcola_lotti_per_rischio(
                equity, distanza, valore,
                frazione_rischio=RISCHIO_FRAZIONE,
                passo_lotto=passo,
                lotto_minimo=passo,
            )
            val.update({
                "lotti": sr["lotti"],
                "passo_lotto": passo,
                "rischio_euro": sr["rischio_euro_effettivo"],
                "rischio_euro_obiettivo": sr["rischio_euro_obiettivo"],
            })
            if sr["scartato"]:
                motivi.append(sr["motivo"] or "sizing scartato")

    vivo, err_vivo = prezzo_vivo(asset, cache_prezzi)
    if vivo is None:
        motivi.append("prezzo vivo M1 non disponibile: %s" % err_vivo)
    else:
        val.update({
            "prezzo_vivo": vivo["prezzo"], "prezzo_vivo_timestamp_utc": vivo["timestamp_utc"],
            "prezzo_vivo_fonte": vivo["fonte"],
            "prezzo_vivo_offset_utc": vivo["utc_offset_seconds_applied"],
        })
        if entry is not None and entry > 0:
            scarto = abs(vivo["prezzo"] - entry) / entry * 100.0
            val["scarto_percentuale"] = round(scarto, 4)
            if scarto > 1.0:
                motivi.append("segnale vecchio: scarto %.2f%% dal prezzo vivo, oltre l'1%%" % scarto)

    if motivi:
        val["motivo"] = "; ".join(motivi)
        return val
    val["idoneo"] = True
    val["esito"] = "CANDIDATO"
    val["motivo"] = ("metodo A pb5 verificato: M15 Londra 07-16 UTC, primo ritest, stop e target "
                     "struttura, stop %.2f pip (<=50), RR nominale %s, RR dopo costi %s, "
                     "lotti %s per %.2f EUR (0,50%% equity)" % (
                         val["stop_pip"], val["rr_nominale"], val["rr_dopo_costi"],
                         val["lotti"], val["rischio_euro"] or 0.0))
    return val


# ------------------------------------------------------------------- esiti P/L

def aggiorna_esiti(reg: dict, verifica_ok: bool) -> tuple[int, int]:
    """Legge P/L da /positions e /account_history. P/L non leggibile NON diventa zero."""
    pending = [t for t in reg["aperture"] if isinstance(t, dict) and t.get("ticket")
               and t.get("strategia") == STRATEGIA and t.get("esito") in ("INVIATO", "APERTO")]
    if not pending:
        return 0, 0
    if not verifica_ok:
        for t in pending:
            t["motivo_chiusura"] = "aggiornamento sospeso: conto DEMO non verificato"
        return 0, 0

    posizioni, _, err_p = get_json(BRIDGE + "/positions")
    if err_p or not isinstance(posizioni, list):
        posizioni = []
    ora = dt.datetime.now(dt.timezone.utc)
    from_ts = int(ora.timestamp()) - 60 * 24 * 3600
    for t in pending:
        try:
            ts = dt.datetime.strptime(str(t.get("ora_apertura_utc")), "%Y-%m-%dT%H:%M:%SZ")
            from_ts = min(from_ts, int(ts.replace(tzinfo=dt.timezone.utc).timestamp()) - 3600)
        except (ValueError, TypeError):
            pass
    storico, _, err_s = get_json(BRIDGE + "/account_history?" + urllib.parse.urlencode(
        {"from_ts": from_ts, "to_ts": int(ora.timestamp()) + 86400}
    ))
    if err_s or not isinstance(storico, dict) or not isinstance(storico.get("closed"), list):
        storico = {"closed": []}

    chiuse: dict[str, dict] = {}
    for d in storico["closed"]:
        if not isinstance(d, dict):
            continue
        for chiave in ("positionId", "ticket", "deal"):
            if d.get(chiave) is not None:
                chiuse.setdefault(str(d[chiave]), d)
    aperte = {str(p.get("ticket")): p for p in posizioni if isinstance(p, dict)}

    aggiornati = 0
    non_leggibili = 0
    for t in pending:
        ticket = str(t["ticket"])
        chiusa = chiuse.get(ticket)
        if chiusa is None and t.get("deal"):
            chiusa = chiuse.get(str(t["deal"]))
        if chiusa is not None:
            valori = [numero(chiusa.get(k)) for k in ("profit", "swap", "commission")]
            if any(v is None for v in valori):
                t.update({"esito": "P/L_NON_LEGGIBILE", "esito_finale": "CHIUSO_SENZA_PL",
                          "pl_netto_euro": None,
                          "motivo_chiusura": ("P/L non leggibile da /account_history: "
                                              "profit/swap/commission mancanti; NON conteggiato come zero")})
                non_leggibili += 1
                aggiornati += 1
                continue
            pl = round(sum(valori) + (numero(chiusa.get("fee")) or 0.0), 4)
            ragione = str(chiusa.get("reason") or "").upper()
            toll = max(2 * (numero(t.get("pip_size")) or PIP_SIZE_DEFAULT), 0.02)
            prezzo_chiusura = numero(chiusa.get("priceClose"))
            toccato_sl = (prezzo_chiusura is not None and t.get("sl") is not None
                          and abs(prezzo_chiusura - float(t["sl"])) <= toll)
            toccato_tp = (prezzo_chiusura is not None and t.get("tp") is not None
                          and abs(prezzo_chiusura - float(t["tp"])) <= toll)
            esito = "WIN" if pl > 0.005 else ("LOSS" if pl < -0.005 else "BE")
            if ragione == "TP" or toccato_tp:
                causa = "target struttura raggiunto (deal: %s)" % (ragione or "prezzo uguale al TP")
            elif ragione == "SL" or toccato_sl:
                causa = "stop struttura colpito (deal: %s)" % (ragione or "prezzo uguale allo SL")
            else:
                causa = "chiusura broker motivo=%s, letto da /account_history" % (ragione or "non dichiarato")
            t.update({
                "esito": esito, "esito_finale": "CHIUSO", "pl_netto_euro": pl,
                "ora_chiusura_utc": iso_ts(chiusa.get("timeClose")),
                "prezzo_chiusura": prezzo_chiusura, "motivo_chiusura": causa,
                "motivo_chiusura_normalizzato": _normalizza_motivo_chiusura(causa) or (
                    "TP" if (ragione == "TP" or toccato_tp) else ("SL" if (ragione == "SL" or toccato_sl) else "altro")
                ),
                "durata_secondi": (int(chiusa.get("timeClose", 0)) - int(chiusa.get("timeOpen", 0))),
            })
            aggiornati += 1
            continue
        p = aperte.get(ticket)
        if p is not None:
            profitto = numero(p.get("profit"))
            swap = numero(p.get("swap"))
            comm = numero(p.get("commission"))
            non_realizzato = None if any(v is None for v in (profitto, swap)) else round(
                profitto + swap + (comm or 0.0), 4)
            t.update({
                "esito": "APERTO", "esito_finale": "APERTO",
                "pl_non_realizzato_euro": non_realizzato,
                "motivo_chiusura": ("ancora aperta: P/L non realizzato letto da GET /positions; "
                                    "non entra nei 30 trade chiusi"),
            })
            aggiornati += 1
            continue
        t.update({"esito": "P/L_NON_LEGGIBILE", "esito_finale": "CHIUSO_SENZA_PL",
                  "pl_netto_euro": None,
                  "motivo_chiusura": ("ticket non in /positions ne' in /account_history: "
                                      "P/L non leggibile, NON conteggiato come zero")})
        non_leggibili += 1
        aggiornati += 1
    return aggiornati, non_leggibili


# ------------------------------------------------------------------- invio

def invia_ordine(val: dict, commento: str) -> tuple[dict | None, str | None, dict]:
    """Ultima verifica DEMO subito prima di UN POST /order/market."""
    verifica = verifica_conto()
    dettaglio = {
        "ok": verifica["ok"], "verificato_utc": verifica["verificato_utc"],
        "login": (verifica.get("controlli") or {}).get("login"),
        "server": (verifica.get("controlli") or {}).get("server"),
        "trade_mode": (verifica.get("controlli") or {}).get("trade_mode"),
        "reale": (verifica.get("controlli") or {}).get("reale"),
        "motivi": verifica["motivi"],
    }
    if not verifica["ok"]:
        return None, "verifica DEMO prima della POST fallita: " + "; ".join(verifica["motivi"]), dettaglio
    corpo = {
        "symbol": val["asset"],
        "side": "BUY" if val["direzione"] == 1 else "SELL",
        "volume": val["lotti"],
        "sl": val["sl"],
        "tp": val["tp"],
        "comment": commento[:31],
        "senzaConferma": True,   # il ponte lo ignora; resta come traccia
    }
    risposta, errore = post_json(BRIDGE + "/order/market", corpo)
    if errore or not isinstance(risposta, dict) or not risposta.get("ticket"):
        return None, "POST /order/market rifiutata: %s" % (errore or str(risposta)[:200]), dettaglio
    return risposta, None, dettaglio


# ------------------------------------------------------------------ scritture

def nuova_riga_trade(val: dict, risposta: dict, verifica_dett: dict, fonte: str, metodo: dict) -> dict:
    return {
        "ticket": risposta.get("ticket"), "deal": risposta.get("deal"),
        "strategia": STRATEGIA,
        "nome_formazione": val.get("nome_formazione") or STRATEGIA,
        "fonte_attribuzione": "val_live_stato.json (segnale coda, ticket assegnato all'apertura)",
        "asset": val["asset"], "timeframe": val["timeframe"],
        "ora_apertura_utc": ora_utc(), "ora_chiusura_utc": None,
        "entry": val["entry"], "sl": val["sl"], "tp": val["tp"],
        "prezzo_eseguito": risposta.get("price"), "volume_eseguito": risposta.get("volume"),
        "direzione": "LONG" if val["direzione"] == 1 else "SHORT",
        "lotti": val["lotti"], "passo_lotto": val["passo_lotto"],
        "rischio_euro": val["rischio_euro"], "sessione": val["sessione"],
        "rr_nominale": val["rr_nominale"], "rr_dopo_costi": val["rr_dopo_costi"],
        "stop_pip": val["stop_pip"], "cap_stop_pip": CAP_STOP_PIP, "metodo": METODO,
        "gestione": "nessuna (pb5: nessun BE ne' stop-profit)",
        "esito": "INVIATO", "esito_finale": "APERTO", "pl_netto_euro": None,
        "pl_non_realizzato_euro": None,
        "motivo_apertura": ("primo ritest M15 Londra 07-16 UTC, stop e target struttura, "
                            "metodo A pb5: " + val["motivo"]),
        "motivo_chiusura": None,
        "motivo_chiusura_normalizzato": None,
        "id_segnale": val["id_segnale"], "timestamp_segnale_utc": val["timestamp_utc"],
        "barra_utc": val["barra_utc"], "fonte_segnali": fonte,
        "provenienza_via": val["provenienza_via"],
        "prezzo_vivo": val["prezzo_vivo"], "prezzo_vivo_timestamp_utc": val["prezzo_vivo_timestamp_utc"],
        "prezzo_vivo_fonte": val["prezzo_vivo_fonte"],
        "verifica_demo_prima_post": verifica_dett,
        "parametri_applicati": metodo,
        "chiamate_post_cumulative": POST_CHIAMATE,
    }


def scrivi_registro(reg: dict) -> None:
    scrivi_json(P_TRADE_JSON, reg)

    with open(P_TRADE_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI_CSV, extrasaction="ignore")
        w.writeheader()
        for t in reg["aperture"]:
            riga = {k: t.get(k) for k in CAMPI_CSV}
            riga["strategia"] = STRATEGIA
            w.writerow(riga)

    corsa = reg.get("corsa") or {}
    verifiche = corsa.get("verifica_demo") or {}
    conteggi = corsa.get("conteggi") or {}
    righe = [
        "# Aperture LIVE demo — %s (una strategia alla volta)" % STRATEGIA, "",
        "Aggiornato: **%s** · modalita' **%s**." % (reg.get("aggiornato_utc"), corsa.get("modalita")), "",
        "**Fonte unica della strategia attiva:** `risultati/val_live_stato.json` "
        "(`coda[0]` e `prossima_strategia`).", "",
        "Metodo: **pb5 A** — primo ritest M15 in Londra 07-16 UTC, stop e target struttura, "
        "tetto stop 50 pip, rischio 0,50% equity, una posizione per segnale, nessun BE. "
        "Il vecchio pb1-0586 a lotti fissi e stop 154 pip NON e' usato.", "",
        "Regola: conto **DEMO** verificato in sola lettura; in DRY-RUN **zero POST**. "
        "Nessun ordine reale, nessuna chiusura, nessuna modifica ad app/ponte.", "",
        "## Strategia attiva (da val_live_stato.json)", "",
    ]
    for k, v in (corsa.get("strategia_attiva") or {}).items():
        righe.append("- **%s:** %s" % (k, json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list)) else v))
    righe += ["", "## Parametri metodo A applicati", "", "| Parametro | Valore |", "|---|---|"]
    for k, v in (reg.get("parametri") or {}).items():
        righe.append("| %s | %s |" % (k, v))
    righe += ["", "## Corsa", "",
              "- **Fonte segnali:** %s" % corsa.get("fonte_segnali"),
              "- **Dettaglio fonte:** %s" % json.dumps(corsa.get("fonte_info"), ensure_ascii=False),
              "- **Verifica DEMO iniziale:** %s" % ("OK" if verifiche.get("ok") else "FALLITA — tutto bloccato"),
              "- **Controlli conto:** %s" % json.dumps(verifiche.get("controlli"), ensure_ascii=False),
              "- **Motivi blocco:** %s" % (verifiche.get("motivi") or "nessuno"),
              "- **Blocchi strategia/metodo:** %s" % (
                  (corsa.get("problemi_strategia") or []) + (corsa.get("problemi_metodo") or [])),
              "- **Chiamate POST:** %s" % corsa.get("chiamate_post"), "",
              "## Conteggi", "", "| Misura | Valore |", "|---|---:|"]
    for k, v in conteggi.items():
        righe.append("| %s | %s |" % (k, v))

    righe += ["", "## Aperture registrate", ""]
    if reg["aperture"]:
        righe += ["| Ticket | Asset | Apertura UTC | Chiusura UTC | Entry | SL | TP | Stop pip | RR | RR dopo costi | Esito | P/L netto |",
                  "|---|---|---|---|---:|---:|---:|---:|---:|---:|---|---:|"]
        for t in reg["aperture"]:
            righe.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
                t.get("ticket"), t.get("asset"), t.get("ora_apertura_utc"),
                t.get("ora_chiusura_utc") or "—", t.get("entry"), t.get("sl"), t.get("tp"),
                t.get("stop_pip"), t.get("rr_nominale"), t.get("rr_dopo_costi"), t.get("esito"),
                ("NON LEGGIBILE" if t.get("pl_netto_euro") is None else t.get("pl_netto_euro"))))
    else:
        righe.append("Nessuna apertura: zero ticket registrati in questa corsa.")

    righe += ["", "## Segnali esaminati e motivi", ""]
    valutazioni = reg.get("valutazioni") or []
    if valutazioni:
        righe += ["| ID segnale | Asset | TF | Formazione | Ora UTC | Idoneo A | Esito | Motivo |",
                  "|---|---|---|---|---|---|---|---|"]
        for v in valutazioni:
            motivo = str(v.get("motivo") or "").replace("|", "/")
            righe.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                v.get("id_segnale"), v.get("asset"), v.get("timeframe"),
                v.get("nome_formazione"), v.get("timestamp_utc"),
                "sì" if v.get("idoneo") else "no", v.get("esito"), motivo[:400]))
    else:
        righe.append("Nessun segnale esaminato.")

    chiusi = trade_chiusi_con_pl(reg)
    n = len(chiusi)
    if n < MAX_TRADE_CHIUSI:
        verdetto = "CAMPIONE INSUFFICIENTE (%d/%d trade chiusi con P/L leggibile)" % (n, MAX_TRADE_CHIUSI)
    else:
        pl = [float(t["pl_netto_euro"]) for t in chiusi]
        win = sum(1 for x in pl if x > 0)
        loss = sum(1 for x in pl if x < 0)
        verdetto = "CONFERMATA LIVE" if sum(pl) / n > 0 and win > loss else "NON CONFERMATA"
    righe += ["", "## Stato del campione", "",
              "- **Verdetto:** %s" % verdetto,
              "- Il P/L non leggibile non viene mai conteggiato come zero.", ""]
    scrivi_atomico(P_TRADE_MD, "\n".join(righe))


# --------------------------------------------------------------------- main

def main() -> int:
    print("=== apertura_live_coda — %s — %s ===" % (STRATEGIA, MODALITA))

    attiva, problemi_strategia = carica_strategia_attiva()
    print("Strategia attiva da val_live_stato.json: %s" % attiva.get("coda_0"))
    for m in problemi_strategia:
        print("  BLOCCO STRATEGIA: " + m)

    metodo, problemi_metodo = carica_metodo_a()
    for m in problemi_metodo:
        print("  BLOCCO METODO: " + m)

    verifica = verifica_conto()
    print("Verifica DEMO: %s" % ("OK" if verifica["ok"] else "FALLITA → nessun invio"))
    for m in verifica["motivi"]:
        print("  BLOCCO CONTO: " + m)

    segnali, fonte, info_fonte = carica_segnali()
    print("Fonte segnali: %s (%d voci)" % (fonte, len(segnali)))

    reg = carica_registro()
    aggiornati, non_leggibili = aggiorna_esiti(reg, verifica["ok"])
    print("Aggiornamento esiti: %d ticket, %d con P/L non leggibile" % (aggiornati, non_leggibili))

    aperti = posizioni_strategia_aperte(verifica["positions"] or [], reg)
    chiusi = trade_chiusi_con_pl(reg)
    slot = MAX_POSIZIONI_STRATEGIA - len(aperti)
    print("Posizioni aperte %s: %d/%d — slot %d — trade chiusi con P/L: %d/%d" % (
        STRATEGIA, len(aperti), MAX_POSIZIONI_STRATEGIA, slot, len(chiusi), MAX_TRADE_CHIUSI))

    gia_ticket = ticket_gia_registrati(reg)
    gia_id = id_gia_registrati(reg)
    cache_prezzi: dict = {}
    equity = numero((verifica.get("account") or {}).get("equity"))
    valutazioni: list[dict] = []
    candidati = 0
    inviati = 0
    non_inviati = 0
    idonei = 0
    conteggi_formazioni: collections.Counter = collections.Counter()

    segnali_ordinati = sorted(segnali, key=lambda s: str(s.get("timestamp_utc") or ""), reverse=True)
    for seg in segnali_ordinati:
        conteggi_formazioni[str(seg.get("nome_formazione") or "?")] += 1
        sid = id_segnale(seg)
        if sid in gia_id:
            continue
        val = valuta_segnale(seg, metodo, equity, cache_prezzi)
        val["esito"] = "IDONEO" if val["idoneo"] else "SCARTATO"
        valutazioni.append(val)
        if not val["idoneo"]:
            non_inviati += 1
            print("  SCARTATO %s %s %s: %s" % (
                val["asset"], val["timeframe"], val["nome_formazione"], val["motivo"][:150]))
            continue
        idonei += 1
        blocchi = []
        if problemi_strategia:
            blocchi.append("strategia attiva non conforme: " + "; ".join(problemi_strategia))
        if problemi_metodo:
            blocchi.append("sorgente metodo A non conforme: " + "; ".join(problemi_metodo))
        if not verifica["ok"]:
            blocchi.append("conto DEMO non verificato")
        if len(chiusi) >= MAX_TRADE_CHIUSI:
            blocchi.append("campione completato: %d/%d" % (len(chiusi), MAX_TRADE_CHIUSI))
        if slot <= 0:
            blocchi.append("tetto %d posizioni aperte della strategia raggiunto" % MAX_POSIZIONI_STRATEGIA)
        # pb5 §1: una posizione alla volta; i segnali sovrapposti si scartano, non si differiscono.
        if aperti:
            blocchi.append("pb5: una posizione alla volta (gia' %d aperta: ticket %s)" % (
                len(aperti), aperti[0].get("ticket")))
        if blocchi:
            val["esito"] = "NON INVIATO"
            val["motivo"] = "; ".join(blocchi)
            non_inviati += 1
            print("  NON INVIATO %s: %s" % (val["asset"], val["motivo"][:160]))
            continue

        if MODALITA == "DRY-RUN":
            candidati += 1
            val["esito"] = "CANDIDATO_DRY_RUN"
            print("  CANDIDATO %s %s entry=%s SL=%s TP=%s stop=%.2f pip lotti=%s rischio=%.2f EUR "
                  "(nessuna POST)" % (val["asset"], val["timeframe"], val["entry"], val["sl"],
                                      val["tp"], val["stop_pip"] or 0.0, val["lotti"],
                                      val["rischio_euro"] or 0.0))
            continue

        commento = "FBL-PB5A-%s" % sid[:8]
        risposta, errore, dettaglio = invia_ordine(val, commento)
        if errore:
            val["esito"] = "NON INVIATO"
            val["motivo"] = errore
            val["verifica_demo_prima_post"] = dettaglio
            non_inviati += 1
            print("  NON INVIATO %s: %s" % (val["asset"], errore[:160]))
            continue
        if str(risposta.get("ticket")) in gia_ticket:
            val["esito"] = "DUPLICATO"
            val["motivo"] = "ticket gia' nel registro: dedup"
            non_inviati += 1
            continue
        riga = nuova_riga_trade(val, risposta, dettaglio, fonte, metodo)
        reg["aperture"].append(riga)
        gia_ticket.add(str(riga["ticket"]))
        gia_id.add(sid)
        val["esito"] = "INVIATO"
        val["ticket"] = riga["ticket"]
        inviati += 1
        slot -= 1
        aperti.append(riga)
        print("  INVIATO ticket=%s %s lotti=%s prezzo=%s" % (
            riga["ticket"], val["asset"], val["lotti"], riga["prezzo_eseguito"]))

    conteggi = {
        "segnali_esaminati": len(valutazioni),
        "formazioni_viste": dict(conteggi_formazioni.most_common()),
        "segnali_idonei_metodo_A": idonei,
        "candidati_dry_run": candidati,
        "aperture_inviate_ora": inviati,
        "non_inviati": non_inviati,
        "aperture_totali_registro": len(reg["aperture"]),
        "posizioni_aperte_strategia": len(aperti),
        "slot_disponibili": slot,
        "trade_chiusi_con_pl": len(chiusi),
        "trade_chiusi_requisito": MAX_TRADE_CHIUSI,
        "esiti_aggiornati": aggiornati,
        "pl_non_leggibili": non_leggibili,
        "chiamate_post": POST_CHIAMATE,
    }
    reg["aggiornato_utc"] = ora_utc()
    reg["strategia"] = STRATEGIA
    reg["parametri"] = metodo
    reg["corsa"] = {
        "modalita": MODALITA, "eseguita_utc": ora_utc(), "strategia": STRATEGIA,
        "strategia_attiva": attiva, "fonte_segnali": fonte, "fonte_info": info_fonte,
        "verifica_demo": verifica, "problemi_strategia": problemi_strategia,
        "problemi_metodo": problemi_metodo, "conteggi": conteggi,
        "chiamate_post": POST_CHIAMATE,
    }
    reg["valutazioni"] = valutazioni
    scrivi_registro(reg)

    print("Segnali esaminati: %d — idonei metodo A: %d — candidati dry-run: %d — inviati: %d" % (
        len(valutazioni), idonei, candidati, inviati))
    print("POST fatte: %d — file: %s" % (
        POST_CHIAMATE, ", ".join(os.path.relpath(p, QUI) for p in (P_TRADE_JSON, P_TRADE_CSV, P_TRADE_MD))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
