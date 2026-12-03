"""Esecutore ordini DEMO delle opportunita' live — Forex Backtest LAB.

REGOLA NON NEGOZIABILE: la MODALITA' DI DEFAULT E' DRY-RUN. In questa modalita'
non viene fatta NESSUNA chiamata POST: si leggono solo /health, /account,
/positions e /history, e si scrivono solo i file dentro ``risultati/``.
L'invio reale avviene SOLO se la variabile d'ambiente ``FBL_ORDINI_DEMO=1``
e' impostata esplicitamente, e SOLO dopo aver verificato che il conto collegato
e' un conto DEMO (``trade_mode == 0`` e ``reale is False``).

Cosa legge:
  - risultati/OPPORTUNITA_LIVE.json (tutte le opportunita' del monitor live);
  - risultati/VALIDAZIONI_LIVE_SALE.md e, se presente, .json (solo riepilogo).

Cosa scrive (solo dentro risultati/):
  - REGISTRO_TRADE_LIVE.json / .md / .csv  (un rigo per ogni tentativo);
  - DRY_RUN_REPORT.md                      (riepilogo della corsa).

Uso:
    python laboratorio/ricerca_strategie/esecutore_demo_live.py

Parametri configurabili via variabili d'ambiente (default dichiarati qui):
  FBL_ORDINI_DEMO            "1" abilita l'invio reale; qualunque altro valore = DRY-RUN
  FBL_LOGIN_DEMO             10013846026   login demo atteso (misurato)
  FBL_SERVER_DEMO            MetaQuotes-Demo  server demo atteso (misurato)
  FBL_RISCHIO_FRAZIONE       0.005         rischio per trade = 0,50% dell'equity
  FBL_MAX_POSIZIONI_PER_ASSET 5            tetto posizioni demo aperte PER ASSET (regola attiva)
  FBL_MAX_POSIZIONI_APERTE   100           freno tecnico globale (alto: non blocca prima di quello per asset)
  FBL_MAX_ORDINI_GIORNO      50            freno di emergenza: ordini al giorno
  FBL_RR_MIN                 1.5           reward/risk minimo
  FBL_DISTANZA_MIN_PIP       3             distanza minima entry-stop in pip
  FBL_SCARTO_MAX_PERCENT     1.0           scarto max segnale-vivo, come tgPiano() dell'app
  FBL_TIMEOUT_GET            10            timeout delle GET in secondi
  FBL_RIPREZZA               0/1           "1" attiva la riprezzatura delle sole candidate DRY-RUN
  FBL_SCADENZA_MINUTI        30            oltre questa eta' il segnale non viene inviato
  FBL_DISTANZA_RIPREZZO_PIP  5             distanza minima dello stop dopo il riprezzo
  FBL_MAX_LOTTI_RIPREZZO     5             lotti oltre i quali l'ordine non viene inviato
  FBL_UNA_POSIZIONE_PER_STRATEGIA 1        regola §12: una posizione aperta per
                                           (nome_formazione/regola, asset); multiple SOLO
                                           con scaletta TP dichiarata (tps / scaletta /
                                           tp1,tp2,...) con almeno due target

Il prezzo vivo e' letto con UNA GET /history per asset (timeframe M1, 3 candele),
riutilizzata per tutte le opportunita' dello stesso asset nella stessa corsa.
Non si inventa nessun prezzo: se la GET fallisce, l'opportunita' e' scartata.
"""
from __future__ import annotations

import collections
import csv
import datetime as dt
import hashlib
import json
import math
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

# ------------------------------------------------------------------ costanti

QUI = os.path.dirname(os.path.abspath(__file__))
RISULTATI = os.path.join(QUI, "risultati")

P_OPPORTUNITA = os.path.join(RISULTATI, "OPPORTUNITA_LIVE.json")
P_VALID_MD = os.path.join(RISULTATI, "VALIDAZIONI_LIVE_SALE.md")
P_VALID_JSON = os.path.join(RISULTATI, "VALIDAZIONI_LIVE_SALE.json")
P_REG_JSON = os.path.join(RISULTATI, "REGISTRO_TRADE_LIVE.json")
P_REG_MD = os.path.join(RISULTATI, "REGISTRO_TRADE_LIVE.md")
P_REG_CSV = os.path.join(RISULTATI, "REGISTRO_TRADE_LIVE.csv")
P_REPORT = os.path.join(RISULTATI, "DRY_RUN_REPORT.md")

# La console di Windows e' spesso cp1252: i messaggi in italiano con frecce o
# accenti non devono mai far cadere il programma prima di scrivere i registri.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

BRIDGE = "http://127.0.0.1:8000"
FEED_STORICO = "http://127.0.0.1:8001/history"

LOGIN_ATTESO = str(os.environ.get("FBL_LOGIN_DEMO", "10013846026"))
SERVER_ATTESO = os.environ.get("FBL_SERVER_DEMO", "MetaQuotes-Demo")
RISCHIO_FRAZIONE = float(os.environ.get("FBL_RISCHIO_FRAZIONE", "0.005"))
# Regola del proprietario: massimo 5 posizioni per OGNI asset diverso.
MAX_POSIZIONI_PER_ASSET = int(os.environ.get("FBL_MAX_POSIZIONI_PER_ASSET", "5"))
# Il vecchio tetto globale resta solo come freno tecnico, con default alto:
# non deve mai bloccare prima del tetto per asset.
MAX_POSIZIONI = int(os.environ.get("FBL_MAX_POSIZIONI_APERTE", "100"))
MAX_ORDINI_GIORNO = int(os.environ.get("FBL_MAX_ORDINI_GIORNO", "50"))
RR_MIN = float(os.environ.get("FBL_RR_MIN", "1.5"))
DISTANZA_MIN_PIP = float(os.environ.get("FBL_DISTANZA_MIN_PIP", "3"))
SCARTO_MAX_PERCENT = float(os.environ.get("FBL_SCARTO_MAX_PERCENT", "1.0"))
TIMEOUT_GET = float(os.environ.get("FBL_TIMEOUT_GET", "10"))
MODALITA = "LIVE" if os.environ.get("FBL_ORDINI_DEMO") == "1" else "DRY-RUN"
# Modalita' esplicita di RIPREZZATURA, decisa dal proprietario ("Riprezzale e inviale").
# Agisce SOLO sulle candidate gia' DRY-RUN non ancora inviate: non tocca le altre opportunita'.
RIPREZZA = os.environ.get("FBL_RIPREZZA") == "1"
SCADENZA_MINUTI = float(os.environ.get("FBL_SCADENZA_MINUTI", "30"))
DISTANZA_RIPREZZO_PIP = float(os.environ.get("FBL_DISTANZA_RIPREZZO_PIP", "5"))
COMMISSIONE_EUR_LOTTO = 1.50
PIP_PER_LATO = 1.0
MAX_LOTTI_RIPREZZO = float(os.environ.get("FBL_MAX_LOTTI_RIPREZZO", "5"))
DECISIONE_PROPRIETARIO = "Riprezzale e inviale (decisione del proprietario)"
# REGOLA NON NEGOZIABILE §12 (cervello/REGOLE.md): una sola posizione aperta per
# coppia (indicatore/strategia, asset). Il loop la forza a 1; solo il valore
# esplicito "0" la disattiva, e anche in quel caso restano attivi dedup e
# verifica dei dati. FBL_RIPREZZA non viene riattivato: blocca i segnali nuovi.
UNA_POSIZIONE_PER_STRATEGIA = os.environ.get("FBL_UNA_POSIZIONE_PER_STRATEGIA", "1") != "0"
# Campi dichiarati dal segnale per una scaletta di take profit. L'ordine e' la
# priorita' con cui vengono letti e dichiarati nel registro.
CAMPI_SCALETTA_TP = ("tps", "scaletta", "scaletta_tp_targets")
NOTE_APERTURA_POSIZIONE = ("nota_apertura", "note_apertura", "note", "notes", "opening_note")

# Passo del lotto: gli indici non hanno 0,01 (vedi tgPiano() in app.html,
# righe 48625-48648: il passo va chiesto al simbolo, mai indovinato).
PASSO_LOTTO = {
    "XAUUSD": 0.01, "XAGUSD": 0.01, "EURUSD": 0.01, "GBPUSD": 0.01,
    "USDJPY": 0.01, "US30": 0.1, "US500": 0.1,
}
PASSO_LOTTO_DEFAULT = 0.01

PIP_SIZE_DEFAULT = 0.0001
VALORE_UNITA_DEFAULT = 100.0

# Contatore processuale: in DRY-RUN resta necessariamente a zero.
POST_CHIAMATE = 0

CSV_CAMPI = [
    "id_opportunita", "timestamp_rilevamento_utc", "timestamp_opportunita_utc",
    "barra_utc", "asset", "timeframe", "sessione", "nome_formazione",
    "direzione_testo", "in_formazione", "livelli", "motivazione",
    "confidenza_punteggio", "confidenza_etichetta",
    "rr_segnale", "prezzo_segnale", "stop_segnale", "target_segnale",
    "prezzo_vivo", "prezzo_vivo_timestamp_utc", "prezzo_vivo_fonte",
    "scarto_assoluto", "scarto_percentuale", "scarto_pip",
    "scarto_frazione_distanza_stop", "distanza_segnale", "distanza_esecuzione",
    "pip_size", "valore_unita_euro", "lotti", "passo_lotto",
    "rischio_euro", "rischio_percentuale", "esito", "motivo",
    "ticket", "ordine_commento", "invio_tentato",
    "esito_finale", "pl", "durata_secondi", "stop_toccato", "target_toccato",
    "motivo_esito", "checklist_falliti",
    # campi della riprezzatura esplicita (FBL_RIPREZZA=1)
    "stato_originale", "decisione_proprietario", "timestamp_riprezzo_utc",
    "prezzo_segnale_originale", "prezzo_m1", "timestamp_m1_utc",
    "utc_offset_seconds_applied", "bid", "ask", "spread", "entry_riprezzato",
    "eta_segnale_minuti", "sl_originale", "tp_originale", "sl_traslato",
    "stop_riprezzato", "distanza_stop_pip", "tp_traslato", "tp_riprezzato",
    "rr_lordo", "rr_dopo_costi", "nota_target", "costi", "saldo_demo_euro",
    "rischio_euro_obiettivo", "rischio_euro_effettivo", "verifica_demo_prima_post",
    "prezzo_eseguito", "volume_eseguito", "deal", "aperte_asset",
    # campi della regola §12 (una posizione per strategia/asset, salvo scaletta TP)
    "strategia", "campo_strategia_usato", "id_segnale", "famiglia_segnale",
    "campo_scaletta_tp_usato", "scaletta_tp_targets", "posizioni_aperte_strategia",
]

# ------------------------------------------------------------------ utilita'


def ora_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def iso_ts(ts: int | float) -> str:
    return dt.datetime.fromtimestamp(int(ts), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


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


def numero(valore) -> float | None:
    """Un prezzo e' valido solo se e' un numero finito e positivo."""
    if valore is None or isinstance(valore, bool):
        return None
    try:
        n = float(valore)
    except (TypeError, ValueError):
        return None
    if n != n or n in (float("inf"), float("-inf")) or n <= 0:
        return None
    return n


def get_json(url: str) -> tuple[dict | list | None, dict, str | None]:
    """Una sola GET. Ritorna (corpo, header, errore). Mai POST da qui."""
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_GET) as risposta:
            corpo = json.load(risposta)
            return corpo, dict(risposta.headers), None
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        return None, {}, f"{type(exc).__name__}: {exc}"


def post_json(url: str, corpo: dict) -> tuple[dict | None, str | None]:
    """L'UNICO punto del programma che puo' scrivere sul conto.

    Chiamato solo se MODALITA' == 'LIVE', dopo una nuova verifica DEMO.
    Il campo ``senzaConferma`` e' la dichiarazione che la conferma e' gia'
    stata data dall'operatore (FBL_ORDINI_DEMO=1): il ponte lo ignora perche'
    non e' un campo del suo OrderRequest, ma resta nel body come traccia.
    """
    global POST_CHIAMATE
    if MODALITA != "LIVE":
        raise RuntimeError("POST bloccata: modalita' DRY-RUN (FBL_ORDINI_DEMO non e' 1)")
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


def chiave_opportunita(opp: dict) -> tuple:
    """Deduplica per asset + timeframe + barra + formazione."""
    return (
        str(opp.get("asset") or ""), str(opp.get("timeframe") or ""),
        str(opp.get("barra_utc") or ""), str(opp.get("nome_formazione") or ""),
    )


def id_opportunita(opp: dict) -> str:
    seme = "|".join([*map(str, chiave_opportunita(opp)), str(opp.get("timestamp_utc") or "")])
    return hashlib.sha1(seme.encode("utf-8")).hexdigest()[:12]


# ------------------------------------------------- regola §12: una posizione sola
#
# La chiave di dedup NON e' l'indice relativo della barra: e' il TEMPO ASSOLUTO
# della candela, la DIREZIONE e la STRATEGIA (nome_formazione/regola + asset).
# Le multiple sono ammesse solo come scaletta TP dichiarata sullo stesso segnale.


def campo_strategia(opp: dict) -> str:
    """Campo del segnale usato come nome strategia (dichiarato nel registro)."""
    for campo in ("regola", "nome_regola", "strategia", "nome_formazione"):
        if isinstance(opp.get(campo), str) and opp[campo].strip():
            return campo
    return ""


def nome_strategia(opp: dict) -> str:
    nome = ""
    campo = campo_strategia(opp)
    if campo:
        nome = str(opp[campo]).strip()
    return nome


def chiave_strategia(opp: dict) -> str:
    """ strategia = nome_formazione/regola + '|' + asset (regola §12). """
    return f"{nome_strategia(opp)}|{str(opp.get('asset') or '').strip()}"


def tempo_assoluto_candela(opp: dict) -> str | None:
    """Tempo ASSOLUTO della candela. Mai indice relativo (barra 0, 1, 2, ...)."""
    for campo in ("barra_utc", "barra_tempo_utc", "candela_utc", "time_open_utc"):
        valore = opp.get(campo)
        if isinstance(valore, bool) or valore is None:
            continue
        if isinstance(valore, (int, float)):
            return iso_ts(valore)
        if isinstance(valore, str) and valore.strip():
            testo = valore.strip()
            if parse_utc(testo):
                return testo
            try:
                return iso_ts(float(testo))
            except (TypeError, ValueError):
                continue
    return None


def direzione_segnale(opp: dict) -> int:
    """Direzione normalizzata: 1 LONG/BUY, -1 SHORT/SELL, 0 sconosciuta."""
    valore = opp.get("direzione")
    if isinstance(valore, bool):
        return 0
    if isinstance(valore, (int, float)) and int(valore) in (1, -1):
        return int(valore)
    if isinstance(valore, str):
        testo = valore.strip().upper()
        if testo in ("1", "LONG", "BUY"):
            return 1
        if testo in ("-1", "SHORT", "SELL"):
            return -1
    testo = str(opp.get("direzione_testo") or "").strip().upper()
    if testo in ("LONG", "BUY"):
        return 1
    if testo in ("SHORT", "SELL"):
        return -1
    return 0


def scaletta_tp(opp: dict) -> tuple[list[float], str | None]:
    """Restituisce (target validi, campo dichiarato). `tp` da solo NON e' scaletta.

    Campi ammessi, in ordine di priorita': `tps`, `scaletta`,
    `scaletta_tp_targets` (forma normalizzata) e i campi separati `tp1`, `tp2`,
    `tp3`, ... Il campo usato viene sempre dichiarato nel registro.
    """
    for campo in CAMPI_SCALETTA_TP:
        if campo not in opp or opp[campo] in (None, "", []):
            continue
        grezzo = opp[campo]
        valori: list[float | None] = []
        if isinstance(grezzo, str):
            valori = [numero(x) for x in re.findall(r"-?\d+(?:[.,]\d+)?", grezzo.replace(",", "."))]
        elif isinstance(grezzo, dict):
            chiavi = sorted(grezzo, key=lambda k: int(re.sub(r"\D", "", str(k)) or 0))
            valori = [numero(grezzo[k]) for k in chiavi]
        elif isinstance(grezzo, (list, tuple)):
            valori = [numero(x) for x in grezzo]
        else:
            valori = [numero(grezzo)]
        return [v for v in valori if v is not None], campo
    indici = []
    for chiave in opp:
        if re.fullmatch(r"tp\d+", str(chiave), re.IGNORECASE):
            indici.append((int(re.sub(r"\D", "", str(chiave))), chiave))
    if indici:
        indici.sort()
        valori = [numero(opp[chiave]) for _, chiave in indici]
        return [v for v in valori if v is not None], "tp1,tp2,..."
    return [], None


def chiave_segnale(opp: dict) -> tuple:
    """(tempo assoluto della candela, direzione, strategia, firma della scaletta).

    La firma della scaletta distingue TP1/TP2/TP3 dello STESSO segnale: senza di
    essa due step della scaletta sarebbero scambiati per lo stesso segnale
    ricalcolato. Senza scaletta la firma e' 'unico'.
    """
    targets, _ = scaletta_tp(opp)
    firma = ("tp", tuple(targets)) if len(targets) >= 2 else ("unico",)
    return (
        str(tempo_assoluto_candela(opp) or ""),
        direzione_segnale(opp),
        chiave_strategia(opp),
        firma,
    )


def famiglia_segnale(opp: dict) -> tuple | None:
    """Identita' del segnale prima degli step TP (stesso tempo/direzione/strategia)."""
    tempo = tempo_assoluto_candela(opp)
    direzione = direzione_segnale(opp)
    strategia = chiave_strategia(opp)
    if not tempo or direzione not in (1, -1) or not nome_strategia(opp) or not str(opp.get("asset") or "").strip():
        return None
    return tempo, direzione, strategia


def id_segnale(opp: dict) -> str:
    """Hash stabile della chiave §12. Vuoto se mancano i dati minimi."""
    if famiglia_segnale(opp) is None:
        return ""
    seme = "|".join(str(pezzo) for pezzo in chiave_segnale(opp))
    return hashlib.sha1(seme.encode("utf-8")).hexdigest()[:12]


def indici_segnale_gia_processati(reg: dict) -> set[str]:
    """Segnali gia' registrati: blocca il segnale ricalcolato in giri successivi."""
    return {id_segnale(t) for t in (reg or {}).get("tentativi", [])
            if isinstance(t, dict) and id_segnale(t)}


def motivo_una_posizione(strategia: str, asset: str) -> str:
    """Testo esatto richiesto dal proprietario per la regola §12."""
    return (f"NON INVIATO — già una posizione aperta per {strategia} "
            f"(asset={asset}); multiple solo con scaletta TP dichiarata")


def riga_registro_per_posizione(pos: dict, reg: dict | None) -> dict | None:
    """Ricostruisce la nota di apertura dal registro (ticket o commento FBL-*)."""
    if isinstance(pos.get("_riga"), dict):
        return pos["_riga"]
    righe = [t for t in (reg or {}).get("tentativi", []) if isinstance(t, dict)]
    ticket = str(pos.get("ticket") or pos.get("positionId") or "")
    if ticket:
        for riga in righe:
            if str(riga.get("ticket") or "") == ticket:
                return riga
    commento = str(pos.get("comment") or "")
    m = re.search(r"FBL-(?:Demo|Rip)-([0-9a-f]{8})", commento, re.IGNORECASE)
    if m:
        for riga in righe:
            if str(riga.get("id_opportunita") or "").startswith(m.group(1)):
                return riga
    return None


def posizioni_da_registro(reg: dict | None) -> list[dict]:
    """Note di apertura del registro: copre il ritardo con cui /positions mostra il ticket."""
    fuori = []
    for riga in (reg or {}).get("tentativi", []):
        if not isinstance(riga, dict) or not riga.get("ticket"):
            continue
        if riga.get("esito_finale") == "CHIUSO":
            continue
        fuori.append({
            "ticket": riga["ticket"], "symbol": riga.get("asset"),
            "comment": riga.get("ordine_commento") or "",
            "_riga": riga,
        })
    return fuori


def info_strategia_posizione(pos: dict, reg: dict | None) -> dict | None:
    """Strategia e famiglia del segnale che ha aperto una posizione, o None."""
    riga = riga_registro_per_posizione(pos, reg)
    asset = str(pos.get("symbol") or (riga or {}).get("asset") or "").strip()
    if riga is not None:
        return {
            "strategia": chiave_strategia(riga),
            "famiglia": famiglia_segnale({**riga, "asset": asset or riga.get("asset")}),
            "fonte": "registro (ticket o commento di apertura)",
        }
    for campo in NOTE_APERTURA_POSIZIONE + ("strategia", "nome_formazione"):
        valore = pos.get(campo)
        if not isinstance(valore, str) or not valore.strip():
            continue
        testo = valore.strip()
        strategia = testo if "|" in testo else f"{testo}|{asset}"
        return {
            "strategia": strategia,
            "famiglia": famiglia_segnale({**pos, "nome_formazione": testo.split("|")[0], "asset": asset}),
            "fonte": f"nota di apertura {campo}",
        }
    return None


def posizioni_uniche(posizioni: list | None, reg: dict | None = None) -> list[dict]:
    """Unisce /positions e note del registro, deduplicando per ticket."""
    viste: set[str] = set()
    uniche: list[dict] = []
    for posizione in list(posizioni or []) + posizioni_da_registro(reg):
        if not isinstance(posizione, dict):
            continue
        ticket = str(posizione.get("ticket") or posizione.get("positionId") or "")
        chiave = ticket or "corpo:" + json.dumps(posizione, sort_keys=True, default=str)
        if chiave in viste:
            continue
        viste.add(chiave)
        uniche.append(posizione)
    return uniche


def conta_posizioni_per_strategia(posizioni: list | None, reg: dict | None = None) -> dict[str, int]:
    """Posizioni demo aperte per strategia (chiave `nome|asset`), dedup per ticket."""
    conteggio: collections.Counter = collections.Counter()
    for posizione in posizioni_uniche(posizioni, reg):
        info = info_strategia_posizione(posizione, reg)
        if info and info.get("strategia"):
            conteggio[info["strategia"]] += 1
    return dict(conteggio)


def famiglie_aperte_per_strategia(posizioni: list | None, reg: dict | None = None) -> dict[str, list]:
    """Famiglie dei segnali che hanno aperto le posizioni, per strategia."""
    out: dict[str, list] = collections.defaultdict(list)
    for posizione in posizioni_uniche(posizioni, reg):
        info = info_strategia_posizione(posizione, reg)
        if info and info.get("strategia"):
            out[info["strategia"]].append(info.get("famiglia"))
    return dict(out)


def prepara_regola_unica(opp: dict, posizioni: list | None = None, reg: dict | None = None,
                         segnali_gia_visti: set[str] | None = None) -> tuple[dict, str | None]:
    """Calcola i campi §12 e restituisce (campi da scrivere, motivo di blocco o None).

    Fail-closed: senza tempo assoluto della candela, direzione, nome strategia o
    asset il segnale viene bloccato con un motivo esplicito. Con una posizione
    gia' aperta della stessa strategia serve una scaletta TP dichiarata con al
    meno due target, e la posizione aperta deve appartenere allo stesso segnale.
    """
    asset = str(opp.get("asset") or "").strip()
    nome = nome_strategia(opp)
    strategia = chiave_strategia(opp)
    tempo = tempo_assoluto_candela(opp)
    direzione = direzione_segnale(opp)
    targets, campo_tp = scaletta_tp(opp)
    famiglia = famiglia_segnale(opp)
    idem = id_segnale(opp)
    campi = {
        "strategia": strategia if nome and asset else None,
        "campo_strategia_usato": campo_strategia(opp) or None,
        "id_segnale": idem or None,
        "famiglia_segnale": "|".join(str(x) for x in famiglia) if famiglia else None,
        "campo_scaletta_tp_usato": campo_tp,
        "scaletta_tp_targets": targets,
        "posizioni_aperte_strategia": None,
    }
    if not (nome and asset and tempo and direzione in (1, -1)):
        return campi, ("NON INVIATO — dati mancanti per la regola di una posizione sola: "
                       "servono nome_formazione/regola, asset, barra_utc (tempo assoluto "
                       "della candela) e direzione")
    if segnali_gia_visti and idem in segnali_gia_visti:
        return campi, ("NON INVIATO — segnale ricalcolato: stessa candela (tempo assoluto), "
                       f"direzione e strategia {strategia} gia' processati; una sola posizione "
                       "per segnale salvo scaletta TP dichiarata")
    if posizioni is not None:
        campi["posizioni_aperte_strategia"] = conta_posizioni_per_strategia(posizioni, reg).get(strategia, 0)
    if not UNA_POSIZIONE_PER_STRATEGIA or not posizioni:
        return campi, None
    aperte = campi["posizioni_aperte_strategia"] or 0
    if aperte == 0:
        return campi, None
    if len(targets) < 2:
        # Il motivo resta ESATTAMENTE quello richiesto dal proprietario; il campo
        # usato (o la sua assenza) e' dichiarato nei campi del rigo.
        return campi, motivo_una_posizione(strategia, asset)
    famiglie = famiglie_aperte_per_strategia(posizioni, reg).get(strategia, [])
    if famiglia not in famiglie:
        return campi, ("NON INVIATO — scaletta TP dichiarata in " + str(campo_tp)
                       + f" ma le posizioni aperte per {strategia} non appartengono allo stesso "
                         "segnale (tempo assoluto/direzione diversi); multiple solo sullo stesso segnale")
    return campi, None


# ------------------------------------------------------------- fonti in lettura


def carica_opportunita() -> tuple[list[dict], int, str | None]:
    dati = leggi_json(P_OPPORTUNITA, None)
    if not isinstance(dati, list):
        return [], 0, f"{os.path.basename(P_OPPORTUNITA)} non leggibile o non e' un array"
    valide = [x for x in dati if isinstance(x, dict)]
    viste: set[tuple] = set()
    viste_segnali: set[str] = set()
    uniche: list[dict] = []
    duplicate = 0
    for opp in valide:
        k = chiave_opportunita(opp)
        idem = id_segnale(opp)
        # Regola §12: tempo assoluto della candela + direzione + strategia (piu'
        # l'eventuale step della scaletta TP). L'indice relativo non e' una chiave.
        if k in viste or (idem and idem in viste_segnali):
            duplicate += 1
            continue
        viste.add(k)
        if idem:
            viste_segnali.add(idem)
        uniche.append(opp)
    # Priorita': piu' recente, poi piu' confidente, poi minore scarto (calcolato dopo).
    uniche.sort(key=lambda x: str(x.get("timestamp_utc") or ""), reverse=True)
    return uniche, duplicate, None


def legge_validazioni() -> dict:
    """Legge (solo lettura) il riepilogo delle validazioni, se presente.

    Il file .json, quando esiste, viene usato se contiene i conteggi; il .md
    viene sempre letto e i conteggi delle righe della tabella vengono ricalcolati.
    Non e' una fonte di ordini: e' un controllo incrociato dichiarato.
    """
    out = {
        "md_presente": os.path.isfile(P_VALID_MD),
        "json_presente": os.path.isfile(P_VALID_JSON),
        "righe_tabella": 0,
        "categorie": {},
        "conteggi_dichiarati": {},
        "nota": "",
    }
    if out["json_presente"]:
        j = leggi_json(P_VALID_JSON, None)
        if isinstance(j, dict):
            for chiave in ("categorie", "conteggi", "conteggi_dichiarati", "statistiche"):
                if isinstance(j.get(chiave), dict):
                    out["conteggi_dichiarati"].update(j[chiave])
    if out["md_presente"]:
        try:
            with open(P_VALID_MD, "r", encoding="utf-8") as f:
                testo = f.read()
        except OSError:
            testo = ""
        conteggi: collections.Counter = collections.Counter()
        for riga in testo.splitlines():
            if not re.match(r"^\|\s*\d{4}-\d\d-\d\dT", riga):
                continue
            colonne = [c.strip() for c in riga.strip().strip("|").split("|")]
            if len(colonne) >= 4:
                out["righe_tabella"] += 1
                categoria = colonne[3].lower()
                if categoria in ("pronto", "mancano dati", "scartato"):
                    conteggi[categoria] += 1
        out["categorie"] = dict(conteggi)
        m = re.search(r"\|\s*\*\*pronto\*\*\s*\(.*?\)\s*\|\s*\*\*(\d+)\*\*", testo)
        if m:
            out["conteggi_dichiarati"]["pronto"] = int(m.group(1))
    if not out["md_presente"] and not out["json_presente"]:
        out["nota"] = "VALIDAZIONI_LIVE_SALE non presente: filtro calcolato dai dati live"
    else:
        out["nota"] = ("usato solo come controllo incrociato: il filtro operativo e' ricalcolato "
                       "dalle opportunita' e dal prezzo vivo")
    return out


P_PARAMETRI_STRATEGIA = os.path.join(RISULTATI, "PARAMETRI_STRATEGIA.json")


def parametri_strategia(strategia: str | None, asset: str, sessione: str | None = None,
                         percorso: str | None = None) -> dict:
    """Legge risultati/PARAMETRI_STRATEGIA.json (scritto SOLO da motore_apprendimento.py,
    mai qui) e restituisce la correzione imparata per questa strategia/asset, se c'e'.
    Fail-safe per costruzione: file assente, vuoto, JSON non valido, o nessuna chiave
    corrispondente -> dizionario vuoto, e il chiamante usa gli stessi default di sempre
    (nessuna regressione per chi non ha mai fatto girare il motore di apprendimento).
    La chiave con sessione (piu' specifica) vince su quella senza, se c'e'.

    ``percorso`` e' None di default (non il modulo-level P_PARAMETRI_STRATEGIA come
    default argument): un default argument catturerebbe il valore al momento in cui
    Python definisce la funzione, non lo rileggerebbe piu' - un test che sovrascrive
    P_PARAMETRI_STRATEGIA del modulo non avrebbe nessun effetto. Qui si rilegge la
    variabile del modulo a ogni chiamata."""
    if percorso is None:
        percorso = P_PARAMETRI_STRATEGIA
    if not strategia or not asset:
        return {}
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            dati = json.load(f)
    except (OSError, ValueError):
        return {}
    parametri = dati.get("parametri") if isinstance(dati, dict) else None
    if not isinstance(parametri, dict):
        return {}
    if sessione:
        voce = parametri.get(f"{strategia}::{asset}::{sessione}")
        if isinstance(voce, dict):
            return voce
    voce = parametri.get(f"{strategia}::{asset}")
    return voce if isinstance(voce, dict) else {}


def verifica_conto() -> dict:
    """Verifica in sola lettura che il conto sia DEMO. Fail-closed."""
    esito = {
        "ok": False, "health": None, "account": None, "motivi": [],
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
            "login": login, "server": server,
            "trade_mode": trade_mode, "reale": reale,
            "login_atteso": LOGIN_ATTESO, "server_atteso": SERVER_ATTESO,
            "equity": account.get("equity"), "valuta": account.get("currency"),
        }
        if trade_mode != 0:
            esito["motivi"].append(f"trade_mode={trade_mode!r} non e' 0 (DEMO)")
        if reale is not False:
            esito["motivi"].append(f"reale={reale!r} non e' False")
        if login and login != LOGIN_ATTESO:
            esito["motivi"].append(f"login {login} diverso da quello demo atteso {LOGIN_ATTESO}")
        if server and server != SERVER_ATTESO:
            esito["motivi"].append(f"server {server} diverso da quello demo atteso {SERVER_ATTESO}")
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


def leggi_posizioni(login_demo: str) -> tuple[list[dict] | None, str | None]:
    """GET /positions, con controllo che la fotografia sia dello stesso conto demo."""
    corpo, header, errore = get_json(f"{BRIDGE}/positions")
    if errore:
        return None, errore
    if not isinstance(corpo, list):
        return None, "/positions non ha restituito un array"
    header_login = str(header.get("X-MT5-Login") or "")
    if header_login and header_login != login_demo:
        return None, f"/positions appartiene al login {header_login}, non a quello demo {login_demo}"
    return corpo, None


def conta_posizioni_per_asset(posizioni: list) -> dict[str, int]:
    """Conteggio delle posizioni demo aperte, per simbolo, da GET /positions."""
    conteggio: collections.Counter = collections.Counter()
    for p in posizioni or []:
        if isinstance(p, dict) and p.get("symbol"):
            conteggio[str(p["symbol"])] += 1
    return dict(conteggio)


def direzione_posizione_aperta(pos: dict) -> int | None:
    """1 = BUY, -1 = SELL, None se non dichiarato. Letto da /positions (campo 'side'), mai
    dedotto dal profitto. 'type' resta per compatibilita' con altre fonti MT5 (0=buy, 1=sell)."""
    lato = str(pos.get("side") or "").strip().upper()
    if lato == "BUY":
        return 1
    if lato == "SELL":
        return -1
    tipo = pos.get("type")
    if tipo == 0:
        return 1
    if tipo == 1:
        return -1
    return None


def direzione_opposta_aperta(asset: str, direzione: int, posizioni: list) -> str | None:
    """Ritorna 'BUY' o 'SELL' se esiste gia' una posizione aperta sullo stesso asset nella
    direzione OPPOSTA a quella della candidata; None se la via e' libera."""
    for p in posizioni or []:
        if not isinstance(p, dict) or str(p.get("symbol") or "") != asset:
            continue
        d = direzione_posizione_aperta(p)
        if d is not None and d == -direzione:
            return "BUY" if d == 1 else "SELL"
    return None


def motivo_tetto_asset(asset: str, aperte: int) -> str:
    """Testo esatto richiesto dal proprietario per il rifiuto per-asset."""
    return (f"NON INVIATO — tetto {MAX_POSIZIONI_PER_ASSET} posizioni per asset raggiunto "
            f"(asset={asset}, aperte={aperte})")


def prezzi_vivi(asset_lista: list[str]) -> tuple[dict[str, dict], dict[str, str]]:
    """Una GET /history M1 per asset. Nessun prezzo inventato nei buchi."""
    prezzi: dict[str, dict] = {}
    errori: dict[str, str] = {}
    for asset in sorted(asset_lista):
        url = FEED_STORICO + "?" + urllib.parse.urlencode(
            {"symbol": asset, "timeframe": "M1", "count": 3}
        )
        corpo, _, errore = get_json(url)
        if errore:
            errori[asset] = errore
            continue
        if not isinstance(corpo, dict) or not corpo.get("ok") or not isinstance(corpo.get("candles"), list):
            errori[asset] = "risposta /history non valida"
            continue
        offset = corpo.get("utc_offset_seconds_applied")
        if not isinstance(offset, (int, float)) or not (-43200 <= offset <= 50400):
            errori[asset] = f"utc_offset_seconds_applied non plausibile: {offset!r}"
            continue
        candele = []
        for c in corpo["candles"]:
            if not isinstance(c, dict):
                continue
            close = numero(c.get("close"))
            if close is None:
                continue
            try:
                t = int(c.get("time"))
            except (TypeError, ValueError):
                continue
            candele.append((t, close))
        if not candele:
            errori[asset] = "nessuna candela M1 valida nella risposta"
            continue
        candele.sort(key=lambda x: x[0])
        t, close = candele[-1]
        prezzi[asset] = {
            "prezzo": close, "timestamp_utc": iso_ts(t), "time_unix": t,
            "fonte": url, "digits": corpo.get("digits"),
            "utc_offset_seconds_applied": offset, "candele_valide": len(candele),
        }
    return prezzi, errori


# ------------------------------------------------------------------ registro


def carica_registro() -> dict:
    reg = leggi_json(P_REG_JSON, None)
    if not isinstance(reg, dict) or not isinstance(reg.get("tentativi"), list):
        return {
            "schema": "esecutore-demo-live-1",
            "creato_utc": ora_utc(),
            "tentativi": [],
            "statistiche": {},
        }
    return reg


def indice_gia_processati(reg: dict) -> set[str]:
    return {str(t.get("id_opportunita")) for t in reg["tentativi"] if isinstance(t, dict)}


def ordini_inviati_oggi(reg: dict, giorno: str) -> int:
    return sum(
        1 for t in reg["tentativi"]
        if isinstance(t, dict) and t.get("invio_tentato") and str(t.get("timestamp_rilevamento_utc") or "").startswith(giorno)
    )


# ----------------------------------------------------------------- valutazione


def valuta(opp: dict, prezzi: dict[str, dict], errori_prezzi: dict[str, str],
           slot: int, inviati_oggi: int, equity: float,
           posizioni_per_asset: dict[str, int] | None = None,
           posizioni: list | None = None, reg: dict | None = None,
           segnali_gia_visti: set[str] | None = None) -> dict:
    """Costruisce un rigo completo. Ogni scarto ha un motivo in parole."""
    posizioni_per_asset = posizioni_per_asset or {}
    adesso = ora_utc()
    entry = numero(opp.get("entry"))
    sl = numero(opp.get("sl"))
    tp = numero(opp.get("tp"))
    direzione = opp.get("direzione")
    asset = str(opp.get("asset") or "")
    pip = numero(opp.get("pip_size")) or PIP_SIZE_DEFAULT
    valore_unita = numero(opp.get("valore_unita_euro")) or VALORE_UNITA_DEFAULT
    passo = PASSO_LOTTO.get(asset, PASSO_LOTTO_DEFAULT)

    riga = {
        "id_opportunita": id_opportunita(opp),
        "timestamp_rilevamento_utc": adesso,
        "timestamp_opportunita_utc": opp.get("timestamp_utc"),
        "barra_utc": opp.get("barra_utc"),
        "asset": asset,
        "timeframe": opp.get("timeframe"),
        "sessione": opp.get("sessione"),
        "nome_formazione": opp.get("nome_formazione"),
        "direzione_testo": "LONG" if direzione == 1 else ("SHORT" if direzione == -1 else "?"),
        "in_formazione": bool(opp.get("in_formazione")),
        "livelli": opp.get("livelli") or {},
        "motivazione": opp.get("motivo") or opp.get("didascalia_grafico"),
        "confidenza_punteggio": (opp.get("confidenza") or {}).get("punteggio"),
        "confidenza_etichetta": (opp.get("confidenza") or {}).get("etichetta"),
        "rr_segnale": opp.get("rr"),
        "prezzo_segnale": entry, "stop_segnale": sl, "target_segnale": tp,
        "prezzo_vivo": None, "prezzo_vivo_timestamp_utc": None, "prezzo_vivo_fonte": None,
        "scarto_assoluto": None, "scarto_percentuale": None, "scarto_pip": None,
        "scarto_frazione_distanza_stop": None,
        "distanza_segnale": None, "distanza_esecuzione": None,
        "pip_size": pip, "valore_unita_euro": valore_unita,
        "lotti": None, "passo_lotto": passo,
        "rischio_euro": None, "rischio_percentuale": RISCHIO_FRAZIONE * 100,
        "esito": "SCARTATO", "motivo": "",
        "ticket": None, "ordine_commento": None, "invio_tentato": False,
        "esito_finale": None, "pl": None, "durata_secondi": None,
        "stop_toccato": None, "target_toccato": None, "motivo_esito": None,
        "checklist_falliti": [],
        "aperte_asset": posizioni_per_asset.get(asset, 0),
        # regola §12: compilati subito dopo, anche in caso di blocco
        "strategia": None, "campo_strategia_usato": None, "id_segnale": None,
        "famiglia_segnale": None, "campo_scaletta_tp_usato": None,
        "scaletta_tp_targets": [], "posizioni_aperte_strategia": None,
    }

    def scarta(motivo: str) -> dict:
        riga["esito"] = "SCARTATO"
        riga["motivo"] = motivo
        return riga

    def non_invia(motivo: str) -> dict:
        riga["esito"] = "NON INVIATO"
        riga["motivo"] = motivo
        return riga

    # 1) Campi obbligatori.
    if entry is None or sl is None or tp is None or direzione not in (1, -1):
        return scarta("campi obbligatori mancanti o non numerici (entry, stop, target, direzione)")
    if (opp.get("stato") or "") == "scartata":
        return scarta(f"gia' scartata dal monitor: {opp.get('motivo') or 'motivo non dichiarato'}")

    # 1b) REGOLA DEL PROPRIETARIO: tetto di 5 posizioni APERTE PER ASSET.
    #     Va prima del freno globale, cosi' e' sempre il tetto per asset a decidere.
    aperte = posizioni_per_asset.get(asset, 0)
    if aperte >= MAX_POSIZIONI_PER_ASSET:
        return non_invia(motivo_tetto_asset(asset, aperte))

    # 1b2) REGOLA DEL PROPRIETARIO (1 dicembre 2026): mai una posizione contro l'altra sullo
    #      stesso asset. MISURATO dal vivo: BUY e SELL aperti insieme su XAUUSD nello stesso
    #      momento. Se esiste gia' una posizione aperta nella direzione OPPOSTA sullo stesso
    #      asset, non si apre: prima deve chiudersi quella (da sola, o dal controllo
    #      invalidazione), altrimenti sono due strategie in conflitto sullo stesso simbolo.
    opposta = direzione_opposta_aperta(asset, direzione, posizioni)
    if opposta:
        richiesta = "BUY" if direzione == 1 else "SELL"
        return non_invia(
            f"NON INVIATO — gia' aperta {opposta} su {asset}: vietato aprire {richiesta} "
            "nella direzione opposta sullo stesso asset (regola del proprietario, 1/12/2026)"
        )

    # 1c) REGOLA §12: una sola posizione aperta per (strategia, asset).
    #     Il dedup e' su tempo assoluto della candela + direzione + strategia;
    #     le multiple richiedono una scaletta TP dichiarata con >= 2 target.
    campi_regola, blocco_regola = prepara_regola_unica(
        opp, posizioni, reg, segnali_gia_visti
    )
    riga.update(campi_regola)
    if blocco_regola:
        return non_invia(blocco_regola)

    # 1d) Motore di apprendimento (risultati/PARAMETRI_STRATEGIA.json, scritto SOLO da
    #     motore_apprendimento.py): se un campione sufficiente ha mostrato che questa
    #     strategia/asset perde in modo sistematico, non si apre piu'. Fail-safe: nessuna
    #     voce -> {} -> nessun effetto, comportamento identico a prima di oggi.
    appreso = parametri_strategia(nome_strategia(opp), asset, opp.get("sessione"))
    if appreso.get("attiva") is False:
        return non_invia("NON INVIATO — strategia disattivata dal motore di apprendimento: "
                          + str(appreso.get("motivo") or "campione sfavorevole"))

    falliti = [k for k, v in (opp.get("checklist") or {}).items()
               if isinstance(v, dict) and v.get("esito") == "fallito"]
    riga["checklist_falliti"] = falliti
    if falliti:
        return scarta("checklist con controlli falliti: " + ", ".join(sorted(falliti)))

    # 2) Lato corretto e distanza minima sul segnale.
    distanza_segnale = abs(entry - sl)
    riga["distanza_segnale"] = distanza_segnale
    if direzione == 1 and not (sl < entry < tp):
        return scarta(f"livelli non coerenti per LONG: stop {sl} deve essere sotto e target {tp} sopra l'entrata {entry}")
    if direzione == -1 and not (sl > entry > tp):
        return scarta(f"livelli non coerenti per SHORT: stop {sl} deve essere sopra e target {tp} sotto l'entrata {entry}")
    distanza_min_pip_effettiva = appreso.get("distanza_min_pip", DISTANZA_MIN_PIP)
    if distanza_segnale / pip < distanza_min_pip_effettiva:
        return scarta(f"distanza entry-stop {distanza_segnale:.6g} sotto il minimo di "
                      f"{distanza_min_pip_effettiva} pip")

    rr_min_effettivo = appreso.get("rr_min", RR_MIN)
    rr = abs(tp - entry) / distanza_segnale
    if rr < rr_min_effettivo:
        return scarta(f"RR {rr:.2f} sotto la soglia {rr_min_effettivo}")

    # 3) Prezzo vivo (mai inventato).
    vivo = prezzi.get(asset)
    if vivo is None:
        return scarta(f"prezzo vivo non disponibile: {errori_prezzi.get(asset, 'GET /history non riuscita')}")
    prezzo_vivo = vivo["prezzo"]
    riga["prezzo_vivo"] = prezzo_vivo
    riga["prezzo_vivo_timestamp_utc"] = vivo["timestamp_utc"]
    riga["prezzo_vivo_fonte"] = vivo["fonte"]

    scarto = abs(prezzo_vivo - entry)
    riga["scarto_assoluto"] = scarto
    riga["scarto_percentuale"] = scarto / entry * 100.0
    riga["scarto_pip"] = scarto / pip
    riga["scarto_frazione_distanza_stop"] = scarto / distanza_segnale
    if riga["scarto_percentuale"] > SCARTO_MAX_PERCENT:
        return scarta(
            f"segnale vecchio: entrata {entry:.6g} distante {riga['scarto_percentuale']:.2f}% "
            f"dal prezzo vivo {prezzo_vivo:.6g}, oltre il {SCARTO_MAX_PERCENT:.2f}% ammesso"
        )

    # 4) I livelli devono essere coerenti ANCHE col prezzo vivo (non solo col segnale).
    if direzione == 1 and not (sl < prezzo_vivo < tp):
        return scarta(f"stop/target non piu' coerenti col prezzo vivo {prezzo_vivo:.6g} per un LONG")
    if direzione == -1 and not (sl > prezzo_vivo > tp):
        return scarta(f"stop/target non piu' coerenti col prezzo vivo {prezzo_vivo:.6g} per un SHORT")

    # 5) Sizing: 0,50% dell'equity sulla distanza PREZZO VIVO -> STOP.
    #    La distanza dal segnale resta registrata, ma il rischio reale si calcola
    #    da dove l'ordine verrebbe eseguito davvero.
    distanza_esecuzione = abs(prezzo_vivo - sl)
    riga["distanza_esecuzione"] = distanza_esecuzione
    if distanza_esecuzione <= 0:
        return scarta("distanza prezzo vivo-stop non positiva")
    rischio_euro = equity * RISCHIO_FRAZIONE
    lotti_grezzi = rischio_euro / (distanza_esecuzione * valore_unita)
    lotti = math.floor(lotti_grezzi / passo + 1e-9) * passo
    lotti = round(lotti, 8)
    riga["lotti"] = lotti
    riga["rischio_euro"] = round(lotti * distanza_esecuzione * valore_unita, 4)
    if lotti <= 0:
        return scarta(
            f"sizing sotto il lotto minimo ({passo}): lotti grezzi {lotti_grezzi:.6f} "
            f"con rischio {rischio_euro:.2f} EUR"
        )

    # 6) Freni di sicurezza: posizioni aperte e tetto giornaliero.
    if slot <= 0:
        return scarta(
            f"limite di sicurezza {MAX_POSIZIONI} posizioni demo aperte simultanee raggiunto "
            f"(slot disponibili: {slot})"
        )
    # Regola del proprietario (1 dicembre 2026): tetto a 0 = nessun tetto, non esiste.
    if MAX_ORDINI_GIORNO > 0 and inviati_oggi >= MAX_ORDINI_GIORNO:
        return scarta(f"tetto giornaliero di {MAX_ORDINI_GIORNO} ordini raggiunto ({inviati_oggi} inviati oggi)")

    riga["esito"] = "DRY-RUN" if MODALITA == "DRY-RUN" else "INVIATO"
    riga["motivo"] = (
        f"filtri superati: RR {rr:.2f}, distanza stop {distanza_segnale / pip:.1f} pip, "
        f"scarto {riga['scarto_percentuale']:.2f}%, lotti {lotti:.4f} per {riga['rischio_euro']:.2f} EUR "
        f"({RISCHIO_FRAZIONE * 100:.2f}% dell'equity)"
    )
    return riga


# --------------------------------------------------------------- esiti inviati


def aggiorna_esiti(reg: dict) -> int:
    """Nei giri successivi recupera P/L e durata da /positions e /history_deals."""
    pending = [t for t in reg["tentativi"] if isinstance(t, dict) and t.get("ticket")
               and t.get("esito") == "INVIATO" and not t.get("esito_finale")]
    if not pending:
        return 0
    ticket_da = [str(t["ticket"]) for t in pending]
    ora = dt.datetime.now(dt.timezone.utc)
    from_ts = int(ora.timestamp()) - 30 * 24 * 3600
    to_ts = int(ora.timestamp()) + 24 * 3600
    for t in pending:
        try:
            ts = dt.datetime.strptime(str(t["timestamp_rilevamento_utc"]), "%Y-%m-%dT%H:%M:%SZ")
            from_ts = min(from_ts, int(ts.replace(tzinfo=dt.timezone.utc).timestamp()) - 3600)
        except (ValueError, TypeError):
            pass

    posizioni, err_p = get_json(f"{BRIDGE}/positions")
    if err_p or not isinstance(posizioni, list):
        posizioni = []
    storico, err_s = get_json(f"{BRIDGE}/history_deals?" + urllib.parse.urlencode(
        {"from_ts": from_ts, "to_ts": to_ts}
    ))
    if err_s or not isinstance(storico, list):
        storico = []
    per_ticket_pos = {str(p.get("ticket")): p for p in posizioni if isinstance(p, dict)}
    per_ticket_chiuse = {str(d.get("positionId")): d for d in storico if isinstance(d, dict)}

    aggiornati = 0
    for t in pending:
        ticket = str(t["ticket"])
        chiusa = per_ticket_chiuse.get(ticket)
        if chiusa:
            pl = sum(float(chiusa.get(k) or 0) for k in ("profit", "swap", "commission"))
            durata = int(chiusa.get("timeClose", 0)) - int(chiusa.get("timeOpen", 0))
            tol = max(2 * (numero(t.get("pip_size")) or PIP_SIZE_DEFAULT), 0.02)
            stop = math.isclose(float(chiusa.get("priceClose") or 0), float(t["stop_segnale"]), abs_tol=tol)
            target = math.isclose(float(chiusa.get("priceClose") or 0), float(t["target_segnale"]), abs_tol=tol)
            motivo = str(chiusa.get("reason") or "MT5")
            if target and motivo.upper() == "TP":
                parole = "successo: target raggiunto, il deal di chiusura riporta il motivo TP"
            elif stop and motivo.upper() == "SL":
                parole = "fallimento: stop colpito, il deal di chiusura riporta il motivo SL"
            elif motivo.upper() == "STOP OUT":
                parole = "fallimento: stop out del broker (margine insufficiente)"
            elif motivo.upper() == "TP":
                parole = "successo: chiusura per take profit (prezzo di chiusura non coincidente col TP dichiarato)"
            elif motivo.upper() == "SL":
                parole = "fallimento: chiusura per stop loss (prezzo di chiusura non coincidente con lo SL dichiarato)"
            else:
                parole = f"chiusura {motivo}: motivo letto dallo storico deal del broker, non dedotto dal prezzo"
            t.update({
                "esito_finale": "CHIUSO", "pl": round(pl, 4), "durata_secondi": durata,
                "stop_toccato": bool(stop), "target_toccato": bool(target),
                "motivo_esito": parole, "prezzo_chiusura": chiusa.get("priceClose"),
            })
            aggiornati += 1
            continue
        aperta = per_ticket_pos.get(ticket)
        if aperta:
            t.update({
                "esito_finale": "APERTO",
                "pl": round(float(aperta.get("profit") or 0), 4),
                "durata_secondi": max(0, int(ora.timestamp() - float(aperta.get("time") or ora.timestamp()))),
                "motivo_esito": "ancora aperta: P/L e durata letti da GET /positions, esito non ancora noto",
            })
            aggiornati += 1
    if ticket_da:
        print(f"  Aggiornamento esiti: {aggiornati}/{len(ticket_da)} ticket con esito noto "
              f"(GET /positions e /history_deals).")
    return aggiornati


# ------------------------------------------------------------- riprezzatura (FBL_RIPREZZA=1)


def parse_utc(testo) -> dt.datetime | None:
    try:
        return dt.datetime.strptime(str(testo), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except (ValueError, TypeError):
        return None


def tick_da_posizioni(posizioni: list, asset: str) -> dict | None:
    """Bid/ask corrente: il ponte lo espone in GET /positions (symbol_info_tick)."""
    for p in posizioni or []:
        if not isinstance(p, dict) or p.get("symbol") != asset:
            continue
        bid, ask = numero(p.get("bid")), numero(p.get("ask"))
        if bid is not None and ask is not None and ask >= bid > 0:
            return {
                "bid": bid, "ask": ask, "spread": ask - bid,
                "fonte": "GET /positions (bid/ask del tick MT5, sola lettura)",
            }
    return None


def tick_da_quote(asset: str, bridge: str = BRIDGE) -> dict | None:
    """Riserva di tick_da_posizioni: GET /quote?symbol=X, sola lettura, non serve una
    posizione aperta su quell'asset. SEGNALATO dal proprietario (2 dicembre 2026): senza
    questa riserva, un asset a zero posizioni (es. XAGUSD, US500) risultava sempre "nessun
    tick MT5" anche a mercato aperto e con il feed /history vivo per lo stesso simbolo —
    era la fonte sbagliata (/positions), non il mercato chiuso."""
    url = bridge + "/quote?" + urllib.parse.urlencode({"symbol": asset})
    corpo, _, errore = get_json(url)
    if errore or not isinstance(corpo, dict):
        return None
    bid, ask = numero(corpo.get("bid")), numero(corpo.get("ask"))
    if bid is not None and ask is not None and ask >= bid > 0:
        return {
            "bid": bid, "ask": ask, "spread": ask - bid,
            "fonte": "GET /quote (bid/ask del tick MT5, sola lettura, senza posizioni aperte)",
        }
    return None


def costi_riprezzo(pip: float, valore_unita: float, lotti: float) -> dict:
    """1 pip per lato + 1,50 EUR/lotto, espressi anche in unita' di prezzo.

    In unita' di prezzo il costo NON dipende dai lotti: (1,50 EUR * L) / (V * L)
    = 1,50 / V. Serve per calcolare l'RR *dopo* costi senza giri circolari.
    """
    pip_price = PIP_PER_LATO * pip
    commissione_price = COMMISSIONE_EUR_LOTTO / valore_unita
    costo_price = 2.0 * pip_price + commissione_price
    return {
        "commissione_eur_per_lotto": COMMISSIONE_EUR_LOTTO,
        "commissione_eur_totali": round(COMMISSIONE_EUR_LOTTO * lotti, 4),
        "pip_per_lato": PIP_PER_LATO,
        "pip_price": pip_price,
        "commissione_price": commissione_price,
        "costo_price_totale": costo_price,
        "costo_eur_totale": round(costo_price * valore_unita * lotti, 4),
    }


def ultimo_m1(asset: str) -> tuple[dict | None, str | None]:
    """Ultima candela M1 da :8001, con offset UTC dichiarato e validato."""
    url = FEED_STORICO + "?" + urllib.parse.urlencode(
        {"symbol": asset, "timeframe": "M1", "count": 3}
    )
    corpo, _, errore = get_json(url)
    if errore:
        return None, errore
    if not isinstance(corpo, dict) or not corpo.get("ok") or not isinstance(corpo.get("candles"), list):
        return None, "risposta /history non valida"
    offset = corpo.get("utc_offset_seconds_applied")
    if not isinstance(offset, (int, float)) or not (-43200 <= offset <= 50400):
        return None, f"utc_offset_seconds_applied non plausibile: {offset!r}"
    candele = []
    for c in corpo["candles"]:
        if not isinstance(c, dict):
            continue
        close = numero(c.get("close"))
        if close is None:
            continue
        try:
            t = int(c.get("time"))
        except (TypeError, ValueError):
            continue
        candele.append((t, close))
    if not candele:
        return None, "nessuna candela M1 valida nella risposta"
    candele.sort(key=lambda x: x[0])
    t, close = candele[-1]
    return {
        "prezzo": close, "time_unix": t, "timestamp_utc": iso_ts(t),
        "offset": offset, "digits": corpo.get("digits"), "fonte": url,
        "candele_valide": len(candele),
    }, None


def riprezza_riga(riga: dict, conto: dict, posizioni: list, slot: int,
                  inviati_oggi: int, reg: dict | None = None) -> dict:
    """Riprezza UNA candidata gia' DRY-RUN. Blocca tutto senza POST se una guardia fallisce."""
    adesso_dt = dt.datetime.now(dt.timezone.utc)
    adesso = adesso_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    direzione = 1 if riga.get("direzione_testo") == "LONG" else -1
    asset = riga.get("asset")
    pip = numero(riga.get("pip_size")) or PIP_SIZE_DEFAULT
    valore_unita = numero(riga.get("valore_unita_euro")) or VALORE_UNITA_DEFAULT
    passo = PASSO_LOTTO.get(asset, PASSO_LOTTO_DEFAULT)
    entry_orig = riga.get("prezzo_segnale")
    sl_orig = riga.get("stop_segnale")
    tp_orig = riga.get("target_segnale")

    out = {
        "id_opportunita": riga.get("id_opportunita"),
        "stato_originale": "DRY-RUN",
        "decisione_proprietario": DECISIONE_PROPRIETARIO,
        "timestamp_riprezzo_utc": adesso,
        "timestamp_opportunita_utc": riga.get("timestamp_opportunita_utc"),
        "asset": asset, "timeframe": riga.get("timeframe"),
        "nome_formazione": riga.get("nome_formazione"),
        "direzione_testo": riga.get("direzione_testo"), "sessione": riga.get("sessione"),
        "prezzo_segnale_originale": entry_orig,
        "sl_originale": sl_orig, "tp_originale": tp_orig,
        "esito": "NON INVIATO", "motivo": "", "ticket": None,
        "invio_tentato": False,
    }
    blocchi: list[str] = []

    # 0) REGOLA DEL PROPRIETARIO: tetto per asset, prima del freno globale.
    aperte = conta_posizioni_per_asset(posizioni).get(asset, 0)
    out["aperte_asset"] = aperte
    if aperte >= MAX_POSIZIONI_PER_ASSET:
        blocchi.append(motivo_tetto_asset(asset, aperte))

    # 0b) REGOLA §12: vale anche sulla riprezzatura (nessuna seconda posizione
    #     per la stessa strategia/asset salvo scaletta TP dichiarata).
    campi_regola, blocco_regola = prepara_regola_unica(riga, posizioni, reg, None)
    out.update(campi_regola)
    if blocco_regola:
        blocchi.append(blocco_regola)

    # 1) ultimo prezzo M1 letto da :8001, offset UTC dichiarato.
    m1, errore_m1 = ultimo_m1(asset)
    if m1 is None:
        blocchi.append(f"M1 non leggibile da :8001: {errore_m1}")
    else:
        out.update({
            "prezzo_m1": m1["prezzo"], "timestamp_m1_utc": m1["timestamp_utc"],
            "utc_offset_seconds_applied": m1["offset"], "fonte_m1": m1["fonte"],
            "candele_m1_valide": m1["candele_valide"],
        })

    # 2) scadenza del segnale.
    ts_segnale = parse_utc(riga.get("timestamp_opportunita_utc"))
    eta = (adesso_dt - ts_segnale).total_seconds() / 60.0 if ts_segnale else None
    out["eta_segnale_minuti"] = round(eta, 2) if eta is not None else None
    if eta is None:
        blocchi.append("timestamp del segnale non leggibile: scadenza non verificabile")
    elif eta > SCADENZA_MINUTI:
        blocchi.append(
            f"segnale scaduto: {eta:.1f} minuti di eta', oltre i {SCADENZA_MINUTI} ammessi"
        )

    # 3) entry all'ask/bid corrente (compra a ask, vende a bid).
    tick = tick_da_posizioni(posizioni, asset) or tick_da_quote(asset)
    if tick is None:
        blocchi.append("bid/ask corrente non disponibile in sola lettura (nessun tick MT5 per l'asset)")
    else:
        out.update({
            "bid": tick["bid"], "ask": tick["ask"], "spread": tick["spread"],
            "fonte_tick": tick["fonte"],
        })
        entry = tick["ask"] if direzione == 1 else tick["bid"]
        out["entry_riprezzato"] = entry
        if entry_orig and entry > 0:
            scarto = abs(entry - entry_orig)
            out["scarto_assoluto"] = scarto
            out["scarto_percentuale"] = scarto / entry_orig * 100.0

    if "entry_riprezzato" in out:
        entry = out["entry_riprezzato"]
        delta = (entry - entry_orig) if entry_orig else 0.0
        dist_min = DISTANZA_RIPREZZO_PIP * pip

        # 4) stop: struttura originale traslata, almeno 5 pip di distanza.
        sl_traslato = sl_orig + delta
        sl_finale = (min(sl_traslato, entry - dist_min) if direzione == 1
                     else max(sl_traslato, entry + dist_min))
        distanza = abs(entry - sl_finale)
        out.update({
            "delta_traslazione": delta, "sl_traslato": sl_traslato,
            "stop_riprezzato": sl_finale, "distanza_stop_price": distanza,
            "distanza_stop_pip": distanza / pip,
        })
        if distanza + 1e-12 < dist_min:
            blocchi.append(
                f"stop a {distanza / pip:.2f} pip, sotto il minimo di {DISTANZA_RIPREZZO_PIP} pip"
            )

        # 5) target: struttura traslata; se l'RR dopo costi e' sotto 1,5 lo si allarga
        #    al minimo che garantisce RR 1,5, arrotondando dalla parte del reward.
        costi = costi_riprezzo(pip, valore_unita, 0.0)
        costo_price = costi["costo_price_totale"]
        if tp_orig is not None and distanza > 0:
            tp_traslato = tp_orig + delta
            reward = abs(tp_traslato - entry)
            rr_lordo = reward / distanza
            rr_net = (reward - costo_price) / (distanza + costo_price)
            out.update({
                "tp_traslato": tp_traslato, "rr_lordo": rr_lordo,
                "rr_prima_costi": rr_lordo, "rr_dopo_costi": rr_net,
            })
            if rr_net < RR_MIN:
                reward_min = RR_MIN * (distanza + costo_price) + costo_price
                tp_min = entry + direzione * reward_min
                tp_finale = (math.ceil(tp_min / pip) * pip if direzione == 1
                             else math.floor(tp_min / pip) * pip)
                tp_finale = round(tp_finale, 6)
                rr_finale = (abs(tp_finale - entry) - costo_price) / (distanza + costo_price)
                out.update({
                    "tp_riprezzato": tp_finale, "rr_dopo_costi": rr_finale,
                    "nota_target": ("target della struttura allargato al minimo che garantisce "
                                    f"RR {RR_MIN} dopo costi (1 pip/lato + 1,50 EUR/lotto)"),
                })
            else:
                out.update({
                    "tp_riprezzato": tp_traslato, "rr_dopo_costi": rr_net,
                    "nota_target": "target della struttura traslato, RR dopo costi gia' sufficiente",
                })
        else:
            blocchi.append("target originale non leggibile o distanza stop non positiva")

        # 6) lotti sul 0,50% del SALDO demo (:8000 /account balance).
        saldo = numero((conto.get("account") or {}).get("balance"))
        if saldo is None or saldo <= 0:
            blocchi.append("saldo demo (:8000 /account balance) non leggibile")
        else:
            rischio = saldo * RISCHIO_FRAZIONE
            lotti_grezzi = rischio / (distanza * valore_unita) if distanza > 0 else 0.0
            lotti = round(math.floor(lotti_grezzi / passo + 1e-9) * passo, 8)
            costi = costi_riprezzo(pip, valore_unita, lotti)
            out.update({
                "saldo_demo_euro": saldo, "rischio_euro_obiettivo": rischio,
                "lotti_grezzi": lotti_grezzi, "lotti": lotti, "passo_lotto": passo,
                "rischio_euro_effettivo": round(lotti * distanza * valore_unita, 4),
                "costi": costi,
            })
            if lotti <= 0:
                blocchi.append(f"lotti sotto il minimo ({passo}): calcolo {lotti_grezzi:.6f}")
            elif lotti > MAX_LOTTI_RIPREZZO:
                blocchi.append(f"lotti {lotti} oltre il tetto di {MAX_LOTTI_RIPREZZO}")

    # 7) freni: abilitazione esplicita, posizioni aperte e tetto giornaliero.
    if MODALITA != "LIVE":
        blocchi.append("invio non abilitato: FBL_ORDINI_DEMO non e' 1")
    if slot <= 0:
        blocchi.append(
            f"tetto di {MAX_POSIZIONI} posizioni demo aperte raggiunto: slot disponibili {slot}"
        )
    if MAX_ORDINI_GIORNO > 0 and inviati_oggi >= MAX_ORDINI_GIORNO:
        blocchi.append(f"tetto giornaliero {MAX_ORDINI_GIORNO} ordini raggiunto ({inviati_oggi})")

    if blocchi:
        out["esito"] = "NON INVIATO"
        out["motivo"] = "; ".join(blocchi)
        out["verifica_demo_prima_post"] = "non eseguita: nessun ordine inviato"
        return out

    # 8) verifica DEMO rifatta subito prima della POST.
    verifica = verifica_conto()
    dettaglio = {
        "ok": verifica["ok"],
        "login": (verifica.get("account") or {}).get("login"),
        "server": (verifica.get("account") or {}).get("server"),
        "trade_mode": (verifica.get("account") or {}).get("trade_mode"),
        "reale": (verifica.get("account") or {}).get("reale"),
        "motivi": verifica["motivi"],
    }
    out["verifica_demo_prima_post"] = dettaglio
    if not verifica["ok"]:
        out["esito"] = "NON INVIATO"
        out["motivo"] = "verifica DEMO rifatta subito prima della POST fallita: " + "; ".join(verifica["motivi"])
        return out

    # 9) invio, una sola volta, sul conto demo verificato.
    commento = f"FBL-Rip-{str(riga.get('id_opportunita'))[:8]}"
    corpo = {
        "symbol": asset,
        "side": "BUY" if direzione == 1 else "SELL",
        "volume": out["lotti"],
        "sl": out["stop_riprezzato"],
        "tp": out["tp_riprezzato"],
        "comment": commento,
        "senzaConferma": True,
    }
    risposta, errore = post_json(f"{BRIDGE}/order/market", corpo)
    out["invio_tentato"] = True
    out["ordine_commento"] = commento
    out["corpo_inviato"] = corpo
    if errore or not isinstance(risposta, dict) or not risposta.get("ticket"):
        out["esito"] = "NON INVIATO"
        out["motivo"] = f"POST /order/market rifiutata dal ponte: {errore or str(risposta)[:200]}"
        return out
    out["esito"] = "INVIATO"
    out["ticket"] = risposta.get("ticket")
    out["prezzo_eseguito"] = risposta.get("price")
    out["volume_eseguito"] = risposta.get("volume")
    out["deal"] = risposta.get("deal")
    out["motivo"] = (
        f"ordine inviato sul conto DEMO verificato, ticket {out['ticket']}; "
        f"{DECISIONE_PROPRIETARIO}; RR dopo costi {out.get('rr_dopo_costi')}, "
        f"rischio {out.get('rischio_euro_effettivo')} EUR"
    )
    return out


def esegui_riprezzature(reg: dict, conto: dict, posizioni: list, slot: int, inviati_oggi: int) -> tuple[list[dict], int]:
    """Riprezza le sole righe DRY-RUN senza ticket. Rispetta gli slot disponibili."""
    candidate = [
        t for t in reg["tentativi"]
        if isinstance(t, dict) and t.get("esito") == "DRY-RUN"
        and not t.get("ticket") and not t.get("invio_tentato")
    ]
    candidate.sort(key=lambda t: str(t.get("timestamp_opportunita_utc") or ""), reverse=True)
    print(f"  RIPREZZATURA richiesta dal proprietario: {len(candidate)} candidate DRY-RUN, "
          f"{slot} slot disponibili.")
    aggiornate = []
    slot_locali = slot
    inviati = 0
    for riga in candidate:
        esito = riprezza_riga(riga, conto, posizioni, slot_locali, inviati_oggi, reg)
        riga.update(esito)
        aggiornate.append(riga)
        if esito["esito"] == "INVIATO":
            slot_locali -= 1
            inviati_oggi += 1
            inviati += 1
        print(f"    {esito['asset']} {esito['timeframe']} {esito['nome_formazione']} "
              f"→ {esito['esito']}" + (f" ticket {esito['ticket']}" if esito.get("ticket") else "")
              + f" — {esito['motivo'][:150]}")
    return aggiornate, inviati


# ------------------------------------------------------------------- scritture


def statistiche(righe: list[dict], lette: int, duplicate: int, gia: int,
                posizioni_aperte: int, slot: int, conto: dict, validazioni: dict,
                conteggi_asset: dict[str, int] | None = None) -> dict:
    contatori: collections.Counter = collections.Counter(r.get("esito") for r in righe)
    motivi: collections.Counter = collections.Counter()
    for r in righe:
        if r.get("esito") in ("SCARTATO", "NON INVIATO"):
            motivo = str(r.get("motivo") or "")
            chiave = motivo.split(":")[0][:80]
            motivi[chiave] += 1
    attivi = [r for r in righe if r.get("esito") in ("DRY-RUN", "INVIATO")]
    lotti = [r["lotti"] for r in attivi if r.get("lotti")]
    rischi = []
    for r in attivi:
        valore = (r.get("rischio_euro_effettivo") if r.get("stato_originale") == "DRY-RUN"
                  else r.get("rischio_euro"))
        if valore:
            rischi.append(valore)
    equity = (conto.get("account") or {}).get("equity")
    return {
        "opportunita_lette": lette,
        "duplicate_rimosse": duplicate,
        "gia_registrate": gia,
        "righe_in_registro": len(righe),
        "posizioni_aperte_prima": posizioni_aperte,
        "slot_disponibili": slot,
        "candidate_strutturali": sum(1 for r in righe if r.get("distanza_esecuzione") is not None),
        "candidate_eseguibili": len(attivi),
        "scartate": contatori.get("SCARTATO", 0),
        "dry_run": contatori.get("DRY-RUN", 0),
        "inviate": contatori.get("INVIATO", 0),
        "non_inviate": contatori.get("NON INVIATO", 0),
        "rifiutate_tetto_asset": sum(
            1 for r in righe
            if f"tetto {MAX_POSIZIONI_PER_ASSET} posizioni per asset raggiunto" in str(r.get("motivo") or "")
        ),
        "rifiutate_una_posizione_strategia": sum(
            1 for r in righe
            if "già una posizione aperta per" in str(r.get("motivo") or "")
        ),
        "rifiutate_segnale_ricalcolato": sum(
            1 for r in righe if "segnale ricalcolato" in str(r.get("motivo") or "")
        ),
        "rifiutate_scaletta_non_dichiarata": sum(
            1 for r in righe
            if "già una posizione aperta per" in str(r.get("motivo") or "")
            and not r.get("campo_scaletta_tp_usato")
        ),
        "posizioni_per_asset": conteggi_asset or {},
        "riprezzate": sum(1 for r in righe if r.get("stato_originale") == "DRY-RUN"
                          and r.get("esito") in ("INVIATO", "NON INVIATO")),
        "sizing_medio_lotti": round(sum(lotti) / len(lotti), 6) if lotti else 0.0,
        "rischio_totale_euro": round(sum(rischi), 4),
        "rischio_totale_percentuale_equity": round(sum(rischi) / equity * 100, 4) if equity else None,
        "equity_conto_euro": equity,
        "scarti_per_motivo": dict(motivi.most_common()),
        "chiamate_post": POST_CHIAMATE,
        "validazioni_lette": validazioni,
    }


def genera_md(reg: dict, conto: dict, validazioni: dict,
              conteggi_asset: dict[str, int] | None = None) -> str:
    s = reg["statistiche"]
    righe = [
        "# Registro trade LIVE — esecutore DEMO",
        "",
        f"Ultimo aggiornamento: **{reg.get('aggiornato_utc')}** · modalita' **{reg.get('modalita')}**.",
        "",
        "Regola: conto **DEMO** verificato in sola lettura; in DRY-RUN **nessuna POST**. "
        "Ogni riga e' un tentativo, non per forza un ordine.",
        "",
        "## Parametri dichiarati", "",
        "| Parametro | Valore |", "|---|---|",
        f"| Rischio per trade | {RISCHIO_FRAZIONE * 100:.2f}% dell'equity |",
        f"| **Tetto posizioni demo aperte PER ASSET (regola attiva)** | **{MAX_POSIZIONI_PER_ASSET}** |",
        f"| **Una posizione per strategia/asset (regola §12)** | {'ATTIVA' if UNA_POSIZIONE_PER_STRATEGIA else 'disattivata esplicitamente'} |",
        "| Campi scaletta TP ammessi | tps / scaletta / scaletta_tp_targets / tp1,tp2,... |",
        f"| Freno tecnico globale (configurabile) | {MAX_POSIZIONI} |",
        f"| Tetto ordini al giorno | {MAX_ORDINI_GIORNO} |",
        f"| RR minimo | {RR_MIN} |",
        f"| Distanza minima stop | {DISTANZA_MIN_PIP} pip |",
        f"| Scarto massimo segnale-vivo | {SCARTO_MAX_PERCENT:.2f}% |",
        f"| Variabile invio | FBL_ORDINI_DEMO=1 → {'LIVE' if MODALITA == 'LIVE' else 'non impostata → DRY-RUN'} |",
        "",
        "## Conto verificato", "",
    ]
    for k, v in (conto.get("controlli") or {}).items():
        righe.append(f"- **{k}:** {v}")
    righe += [
        f"- **Verifica:** {'OK — DEMO' if conto.get('ok') else 'FALLITA — tutto bloccato'}",
        "",
        "## Statistiche", "",
        "| Misura | Valore |", "|---|---:|",
    ]
    for k, v in s.items():
        if k != "validazioni_lette" and not isinstance(v, dict):
            righe.append(f"| {k} | {v} |")
    if s.get("scarti_per_motivo"):
        righe += ["", "### Motivi di scarto", "", "| Motivo | Quante |", "|---|---:|"]
        for k, v in s["scarti_per_motivo"].items():
            righe.append(f"| {str(k).replace('|', '/')} | {v} |")
    righe += [
        "", "## Posizioni aperte per asset (GET /positions)", "",
        f"Totale posizioni demo aperte: **{s['posizioni_aperte_prima']}**. "
        f"Regola del proprietario: massimo **{MAX_POSIZIONI_PER_ASSET}** posizioni per asset diverso; "
        f"il freno globale ({MAX_POSIZIONI}) e' solo tecnico e non blocca prima di quello per asset.", "",
        "| Asset | Aperte | Stato |", "|---|---:|---|",
    ]
    for asset, n in sorted((conteggi_asset or {}).items()):
        stato = "PIENO — nessuna nuova posizione" if n >= MAX_POSIZIONI_PER_ASSET else "libero"
        righe.append(f"| {asset} | {n} | {stato} |")
    prova = reg.get("prova_interna") or {}
    if prova:
        righe += [
            "", "## Prova interna del tetto per asset", "",
            f"Esito: **{prova.get('esito_complessivo')}** — posizioni finte: {prova.get('posizioni_finte')}.",
            "",
            f"- Caso A (XAUUSD con 5 aperte): {prova['caso_A_XAUUSD']['esito']} — "
            f"{prova['caso_A_XAUUSD']['motivo']} — superata: {prova['caso_A_XAUUSD']['superata']}",
            f"- Caso B (EURUSD con 5 XAUUSD aperte): {prova['caso_B_EURUSD']['esito']} — "
            f"{prova['caso_B_EURUSD']['motivo']} — superata: {prova['caso_B_EURUSD']['superata']}",
        ]
    riprezzate = [t for t in reg["tentativi"] if t.get("stato_originale") == "DRY-RUN"
                  and t.get("esito") in ("INVIATO", "NON INVIATO")]
    if riprezzate:
        righe += [
            "", "## Riprezzatura (FBL_RIPREZZA=1)", "",
            f"Decisione del proprietario: **{DECISIONE_PROPRIETARIO}**. "
            "PrezzoEntry = ask per LONG / bid per SHORT; stop = struttura traslata o "
            f"{DISTANZA_RIPREZZO_PIP} pip, il piu' distante; target adattato per RR >= {RR_MIN} "
            "dopo costi (1 pip/lato + 1,50 EUR/lotto); lotti sul 0,50% del saldo demo.", "",
            "| ID | Asset · TF · formazione | Esito | Segnale → riprezzato | M1 (offset) | SL / TP | Lotti | RR dopo costi | Rischio EUR | Ticket | Motivo |",
            "|---|---|---|---|---|---|---:|---:|---:|---|---|",
        ]
        for t in riprezzate:
            righe.append(
                f"| {t.get('id_opportunita')} | {t.get('asset')} · {t.get('timeframe')} · "
                f"{t.get('nome_formazione')} | **{t.get('esito')}** | "
                f"{t.get('prezzo_segnale_originale')} → {t.get('entry_riprezzato')} | "
                f"{t.get('prezzo_m1')} ({t.get('utc_offset_seconds_applied')}s) | "
                f"{t.get('stop_riprezzato')} / {t.get('tp_riprezzato')} | "
                f"{t.get('lotti')} | {t.get('rr_dopo_costi')} | {t.get('rischio_euro_effettivo')} | "
                f"{t.get('ticket') or '—'} | {str(t.get('motivo')).replace('|', '/')[:200]} |"
            )
    righe += [
        "", "## Tentativi", "",
        "| # | Opportunita' | Esito | Segnale → vivo | Scarto | Lotti | Rischio EUR | Motivo |",
        "|---:|---|---|---|---:|---:|---:|---|",
    ]
    for n, t in enumerate(reg["tentativi"], 1):
        opp = f"{t.get('asset')} · {t.get('timeframe')} · {t.get('nome_formazione')} · {t.get('barra_utc')}"
        prezzi = ""
        if t.get("entry_riprezzato"):
            prezzi = f"{t.get('prezzo_segnale_originale')} → {t['entry_riprezzato']:.6g} (riprezzato)"
        elif t.get("prezzo_segnale") and t.get("prezzo_vivo"):
            prezzi = f"{t['prezzo_segnale']:.6g} → {t['prezzo_vivo']:.6g}"
        scarto = f"{t['scarto_percentuale']:.2f}%" if t.get("scarto_percentuale") is not None else "—"
        lotti = f"{t['lotti']:.4f}" if t.get("lotti") is not None else "—"
        rischio_val = t.get("rischio_euro_effettivo") or t.get("rischio_euro")
        rischio = f"{rischio_val:.2f}" if rischio_val is not None else "—"
        motivo = str(t.get("motivo") or "").replace("|", "/").replace("\n", " ")
        righe.append(
            f"| {n} | {opp} | **{t.get('esito')}** | {prezzi} | {scarto} | {lotti} | {rischio} | {motivo[:220]} |"
        )
    righe += [
        "", "## Dettaglio dei tentativi accettati", "",
    ]
    accettati = [t for t in reg["tentativi"] if t.get("esito") in ("DRY-RUN", "INVIATO")]
    if not accettati:
        righe.append("_Nessun tentativo accettato in questa corsa._")
    for t in accettati:
        righe += [
            f"### {t.get('asset')} · {t.get('timeframe')} · {t.get('nome_formazione')} — {t.get('esito')}",
            "",
            f"- **ID opportunita':** {t.get('id_opportunita')} · **ticket:** {t.get('ticket') or 'nessuno'}",
            f"- **Sessione:** {t.get('sessione')} · **barra UTC:** {t.get('barra_utc')} "
            f"({'in formazione' if t.get('in_formazione') else 'chiusa'})",
            f"- **Direzione:** {t.get('direzione_testo')} · **livelli chiave:** "
            f"{json.dumps(t.get('livelli'), ensure_ascii=False)}",
            f"- **Entry / SL / TP segnale:** {t.get('prezzo_segnale')} / {t.get('stop_segnale')} / "
            f"{t.get('target_segnale')} · **RR:** {t.get('rr_segnale')}",
            f"- **Confidenza:** {t.get('confidenza_etichetta')} ({t.get('confidenza_punteggio')}/100)",
            f"- **Motivazione:** {t.get('motivazione')}",
            f"- **Prezzo vivo:** {t.get('prezzo_vivo')} alle {t.get('prezzo_vivo_timestamp_utc')} "
            f"(GET M1: {t.get('prezzo_vivo_fonte')})",
            f"- **Scarto:** {t.get('scarto_assoluto')} assoluto · {t.get('scarto_percentuale'):.3f}% · "
            f"{t.get('scarto_pip'):.1f} pip · {t.get('scarto_frazione_distanza_stop'):.3f} della distanza stop",
            f"- **Sizing:** {t.get('lotti')} lotti (passo {t.get('passo_lotto')}) · "
            f"rischio {t.get('rischio_euro')} EUR · distanza esecuzione {t.get('distanza_esecuzione')}",
            f"- **Esito finale:** {t.get('esito_finale') or 'non noto'} · "
            f"P/L {t.get('pl')} · durata {t.get('durata_secondi')}s · {t.get('motivo_esito') or '—'}",
            "",
        ]
    righe += [
        "---", "",
        "**Nota.** Le opportunita' sono su barra in formazione: il prezzo segnale e' provvisorio. "
        "Il prezzo vivo e' sempre riletto dal ponte e mai inventato. Nessun ordine e' stato inviato "
        "in modalita' DRY-RUN.", "",
    ]
    return "\n".join(righe)


def genera_csv(reg: dict) -> str:
    import io
    buf = io.StringIO(newline="")
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CSV_CAMPI)
    for t in reg["tentativi"]:
        w.writerow([
            json.dumps(t.get(c), ensure_ascii=False) if isinstance(t.get(c), (dict, list)) else (t.get(c) if t.get(c) is not None else "")
            for c in CSV_CAMPI
        ])
    return "\ufeff" + buf.getvalue()


def genera_report(reg: dict, conto: dict, validazioni: dict, duplicate: int,
                  conteggi_asset: dict[str, int] | None = None) -> str:
    s = reg["statistiche"]
    attivi = [t for t in reg["tentativi"] if t.get("esito") in ("DRY-RUN", "INVIATO")]
    righe = [
        "# DRY RUN REPORT — esecutore ordini demo", "",
        f"**Data e ora UTC:** {reg.get('aggiornato_utc')} · "
        f"**modalita' della corsa:** {reg.get('modalita')} · "
        f"**POST effettuate:** {POST_CHIAMATE}", "",
        "## Dichiarazione", "",
    ]
    if POST_CHIAMATE == 0:
        righe.append("**ZERO ordini sono stati inviati. Nessuna chiamata POST e' stata fatta in questa corsa.** "
                     "Sono state eseguite solo GET di sola lettura e scritti solo i file in `risultati/`.")
    else:
        righe.append(f"**Attenzione:** in questa corsa sono state fatte {POST_CHIAMATE} chiamate POST "
                     "sul conto demo verificato (variabile FBL_ORDINI_DEMO=1). "
                     f"{'Decisione del proprietario: ' + DECISIONE_PROPRIETARIO + '.' if RIPREZZA else ''}")
    if RIPREZZA:
        righe.append(f"Modalita' **FBL_RIPREZZA=1** attiva: {s['riprezzate']} candidate DRY-RUN riprezzate, "
                     f"{s['inviate']} ordini inviati, {s['non_inviate']} non inviate con motivo.")
    righe += [
        "", "## Verifica del conto (sola lettura)", "",
        f"- `GET {conto['url_health']}` → status **{ (conto.get('health') or {}).get('status') }**",
        f"- `GET {conto['url_account']}` → login **{(conto.get('account') or {}).get('login')}**, "
        f"server **{(conto.get('account') or {}).get('server')}**, "
        f"trade_mode **{(conto.get('account') or {}).get('trade_mode')}**, "
        f"reale **{(conto.get('account') or {}).get('reale')}**",
        f"- **Esito verifica demo:** {'DEMO CONFERMATO — procedure sbloccate' if conto.get('ok') else 'NON DEMO — tutto bloccato, nessuna procedura avviata'}",
        "",
        "## Numeri della prova", "",
        "| Misura | Valore |", "|---|---:|",
        f"| Opportunita' lette da OPPORTUNITA_LIVE.json | {s['opportunita_lette']} |",
        f"| Duplicati rimossi (asset+TF+barra+formazione) | {duplicate} |",
        f"| Righe scritte nel registro | {s['righe_in_registro']} |",
        f"| Candidate che passano tutti i filtri prima del tetto posizioni | {s['candidate_strutturali']} |",
        f"| Candidate eseguibili (con prezzo vivo e sizing) | {s['candidate_eseguibili']} |",
        f"| Esito DRY-RUN | {s['dry_run']} |",
        f"| Esito INVIATO | {s['inviate']} |",
        f"| Esito NON INVIATO | {s['non_inviate']} |",
        f"| Candidate riprezzate | {s['riprezzate']} |",
        f"| Scartate | {s['scartate']} |",
        f"| Posizioni demo aperte prima della corsa | {s['posizioni_aperte_prima']} |",
        f"| Slot disponibili (tetto {MAX_POSIZIONI}) | {s['slot_disponibili']} |",
        f"| Sizing medio dei candidati | {s['sizing_medio_lotti']:.6f} lotti |",
        f"| Rischio totale dei candidati | {s['rischio_totale_euro']:.2f} EUR |",
        f"| Rischio totale in % dell'equity | {s['rischio_totale_percentuale_equity']} |",
        f"| Equity usata per il calcolo | {s['equity_conto_euro']} EUR |",
        "", "## Fonti di validazione lette", "",
        f"- `VALIDAZIONI_LIVE_SALE.md`: {'presente' if validazioni['md_presente'] else 'assente'} · "
        f"righe tabella: {validazioni['righe_tabella']} · categorie: {validazioni['categorie']}",
        f"- `VALIDAZIONI_LIVE_SALE.json`: {'presente' if validazioni['json_presente'] else 'assente'}",
        f"- Nota: {validazioni['nota']}.",
        "", "## Freni di emergenza dichiarati", "",
        f"- Rischio per singolo trade: **{RISCHIO_FRAZIONE * 100:.2f}%** dell'equity (scelta del proprietario).",
        f"- **Massimo {MAX_POSIZIONI_PER_ASSET} posizioni demo aperte PER ASSET** (regola del proprietario, "
        "configurabile con `FBL_MAX_POSIZIONI_PER_ASSET`): se un asset ne ha gia' 5, la candidata "
        "viene rifiutata prima di qualunque altro controllo.",
        f"- Vecchio freno globale **{MAX_POSIZIONI}** posizioni, solo tecnico e configurabile con "
        "`FBL_MAX_POSIZIONI_APERTE`: non blocca prima del tetto per asset.",
        f"- Massimo **{MAX_ORDINI_GIORNO}** ordini al giorno, contati nel registro "
        "(tetto configurabile con `FBL_MAX_ORDINI_GIORNO`).",
        "- **Una sola posizione aperta per coppia (nome_formazione/regola, asset)** — regola §12: "
        "il dedup e' su tempo assoluto della candela + direzione + strategia, non sull'indice "
        "relativo. Multiple solo con scaletta TP dichiarata (`tps`, `scaletta`, "
        "`scaletta_tp_targets` o `tp1,tp2,...`) con almeno due target sullo stesso segnale "
        "(variabile `FBL_UNA_POSIZIONE_PER_STRATEGIA`, default 1, forzata a 1 dal loop).",
        f"- Rifiuti per una-posizione-strategia: **{s['rifiutate_una_posizione_strategia']}**; "
        f"segnali ricalcolati: **{s['rifiutate_segnale_ricalcolato']}**; "
        f"scalette non dichiarate: **{s['rifiutate_scaletta_non_dichiarata']}**.",
        "- La guardia agisce SOLO sulle nuove aperture: non chiude alcuna posizione. "
        "Le eccedenze pre-esistenti restano fuori regola finche' non si chiudono da sole "
        "(decisione del proprietario, 30 novembre 2026).",
        "- Invio reale solo con `FBL_ORDINI_DEMO=1` **e** conto demo verificato di nuovo subito prima di ogni POST.",
    ]
    conteggi = conteggi_asset or {}
    piene = [a for a, n in sorted(conteggi.items()) if n >= MAX_POSIZIONI_PER_ASSET]
    libere = [a for a, n in sorted(conteggi.items()) if n < MAX_POSIZIONI_PER_ASSET]
    righe += [
        "", "## Tetto posizioni per asset — decisione del proprietario", "",
        "«Adesso lasciamo stare [le posizioni], poi facciamo in modo di tenere massimo 5 posizioni "
        "massime per ogni asset diverso».", "",
        f"**Posizioni demo aperte lette da `GET /positions`: {s['posizioni_aperte_prima']}.**", "",
        "| Asset | Posizioni aperte | Stato |", "|---|---:|---|",
    ]
    for asset, n in sorted(conteggi.items()):
        stato = ("**PIENO — nessuna nuova posizione finche' non scende sotto 5**"
                 if n >= MAX_POSIZIONI_PER_ASSET else "libero")
        righe.append(f"| {asset} | {n} | {stato} |")
    if piene:
        dichiarazione = (
            ", ".join(f"nessuna nuova posizione {a} verra' aperta finche' non scende sotto 5" for a in piene)
            + "; " + (f"gli altri asset ({', '.join(libere)}) restano liberi"
                      if libere else "nessun altro asset e' attualmente aperto") + "."
        )
    else:
        dichiarazione = "Nessun asset e' al tetto: tutti gli asset restano liberi."
    righe += [
        "", "**Dichiarazione:** " + dichiarazione,
        f"Candidate rifiutate dal nuovo tetto in questa corsa: **{s['rifiutate_tetto_asset']}**.",
    ]
    prova = reg.get("prova_interna") or {}
    if prova:
        righe += [
            "", "## Prova interna (senza POST)", "",
            f"Esito complessivo: **{prova.get('esito_complessivo')}**. "
            f"Con 5 posizioni XAUUSD finte: candidata XAUUSD → {prova['caso_A_XAUUSD']['esito']} "
            f"({prova['caso_A_XAUUSD']['motivo']}); candidata EURUSD → {prova['caso_B_EURUSD']['esito']} "
            f"(supera gli altri filtri: lotti {prova['caso_B_EURUSD'].get('lotti')}, "
            f"RR {prova['caso_B_EURUSD'].get('rr')}).",
        ]
    riprezzate = [t for t in reg["tentativi"] if t.get("stato_originale") == "DRY-RUN"
                  and t.get("esito") in ("INVIATO", "NON INVIATO")]
    if riprezzate:
        righe += [
            "", "## Riprezzatura richiesta dal proprietario", "",
            f"**{DECISIONE_PROPRIETARIO}.** Regole applicate: ultimo M1 riletto da :8001 con offset UTC "
            "dichiarato; entry = ask (LONG) / bid (SHORT); stop = struttura originale traslata o "
            f"{DISTANZA_RIPREZZO_PIP} pip (il piu' distante); target adattato per RR >= {RR_MIN} dopo "
            "costi (1 pip per lato + 1,50 EUR/lotto); lotti = 0,50% del **saldo** demo letto da :8000; "
            f"niente invio se eta' > {SCADENZA_MINUTI} minuti, lotti > {MAX_LOTTI_RIPREZZO}, "
            "RR dopo costi < 1,5 o stop < 5 pip; verifica DEMO rifatta subito prima di ogni POST.", "",
            "| Ticket | Asset · TF · formazione | Direzione | Entry riprezzato (M1) | SL | TP | Lotti | RR dopo costi | Rischio EUR | Esito | Motivo |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|---|---|",
        ]
        for t in riprezzate:
            righe.append(
                f"| {t.get('ticket') or '—'} | {t.get('asset')} · {t.get('timeframe')} · "
                f"{t.get('nome_formazione')} | {t.get('direzione_testo')} | "
                f"{t.get('entry_riprezzato')} (M1 {t.get('prezzo_m1')}, offset "
                f"{t.get('utc_offset_seconds_applied')}s) | {t.get('stop_riprezzato')} | "
                f"{t.get('tp_riprezzato')} | {t.get('lotti')} | {t.get('rr_dopo_costi')} | "
                f"{t.get('rischio_euro_effettivo')} | **{t.get('esito')}** | "
                f"{str(t.get('motivo')).replace('|', '/')[:250]} |"
            )
    righe += ["", "## Candidati della corsa", ""]
    if not attivi:
        righe.append("_Nessun candidato accettato._")
    for t in attivi:
        righe.append(
            f"- **{t.get('asset')} {t.get('timeframe')} {t.get('nome_formazione')}** "
            f"({t.get('direzione_testo')}, {t.get('sessione')}) — esito {t.get('esito')}, "
            f"{t.get('lotti')} lotti, {t.get('rischio_euro_effettivo') or t.get('rischio_euro')} EUR di rischio, "
            f"scarto {t.get('scarto_percentuale'):.3f}%, ticket {t.get('ticket') or 'none'}. "
            f"Motivazione: {t.get('motivazione')}"
        )
    righe += [
        "", "## Nota operativa", "",
        "Tutte le opportunita' del monitor sono su barra in formazione: il prezzo segnale e' provvisorio "
        "e il prezzo vivo e' riletto a ogni corsa. Se il prezzo si e' mosso oltre l'1% dal segnale "
        "(regola gia' usata da `tgPiano()` nell'app), l'opportunita' viene scartata. "
        "Nessun prezzo viene inventato: se `GET /history` non risponde, l'opportunita' e' scartata.", "",
    ]
    return "\n".join(righe)


# --------------------------------------------------------------- prova interna


def prova_interna_tetto_asset() -> dict:
    """Prova interna, senza rete e senza POST, della regola 5 posizioni per asset.

    Caso A: 5 posizioni XAUUSD finte + candidata XAUUSD  -> DEVE essere rifiutata.
    Caso B: 5 posizioni XAUUSD finte + candidata EURUSD  -> DEVE passare gli altri filtri
            (il tetto di XAUUSD non deve toccare un asset diverso).
    """
    adesso = ora_utc()
    base = {
        "timestamp_utc": adesso, "barra_utc": adesso, "timeframe": "M5",
        "sessione": "prova interna", "nome_formazione": "prova_interna",
        "in_formazione": True, "livelli": {}, "stato": "osservata",
        "motivo": "prova interna", "confidenza": {"punteggio": 80, "etichetta": "alta"},
        "checklist": {"passo_01": {"esito": "ok", "nota": "prova"}},
    }
    xau = {**base, "asset": "XAUUSD", "direzione": 1,
           "entry": 3690.0, "sl": 3680.0, "tp": 3710.0, "rr": 2.0,
           "pip_size": 0.01, "valore_unita_euro": 100.0}
    eur = {**base, "asset": "EURUSD", "direzione": 1,
           "entry": 1.1000, "sl": 1.0990, "tp": 1.1020, "rr": 2.0,
           "pip_size": 0.0001, "valore_unita_euro": 92000.0}
    prezzi = {
        "XAUUSD": {"prezzo": 3690.0, "timestamp_utc": adesso, "fonte": "prova interna"},
        "EURUSD": {"prezzo": 1.1000, "timestamp_utc": adesso, "fonte": "prova interna"},
    }
    conteggi = {"XAUUSD": 5}
    r_xau = valuta(xau, prezzi, {}, 10, 0, 10000.0, conteggi)
    r_eur = valuta(eur, prezzi, {}, 10, 0, 10000.0, conteggi)
    atteso = motivo_tetto_asset("XAUUSD", 5)
    ok_xau = r_xau["esito"] == "NON INVIATO" and atteso in r_xau["motivo"]
    ok_eur = r_eur["esito"] in ("DRY-RUN", "INVIATO") and "tetto" not in str(r_eur["motivo"]).lower()
    return {
        "eseguita_utc": adesso, "posizioni_finte": conteggi,
        "caso_A_XAUUSD": {
            "esito": r_xau["esito"], "motivo": r_xau["motivo"],
            "aperte_asset": r_xau.get("aperte_asset"), "superata": ok_xau,
        },
        "caso_B_EURUSD": {
            "esito": r_eur["esito"], "motivo": r_eur["motivo"],
            "aperte_asset": r_eur.get("aperte_asset"),
            "lotti": r_eur.get("lotti"), "rr": r_eur.get("rr_segnale"),
            "superata": ok_eur,
        },
        "esito_complessivo": "OK" if (ok_xau and ok_eur) else "FALLITA",
    }


# ---------------------------------------------------------------------- main


def main() -> int:
    print(f"Esecutore ordini DEMO — modalita' {MODALITA} — {ora_utc()}")
    prova_interna = prova_interna_tetto_asset()
    print(f"  Prova interna tetto per asset: {prova_interna['esito_complessivo']} "
          f"(A XAUUSD: {prova_interna['caso_A_XAUUSD']['esito']}, "
          f"B EURUSD: {prova_interna['caso_B_EURUSD']['esito']})")
    conto = verifica_conto()
    if conto["ok"]:
        print(f"  Conto verificato: DEMO — login {conto['controlli']['login']} @ "
              f"{conto['controlli']['server']}, equity {conto['controlli']['equity']} "
              f"{conto['controlli']['valuta']}")
    else:
        print("  CONTO NON DEMO VERIFICATO — blocco totale:")
        for m in conto["motivi"]:
            print(f"    - {m}")

    validazioni = legge_validazioni()
    opportunistiche, duplicate, err_opp = carica_opportunita()
    reg = carica_registro()
    gia = indice_gia_processati(reg)
    segnali_gia_visti = indici_segnale_gia_processati(reg)
    print(f"  Opportunita' lette: {len(opportunistiche)} (duplicati rimossi: {duplicate}, "
          f"gia' registrate: {len(gia)}, segnali §12 gia' visti: {len(segnali_gia_visti)})")
    if err_opp:
        print(f"  ATTENZIONE: {err_opp}")

    posizioni_aperte = 0
    slot = 0
    conteggi_asset: dict[str, int] = {}
    posizioni: list = []
    err_pos = None
    if conto["ok"]:
        posizioni, err_pos = leggi_posizioni(conto["controlli"]["login"])
        if err_pos:
            conto["ok"] = False
            conto["motivi"].append(f"posizioni non leggibili o di altro conto: {err_pos}")
        else:
            posizioni_aperte = len(posizioni)
            conteggi_asset = conta_posizioni_per_asset(posizioni)
            slot = max(0, MAX_POSIZIONI - posizioni_aperte)
            print(f"  Posizioni demo aperte: {posizioni_aperte} → freno globale {MAX_POSIZIONI}, "
                  f"slot tecnici {slot}")
            print("  Posizioni per asset: "
                  + ", ".join(f"{k}={v}" for k, v in sorted(conteggi_asset.items()))
                  + f" — tetto per asset {MAX_POSIZIONI_PER_ASSET}")

    prezzi: dict[str, dict] = {}
    errori_prezzi: dict[str, str] = {}
    if conto["ok"]:
        asset = sorted({str(o.get("asset")) for o in opportunistiche if o.get("asset")})
        prezzi, errori_prezzi = prezzi_vivi(asset)
        if errori_prezzi:
            print(f"  GET /history non riuscita per {len(errori_prezzi)} asset: "
                  + ", ".join(sorted(errori_prezzi)))

    equity = numero((conto.get("account") or {}).get("equity")) or 10000.0
    slot_iniziale = slot
    righe = list(reg["tentativi"])
    oggi = ora_utc()[:10]
    inviati_oggi = ordini_inviati_oggi(reg, oggi)

    inviati_riprezzo = 0
    if RIPREZZA:
        # Modalita' esplicita: NON si processano nuove opportunita'. Solo le
        # candidate DRY-RUN gia' registrate vengono riprezzate e, se ci sono
        # slot, inviate. Nessun ordine beyond lo slot disponibile.
        if conto["ok"]:
            _, inviati_riprezzo = esegui_riprezzature(reg, conto, posizioni, slot, inviati_oggi)
        else:
            print("  RIPREZZATURA BLOCCATA: conto non demo verificato.")
    elif not conto["ok"]:
        print("  Scrittura del registro con tutto BLOCCATO (nessuna GET /history, nessuna POST).")
        for opp in opportunistiche:
            if id_opportunita(opp) in gia:
                continue
            riga = valuta_bloccata(opp, conto)
            righe.append(riga)
    else:
        # Ricarica il registro per non ricalcolare le righe gia' salvate.
        righe = list(reg["tentativi"])
        for opp in opportunistiche:
            if id_opportunita(opp) in gia:
                continue
            riga = valuta(opp, prezzi, errori_prezzi, slot, inviati_oggi, equity,
                          conteggi_asset, posizioni, reg, segnali_gia_visti)
            righe.append(riga_finale(riga))
            if riga.get("id_segnale"):
                segnali_gia_visti.add(riga["id_segnale"])
            if riga["esito"] in ("DRY-RUN", "INVIATO"):
                slot -= 1
                if riga["esito"] == "INVIATO":
                    inviati_oggi += 1

    reg["tentativi"] = righe
    aggiorna_esiti(reg)
    reg["modalita"] = MODALITA
    reg["aggiornato_utc"] = ora_utc()
    reg["conto"] = conto
    reg["prova_interna"] = prova_interna
    reg["posizioni_totali"] = posizioni_aperte
    reg["posizioni_per_asset"] = conteggi_asset
    reg["riprezzatura"] = {
        "attiva": RIPREZZA,
        "decisione_proprietario": DECISIONE_PROPRIETARIO,
        "candidate_processate": sum(1 for t in righe if t.get("stato_originale") == "DRY-RUN"
                                    and t.get("esito") in ("INVIATO", "NON INVIATO")),
        "ordini_inviati": inviati_riprezzo,
        "scadenza_minuti": SCADENZA_MINUTI,
        "distanza_min_pip": DISTANZA_RIPREZZO_PIP,
        "commissione_eur_per_lotto": COMMISSIONE_EUR_LOTTO,
        "pip_per_lato": PIP_PER_LATO,
        "max_lotti": MAX_LOTTI_RIPREZZO,
    }
    reg["parametri"] = {
        "rischio_frazione": RISCHIO_FRAZIONE, "max_posizioni_aperte": MAX_POSIZIONI,
        "max_posizioni_per_asset": MAX_POSIZIONI_PER_ASSET,
        "max_ordini_giorno": MAX_ORDINI_GIORNO, "rr_min": RR_MIN,
        "una_posizione_per_strategia": UNA_POSIZIONE_PER_STRATEGIA,
        "campi_scaletta_tp": list(CAMPI_SCALETTA_TP) + ["tp1,tp2,..."],
        "distanza_min_pip": DISTANZA_MIN_PIP, "scarto_max_percent": SCARTO_MAX_PERCENT,
        "variabile_invio": "FBL_ORDINI_DEMO=1" if MODALITA == "LIVE" else "non impostata",
        "variabile_riprezzo": "FBL_RIPREZZA=1" if RIPREZZA else "non impostata",
        "base_rischio_riprezzo": "saldo demo balance da /account (:8000)",
    }
    reg["statistiche"] = statistiche(
        righe, len(opportunistiche), duplicate, len(gia),
        posizioni_aperte, slot_iniziale, conto, validazioni, conteggi_asset,
    )
    scrivi_json(P_REG_JSON, reg)
    scrivi_atomico(P_REG_MD, genera_md(reg, conto, validazioni, conteggi_asset))
    scrivi_atomico(P_REG_CSV, genera_csv(reg))
    scrivi_atomico(P_REPORT, genera_report(reg, conto, validazioni, duplicate, conteggi_asset))

    s = reg["statistiche"]
    print(f"  Candidate eseguibili: {s['candidate_eseguibili']} · "
          f"rischio totale: {s['rischio_totale_euro']:.2f} EUR · "
          f"sizing medio: {s['sizing_medio_lotti']:.6f} lotti")
    print(f"  Esiti: DRY-RUN {s['dry_run']} · INVIATO {s['inviate']} · SCARTATO {s['scartate']}")
    print(f"  POST fatte in questa corsa: {POST_CHIAMATE}"
          + (" (nessun ordine inviato)" if POST_CHIAMATE == 0 else ""))
    print(f"  File scritti: {', '.join(os.path.basename(p) for p in (P_REG_JSON, P_REG_MD, P_REG_CSV, P_REPORT))}")
    return 0 if conto["ok"] else 2


def valuta_bloccata(opp: dict, conto: dict) -> dict:
    """Rigo di blocco: nessuna GET /history, nessun calcolo di sizing."""
    r = valuta(opp, {}, {"x": "blocco: conto non demo"}, 0, MAX_ORDINI_GIORNO, 0.0)
    r["esito"] = "SCARTATO"
    r["motivo"] = "BLOCCO DI SICUREZZA: " + "; ".join(conto["motivi"])
    r["lotti"] = None
    r["rischio_euro"] = None
    r["prezzo_vivo"] = None
    r["scarto_percentuale"] = None
    return r


def riga_finale(riga: dict) -> dict:
    """Aggiunge la nota DRY-RUN oppure, solo in modalita' LIVE, invia l'ordine."""
    if riga.get("esito") not in ("DRY-RUN", "INVIATO"):
        return riga
    direzione = 1 if riga["direzione_testo"] == "LONG" else -1
    lotti = riga["lotti"]
    if riga["esito"] == "DRY-RUN":
        riga["motivo"] += " — DRY-RUN: nessun POST, nessun ordine inviato"
        return riga

    # Invio reale: solo qui, solo se la modalita' e' LIVE e il conto e' ancora demo.
    verifica = verifica_conto()
    if not verifica["ok"]:
        riga["esito"] = "SCARTATO"
        riga["motivo"] = "POST annullata: verifica DEMO rifatta subito prima dell'invio e fallita"
        return riga
    commento = f"FBL-Demo-{riga['id_opportunita'][:8]}"
    corpo = {
        "symbol": riga["asset"],
        "side": "BUY" if direzione == 1 else "SELL",
        "volume": lotti,
        "sl": riga["stop_segnale"],
        "tp": riga["target_segnale"],
        "comment": commento,
        "senzaConferma": True,
    }
    risposta, errore = post_json(f"{BRIDGE}/order/market", corpo)
    riga["invio_tentato"] = True
    riga["ordine_commento"] = commento
    if errore or not isinstance(risposta, dict) or not risposta.get("ticket"):
        riga["esito"] = "SCARTATO"
        riga["motivo"] = f"POST /order/market rifiutata: {errore or str(risposta)[:160]}"
        return riga
    riga["ticket"] = risposta["ticket"]
    riga["prezzo_eseguito"] = risposta.get("price")
    riga["volume_eseguito"] = risposta.get("volume")
    riga["deal"] = risposta.get("deal")
    riga["motivo"] += (
        f" — INVIATO sul conto demo verificato, ticket {riga['ticket']} "
        "collegato all'opportunita' via id e commento ordine"
    )
    return riga


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("Interrotto dall'utente.")
        sys.exit(130)
