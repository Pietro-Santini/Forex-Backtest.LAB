"""Chiude (o protegge) le posizioni DEMO aperte PRIMA dell'apertura delle sessioni.

REGOLA NON NEGOZIABILE: la modalita' di DEFAULT e' DRY-RUN. In DRY-RUN si fanno
SOLO GET in lettura (/health, /account, /positions su :8000 e /history su :8001)
e si scrivono SOLO i due file dentro ``risultati/``. Nessuna POST.

L'invio reale avviene SOLO se ``FBL_CHIUDI_SESSIONE=1``, dentro la finestra dei
5 minuti precedenti l'apertura, dopo una NUOVA verifica che il conto e' DEMO,
senza ripetere una chiusura gia' tentata e fino al tetto giornaliero.

Endpoint usati (letti in sola lettura da installer_build/build/bridge.py):
  GET  :8000/health      -> status, mt5_account
  GET  :8000/account     -> login, server, trade_mode, reale, balance, equity
  GET  :8000/positions   -> array di posizioni; X-MT5-Login/Server negli header
  GET  :8001/history     -> M1 veri (symbol, timeframe, count); time = unix UTC
  POST :8000/order/close -> CloseRequest {"ticket": int}
  POST :8000/order/modify-> ModifyRequest {"ticket": int, "sl": float}

Convenzioni orarie (dichiarate, non indovinate):
  - ``dati/MANIFESTO-MULTIASSET.json``: i `time` del ponte sono gia' secondi unix
    UTC e ``utc_offset_seconds_applied`` e' l'offset del SERVER broker (UTC+2),
    NON l'ora del dispositivo. L'app mostra sempre l'ora LOCALE (Europe/Rome).
  - Su questo Windows ``zoneinfo.TZPATH`` e' vuoto e ``tzdata`` non e' installato
    (misurato il 30 novembre 2026): le regole DST sono quindi DICHIARATE
    esplicitamente qui sotto, senza dipendenze esterne.

Uso:
    python laboratorio/ricerca_strategie/chiudi_sessione_live.py            # DRY-RUN
    python laboratorio/ricerca_strategie/chiudi_sessione_live.py --selftest # prove locali

Parametri via variabile d'ambiente (default dichiarati qui):
  FBL_CHIUDI_SESSIONE       "1" abilita l'invio reale; qualsiasi altro valore = DRY-RUN
  FBL_LOGIN_DEMO            10013846026   login demo atteso (misurato)
  FBL_SERVER_DEMO           MetaQuotes-Demo
  FBL_TIMEOUT_GET           10            timeout GET/POST in secondi
  FBL_FINESTRA_MINUTI       5             minuti prima dell'apertura in cui agire
  FBL_CANDLE_M1             90            candele M1 lette per asset (una GET)
  FBL_PL_CHIUDI_MIN         5.0           P/L netto minimo in EUR per CHIUDI
  FBL_PL_BE_MIN             0.5           P/L minimo per proporre SL a break-even
  FBL_TARGET_VICINO_PIP     5.0           target entro tanti pip = "vicino"
  FBL_VOL_RATIO_MAX         2.0           volatilita' M1 recente / baseline
  FBL_VOL_PIP_MAX           30.0          range M1 assoluto in pip
  FBL_MAX_CHIUSURE_GIORNO   10            tetto giornaliero configurabile

Nessun prezzo viene inventato: se /history non risponde, la volatilita' resta null
e la decisione e' presa solo sui dati certi, dichiarando il dato mancante.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import math
import os
import statistics
import sys
import urllib.error
import urllib.parse
import urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))
RISULTATI = os.path.join(QUI, "risultati")
P_JSON = os.path.join(RISULTATI, "OSSERVAZIONI_SESSIONI_LIVE.json")
P_MD = os.path.join(RISULTATI, "OSSERVAZIONI_SESSIONI_LIVE.md")
P_SPREAD = os.path.join(RISULTATI, "SPREAD_APERTURA_SESSIONE.json")
P_MANIFESTO = os.path.join(QUI, "dati", "MANIFESTO-MULTIASSET.json")

# La console di Windows e' spesso cp1252: testi italiani con accenti o frecce
# non devono mai far cadere il programma prima di scrivere i registri.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

UTC = dt.timezone.utc

BRIDGE = "http://127.0.0.1:8000"
FEED = "http://127.0.0.1:8001/history"

LOGIN_ATTESO = str(os.environ.get("FBL_LOGIN_DEMO", "10013846026"))
SERVER_ATTESO = os.environ.get("FBL_SERVER_DEMO", "MetaQuotes-Demo")
ABILITATO = os.environ.get("FBL_CHIUDI_SESSIONE") == "1"
MODALITA = "LIVE" if ABILITATO else "DRY-RUN"
TIMEOUT_GET = float(os.environ.get("FBL_TIMEOUT_GET", "10"))
FINESTRA_MIN = float(os.environ.get("FBL_FINESTRA_MINUTI", "5"))
# Minuti DOPO l'apertura in cui lo spread osservato e' ancora "spread di apertura
# sessione" (comportamento dichiarato: la registrazione guarda indietro di questi
# minuti, non la prossima apertura).
MINUTI_DOPO_APERTURA = float(os.environ.get("FBL_MINUTI_DOPO_APERTURA", "5"))
CANDLE_M1 = int(os.environ.get("FBL_CANDLE_M1", "90"))
PL_CHIUDI_MIN = float(os.environ.get("FBL_PL_CHIUDI_MIN", "5.0"))
PL_BE_MIN = float(os.environ.get("FBL_PL_BE_MIN", "0.5"))
TARGET_VICINO_PIP = float(os.environ.get("FBL_TARGET_VICINO_PIP", "5.0"))
VOL_RATIO_MAX = float(os.environ.get("FBL_VOL_RATIO_MAX", "2.0"))
VOL_PIP_MAX = float(os.environ.get("FBL_VOL_PIP_MAX", "30.0"))
MAX_CHIUSURE_GIORNO = int(os.environ.get("FBL_MAX_CHIUSURE_GIORNO", "10"))
MINUTI_FOLLOWUP = (5, 15, 30)

PIP_DICHIARATI = {
    "EURUSD": 0.0001, "GBPUSD": 0.0001, "AUDUSD": 0.0001,
    "USDCAD": 0.0001, "USDCHF": 0.0001, "NZDUSD": 0.0001, "EURGBP": 0.0001,
    "USDJPY": 0.01, "EURJPY": 0.01, "GBPJPY": 0.01,
    "XAUUSD": 0.01, "XAGUSD": 0.01, "US30": 0.01, "DJI": 0.01, "US500": 0.01,
}
PIP_DEFAULT = 0.0001

# Contatore processuale: in DRY-RUN resta necessariamente a zero.
POST_CHIAMATE = 0


# ------------------------------------------------------------------ utilita'

def ora_utc() -> str:
    return dt.datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def iso_ts(ts) -> str | None:
    try:
        return dt.datetime.fromtimestamp(int(ts), UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (TypeError, ValueError, OSError, OverflowError):
        return None


def parse_utc(testo) -> dt.datetime | None:
    try:
        return dt.datetime.strptime(str(testo), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
    except (TypeError, ValueError):
        return None


def scrivi_atomico(percorso: str, testo: str) -> None:
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    tmp = os.path.join(os.path.dirname(percorso), f".{os.path.basename(percorso)}.{os.getpid()}.tmp")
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
    except (OSError, ValueError):
        return ripiego


def numero(valore, positivo: bool = True) -> float | None:
    """Prezzo/volume validi solo se il valore c'e' ed e' finito.

    Con ``positivo=False`` si usano quantita' che possono essere negative o nulle
    (P/L, commissioni). ``Number(null)===0`` non si applica qui: prima si guarda
    che il valore ci sia, poi che sia un numero.
    """
    if valore is None or isinstance(valore, bool):
        return None
    try:
        n = float(valore)
    except (TypeError, ValueError):
        return None
    if n != n or n in (float("inf"), float("-inf")):
        return None
    if positivo and n <= 0:
        return None
    return n


def pl_netto_euro(pos: dict) -> float:
    """P/L se chiuso ora: profit + swap + commissione di ingresso e di uscita.

    Il `commission` di /positions e' solo quello del deal di ingresso; per
    decidere se chiudere si conteggia anche l'uscita (stessa grandezza), cosi'
    una posizione con profitto lordo ma commissioni che lo azzerano NON viene
    mai scambiata per una posizione in profitto.
    """
    profit = numero(pos.get("profit"), False)
    swap = numero(pos.get("swap"), False)
    comm = numero(pos.get("commission"), False)
    if profit is None:
        return 0.0
    return round(profit + (swap or 0.0) + 2.0 * (comm or 0.0), 2)


def get_json(url: str) -> tuple[object | None, dict, str | None]:
    """Una sola GET. Ritorna (corpo, header, errore). Mai POST da qui."""
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_GET) as risposta:
            # I nomi degli header HTTP non distinguono maiuscole/minuscole e il
            # ponte li invia in minuscolo (x-mt5-login, misurato il 30/11/2026).
            return json.load(risposta), {k.lower(): v for k, v in risposta.headers.items()}, None
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        return None, {}, f"{type(exc).__name__}: {exc}"


def post_json(url: str, corpo: dict) -> tuple[dict | None, str | None]:
    """L'UNICO punto che puo' scrivere sul conto. Bloccato in DRY-RUN."""
    global POST_CHIAMATE
    if not ABILITATO:
        raise RuntimeError("POST bloccata: FBL_CHIUDI_SESSIONE non e' 1 (DRY-RUN)")
    dati = json.dumps(corpo).encode("utf-8")
    richiesta = urllib.request.Request(
        url, data=dati, headers={"Content-Type": "application/json"}, method="POST"
    )
    POST_CHIAMATE += 1
    try:
        with urllib.request.urlopen(richiesta, timeout=TIMEOUT_GET) as risposta:
            return json.load(risposta), None
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        return None, f"{type(exc).__name__}: {exc}"


def zoneinfo_disponibile() -> bool:
    """Misura, non supposizione: su questo Windows il database IANA manca."""
    try:
        import zoneinfo
        zoneinfo.ZoneInfo("Europe/Rome")
        return True
    except Exception:
        return False


# --------------------------------------------------- DST: regole DICHIARATE

# Fonte canonica: sessioni_mercato.py (punto 13 scaletta). Le definizioni DST e le
# aperture di borsa restano qui con gli stessi nomi per compatibilita', ma sono
# importate dalla sorgente unica per evitare divergenze.
try:
    from sessioni_mercato import (
        FUSI as _FUSI_CANONICI,
        offset_utc as _offset_utc_canonico,
        locale_a_utc as _locale_a_utc_canonico,
        SESSIONI_APERTURA as _SESSIONI_APERTURA_CANONICHE,
        spread_apertura_record as _spread_apertura_record,
        registra_spread_apertura as _registra_spread_apertura,
    )
    FUSI = _FUSI_CANONICI
    SESSIONI = _SESSIONI_APERTURA_CANONICHE
    _SESSIONI_FONTE = "sessioni_mercato.py"
except Exception:
    _SESSIONI_FONTE = "chiudi_sessione_live.py (fallback locale)"
    def _n_domenica(anno: int, mese: int, n: int) -> dt.date:
        primo = dt.date(anno, mese, 1)
        delta = (6 - primo.weekday()) % 7
        return primo + dt.timedelta(days=delta + 7 * (n - 1))

    def _ultima_domenica(anno: int, mese: int) -> dt.date:
        if mese == 12:
            primo_dopo = dt.date(anno + 1, 1, 1)
        else:
            primo_dopo = dt.date(anno, mese + 1, 1)
        ultimo = primo_dopo - dt.timedelta(days=1)
        delta = (ultimo.weekday() - 6) % 7
        return ultimo - dt.timedelta(days=delta)

    def _transizione(giorno: dt.date, ora: int) -> dt.datetime:
        return dt.datetime.combine(giorno, dt.time(ora), UTC)

    FUSI = {
        "Europe/Rome": {"etichette": ("CET", "CEST"), "invernale": 1, "estivo": 2,
                        "inizio": lambda a: _transizione(_ultima_domenica(a, 3), 1),
                        "fine": lambda a: _transizione(_ultima_domenica(a, 10), 1),
                        "regola": "ultima domenica di marzo 01:00 UTC -> UTC+2; ultima domenica di ottobre 01:00 UTC -> UTC+1"},
        "Europe/London": {"etichette": ("GMT", "BST"), "invernale": 0, "estivo": 1,
                          "inizio": lambda a: _transizione(_ultima_domenica(a, 3), 1),
                          "fine": lambda a: _transizione(_ultima_domenica(a, 10), 1),
                          "regola": "ultima domenica di marzo 01:00 UTC -> UTC+1; ultima domenica di ottobre 01:00 UTC -> UTC+0"},
        "America/New_York": {"etichette": ("EST", "EDT"), "invernale": -5, "estivo": -4,
                             "inizio": lambda a: _transizione(_n_domenica(a, 3, 2), 7),
                             "fine": lambda a: _transizione(_n_domenica(a, 11, 1), 6),
                             "regola": "seconda domenica di marzo 07:00 UTC -> UTC-4; prima domenica di novembre 06:00 UTC -> UTC-5"},
        "Australia/Sydney": {"etichette": ("AEST", "AEDT"), "invernale": 10, "estivo": 11,
                             "inizio": lambda a: _transizione(_n_domenica(a, 10, 1), 16),
                             "fine": lambda a: _transizione(_n_domenica(a, 4, 1), 16),
                             "regola": "prima domenica di ottobre 16:00 UTC -> UTC+11; prima domenica di aprile 16:00 UTC -> UTC+10 (emisfero sud: attraversa Capodanno)"},
        "Asia/Tokyo": {"etichette": ("JST", "JST"), "invernale": 9, "estivo": 9,
                       "inizio": None, "fine": None, "regola": "UTC+9 fisso, nessuna ora legale"},
    }
    SESSIONI = [
        {"nome": "Sydney", "fuso": "Australia/Sydney", "ora_locale": "08:00"},
        {"nome": "Tokyo", "fuso": "Asia/Tokyo", "ora_locale": "09:00"},
        {"nome": "Londra", "fuso": "Europe/London", "ora_locale": "08:00"},
        {"nome": "New York", "fuso": "America/New_York", "ora_locale": "08:00"},
    ]
    _offset_utc_canonico = None
    _locale_a_utc_canonico = None


def offset_utc(fuso: str, istante: dt.datetime) -> int:
    """Offset del fuso in un dato istante UTC, secondo le regole dichiarate."""
    if '_offset_utc_canonico' in globals() and _offset_utc_canonico is not None:
        return _offset_utc_canonico(fuso, istante)
    regola = FUSI[fuso]
    if regola["inizio"] is None:
        return regola["invernale"]
    anno = istante.year
    ini = regola["inizio"](anno)
    fin = regola["fine"](anno)
    estate = (ini <= istante < fin) if ini < fin else (istante >= ini or istante < fin)
    return regola["estivo"] if estate else regola["invernale"]


def locale_a_utc(fuso: str, data: dt.date, ora: int, minuto: int) -> dt.datetime | None:
    """Converte un orario locale in UTC; None se cadesse nel salto DST."""
    if '_locale_a_utc_canonico' in globals() and _locale_a_utc_canonico is not None:
        return _locale_a_utc_canonico(fuso, data, ora, minuto)
    regola = FUSI[fuso]
    naive = dt.datetime.combine(data, dt.time(ora, minuto))
    for off in sorted({regola["invernale"], regola["estivo"]}):
        candidato = (naive - dt.timedelta(hours=off)).replace(tzinfo=UTC)
        if offset_utc(fuso, candidato) == off:
            return candidato
    return None


def apertura_utc(sessione: dict, data: dt.date) -> dt.datetime | None:
    ora, minuto = (int(x) for x in sessione["ora_locale"].split(":"))
    return locale_a_utc(sessione["fuso"], data, ora, minuto)


def aperture_dichiarate() -> list[dict]:
    """Tabella esplicita degli orari UTC di apertura, inverno ed estate."""
    out = []
    for s in SESSIONI:
        ora, minuto = (int(x) for x in s["ora_locale"].split(":"))
        regola = FUSI[s["fuso"]]
        riga = {
            "sessione": s["nome"], "fuso": s["fuso"], "ora_locale": s["ora_locale"],
            "regola_dst": regola["regola"], "etichette": regola["etichette"],
            "apertura_utc_inverno": None, "apertura_utc_estate": None,
        }
        for chiave, data in (("apertura_utc_inverno", dt.date(2026, 1, 15)),
                             ("apertura_utc_estate", dt.date(2026, 7, 15))):
            ap = apertura_utc(s, data)
            if ap is not None:
                riga[chiave] = ap.strftime("%H:%M")
        out.append(riga)
    return out


def calendario_sessioni(adesso: dt.datetime) -> tuple[list[dict], dt.datetime | None]:
    """Per ogni sessione: prossima apertura e se siamo nella finestra pre-apertura."""
    righe = []
    for s in SESSIONI:
        candidati = []
        for delta in (-1, 0, 1, 2):
            ap = apertura_utc(s, (adesso + dt.timedelta(days=delta)).date())
            if ap is not None:
                candidati.append(ap)
        futuri = [c for c in candidati if c > adesso]
        in_finestra = next(
            (c for c in candidati
             if c - dt.timedelta(minutes=FINESTRA_MIN) <= adesso < c), None
        )
        passati = [c for c in candidati if c <= adesso]
        ultima = max(passati) if passati else None
        righe.append({
            "sessione": s["nome"], "fuso": s["fuso"],
            "prossima_apertura_utc": min(futuri).strftime("%Y-%m-%dT%H:%M:%SZ") if futuri else None,
            "secondi_all_apertura": int((min(futuri) - adesso).total_seconds()) if futuri else None,
            "in_finestra_pre_apertura": in_finestra is not None,
            "apertura_in_finestra_utc": in_finestra.strftime("%Y-%m-%dT%H:%M:%SZ") if in_finestra else None,
            # L'ultima apertura effettiva: serve a dire "la sessione si e' appena
            # aperta" senza indovinare, e a datare lo spread sull'apertura giusta.
            "ultima_apertura_utc": ultima.strftime("%Y-%m-%dT%H:%M:%SZ") if ultima else None,
            "secondi_dall_apertura": int((adesso - ultima).total_seconds()) if ultima else None,
        })
    prossime = [parse_utc(r["prossima_apertura_utc"]) for r in righe if r["prossima_apertura_utc"]]
    return righe, min(prossime) if prossime else None


# ------------------------------------------------------------- fonti in lettura

def _pip_dichiarati_dal_progetto() -> dict:
    """La convenzione pip del progetto, quando il manifesto non c'e'.

    PERCHE' ESISTE (misurato l'8 dicembre 2026). `MANIFESTO-MULTIASSET.json` non esisteva su
    questo PC, quindi `pip_size_dichiarati` era `{}` e **il pip non era noto per nessun asset**.
    Non e' un dettaglio di contorno: e' la radice della gestione delle uscite.
      - La soglia di rumore dell'invalidazione diventa 0 (sta scritto in 421 motivi del giornale
        di quel giorno: «pip non noto: soglia 0»), quindi OGNI minima rottura oltre il livello
        conta come struttura rotta, e il sistema chiude invece di accompagnare.
      - `decidi_breakeven` porta lo stop ESATTAMENTE all'apertura, perche' il suo margine e'
        `0.1 * pip`: con pip assente vale 0. Il docstring di quella funzione dice da se' perche'
        quel margine c'e', «altrimenti lo spread da solo potrebbe far risultare una piccola
        perdita netta su un trade a pareggio».
      - `decidi_trailing` e `decidi_stop_profit` ricevono pip=None.
    I numeri di quel giorno lo mostrano in una riga: 421 decisioni di chiusura contro 5
    break-even e 6 trailing.

    La convenzione NON si reinventa qui: e' quella gia' dichiarata in
    `analista_ict.PIP_SIZE_MANIFEST`, e si legge da la', perche' due tabelle di pip in due file
    sono due cervelli che prima o poi dicono numeri diversi. Se quell'import non riesce, si
    ritorna vuoto e il chiamante resta come prima: meglio nessun dato che un dato inventato qui.
    """
    try:
        from analista_ict import PIP_SIZE_MANIFEST
    except Exception:
        return {}
    return {k: v for k, v in PIP_SIZE_MANIFEST.items()
            if isinstance(v, (int, float)) and v > 0}


def carica_convenzioni() -> dict:
    manifesto = leggi_json(P_MANIFESTO, None)
    asset = manifesto.get("asset", {}) if isinstance(manifesto, dict) else {}
    pip = {}
    offset = {}
    for simbolo, info in asset.items():
        if not isinstance(info, dict):
            continue
        p = numero(info.get("pip_size"))
        if p is not None:
            pip[simbolo] = p
        o = info.get("offset_utc", {})
        if isinstance(o, dict) and numero(o.get("ponte_utc_offset_seconds_applied"), False) is not None:
            offset[simbolo] = o["ponte_utc_offset_seconds_applied"]
    # Il manifesto vince sempre: e' misurato sul broker. Il fallback copre SOLO gli asset che
    # il manifesto non dichiara, e la fonte di ogni pip resta scritta qui sotto, cosi' chi legge
    # un motivo del giornale sa se quel numero e' misurato o convenzionale.
    pip_fallback = _pip_dichiarati_dal_progetto()
    fonte_pip = {}
    for simbolo in pip:
        fonte_pip[simbolo] = "manifesto"
    for simbolo, valore in pip_fallback.items():
        if simbolo not in pip:
            pip[simbolo] = valore
            fonte_pip[simbolo] = "convenzione dichiarata del progetto (manifesto assente)"

    return {
        "manifesto": "laboratorio/ricerca_strategie/dati/MANIFESTO-MULTIASSET.json",
        "pip_fonte": fonte_pip,
        "manifesto_generato_utc": manifesto.get("generato_utc") if isinstance(manifesto, dict) else None,
        "convenzione_timestamp": manifesto.get("convenzione_timestamp", {}) if isinstance(manifesto, dict) else {},
        "pip_size_dichiarati": pip,
        "utc_offset_ponte_dichiarati_secondi": offset,
        "fuso_dispositivo": "Europe/Rome (ora LOCALE del dispositivo; l'ora del broker non si mostra)",
        "zoneinfo_iana_disponibile": zoneinfo_disponibile(),
        "metodo_dst": "regole esplicite dichiarate nel modulo (TZPATH vuoto e tzdata assente su questo Windows)",
        "aperture_utc_dichiarate": aperture_dichiarate(),
        "ponte_sorgente": "installer_build/build/bridge.py (letto in sola lettura)",
        "endpoint_chiusura": "POST /order/close con CloseRequest {ticket: int}",
        "endpoint_modifica_sl": "POST /order/modify con ModifyRequest {ticket: int, sl: float}",
    }


def verifica_conto() -> dict:
    """Verifica in sola lettura che il conto sia DEMO. Fail-closed."""
    esito = {
        "ok": False, "motivi": [], "health": None, "account": None,
        "controlli": {}, "url_health": f"{BRIDGE}/health", "url_account": f"{BRIDGE}/account",
    }
    health, _, err_h = get_json(esito["url_health"])
    account, _, err_a = get_json(esito["url_account"])
    esito["health"] = health
    esito["account"] = account
    if err_h:
        esito["motivi"].append(f"/health non leggibile: {err_h}")
    if err_a:
        esito["motivi"].append(f"/account non leggibile: {err_a}")
    if not isinstance(health, dict) or health.get("status") != "ok":
        esito["motivi"].append("health.status non e' 'ok'")

    if isinstance(account, dict):
        login = str(account.get("login") or "")
        server = str(account.get("server") or "")
        trade_mode = account.get("trade_mode")
        reale = account.get("reale")
        esito["controlli"] = {
            "login": login, "server": server, "trade_mode": trade_mode, "reale": reale,
            "login_atteso": LOGIN_ATTESO, "server_atteso": SERVER_ATTESO,
            "balance": account.get("balance"), "equity": account.get("equity"),
            "valuta": account.get("currency"),
        }
        if trade_mode != 0:
            esito["motivi"].append(f"trade_mode={trade_mode!r} non e' 0 (DEMO)")
        if reale is not False:
            esito["motivi"].append(f"reale={reale!r} non e' False")
        if not login or login != LOGIN_ATTESO:
            esito["motivi"].append(f"login {login!r} diverso da quello demo atteso {LOGIN_ATTESO}")
        if not server or server != SERVER_ATTESO:
            esito["motivi"].append(f"server {server!r} diverso da quello demo atteso {SERVER_ATTESO}")
        if isinstance(health, dict) and isinstance(health.get("mt5_account"), dict):
            h = health["mt5_account"]
            if h.get("login") and str(h["login"]) != login:
                esito["motivi"].append("/health e /account dichiarano login diversi")
            if h.get("server") and str(h["server"]) != server:
                esito["motivi"].append("/health e /account dichiarano server diversi")
    else:
        esito["motivi"].append("/account non ha restituito un oggetto")

    esito["ok"] = not esito["motivi"]
    return esito


def leggi_posizioni(login_demo: str) -> tuple[list[dict] | None, str | None, dict]:
    """GET /positions con controllo del conto dichiarato negli header."""
    corpo, header, errore = get_json(f"{BRIDGE}/positions")
    info = {
        "header_login": str(header.get("x-mt5-login") or ""),
        "header_server": str(header.get("x-mt5-server") or ""),
    }
    if errore:
        return None, errore, info
    if not isinstance(corpo, list):
        return None, "/positions non ha restituito un array", info
    header_login = info["header_login"]
    if not header_login:
        return None, "header X-MT5-Login assente: impossibile dimostrare che le posizioni siano del conto demo", info
    if header_login != login_demo:
        return None, (f"posizioni del login {header_login}, non di quello demo {login_demo}: "
                      "nessuna posizione toccata"), info
    return [p for p in corpo if isinstance(p, dict)], None, info


def leggi_m1(asset: str, convenzioni: dict) -> tuple[dict | None, str | None]:
    """Una GET /history M1 per asset. Nessun prezzo inventato nei buchi."""
    url = FEED + "?" + urllib.parse.urlencode(
        {"symbol": asset, "timeframe": "M1", "count": CANDLE_M1}
    )
    corpo, _, errore = get_json(url)
    if errore:
        return None, errore
    if not isinstance(corpo, dict) or not corpo.get("ok") or not isinstance(corpo.get("candles"), list):
        return None, "risposta /history non valida"
    offset = corpo.get("utc_offset_seconds_applied")
    if not isinstance(offset, (int, float)) or not (-43200 <= offset <= 50400):
        return None, f"utc_offset_seconds_applied non plausibile: {offset!r}"
    dichiarato = convenzioni["utc_offset_ponte_dichiarati_secondi"].get(asset)
    divergenza = None
    if dichiarato is not None and int(offset) != int(dichiarato):
        divergenza = (f"offset del ponte {offset}s diverso dal manifesto {dichiarato}s: "
                      "i `time` restano secondi unix UTC, la differenza e' dichiarata")
    candele = []
    for c in corpo["candles"]:
        if not isinstance(c, dict):
            continue
        t, h, l, close = numero(c.get("time"), False), numero(c.get("high")), numero(c.get("low")), numero(c.get("close"))
        if t is None or h is None or l is None or close is None or h < l:
            continue
        candele.append({"t": int(t), "h": h, "l": l, "c": close})
    if not candele:
        return None, "nessuna candela M1 valida nella risposta"
    candele.sort(key=lambda x: x["t"])
    return {
        "candele": candele, "url": url, "utc_offset_seconds_applied": offset,
        "offset_dichiarato_manifesto": dichiarato, "divergenza_offset": divergenza,
        "digits": corpo.get("digits"), "candele_valide": len(candele),
    }, None


def volatilita_m1(m1: dict | None, pip: float) -> dict:
    """Volatilita' M1 recente: range in pip, rapporto 5/60, massimo."""
    out = {
        "volatilita_pip_medio_5": None, "volatilita_pip_mediana_60": None,
        "volatilita_ratio_5_su_60": None, "volatilita_pip_max_5": None,
        "candele_usate": 0, "fonte": None, "errore": None,
    }
    if not m1:
        out["errore"] = "M1 non disponibile"
        return out
    candele = m1["candele"]
    range_pip = [(c["h"] - c["l"]) / pip for c in candele]
    recenti = range_pip[-5:]
    base = range_pip[-60:]
    out.update({
        "volatilita_pip_medio_5": round(statistics.fmean(recenti), 4) if recenti else None,
        "volatilita_pip_mediana_60": round(statistics.median(base), 4) if base else None,
        "volatilita_pip_max_5": round(max(recenti), 4) if recenti else None,
        "candele_usate": len(candele), "fonte": m1["url"], "errore": m1.get("divergenza_offset"),
    })
    med = statistics.median(base) if base else 0.0
    if recenti and med > 0:
        out["volatilita_ratio_5_su_60"] = round(statistics.fmean(recenti) / med, 4)
    return out


# ----------------------------------------------------------------- decisione

def prezzo_di_chiusura(pos: dict) -> float | None:
    """Prezzo a cui il ponte chiuderebbe: bid per BUY, ask per SELL."""
    lato = str(pos.get("side") or "").upper()
    prezzo = numero(pos.get("bid")) if lato == "BUY" else numero(pos.get("ask")) if lato == "SELL" else None
    return prezzo


def prezzo_break_even(pos: dict) -> tuple[float | None, str]:
    """SL a pareggio: ingresso + costo di ingresso + metà spread, arrotondato."""
    ingresso = numero(pos.get("price_open"))
    bid, ask = numero(pos.get("bid")), numero(pos.get("ask"))
    lato = str(pos.get("side") or "").upper()
    if ingresso is None or bid is None or ask is None or ask < bid or lato not in ("BUY", "SELL"):
        return None, "bid/ask o prezzo di apertura non validi: BE non calcolabile"
    vp = numero(pos.get("valore_punto"))
    comm = numero(pos.get("commission"), False)
    costo_prezzo = abs(comm) / vp if (vp is not None and vp > 0 and comm is not None) else 0.0
    meta_spread = (ask - bid) / 2.0
    digits = pos.get("digits")
    passo = 10.0 ** (-int(digits)) if digits is not None else None
    grezzo = ingresso + costo_prezzo + meta_spread if lato == "BUY" else ingresso - costo_prezzo - meta_spread
    if passo is not None:
        be = math.ceil(grezzo / passo - 1e-9) * passo if lato == "BUY" else math.floor(grezzo / passo + 1e-9) * passo
        be = round(be, int(digits))
    else:
        be = round(grezzo, 5)
    nota = (f"ingresso {ingresso:g}, commissione {comm if comm is not None else 0:g} EUR "
            f"su valore_punto {vp if vp is not None else 'n/d'}, mezzo spread {meta_spread:g}")
    return be, nota


def decide(pos: dict, pl: float, vol: dict, pip: float, apertura: dict) -> dict:
    """Decisione numerica. Solo P/L > 0 entra nelle tre azioni."""
    lato = str(pos.get("side") or "").upper()
    prezzo = prezzo_di_chiusura(pos) or numero(pos.get("price_current"))
    entrata = numero(pos.get("price_open"))
    tp = numero(pos.get("tp"))
    distanza_target = None
    if tp is not None and prezzo is not None:
        distanza_target = (tp - prezzo) / pip if lato == "BUY" else (prezzo - tp) / pip
    secondi = apertura.get("secondi_all_apertura")
    in_finestra = bool(apertura.get("in_finestra_pre_apertura"))
    ratio = vol.get("volatilita_ratio_5_su_60")
    vmax = vol.get("volatilita_pip_max_5")
    vmed = vol.get("volatilita_pip_medio_5")

    riga = {
        "azione": "NESSUNA — Freno perdita",
        "prezzo_azione": prezzo, "distanza_target_pip": distanza_target,
        "volatilita": vol, "secondi_all_apertura": secondi, "in_finestra": in_finestra,
        "motivo": "", "be_calcolato": None,
    }
    if pl <= 0:
        riga["motivo"] = (
            f"freno: P/L {pl:.2f} EUR non positivo; il proprietario non ha dato conferma "
            "per chiudere posizioni in perdita. Nessuna azione."
        )
        return riga

    violento = ((ratio is not None and ratio >= VOL_RATIO_MAX) or
                (vmax is not None and vmax >= VOL_PIP_MAX))
    vicino = distanza_target is not None and distanza_target <= TARGET_VICINO_PIP
    numeri = (
        f"P/L {pl:.2f} EUR; target a {distanza_target:.2f} pip" if distanza_target is not None
        else f"P/L {pl:.2f} EUR; target non dichiarato",
        f"volatilita M1 media(5) {vmed if vmed is not None else 'n/d'} pip, "
        f"max(5) {vmax if vmax is not None else 'n/d'} pip, "
        f"ratio 5/60 {ratio if ratio is not None else 'n/d'}",
        f"tempo residuo {secondi if secondi is not None else 'n/d'} s "
        f"({'DENTRO' if in_finestra else 'FUORI'} finestra di {FINESTRA_MIN:g} min)",
    )
    coda = "; ".join(numeri)

    if in_finestra and pl >= PL_CHIUDI_MIN and (vicino or violento):
        riga["azione"] = "CHIUDI"
        riga["motivo"] = (
            coda + f"; CHIUDI perche' P/L >= {PL_CHIUDI_MIN:g} EUR e " +
            ("target vicino" if vicino else "volatilita M1 oltre soglia") +
            f" (soglie: target <= {TARGET_VICINO_PIP:g} pip, ratio >= {VOL_RATIO_MAX:g} "
            f"oppure max >= {VOL_PIP_MAX:g} pip)"
        )
        return riga

    sl = numero(pos.get("sl"))
    be, nota_be = prezzo_break_even(pos)
    riga["be_calcolato"] = be
    migliora = be is not None and (
        sl is None or (lato == "BUY" and be > sl) or (lato == "SELL" and be < sl)
    )
    if pl >= PL_BE_MIN and migliora and (vicino or violento):
        riga["azione"] = "SPOSTA SL A BE"
        riga["prezzo_azione"] = be
        riga["motivo"] = (
            coda + f"; SPOSTA SL A BE perche' P/L >= {PL_BE_MIN:g} EUR, "
            f"SL {sl if sl is not None else 'assente'} peggiore del BE {be:g} "
            f"({nota_be}) e il rischio di apertura e' concreto"
        )
        return riga

    riga["azione"] = "TIENI"
    riga["motivo"] = (
        coda + f"; TIENI: P/L sotto {PL_CHIUDI_MIN:g} EUR per chiudere, "
        f"target non vicino e volatilita' non oltre soglia" +
        ("" if be is None else f"; BE {be:g} pronto solo se migliora lo stop")
    )
    return riga


# ------------------------------------------------------------------ follow-up

def id_osservazione(ticket, apertura_utc: str) -> str:
    return f"{ticket}@{apertura_utc}"


def followup(obs: dict, m1: dict | None, posiz_correnti: dict, now: dt.datetime) -> dict:
    """Compila prezzi a 5/15/30 minuti, P/L se tenuta, volatilita', crollo evitato."""
    out = obs.get("follow_up") or {
        "prezzi_dopo_minuti": {}, "pl_se_tenuta_euro": {}, "volatilita_dopo_pip": {},
        "crollo_evitato": {}, "crollo_evitato_euro": {}, "pl_reale_da_posizioni": None,
        "stato_posizione": None, "stato": "in attesa",
    }
    ts = parse_utc(obs.get("timestamp_utc"))
    if ts is None:
        out["stato"] = "non calcolabile: timestamp non leggibile"
        return out
    ingresso = numero(obs.get("prezzo_open"))
    vp = numero(obs.get("valore_punto"), False)
    lato = str(obs.get("lato") or "").upper()
    prezzo_dec = numero(obs.get("prezzo_azione"))
    pip = numero(obs.get("pip_size")) or PIP_DEFAULT
    if m1:
        candele = m1["candele"]
        for minuti in MINUTI_FOLLOWUP:
            bersaglio = int((ts + dt.timedelta(minutes=minuti)).timestamp())
            successivi = [c for c in candele if c["t"] >= bersaglio]
            if not successivi:
                continue
            cand = successivi[0]
            chiave = str(minuti)
            out["prezzi_dopo_minuti"][chiave] = {"prezzo": cand["c"], "timestamp_utc": iso_ts(cand["t"])}
            out["volatilita_dopo_pip"][chiave] = round((cand["h"] - cand["l"]) / pip, 4)
            if ingresso is not None and vp is not None:
                pl = (cand["c"] - ingresso) * vp if lato == "BUY" else (ingresso - cand["c"]) * vp
                out["pl_se_tenuta_euro"][chiave] = round(pl, 2)
            if prezzo_dec is not None and vp is not None:
                avverso = (prezzo_dec - cand["c"]) if lato == "BUY" else (cand["c"] - prezzo_dec)
                out["crollo_evitato_euro"][chiave] = round(max(0.0, avverso) * vp, 2)
                out["crollo_evitato"][chiave] = avverso > 0
    ticket = str(obs.get("ticket"))
    corrente = posiz_correnti.get(ticket)
    if corrente is not None:
        out["stato_posizione"] = "APERTA"
        pl_reale = numero(corrente.get("profit"), False)
        if pl_reale is not None:
            out["pl_reale_da_posizioni"] = round(pl_reale, 2)
    elif (now - ts).total_seconds() > 60:
        out["stato_posizione"] = "NON PIU' APERTA (chiusa da SL/TP, manualmente o da questo modulo)"
    completi = sum(1 for m in MINUTI_FOLLOWUP if str(m) in out["prezzi_dopo_minuti"])
    out["stato"] = "completo" if completi == len(MINUTI_FOLLOWUP) else f"parziale ({completi}/3)"
    return out


# ------------------------------------------------------------------- invio reale

def agisci(obs: dict, conto: dict, posiz_correnti: dict, cap_rimanente: int) -> dict:
    """Invio reale: solo in finestra, con verifica DEMO rifatta e una volta sola."""
    if not ABILITATO:
        obs["esito_invio"] = "NON INVIATO: FBL_CHIUDI_SESSIONE non e' 1 (DRY-RUN)"
        return obs
    azione = obs["azione"]
    if azione not in ("CHIUDI", "SPOSTA SL A BE"):
        obs["esito_invio"] = "NON INVIATO: azione non dispositiva"
        return obs
    if not obs.get("in_finestra"):
        obs["esito_invio"] = "NON INVIATO: fuori dalla finestra di pre-apertura"
        return obs
    if obs.get("invio_tentato"):
        obs["esito_invio"] = "NON INVIATO: gia' tentato in un giro precedente (dedup)"
        return obs
    if cap_rimanente <= 0:
        obs["esito_invio"] = f"NON INVIATO: tetto giornaliero di {MAX_CHIUSURE_GIORNO} raggiunto"
        return obs

    # Verifica DEMO rifatta subito prima di scrivere sul conto.
    verifica = verifica_conto()
    dettaglio = {
        "ok": verifica["ok"], "login": (verifica.get("account") or {}).get("login"),
        "server": (verifica.get("account") or {}).get("server"),
        "trade_mode": (verifica.get("account") or {}).get("trade_mode"),
        "reale": (verifica.get("account") or {}).get("reale"), "motivi": verifica["motivi"],
    }
    obs["verifica_demo_prima_post"] = dettaglio
    if not verifica["ok"]:
        obs["esito_invio"] = "NON INVIATO: verifica DEMO rifatta fallita — " + "; ".join(verifica["motivi"])
        return obs

    # Ricontrollo che il ticket sia ancora aperto, dello stesso asset e in profitto.
    ticket = str(obs["ticket"])
    pos = posiz_correnti.get(ticket)
    if pos is None:
        obs["esito_invio"] = "NON INVIATO: posizione non piu' aperta in /positions"
        return obs
    if str(pos.get("symbol")) != str(obs.get("asset")):
        obs["esito_invio"] = "NON INVIATO: asset cambiato dopo la decisione"
        return obs
    pl_ora = pl_netto_euro(pos)
    if pl_ora <= 0:
        obs["esito_invio"] = "NON INVIATO: P/L non piu' positivo alla verifica immediata"
        return obs

    if azione == "CHIUDI":
        corpo = {"ticket": int(obs["ticket"])}
        url = f"{BRIDGE}/order/close"
    else:
        be = numero(obs.get("prezzo_azione"))
        if be is None:
            obs["esito_invio"] = "NON INVIATO: prezzo BE non valido"
            return obs
        corpo = {"ticket": int(obs["ticket"]), "sl": be}
        url = f"{BRIDGE}/order/modify"
    obs["invio_tentato"] = True
    obs["corpo_inviato"] = corpo
    risposta, errore = post_json(url, corpo)
    obs["esito_invio"] = (
        f"INVIATO su conto DEMO verificato: {risposta}" if risposta and not errore
        else f"POST rifiutata: {errore or str(risposta)[:200]}"
    )
    obs["risposta_ponte"] = risposta
    return obs


# ------------------------------------------------------------------- registri

def carica_registro() -> dict:
    reg = leggi_json(P_JSON, None)
    if not isinstance(reg, dict) or not isinstance(reg.get("osservazioni"), list):
        return {
            "schema": "osservazioni-sessioni-live-1", "creato_utc": ora_utc(),
            "aggiornato_utc": None, "modalita": MODALITA, "convenzioni": {},
            "sessioni": [], "osservazioni": [], "statistiche": {},
        }
    return reg


def nuove_osservazioni(reg: dict) -> dict[str, dict]:
    return {
        str(o.get("id")): o for o in reg["osservazioni"]
        if isinstance(o, dict) and o.get("id")
    }


def genera_md(reg: dict, conto: dict, sessioni: list[dict], prossima: dt.datetime | None) -> str:
    s = reg.get("statistiche", {})
    c = reg.get("convenzioni", {})
    righe = [
        "# Osservazioni — chiusure prima dell'apertura delle sessioni",
        "",
        f"Ultimo aggiornamento: **{reg.get('aggiornato_utc')}** · modalita' **{reg.get('modalita')}**.",
        "",
        "Regola: in DRY-RUN **nessuna POST**: si leggono solo /health, /account, /positions "
        "(:8000) e /history (:8001) e si scrivono solo i due file `OSSERVAZIONI_SESSIONI_LIVE.*`. "
        "Le posizioni in perdita NON vengono chiuse senza conferma del proprietario.",
        "",
        "## Convenzioni orarie dichiarate", "",
        f"- Manifesto: `{c.get('manifesto')}` (generato {c.get('manifesto_generato_utc')}).",
        f"- Convenzione ponte: {c.get('convenzione_timestamp', {}).get('ponte', 'n/d')}",
        f"- Fuso del dispositivo: **{c.get('fuso_dispositivo')}** (l'ora del broker non si mostra).",
        f"- Metodo DST: {c.get('metodo_dst')}.",
        f"- `zoneinfo` con database IANA disponibile: **{c.get('zoneinfo_iana_disponibile')}** "
        "(misurato su questo Windows).",
        f"- Chiusura reale: `{c.get('endpoint_chiusura')}`; modifica SL: `{c.get('endpoint_modifica_sl')}`.",
        "",
        "| Sessione | Ora locale | UTC inverno | UTC estate | Fuso | Regola DST |",
        "|---|---|---|---|---|---|",
    ]
    for a in c.get("aperture_utc_dichiarate", []):
        righe.append(
            f"| {a['sessione']} | {a['ora_locale']} | {a['apertura_utc_inverno'] or '—'} | "
            f"{a['apertura_utc_estate'] or '—'} | {a['fuso']} | {a['regola_dst']} |"
        )
    righe += [
        "", "## Calendario di questa corsa", "",
        "| Sessione | Prossima apertura UTC | Secondi residui | Finestra pre-apertura |",
        "|---|---|---:|---|",
    ]
    for x in sessioni:
        righe.append(
            f"| {x['sessione']} | {x['prossima_apertura_utc'] or '—'} | "
            f"{x['secondi_all_apertura'] if x['secondi_all_apertura'] is not None else '—'} | "
            f"{'SI' if x['in_finestra_pre_apertura'] else 'no'} |"
        )
    righe += [
        "",
        f"**Prossima apertura assoluta:** {prossima.strftime('%Y-%m-%dT%H:%M:%SZ') if prossima else 'n/d'}.",
        "", "## Conto verificato", "",
    ]
    for k, v in (conto.get("controlli") or {}).items():
        righe.append(f"- **{k}:** {v}")
    righe += [
        f"- **Verifica DEMO:** {'OK' if conto.get('ok') else 'FALLITA — nessuna azione'}",
        "", "## Riepilogo", "", "| Misura | Valore |", "|---|---:|",
    ]
    for k, v in s.items():
        if not isinstance(v, (dict, list)):
            righe.append(f"| {k} | {v} |")
    righe += [
        "", "## Tutte le osservazioni", "",
        "| Timestamp UTC | Sessione | Asset | Ticket | P/L prima (EUR) | Azione | Prezzo | "
        "Target (pip) | Vol M1 (pip) | Sec. residui | Motivo numerico |",
        "|---|---|---|---|---:|---|---:|---:|---:|---:|---|",
    ]
    for o in reg["osservazioni"]:
        vol = o.get("volatilita") or {}
        motivo = str(o.get("motivo") or "").replace("|", "/").replace("\n", " ")
        righe.append(
            f"| {o.get('timestamp_utc')} | {o.get('sessione')} | {o.get('asset')} | "
            f"{o.get('ticket')} | {o.get('pl_prima_euro')} | **{o.get('azione')}** | "
            f"{o.get('prezzo_azione')} | {o.get('distanza_target_pip')} | "
            f"{vol.get('volatilita_pip_medio_5')} | {o.get('secondi_all_apertura')} | {motivo[:280]} |"
        )
    righe += [
        "", "## Esiti reali nei giri successivi", "",
        "Prezzi e volatilita' letti da candele M1 vere (:8001). `P/L se tenuta` e `crollo evitato` "
        "sono **stime controfattuali** dal prezzo M1 (con `valore_punto` letto da /positions), non "
        "esiti di ordini inviati: per una CHIUDI il crollo evitato e' cio' che sarebbe accaduto "
        "se la posizione fosse stata tenuta.",
        "",
        "| ID | Azione | Prezzo +5/+15/+30 min | P/L se tenuta +5/+15/+30 (EUR) | "
        "Vol M1 dopo (pip) | Crollo evitato | P/L reale da /positions | Stato |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for o in reg["osservazioni"]:
        f = o.get("follow_up") or {}
        prezzi = "/".join(str(f.get("prezzi_dopo_minuti", {}).get(str(m), {}).get("prezzo", "—")) for m in MINUTI_FOLLOWUP)
        pl = "/".join(str(f.get("pl_se_tenuta_euro", {}).get(str(m), "—")) for m in MINUTI_FOLLOWUP)
        vol = "/".join(str(f.get("volatilita_dopo_pip", {}).get(str(m), "—")) for m in MINUTI_FOLLOWUP)
        crollo = "/".join("si" if f.get("crollo_evitato", {}).get(str(m)) else ("no" if str(m) in f.get("crollo_evitato", {}) else "—") for m in MINUTI_FOLLOWUP)
        righe.append(
            f"| {o.get('id')} | {o.get('azione')} | {prezzi} | {pl} | {vol} | {crollo} | "
            f"{f.get('pl_reale_da_posizioni') if f.get('pl_reale_da_posizioni') is not None else '—'} | "
            f"{f.get('stato')} |"
        )
    righe.append("")
    return "\n".join(righe)


# -------------------------------------------------------------------- selftest

def selftest() -> int:
    """Prove locali sul COMPORTAMENTO, senza rete e senza scritture."""
    controlli = 0

    def ok(condizione, etichetta):
        nonlocal controlli
        if not condizione:
            raise AssertionError(f"FALLITO: {etichetta}")
        controlli += 1

    # DST esplicito: cambi esatti in UTC.
    ok(offset_utc("Europe/Rome", dt.datetime(2026, 3, 29, 0, 59, tzinfo=UTC)) == 1, "Roma prima DST")
    ok(offset_utc("Europe/Rome", dt.datetime(2026, 3, 29, 1, 0, tzinfo=UTC)) == 2, "Roma dopo DST")
    ok(offset_utc("Europe/Rome", dt.datetime(2026, 10, 25, 0, 59, tzinfo=UTC)) == 2, "Roma fine estate")
    ok(offset_utc("Europe/Rome", dt.datetime(2026, 10, 25, 1, 0, tzinfo=UTC)) == 1, "Roma after fine")
    ok(offset_utc("America/New_York", dt.datetime(2026, 3, 8, 6, 59, tzinfo=UTC)) == -5, "NY inverno")
    ok(offset_utc("America/New_York", dt.datetime(2026, 3, 8, 7, 0, tzinfo=UTC)) == -4, "NY estate")
    ok(offset_utc("America/New_York", dt.datetime(2026, 11, 1, 5, 59, tzinfo=UTC)) == -4, "NY fine estate")
    ok(offset_utc("America/New_York", dt.datetime(2026, 11, 1, 6, 0, tzinfo=UTC)) == -5, "NY rientro")
    ok(offset_utc("Australia/Sydney", dt.datetime(2026, 10, 4, 15, 59, tzinfo=UTC)) == 10, "Sydney inverno")
    ok(offset_utc("Australia/Sydney", dt.datetime(2026, 10, 4, 16, 0, tzinfo=UTC)) == 11, "Sydney estate")
    ok(offset_utc("Australia/Sydney", dt.datetime(2026, 4, 5, 15, 59, tzinfo=UTC)) == 11, "Sydney fine estate")
    ok(offset_utc("Australia/Sydney", dt.datetime(2026, 4, 5, 16, 0, tzinfo=UTC)) == 10, "Sydney rientro")

    # Orari locali -> UTC (Asia 09:00 JST = 00:00 UTC, cioe' 01:00 a Roma d'inverno).
    def ap(nome, data):
        s = next(x for x in SESSIONI if x["nome"] == nome)
        return apertura_utc(s, dt.date.fromisoformat(data)).strftime("%H:%M")
    ok(ap("Tokyo", "2026-11-30") == "00:00", "Tokyo UTC")
    ok(ap("Londra", "2026-11-30") == "08:00", "Londra inverno UTC (08:00 GMT)")
    ok(ap("Londra", "2026-07-15") == "07:00", "Londra estate UTC (08:00 BST)")
    ok(ap("New York", "2026-11-30") == "13:00", "NY inverno UTC")
    ok(ap("New York", "2026-07-15") == "12:00", "NY estate UTC")
    ok(ap("Sydney", "2026-11-30") == "21:00", "Sydney AEDT UTC")
    ok(ap("Sydney", "2026-07-15") == "22:00", "Sydney AEST UTC")

    # Finestra di 5 minuti: dentro 4 minuti prima, fuori 6 minuti prima.
    adesso = dt.datetime(2026, 11, 30, 12, 56, tzinfo=UTC)  # NY apre 13:00
    _, prossima = calendario_sessioni(adesso)
    ok(prossima == dt.datetime(2026, 11, 30, 13, 0, tzinfo=UTC), "prossima apertura NY")
    righe, _ = calendario_sessioni(adesso)
    ny = next(r for r in righe if r["sessione"] == "New York")
    ok(ny["in_finestra_pre_apertura"] is True, "dentro finestra")
    righe, _ = calendario_sessioni(dt.datetime(2026, 11, 30, 12, 54, tzinfo=UTC))
    ny = next(r for r in righe if r["sessione"] == "New York")
    ok(ny["in_finestra_pre_apertura"] is False, "fuori finestra")

    # Prezzi: null/non positivi non diventano zero.
    ok(numero(None) is None and numero(0) is None and numero("x") is None, "prezzo nullo")
    ok(numero(-3.5, False) == -3.5, "P/L negativo ammesso")
    ok(pl_netto_euro({"profit": 2.0, "swap": -0.5, "commission": -1.0}) == -0.5,
       "P/L netto include commissione di uscita")

    # Decisioni con dati sintetici.
    pos = {
        "side": "BUY", "price_open": 100.0, "price_current": 105.0,
        "bid": 105.0, "ask": 105.02, "tp": 105.03, "sl": 99.0,
        "commission": -1.0, "valore_punto": 100.0, "digits": 2,
    }
    vol = {"volatilita_pip_medio_5": 2.0, "volatilita_pip_max_5": 3.0,
           "volatilita_ratio_5_su_60": 0.9}
    ap_inside = {"secondi_all_apertura": 240, "in_finestra_pre_apertura": True}
    ok(decide(pos, 5.0, vol, 0.01, ap_inside)["azione"] == "CHIUDI", "CHIUDI target vicino")
    pos_lontano = dict(pos, tp=200.0)
    vol_alta = dict(vol, volatilita_ratio_5_su_60=2.5)
    ok(decide(pos_lontano, 1.0, vol_alta, 0.01, ap_inside)["azione"] == "SPOSTA SL A BE", "BE")
    ok(decide(pos_lontano, -2.0, vol, 0.01, ap_inside)["azione"].startswith("NESSUNA"), "freno perdita")
    ok(decide(pos_lontano, 1.0, vol, 0.01, {"secondi_all_apertura": 600, "in_finestra_pre_apertura": False})["azione"] == "TIENI", "TIENI target lontano e volatilita' bassa")

    # Dedup stabile.
    ok(id_osservazione(123, "2026-11-30T13:00:00Z") == "123@2026-11-30T13:00:00Z", "dedup")

    # --- spread di apertura sessione (punto 13 scaletta) ---------------------
    # Il calendario deve dire anche QUANDO si e' aperta la sessione l'ultima
    # volta: senza quel numero "appena aperta" si indovina, e il record finiva
    # datato con l'apertura SUCCESSIVA (misurato prima della cura).
    righe, _ = calendario_sessioni(dt.datetime(2026, 11, 30, 13, 3, tzinfo=UTC))
    ny = next(r for r in righe if r["sessione"] == "New York")
    ok(ny["ultima_apertura_utc"] == "2026-11-30T13:00:00Z", "ultima apertura NY nota")
    ok(ny["secondi_dall_apertura"] == 180, "minuti dall'apertura NY")
    righe, _ = calendario_sessioni(dt.datetime(2026, 11, 30, 12, 30, tzinfo=UTC))
    ny = next(r for r in righe if r["sessione"] == "New York")
    ok(ny["secondi_dall_apertura"] is None or ny["secondi_dall_apertura"] > 3600,
       "prima dell'apertura non risulta 'appena aperta'")

    global P_SPREAD

    def lettore_finto(url):
        simbolo = url.split("symbol=")[-1]
        return ({"bid": 1.1000 if simbolo == "EURUSD" else 2000.0,
                 "ask": 1.1004 if simbolo == "EURUSD" else 2002.0}, {}, None)

    def lettore_rotto(url):
        return (None, {}, "WinError 10061")

    posizioni_prova = [{"symbol": "EURUSD"}, {"symbol": "XAUUSD"}]
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        percorso_prova = os.path.join(tmp, "SPREAD_APERTURA_SESSIONE.json")
        globale = P_SPREAD
        P_SPREAD = percorso_prova
        try:
            # Tre minuti dopo l'apertura NY: si registra, datato sull'APERTURA GIUSTA.
            istante = dt.datetime(2026, 11, 30, 13, 3, tzinfo=UTC)
            righe, _ = calendario_sessioni(istante)
            esiti = registra_spread_sessioni(righe, posizioni_prova, istante,
                                             lettore_quote=lettore_finto)
            ok(len(esiti) >= 2 and all(e["aggiunto"] for e in esiti), "spread registrato dopo apertura")
            dati = json.loads(open(percorso_prova, encoding="utf-8").read())
            ny_rec = [d for d in dati if d["sessione"] == "New York"]
            ok(ny_rec and ny_rec[0]["apertura_sessione_utc"] == "2026-11-30T13:00:00Z",
               "lo spread e' datato sull'apertura effettiva, non sulla prossima")
            ok(any(abs((d["spread"] or 0) - 0.0004) < 1e-9 for d in dati if d["simbolo"] == "EURUSD"),
               "spread EURUSD = ask - bid")
            # Sei minuti dopo l'apertura: fuori dalla finestra dichiarata, non si
            # scrive niente (nessun valore inventato).
            prima = len(dati)
            istante = dt.datetime(2026, 11, 30, 13, 6, tzinfo=UTC)
            righe, _ = calendario_sessioni(istante)
            esiti = registra_spread_sessioni(righe, posizioni_prova, istante,
                                             lettore_quote=lettore_finto)
            dati = json.loads(open(percorso_prova, encoding="utf-8").read())
            ok(len(dati) == prima and not esiti, "fuori dalla finestra: nessuna scrittura")
            # Quotazione illeggibile: si registra il motivo, non un valore inventato.
            # Apertura DIVERSA (il giorno dopo), cosi' la dedup non la scambia per
            # il record buono di sopra: senza un'aperura nuova il test passerebbe
            # senza misurare niente.
            istante = dt.datetime(2026, 12, 1, 13, 1, tzinfo=UTC)
            righe, _ = calendario_sessioni(istante)
            esiti = registra_spread_sessioni(righe, posizioni_prova, istante,
                                             lettore_quote=lettore_rotto)
            dati = json.loads(open(percorso_prova, encoding="utf-8").read())
            rec = [d for d in dati
                   if d["sessione"] == "New York" and d["simbolo"] == "EURUSD"
                   and d["apertura_sessione_utc"] == "2026-12-01T13:00:00Z"][-1]
            ok(rec["spread"] is None and rec["motivo_assente"], "quotazione assente: motivo scritto")
            ok(all(e["aggiunto"] for e in esiti), "record con motivo assente viene comunque scritto")
            # Il secondo passaggio sullo STESSO istante non riscrive il record.
            n_prima = len(dati)
            registra_spread_sessioni(righe, posizioni_prova, istante, lettore_quote=lettore_rotto)
            dati = json.loads(open(percorso_prova, encoding="utf-8").read())
            ok(len(dati) == n_prima, "dedup per (sessione, apertura, simbolo)")
        finally:
            P_SPREAD = globale

    print(f"SELFTEST: {controlli}/{controlli} controlli verdi (nessuna rete, nessuna POST).")
    return 0


# ----------------------------------------------------------------------- main

def registra_spread_sessioni(sessioni: list[dict], posizioni: list[dict], adesso: dt.datetime,
                             lettore_quote=None) -> list[dict]:
    """Registra lo spread all'apertura sessione (comportamento dichiarato).

    Quando una sessione e' nella finestra pre-apertura o si e' appena aperta
    (entro MINUTI_DOPO_APERTURA minuti, misurati sull'ULTIMA apertura effettiva),
    legge /quote per i simboli delle posizioni aperte e salva un record in
    P_SPREAD. Deduplica per (sessione, apertura_utc, simbolo).
    Solo GET in lettura; nessun ordine, nessuna modifica.

    `lettore_quote` si inietta per le prove locali (nessuna rete): deve avere la
    stessa forma di `get_json(url) -> (corpo, header, errore)`.
    """
    risultati: list[dict] = []
    if '_registra_spread_apertura' not in globals() or _registra_spread_apertura is None:
        return risultati
    simboli = sorted({str(p.get("symbol") or "") for p in posizioni if p.get("symbol")})
    if not simboli:
        return risultati
    legge = lettore_quote or get_json
    for s in sessioni:
        in_finestra = bool(s.get("in_finestra_pre_apertura"))
        sec_da = s.get("secondi_dall_apertura")
        appena_aperta = isinstance(sec_da, (int, float)) and sec_da <= MINUTI_DOPO_APERTURA * 60
        if not (in_finestra or appena_aperta):
            continue
        # L'istante dell'APERTURA a cui si riferisce l'osservazione: se la
        # sessione si e' appena aperta e' l'ultima apertura effettiva, non la
        # prossima (scriverla qui produrrebbe un record con data futura).
        if appena_aperta and s.get("ultima_apertura_utc"):
            apertura = s["ultima_apertura_utc"]
        else:
            apertura = s.get("apertura_in_finestra_utc") or s.get("prossima_apertura_utc")
        if not apertura:
            continue
        for sym in simboli:
            q, _, err = legge(f"{BRIDGE}/quote?symbol={sym}")
            bid = ask = None
            fonte = "bridge:/quote"
            if isinstance(q, dict) and not err:
                bid, ask = q.get("bid"), q.get("ask")
            else:
                fonte = f"bridge:/quote errore: {err or 'risposta non valida'}"
            rec = _spread_apertura_record(
                s.get("sessione") or "n/d", str(apertura), sym, bid, ask, ora_utc(), fonte
            )
            esito = _registra_spread_apertura(P_SPREAD, rec)
            risultati.append({"simbolo": sym, **esito, "spread": rec.get("spread"), "sessione": s.get("sessione")})
    return risultati


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selftest", action="store_true", help="solo prove locali, nessuna rete")
    args = parser.parse_args()
    if args.selftest:
        return selftest()

    print(f"Modalita': {MODALITA} — FBL_CHIUDI_SESSIONE={'1' if ABILITATO else 'non impostato'}")
    print(f"POST che questo programma puo' inviare in questa corsa: {0 if not ABILITATO else 'al massimo '+str(MAX_CHIUSURE_GIORNO)}")

    convenzioni = carica_convenzioni()
    reg = carica_registro()
    reg["convenzioni"] = convenzioni
    reg["modalita"] = MODALITA

    conto = verifica_conto()
    if not conto["ok"]:
        reg["osservazioni"] = []
        reg["statistiche"] = {
            "bloccato": True, "motivo_blocco": "; ".join(conto["motivi"]),
            "posizioni_aperte": 0, "posizioni_in_profitto": 0, "decisioni_generate": 0,
            "chiamate_post": POST_CHIAMATE,
        }
        reg["sessioni"] = calendario_sessioni(dt.datetime.now(UTC))[0]
        reg["aggiornato_utc"] = ora_utc()
        scrivi_json(P_JSON, reg)
        scrivi_atomico(P_MD, genera_md(reg, conto, reg["sessioni"], None))
        print("BLOCCO: conto non verificato DEMO. Nessuna posizione letta, nessuna POST.")
        for m in conto["motivi"]:
            print(f"  - {m}")
        return 2

    login_demo = str((conto.get("account") or {}).get("login") or LOGIN_ATTESO)
    posizioni, errore_pos, info_pos = leggi_posizioni(login_demo)
    if posizioni is None:
        reg["osservazioni"] = []
        reg["statistiche"] = {
            "bloccato": True, "motivo_blocco": errore_pos, "header_posizioni": info_pos,
            "posizioni_aperte": 0, "posizioni_in_profitto": 0, "decisioni_generate": 0,
            "chiamate_post": POST_CHIAMATE,
        }
        reg["sessioni"] = calendario_sessioni(dt.datetime.now(UTC))[0]
        reg["aggiornato_utc"] = ora_utc()
        scrivi_json(P_JSON, reg)
        scrivi_atomico(P_MD, genera_md(reg, conto, reg["sessioni"], None))
        print(f"BLOCCO: /positions non affidabile ({errore_pos}). Nessuna POST.")
        return 2

    adesso = dt.datetime.now(UTC)
    sessioni, prossima = calendario_sessioni(adesso)
    fine = next((s for s in sessioni if s["in_finestra_pre_apertura"]), None)
    spread_registrati = []
    try:
        spread_registrati = registra_spread_sessioni(sessioni, posizioni, adesso)
    except Exception:
        spread_registrati = []
    sessione_attiva = fine["sessione"] if fine else (
        min(sessioni, key=lambda x: x["secondi_all_apertura"])["sessione"] if sessioni else "n/d"
    )
    apertura_attiva = (
        {"secondi_all_apertura": fine["secondi_all_apertura"],
         "in_finestra_pre_apertura": True,
         "apertura_utc": fine["apertura_in_finestra_utc"]}
        if fine else
        {"secondi_all_apertura": next((x["secondi_all_apertura"] for x in sessioni if x["sessione"] == sessione_attiva), None),
         "in_finestra_pre_apertura": False,
         "apertura_utc": next((x["prossima_apertura_utc"] for x in sessioni if x["sessione"] == sessione_attiva), None)}
    )

    # Una GET /history per asset: serve a volatilita' e follow-up. Include anche
    # gli asset delle osservazioni passate, cosi' l'esito reale continua a essere
    # compilato anche quando la sessione di riferimento e' cambiata.
    asset_lista = sorted(
        {str(p.get("symbol") or "") for p in posizioni if p.get("symbol")} |
        {str(o.get("asset") or "") for o in reg["osservazioni"] if o.get("asset")}
    )
    m1_per_asset = {}
    errori_m1 = {}
    for asset in asset_lista:
        m1, err = leggi_m1(asset, convenzioni)
        if err:
            errori_m1[asset] = err
        else:
            m1_per_asset[asset] = m1

    per_ticket = {str(p.get("ticket")): p for p in posizioni}
    gia = nuove_osservazioni(reg)
    ids_gia_presenti = set(gia)
    oggi = adesso.strftime("%Y-%m-%d")
    inviati_oggi = sum(
        1 for o in gia.values()
        if o.get("invio_tentato") and str(o.get("timestamp_utc") or "").startswith(oggi)
    )
    cap_rimanente = max(0, MAX_CHIUSURE_GIORNO - inviati_oggi)

    in_profitto = 0
    decisioni = 0
    nuove = 0
    aggiornate_followup = 0
    for pos in sorted(posizioni, key=lambda p: str(p.get("ticket"))):
        ticket = str(pos.get("ticket") or "")
        asset = str(pos.get("symbol") or "")
        pl = pl_netto_euro(pos)
        if pl > 0:
            in_profitto += 1
        pip = convenzioni["pip_size_dichiarati"].get(asset) or PIP_DEFAULT
        vol = volatilita_m1(m1_per_asset.get(asset), pip)
        apertura = dict(apertura_attiva)
        apertura["sessione"] = sessione_attiva
        chiave = id_osservazione(ticket, apertura.get("apertura_utc") or "n/d")
        oss = gia.get(chiave)
        if oss is None:
            dec = decide(pos, pl, vol, pip, apertura)
            if pl > 0:
                decisioni += 1
            oss = {
                "id": chiave, "timestamp_utc": ora_utc(), "sessione": sessione_attiva,
                "apertura_sessione_utc": apertura.get("apertura_utc"),
                "finestra_5min": apertura.get("in_finestra_pre_apertura"),
                "asset": asset, "ticket": pos.get("ticket"), "lato": str(pos.get("side") or "").upper(),
                "volume": pos.get("volume"), "prezzo_open": numero(pos.get("price_open")),
                "prezzo_current": numero(pos.get("price_current")),
                "bid": numero(pos.get("bid")), "ask": numero(pos.get("ask")),
                "sl": numero(pos.get("sl")), "tp": numero(pos.get("tp")),
                "valore_punto": numero(pos.get("valore_punto"), False),
                "commissione_ingresso": numero(pos.get("commission"), False),
                "digits": pos.get("digits"), "pip_size": pip,
                "pl_prima_euro": pl, "pl_lordo_euro": numero(pos.get("profit"), False),
                "pl_swap_euro": numero(pos.get("swap"), False),
                "pl_commissione_ingresso_euro": numero(pos.get("commission"), False),
                "azione": dec["azione"],
                "prezzo_azione": dec["prezzo_azione"],
                "distanza_target_pip": dec["distanza_target_pip"],
                "be_calcolato": dec["be_calcolato"], "motivo": dec["motivo"],
                "volatilita": dec["volatilita"],
                "secondi_all_apertura": dec["secondi_all_apertura"],
                "errore_m1": errori_m1.get(asset),
                "offset_utc_applicato": (m1_per_asset.get(asset) or {}).get("utc_offset_seconds_applied"),
                "divergenza_offset": (m1_per_asset.get(asset) or {}).get("divergenza_offset"),
                "invio_tentato": False, "esito_invio": "NON INVIATO (DRY-RUN)" if not ABILITATO else None,
                "verifica_demo_prima_post": None, "risposta_ponte": None,
                "follow_up": {},
            }
            reg["osservazioni"].append(oss)
            nuove += 1

        if ABILITATO and oss["azione"] in ("CHIUDI", "SPOSTA SL A BE"):
            agisci(oss, conto, per_ticket, cap_rimanente)
            if oss.get("invio_tentato"):
                cap_rimanente -= 1

    # Secondo passo: l'esito reale viene compilato per TUTTE le osservazioni,
    # comprese quelle delle sessioni precedenti e appena create. La decisione
    # resta congelata; cambia solo il follow-up sui M1 veri.
    aggiornate_followup = 0
    for oss in reg["osservazioni"]:
        oss["follow_up"] = followup(oss, m1_per_asset.get(str(oss.get("asset") or "")), per_ticket, adesso)
        if str(oss.get("id")) in ids_gia_presenti:
            aggiornate_followup += 1

    contatori = collections.Counter(o.get("azione") for o in reg["osservazioni"])
    reg["sessioni"] = sessioni
    reg["statistiche"] = {
        "modalita": MODALITA, "conto_demo_verificato": conto["ok"],
        "posizioni_aperte": len(posizioni), "posizioni_in_profitto": in_profitto,
        "posizioni_in_perdita": len(posizioni) - in_profitto,
        "decisioni_generate_in_questa_corsa": decisioni,
        "osservazioni_nuove": nuove, "osservazioni_followup_aggiornate": aggiornate_followup,
        "osservazioni_totali": len(reg["osservazioni"]),
        "sessione_riferimento": sessione_attiva,
        "prossima_apertura_utc": prossima.strftime("%Y-%m-%dT%H:%M:%SZ") if prossima else None,
        "in_finestra_pre_apertura": bool(fine),
        "decisioni_per_azione": dict(contatori),
        "tetto_giornaliero": MAX_CHIUSURE_GIORNO,
        "inviati_oggi_prima_corsa": inviati_oggi,
        "chiamate_post": POST_CHIAMATE,
        "errori_m1": errori_m1,
        "header_posizioni": info_pos,
    }
    reg["aggiornato_utc"] = ora_utc()
    scrivi_json(P_JSON, reg)
    scrivi_atomico(P_MD, genera_md(reg, conto, sessioni, prossima))

    print(f"Posizioni aperte: {len(posizioni)}")
    print(f"Posizioni in profitto: {in_profitto} (in perdita: {len(posizioni) - in_profitto})")
    print(f"Decisioni generate in questa corsa: {decisioni} ({dict(contatori)})")
    print(f"Prossima apertura sessione: {prossima.strftime('%Y-%m-%dT%H:%M:%SZ') if prossima else 'n/d'} "
          f"({sessione_attiva})" + (f" — DENTRO finestra {FINESTRA_MIN:g} min" if fine else " — fuori finestra"))
    print(f"Chiamate POST: {POST_CHIAMATE}" + ("  => ZERO POST confermato" if POST_CHIAMATE == 0 else ""))
    print(f"Registri scritti: {P_JSON} e {P_MD}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
