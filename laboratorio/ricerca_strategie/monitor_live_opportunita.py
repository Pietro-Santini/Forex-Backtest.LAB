"""Monitor live in sola lettura delle opportunita' ICT su sette asset.

REGOLA (non negoziabile): SOLO GET di sola lettura a
``http://127.0.0.1:8001/history``. Nessun POST, nessun ordine, nessun
riavvio del ponte, nessuna scrittura nell'applicazione in uso. Tutto cio'
che viene prodotto sono quattro file di sola osservazione dentro ``risultati/``.

Scrive, in modo atomico (file temporaneo + rename):
  - risultati/OPPORTUNITA_LIVE.json   array delle opportunita' (max 500)
  - risultati/OPPORTUNITA_LIVE.md     didascalie in italiano, una sezione per opportunita'
  - risultati/SIGNALI_SALE_LIVE.json  stesso contenuto in formato concettuale "sala segnali"
  - risultati/monitor_live.log        ultimo aggiornamento e conteggi

Uso:
    python laboratorio/ricerca_strategie/monitor_live_opportunita.py

Le formazioni sono riconosciute dalle funzioni pure gia' studiate in
``risultati/agente7_segnali.py`` quando sono importabili; altrimenti si usano
regole semplici e dichiarate nel campo ``provenienza`` di ogni opportunita'.
Nessuna candela viene inventata nei buchi: l'aggregazione raggruppa solo le M1
arrivate, senza creare barre vuote.
"""
from __future__ import annotations

import datetime as dt
import importlib.util
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

# ------------------------------------------------------------------ costanti

QUI = os.path.dirname(os.path.abspath(__file__))
RISULTATI = os.path.join(QUI, "risultati")

BASE_URL = "http://127.0.0.1:8001/history"
INTERVALLO_SECONDI = 5  # MISURATO 2 dicembre 2026: con 30s la catena bot (ICT->monitor->
# decisore->esecutore) arrivava fino a 150s dal segnale all'ordine, contro il "controllo
# al secondo" richiesto dal proprietario. Stretto qui e negli altri tre stadi a valle.
TIMEOUT_GET = 15
COUNT_M1 = 300

SIMBOLI = ["XAUUSD", "EURUSD", "GBPUSD", "USDJPY", "US30", "US500", "XAGUSD"]
TIMEFRAME = {"M1": 1, "M5": 5, "M15": 15, "M30": 30, "H1": 60}
TF_DA_LEGGERE = ("M5", "M15", "M30", "H1")

# Euro per 1,00 di movimento di prezzo per 1 lotto (checklist, passo 10).
VALORE_UNITA_EURO = {
    "XAUUSD": 100.0, "EURUSD": 92000.0, "GBPUSD": 117000.0,
    "USDJPY": 633.0, "US30": 100.0, "US500": 100.0, "XAGUSD": 4600.0,
}
# pip_size dichiarati nel manifesto multi-asset del banco.
PIP_SIZE = {
    "XAUUSD": 0.01, "EURUSD": 0.0001, "GBPUSD": 0.0001, "USDJPY": 0.01,
    "US30": 0.01, "US500": 0.01, "XAGUSD": 0.01,
}
RISCHIO_EURO_IPOTETICO = 25.0  # 0,25% di 10.000 EUR: mai un ordine reale.
CAPITALE_IPOTETICO = 10000.0

# SOGLIE MINIME DELLE OPPORTUNITÀ LIVE (richiesta del proprietario, 1 dicembre 2026, registro R56
# e R49): «i valori devono essere precisi e calcolati su una base che regge non a caso».
# Misurato su OPPORTUNITA_LIVE.json prima della cura: 268 voci su 500 con rapporto
# rischio/rendimento da 0,000 a 0,1 - target a due passi dall'entrata, posizioni chiuse in un tick.
# Quindi: stop e target almeno MIN_PIP pip dell'asset dall'entrata (o tre buffer di struttura, il
# maggiore dei due) e rapporto nominale target/stop almeno MIN_RR. Sotto queste soglie la proposta
# non è un'opportunità: non viene scritta.
MIN_PIP = 25
MIN_RR = 1.2
MAX_OPPORTUNITA = 500

# ------------------------------------------------------------------ confidenza
# CURA del 4 dicembre 2026 — difetto misurato: la confidenza saturava a 95/100
# sul 100% delle 1 580 decisioni di oggi (regola 12 di risultati/
# REGOLE_APPRESE_LIVE.md, lezione scritta dal sistema il 29/11: «confidenza non
# discriminante — 95/100 su tutte le opportunita'»; riletto oggi su
# OPPORTUNITA_LIVE.json: 13 voci su 13 con punteggio 95 ed etichetta "alta").
#
# CAUSA MISURATA, non intuita: `stato_finale` faceva
# `max(5, min(95, 50 + 8*len(ok) - 12*len(falliti) - 3*len(attenzione)))` con una
# checklist che scriveva A MANO cinque "ok" (passo_04, passo_06, passo_08,
# tf_H1, modalita_live) e due "attenzione" fisse (passo_07, passo_14): con 13
# "ok" e 5 "attenzione" il valore grezzo era 139, quindi era il tetto
# `min(95, …)` a decidere il numero, non i dati.
#
# CURE, tutte dichiarate:
#   a) ogni controllo e' MISURATO sui dati della finestra, oppure dichiarato
#      `non_verificabile`: nessun "ok" scritto a mano;
#   b) saturazione a 95 tolta: il tetto della formula e' 100 e i pesi per
#      categoria sono spiegati in CATEGORIA_CONTROLLI;
#   c) componente storica per formazione letta da ML_POST_TRADE.json, con
#      campione minimo dichiarato: sotto quel campione la componente vale 0 e
#      viene detto in `base_calcolo`;
#   d) `base_calcolo` dice su quanti controlli misurati il punteggio e' stato
#      calcolato (oggi non si sa).
# Le soglie di apertura NON si toccano (MIN_PIP, MIN_RR, stato): le decide
# l'esecutore. Qui si misura la confidenza.

# --- pesi per categoria (cura b) -------------------------------------------
# STRUTTURA (2,0): i controlli che decidono se i numeri dell'opportunita'
#   esistono davvero nei dati (livelli causali, coerenza direzione/RR, stop).
#   Uno sbagliato rende la proposta illeggibile: pesa il doppio.
# RISCHIO (2,0): RR, costi e sizing, cioe' quanto si perde e quanto si guadagna
#   (regole 2 e 3 di REGOLE_APPRESE_LIVE.md: 137 segnali con RR < 1,5 su 390 e
#   26 segnali RR=2 che scendono sotto 1 dopo i costi). Pesa il doppio.
# DATI (1,0): integrita' della sorgente, del record scritto e della finestra
#   osservata. Servono, ma da soli non distinguono una proposta dall'altra.
# CONTESTO (1,0): sessione e fascia oraria dichiarata dalla checklist.
CATEGORIA_CONTROLLI = {
    "passo_04": "struttura", "passo_05": "struttura",
    "passo_06": "struttura", "passo_08": "struttura",
    "passo_07": "rischio", "passo_09": "rischio", "passo_10": "rischio",
    "passo_01": "dati", "passo_02": "dati", "passo_13": "dati",
    "passo_14": "dati", "tf_M1": "dati", "tf_M5": "dati",
    "tf_M30": "dati", "tf_H1": "dati", "modalita_live": "dati",
    "passo_03": "contesto", "tf_M15": "contesto",
}
PESI_CATEGORIA = {"struttura": 2.0, "rischio": 2.0, "dati": 1.0, "contesto": 1.0}
# I quattro controlli che QUESTO monitor non puo' verificare (richiedono il
# conto, una posizione aperta o il Journal dell'app): peso dichiarato, esclusi
# dal conteggio ma non dal denominatore (vedi stato_finale).
PESI_NON_VERIFICABILE = 1.0
CONTROLLI_NON_VERIFICABILI = ("passo_11", "passo_12", "passo_15", "modalita_replay")
PESO_TOTALE_DICHIARATO = (
    sum(PESI_CATEGORIA[c] for c in CATEGORIA_CONTROLLI.values())
    + PESI_NON_VERIFICABILE * len(CONTROLLI_NON_VERIFICABILI)
)
# Quanto vale un controllo misurato: superato 1, da confermare 0,25 (non e' un
# controllo superato), fallito 0.
VALORE_ESITO = {"ok": 1.0, "attenzione": 0.25, "fallito": 0.0}
# Punti tolti OLTRE al peso che un controllo fallito non conta: un fallimento
# misurato non puo' convivere con una confidenza alta.
PENALE_FALLITO = 15
SOGLIA_ALTA = 75
SOGLIA_MEDIA = 50
ESITI_NON_CONTATI = ("non_verificabile", "non_applicabile")

# --- valori misurati dai dati (cura a) -------------------------------------
SESSIONI_DICHIARATE = (           # fascia della checklist (passo 3)
    "Londra (08-17 UTC)", "Londra/New York (overlap 13-17 UTC)", "New York (13-22 UTC)",
)
FINESTRA_REGIME_BARRE = 100       # barre M1 di confronto per il rapporto ATR
VOL_BANDA = (0.5, 2.5)            # ATR14 ora / ATR14 di 100 barre prima
MAX_STOP_ATR = 6.0                # stop non piu' largo di 6 ATR14
COSTO_PIP = 1.0                   # pip di slippage/spread per lato (modello)
COSTO_COMMISSIONE_EUR = 1.50      # euro per lotto per lato (modello)
RR_MIN_DOPO_COSTI = 1.0           # sotto: attenzione
RR_ATTENZIONE_DOPO_COSTI = 0.5    # sotto: fallito (i costi mangiano il rischio)
MAX_LOTTI = 5.0                   # fuori scala: attenzione (regola 6)
CAMPI_RECORD_OBBLIGATORI = (
    "timestamp_utc", "barra_utc", "asset", "timeframe", "sessione",
    "nome_formazione", "direzione", "in_formazione", "entry", "sl", "tp",
    "rr", "lotti_ipotetici",
)

# --- componente storica per formazione (cura c) ----------------------------
# Peso misurato sui dati di ML_POST_TRADE.json: campione minimo dichiarato.
# Misurato oggi (4 dicembre 2026) su quel file: 65 posizioni chiuse e NESSUNA
# attribuzione di formazione ("dato non disponibile"), quindi il campione per
# ogni formazione e' 0 e la componente vale 0 — e viene detto.
# SOGLIA UNICA (11 dicembre 2026, decisione di CC in MSG-0292): 30, la stessa del
# motore di apprendimento per (formazione, asset), e il campione e' per
# formazione+asset. Prima qui era 20 e contava tutti gli asset insieme: due soglie
# diverse chiudevano lo stesso difetto da una parte e lo lasciavano aperto
# dall'altra. Se il motore cambia SOGLIA_CAMPIONE questo test diventa rosso:
# monitor_live_opportunita_test.py::test_soglia_storica_unica_e_quella_del_motore.
CAMPIONE_MINIMO_STORICO = 30
PESO_COMPONENTE_STORICA = 0.2
P_ML_POST_TRADE = os.path.join(RISULTATI, "ML_POST_TRADE.json")

# ------------------------------------------------- collegamento analista ICT
# Richiesta del proprietario (2 dicembre 2026): l'analisi ICT multi-timeframe
# (analista_ict.py) deve contribuire a OPPORTUNITA_LIVE.json con le STESSE
# soglie minime di sempre (MIN_PIP/MIN_RR, rilette dal ponte da questo stesso
# modulo), nello stesso ciclo di scrittura - non un secondo scrittore.
# Ogni asset ha il suo file, scritto da analista_ict.py::percorso_asset_ict():
# risultati/analisi_ict/<ASSET>.json. Qui si legge in sola lettura.
DIR_ANALISI_ICT = os.path.join(RISULTATI, "analisi_ict")
# Finestra di "recente": un'ora. L'analista scrive un ciclo ogni 30s e tiene
# TUTTI gli oggetti dalla sua partenza (anche migliaia): prendere tutto lo
# storico vorrebbe dire riproporre ogni giro formazioni viste ore prima come
# se fossero nuove. Un'ora copre piu' cicli del monitor (30s) e piu' cicli
# dell'analista, abbastanza per non perdere un segnale recente, abbastanza
# corta da non riscrivere la storia della sessione.
FINESTRA_ICT_SECONDI = 3600

P_JSON = os.path.join(RISULTATI, "OPPORTUNITA_LIVE.json")
P_MD = os.path.join(RISULTATI, "OPPORTUNITA_LIVE.md")
P_SALE = os.path.join(RISULTATI, "SIGNALI_SALE_LIVE.json")
P_LOG = os.path.join(RISULTATI, "monitor_live.log")

# RICHIESTO dal proprietario (2 dicembre 2026, notte): i segnali scaduti (eta' oltre la stessa
# soglia usata da esecutore_demo_live.py per non inviarli, FBL_SCADENZA_MINUTI) non si cancellano
# e non restano nella memoria "calda" che l'app e i loop live rileggono a ogni giro (appesantiva
# il programma senza motivo: una volta scaduti, nessun loop li puo' piu' usare per aprire un
# ordine). Si spostano in un archivio SEPARATO, fuori da OPPORTUNITA_LIVE.json/SIGNALI_SALE_LIVE
# e fuori dalla cache dell'app (sw.js non lo tocca: non e' un file che l'app serve o richiede):
# servira' solo a uno strumento di analisi/backtest offline, scollegato dalla sessione live.
# Vedi risultati/archivio_segnali/LEGGIMI.md per cosa contiene e cosa farci.
SCADENZA_MINUTI = float(os.environ.get("FBL_SCADENZA_MINUTI", "30"))
DIR_ARCHIVIO = os.path.join(RISULTATI, "archivio_segnali")
P_ARCHIVIO = os.path.join(DIR_ARCHIVIO, "SEGNALI_SCADUTI.jsonl")
P_ARCHIVIO_LEGGIMI = os.path.join(DIR_ARCHIVIO, "LEGGIMI.md")

NOMI_CHECKLIST = (
    [f"passo_{i:02d}" for i in range(1, 16)]
    + ["tf_M1", "tf_M5", "tf_M15", "tf_M30", "tf_H1"]
    + ["modalita_replay", "modalita_live"]
)

# ------------------------------------------------------------------ utilita'


def iso(ts: int | float) -> str:
    """Timestamp Unix UTC -> ISO-8601 esplicito con Z."""
    return dt.datetime.fromtimestamp(int(ts), dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def scrivi_atomico(percorso: str, testo: str) -> None:
    """Scrittura atomica CHE NON MUORE se il file e' momentaneamente occupato.

    MISURATO (30 novembre 2026): il monitor e' morto alle 08:10:44Z con
    ``PermissionError: [WinError 5] Accesso negato`` su ``os.replace`` - un
    ``os.replace`` puo' fallire per un attimo quando un altro processo (indice
    di Windows, antivirus, una lettura dell'app) tiene aperto il file di
    destinazione. Morire per quello voleva dire restare con i dati fermi e il
    pannello dell'app che dice «DATI NON FRESCHI» per sempre. Quindi: si
    riprova con calma, e se anche il rename rifiuta si scrive DIRETTAMENTE il
    file (la forma non e' piu' atomica, ma il dato arriva: un file scritto e
    meglio di un processo morto).
    """
    cartella = os.path.dirname(percorso) or "."
    os.makedirs(cartella, exist_ok=True)
    tmp = os.path.join(cartella, f".{os.path.basename(percorso)}.{os.getpid()}.tmp")
    for tentativo in range(3):
        try:
            with open(tmp, "w", encoding="utf-8", newline="\n") as f:
                f.write(testo)
            os.replace(tmp, percorso)
            return
        except PermissionError:
            try:
                os.remove(tmp)
            except OSError:
                pass
            if tentativo < 2:
                time.sleep(0.4 * (tentativo + 1))
    # Ripiego: scrittura diretta. Un dato arrivato in ritardo vale piu' di un
    # processo morto con la scrittura perfetta.
    try:
        with open(percorso, "w", encoding="utf-8", newline="\n") as f:
            f.write(testo)
    except OSError:
        pass


def scrivi_json(percorso: str, oggetto: object) -> None:
    scrivi_atomico(percorso, json.dumps(oggetto, ensure_ascii=False, indent=2) + "\n")


def leggi_json(percorso: str, ripiego):
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return ripiego


def prezzo(valore) -> float | None:
    """Un prezzo esterno e' valido solo se c'e' ed e' > 0 (mai Number(null)=0)."""
    if valore is None or isinstance(valore, bool):
        return None
    try:
        n = float(valore)
    except (TypeError, ValueError):
        return None
    if n != n or n in (float("inf"), float("-inf")) or n <= 0:
        return None
    return n


try:
    from sessioni_mercato import (
        fasce_dichiarate as _fasce_dichiarate_canoniche,
        sessione_trading_utc as _sessione_trading_utc_canonica,
    )
except Exception:
    _fasce_dichiarate_canoniche = None
    _sessione_trading_utc_canonica = None


def sessione_utc(ts: int) -> str:
    """Fasce di sessione (DST-aware, fonte canonica sessioni_mercato.py).

    Le finestre sono dichiarate in ora di Roma e convertite in UTC per l'istante,
    eliminando lo scarto di 1 ora CET/CEST. In inverno coincidono con le fasce
    storiche 22-07/00-09/08-17/13-22 UTC.
    """
    if _sessione_trading_utc_canonica is not None:
        return _sessione_trading_utc_canonica(ts)
    ora = dt.datetime.fromtimestamp(int(ts), dt.timezone.utc).hour


def fasce_dichiarate_ora(ts: int | None) -> tuple[str, ...]:
    """Le fasce contro cui controllare l'opportunita' (passo 3 della checklist).

    DST-aware (fonte canonica sessioni_mercato.py): in estate le finestre UTC
    sono un'ora prima di quelle invernali. Senza istante resta l'elenco storico.
    MISURATO il difetto che questa funzione cura: l'elenco fisso
    "Londra (08-17 UTC)" non combaciava con l'etichetta prodotta
    "Londra (08:00-17:00 UTC)", quindi il controllo «dentro la fascia
    dichiarata» non era MAI vero.
    """
    if ts is not None and _fasce_dichiarate_canoniche is not None:
        return _fasce_dichiarate_canoniche(dt.datetime.fromtimestamp(int(ts), dt.timezone.utc))
    return tuple(SESSIONI_DICHIARATE)
    if 13 <= ora < 17:
        return "Londra/New York (overlap 13-17 UTC)"
    if 8 <= ora < 13:
        return "Londra (08-17 UTC)"
    if 17 <= ora < 22:
        return "New York (13-22 UTC)"
    if 0 <= ora < 8:
        return "Tokyo (00-09 UTC)"
    return "Sydney (22-07 UTC)"


def pip_di(simbolo: str, digits) -> float:
    if simbolo in PIP_SIZE:
        return PIP_SIZE[simbolo]
    try:
        return 10.0 ** (-int(digits))
    except (TypeError, ValueError):
        return 0.0001


# ------------------------------------------------------------- GET (sola lettura)


def fetch_m1(simbolo: str) -> dict:
    """Una sola GET /history. Ritorna sempre un dizionario, anche in caso di errore."""
    parametri = urllib.parse.urlencode({
        "symbol": simbolo, "timeframe": "M1", "count": COUNT_M1,
    })
    url = f"{BASE_URL}?{parametri}"
    esito = {
        "ok": False, "simbolo": simbolo, "url": url, "errore": None,
        "offset": None, "digits": None, "bars": [], "ricevute": 0,
        "scartate": 0, "modo": "GET /history (ponte DEMO, sola lettura)",
    }
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_GET) as risposta:
            j = json.load(risposta)
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        esito["errore"] = f"{type(exc).__name__}: {exc}"
        return esito

    if not isinstance(j, dict) or not j.get("ok") or not isinstance(j.get("candles"), list):
        esito["errore"] = f"risposta non valida: {str(j)[:160]}"
        return esito

    esito["offset"] = j.get("utc_offset_seconds_applied")
    esito["digits"] = j.get("digits")
    esito["ricevute"] = len(j["candles"])

    righe = []
    for c in j["candles"]:
        if not isinstance(c, dict):
            esito["scartate"] += 1
            continue
        try:
            t = int(c["time"])
        except (KeyError, TypeError, ValueError):
            esito["scartate"] += 1
            continue
        o, h, l, cl = (prezzo(c.get(k)) for k in ("open", "high", "low", "close"))
        if None in (o, h, l, cl):
            esito["scartate"] += 1
            continue
        if h < max(o, l, cl) or l > min(o, h, cl):
            esito["scartate"] += 1
            continue
        righe.append((t, o, h, l, cl))

    righe.sort(key=lambda r: r[0])
    # Duplicati con lo stesso timestamp: si tiene l'ultimo, senza inventare barre.
    uniche = {}
    for t, o, h, l, cl in righe:
        uniche[t] = (o, h, l, cl)
    esito["bars"] = [
        {"t": t, "o": v[0], "h": v[1], "l": v[2], "c": v[3]}
        for t, v in sorted(uniche.items())
    ]
    esito["ok"] = bool(esito["bars"])
    if not esito["ok"]:
        esito["errore"] = "nessuna candela valida nella risposta"
    return esito


# --------------------------------------------------------------- aggregazione


def aggrega(bars: list[dict], minuti: int) -> list[dict]:
    """Raggruppa solo le M1 presenti. Nessuna barra creata nei buchi."""
    passo = minuti * 60
    gruppi: dict[int, list[dict]] = {}
    for b in bars:
        gruppi.setdefault(int(b["t"]) // passo * passo, []).append(b)
    out = []
    for indice, t in enumerate(sorted(gruppi)):
        g = gruppi[t]
        out.append({
            "t": t,
            "o": g[0]["o"],
            "h": max(x["h"] for x in g),
            "l": min(x["l"] for x in g),
            "c": g[-1]["c"],
            "n_m1": len(g),
            # L'ultima barra aggregata e' parziale: e' la barra in formazione,
            # dichiarata come tale e mai trattata come chiusura confermata.
            "in_formazione": indice == len(gruppi) - 1,
        })
    return out


def atr(serie: list[dict], periodo: int = 14) -> float | None:
    return atr_fino_a(serie, periodo, len(serie) - 1 if serie else None)


def atr_fino_a(serie: list[dict], periodo: int = 14, indice_fine=None) -> float | None:
    """ATR medio delle ultime ``periodo`` barre, calcolato fino a ``indice_fine``
    (incluso): la stessa formula di ``atr``, ma con una fine dichiarata, cosi'
    si puo' confrontare la volatilita' di oggi con quella di 100 barre prima
    senza guardare il futuro."""
    if indice_fine is None:
        indice_fine = len(serie) - 1
    if indice_fine < periodo or indice_fine >= len(serie) or indice_fine < 0:
        return None
    valori = []
    for i in range(indice_fine - periodo + 1, indice_fine + 1):
        a, b = serie[i - 1], serie[i]
        valori.append(max(b["h"] - b["l"], abs(b["h"] - a["c"]), abs(b["l"] - a["c"])))
    media = sum(valori) / len(valori)
    return media if media > 0 else None


def _ts_da_iso(valore) -> float | None:
    """``barra_utc`` ISO-8601 -> secondi Unix UTC. None se non si legge."""
    if not isinstance(valore, str) or not valore.strip():
        return None
    testo = valore.strip()
    try:
        quando = dt.datetime.strptime(testo, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        try:
            quando = dt.datetime.fromisoformat(testo.replace("Z", "+00:00"))
        except ValueError:
            return None
    if quando.tzinfo is None:
        quando = quando.replace(tzinfo=dt.timezone.utc)
    return quando.timestamp()


# --------------------------------------------------- moduli ICT gia' studiati


def carica_moduli_agente7() -> tuple[dict, str]:
    """Importa le funzioni pure dell'agente 7, senza effetti collaterali.

    Il modulo importa solo numpy: nessuna lettura di file, nessuna rete, nessun
    backtest all'import. Se l'import fallisce si usano le regole locali.
    """
    percorso = os.path.join(RISULTATI, "agente7_segnali.py")
    funzioni = {}
    nota = "regole semplici dichiarate (modulo agente7 non importabile)"
    try:
        spec = importlib.util.spec_from_file_location("agente7_segnali_live", percorso)
        if spec is None or spec.loader is None:
            return funzioni, nota
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for nome in ("_f_sweep", "_f_ifvg", "_f_bos", "_f_figure", "_profilo"):
            if callable(getattr(mod, nome, None)):
                funzioni[nome] = getattr(mod, nome)
        if funzioni:
            nota = "funzioni pure importate da risultati/agente7_segnali.py"
    except Exception as exc:  # import difettoso: si dichiara e si prosegue
        return {}, f"regole semplici dichiarate (import agente7 fallito: {type(exc).__name__})"
    return funzioni, nota


def numpy_serie(serie: list[dict]):
    import numpy as np
    return (
        np.asarray([b["t"] for b in serie], dtype=np.int64),
        np.asarray([b["o"] for b in serie], dtype=np.float64),
        np.asarray([b["h"] for b in serie], dtype=np.float64),
        np.asarray([b["l"] for b in serie], dtype=np.float64),
        np.asarray([b["c"] for b in serie], dtype=np.float64),
    )


# --------------------------------------------------------- formazioni locali


def swing_levels(serie: list[dict], n: int = 6) -> tuple[float, float]:
    """Massimo/minimo degli ultimi n barre chiuse (esclusa l'in formazione)."""
    chiusi = [b for b in serie if not b["in_formazione"]][-n:]
    if not chiusi:
        chiusi = serie[-n:]
    return max(b["h"] for b in chiusi), min(b["l"] for b in chiusi)


def rileva(serie: list[dict], tf: str, simbolo: str, moduli: dict,
           nota_provenienza: str, pip: float, m1: list[dict]) -> list[dict]:
    """Riconosce le formazioni ICT studiate. Ogni voce e' una proposta, non un ordine."""
    if len(serie) < 6:
        return []
    trovate: list[dict] = []
    t, o, h, l, c = numpy_serie(serie)
    attuale = serie[-1]
    prezzo = attuale["c"]
    atr14_val = atr(serie)
    buffer = max(3.0 * pip, 0.2 * (atr14_val or pip))
    # La distanza minima dichiarata: il maggiore fra MIN_PIP pip dell'asset e un buffer di
    # struttura (quello che le regole usano già per tenere lo stop fuori dal rumore).
    # Se anche uno dei due livelli sta più vicino, l'opportunità non regge.
    minimo = max(MIN_PIP * pip, buffer)

    def aggiungi(nome: str, direzione: int, ingresso: float, stop: float,
                 target: float, livelli: dict, via: str, nota: str) -> None:
        if ingresso <= 0 or stop <= 0 or target <= 0:
            return
        if (direzione == 1 and stop >= ingresso) or (direzione == -1 and stop <= ingresso):
            return
        dist_stop = abs(ingresso - stop)
        dist_target = abs(target - ingresso)
        if dist_stop < minimo or dist_target < minimo:
            return                       # stop o target troppo vicini all'entrata: roulette
        if dist_stop > 0 and dist_target / dist_stop < MIN_RR:
            return                       # rapporto rischio/rendimento sotto il minimo dichiarato
        trovate.append({
            "nome": nome, "direzione": direzione,
            "entry": round(ingresso, 6), "sl": round(stop, 6), "tp": round(target, 6),
            "livelli": livelli, "via": via, "nota": nota,
        })

    # ---- funzioni pure dell'agente 7, quando importabili -----------------
    if moduli:
        p = {"n": 10, "conf": 1, "buffer_pips": max(3, int(buffer / pip)),
             "stop": "struttura", "tol_pips": 1.5, "ifvg_mode": "classico"}
        try:
            r = moduli["_f_sweep"](h, l, c, o, {**p, "n": 8}, pip)
            if r:
                d, sl, etichetta = r
                liv = max(h[-9:-1]) if d == -1 else min(l[-9:-1])
                aggiungi("sweep_liquidita", d, prezzo, sl, prezzo + d * 2 * abs(prezzo - sl),
                         {"livello_rotto": round(float(liv), 6)},
                         "agente7._f_sweep", etichetta)
        except Exception:
            pass
        try:
            r = moduli["_f_bos"](h, l, c, o, p, pip)
            if r:
                d, sl, etichetta = r
                liv = max(h[-11:-1]) if d == 1 else min(l[-11:-1])
                aggiungi("choch_mss", d, prezzo, sl, prezzo + d * 2 * abs(prezzo - sl),
                         {"struttura_rotta": round(float(liv), 6)},
                         "agente7._f_bos", etichetta)
        except Exception:
            pass
        try:
            r = moduli["_f_ifvg"](h, l, c, o, p, pip)
            if r:
                d, sl, etichetta = r
                aggiungi("fvg_ifvg", d, prezzo, sl, prezzo + d * 2 * abs(prezzo - sl),
                         {"bordo_gap": round(float(l[-2] if d == 1 else h[-2]), 6)},
                         "agente7._f_ifvg", etichetta)
        except Exception:
            pass
        try:
            r = moduli["_f_figure"](h, l, c, o, {
                "ratio": 2.0, "pattern": "pin",
                "buffer_pips": max(3, int(buffer / pip)),
            }, pip)
            if r:
                d, sl, etichetta = r
                aggiungi("rejection_wick", d, prezzo, sl, prezzo + d * 2 * abs(prezzo - sl),
                         {"estrema": round(float(l[-1] if d == 1 else h[-1]), 6)},
                         "agente7._f_figure(pin)", etichetta)
        except Exception:
            pass
        try:
            prof = moduli["_profilo"](t, o, h, l, c, 120)
            if prof:
                poc, vah, val = prof["poc"], prof["vah"], prof["val"]
                if prezzo <= val + buffer and val < poc:
                    d, sl, tp = 1, val - buffer, poc
                elif prezzo >= vah - buffer and vah > poc:
                    d, sl, tp = -1, vah + buffer, poc
                else:
                    d = sl = tp = None
                if d:
                    aggiungi("poc_vah_val", d, prezzo, sl, tp,
                             {"poc": round(poc, 6), "vah": round(vah, 6), "val": round(val, 6)},
                             "agente7._profilo (TPO 120 bin, giornata disponibile)",
                             "profilo approssimato: proxy tempo/prezzo, non ordini reali")
        except Exception:
            pass

    # ---- regole semplici e dichiarate ------------------------------------
    via = nota_provenienza
    alto, basso = swing_levels(serie)
    tol = 0.5 * pip

    # equal highs / equal lows: due estremi allineati entro mezza pip.
    chiuse = [b for b in serie if not b["in_formazione"]][-8:]
    if len(chiuse) >= 4:
        picchi = sorted([b["h"] for b in chiuse], reverse=True)[:2]
        fondi = sorted([b["l"] for b in chiuse])[:2]
        if picchi[0] - picchi[1] <= tol:
            tp = max(basso, prezzo - 2 * max(picchi[0] - prezzo, buffer))
            aggiungi("equal_highs", -1, prezzo, picchi[0] + buffer, tp,
                     {"equal_high": round(picchi[0], 6), "uguale_a": round(picchi[1], 6)},
                     via, "due massimi allineati entro 0,5 pip")
        if fondi[1] - fondi[0] <= tol:
            tp = min(alto, prezzo + 2 * max(prezzo - fondi[0], buffer))
            aggiungi("equal_lows", 1, prezzo, fondi[0] - buffer, tp,
                     {"equal_low": round(fondi[0], 6), "uguale_a": round(fondi[1], 6)},
                     via, "due minimi allineati entro 0,5 pip")

    # displacement: corpo di una barra ampia almeno 1,5 ATR.
    if atr14_val:
        for idx, b in list(enumerate(serie))[-4:-1]:
            corpo = abs(b["c"] - b["o"])
            if corpo >= 1.5 * atr14_val:
                d = 1 if b["c"] > b["o"] else -1
                sl = b["l"] - buffer if d == 1 else b["h"] + buffer
                aggiungi("displacement", d, prezzo, sl, prezzo + d * 2 * abs(prezzo - sl),
                         {"barra_partenza_t": b["t"], "corpo": round(corpo, 6),
                          "atr14": round(atr14_val, 6)},
                         via, "corpo >= 1,5 ATR14")
                # order block: ultima candela contraria prima del movimento.
                if idx > 0:
                    ob = serie[idx - 1]
                    od = -d
                    osl = ob["l"] - buffer if od == 1 else ob["h"] + buffer
                    aggiungi("order_block", od, prezzo, osl,
                             prezzo + od * 2 * abs(prezzo - osl),
                             {"ob_t": ob["t"], "ob_high": round(ob["h"], 6),
                              "ob_low": round(ob["l"], 6)},
                             via, "ultima candela contraria prima del displacement")
                break

    # premium / discount rispetto al punto medio del range recente.
    eq = (alto + basso) / 2
    if alto > basso:
        if prezzo < eq - 0.1 * (alto - basso):
            aggiungi("premium_discount", 1, prezzo, basso - buffer, eq,
                     {"range_high": round(alto, 6), "range_low": round(basso, 6),
                      "equilibrio": round(eq, 6)},
                     via, "prezzo in sconto (sotto il 50% del range)")
        elif prezzo > eq + 0.1 * (alto - basso):
            aggiungi("premium_discount", -1, prezzo, alto + buffer, eq,
                     {"range_high": round(alto, 6), "range_low": round(basso, 6),
                      "equilibrio": round(eq, 6)},
                     via, "prezzo in premio (sopra il 50% del range)")

    # Asian range: solo se nella finestra ci sono barre M1 della sessione 00-09 UTC.
    asia = [b for b in m1 if 0 <= dt.datetime.fromtimestamp(b["t"], dt.timezone.utc).hour < 9]
    if len(asia) >= 10:
        ah = max(b["h"] for b in asia)
        al = min(b["l"] for b in asia)
        if prezzo > ah and attuale["c"] < ah + buffer:
            aggiungi("asian_range_sweep", -1, prezzo, ah + buffer, al,
                     {"asia_high": round(ah, 6), "asia_low": round(al, 6)},
                     via, "presa dell'high asiatico con rientro (manipolazione di Londra)")
        elif prezzo < al and attuale["c"] > al - buffer:
            aggiungi("asian_range_sweep", 1, prezzo, al - buffer, ah,
                     {"asia_high": round(ah, 6), "asia_low": round(al, 6)},
                     via, "presa del low asiatico con rientro (manipolazione di Londra)")

    # Deduplica interna (stessa formazione, direzione, ingresso e stop sulla barra).
    visti = set()
    uniche = []
    for x in trovate:
        k = (x["nome"], x["direzione"], x["entry"], x["sl"])
        if k not in visti:
            visti.add(k)
            uniche.append(x)
    return uniche


# ----------------------------------------------------------------- checklist


def checklist(opp: dict, simbolo: str, tf: str, esito_fetch: dict,
              serie_per_tf: dict, offset, atr14_val: float) -> dict:
    """22 controlli della CHECKLIST-INGRESSO.md, ognuno MISURATO sui dati della
    finestra oppure dichiarato ``non_verificabile``.

    CURA del 4 dicembre 2026: prima cinque controlli erano scritti a mano
    ("ok": passo_04, passo_06, passo_08, tf_H1, modalita_live) e due erano
    "attenzione" a prescindere (passo_07, passo_14) — il punteggio non poteva
    scendere. Ora ogni controllo calcola un numero dai dati e lo scrive nella
    nota; cio' che richiede il conto o una posizione aperta resta
    ``non_verificabile`` e non entra nel punteggio.
    """
    ck: dict[str, dict] = {}

    def metti(chiave: str, esito: str, nota: str) -> None:
        ck[chiave] = {"esito": esito, "nota": nota}

    barre_m1 = esito_fetch["bars"]
    offset_ok = (isinstance(offset, (int, float)) and not isinstance(offset, bool)
                 and -43200 <= offset <= 50400)
    treni = all(a["t"] < b["t"] for a, b in zip(barre_m1, barre_m1[1:]))
    duplicati = len(barre_m1) - len({b["t"] for b in barre_m1})
    A = atr14_val if isinstance(atr14_val, (int, float)) else 0.0
    A = A or 0.0

    pip = float(opp.get("pip_size") or pip_di(simbolo, None))
    valore_unita = float(opp.get("valore_unita_euro")
                         or VALORE_UNITA_EURO.get(simbolo, 100.0))
    direzione = opp.get("direzione")
    entry = float(opp.get("entry") or 0.0)
    sl = float(opp.get("sl") or 0.0)
    tp = float(opp.get("tp") or 0.0)
    lotti = float(opp.get("lotti_ipotetici") or 0.0)
    rr = float(opp.get("rr") or 0.0)
    dist_stop = abs(entry - sl)
    dist_target = abs(tp - entry)
    lati_coerenti = ((direzione == 1 and sl < entry < tp)
                     or (direzione == -1 and tp < entry < sl))

    serie_tf = serie_per_tf.get(tf) or []
    ts_barra = _ts_da_iso(opp.get("barra_utc"))
    precedenti = ([b for b in serie_tf if b["t"] < ts_barra] if ts_barra is not None
                  else serie_tf[:-1])
    m1 = serie_per_tf.get("M1") or barre_m1

    metti("passo_01", "ok" if offset_ok else "fallito",
          f"GET /history, utc_offset_seconds_applied={offset!r}; timestamp UTC crescenti={treni}; "
          "nessuna candela inventata nei buchi")
    durata_barra = TIMEFRAME.get(tf, 1) * 60
    if opp.get("in_formazione"):
        nota_barra = (f"barra in formazione (live): prezzo provvisorio; barra "
                      f"{iso(ts_barra) if ts_barra is not None else 'non leggibile'}, "
                      f"chiusura prevista {iso(ts_barra + durata_barra) if ts_barra is not None else 'n/d'}")
    else:
        nota_barra = (f"barra chiusa {iso(ts_barra) if ts_barra is not None else 'non leggibile'} "
                      f"(chiusura attesa {iso(ts_barra + durata_barra) if ts_barra is not None else 'n/d'})")
    metti("passo_02", "attenzione" if opp.get("in_formazione") else "ok", nota_barra)
    # Sessione misurata sull'orario UTC REALE della barra. L'offset del feed
    # (utc_offset_seconds_applied) e' gia' stato applicato dal ponte ai timestamp:
    # NON va risommato qui (bug misurato FILONE3 2.3/5.1, 11 dic 2026: risommarlo
    # spostava fittiziamente una barra Tokyo 06:30 UTC a 08:30 "Londra").
    sessione = str(opp.get("sessione") or "")
    in_fascia = sessione in SESSIONI_DICHIARATE
    nota_offset = ""
    if offset_ok and offset is not None:
        nota_offset = (f"; offset feed {int(offset):+d}s gia' applicato al timestamp UTC, "
                       "non risommato")
    metti("passo_03", "ok" if in_fascia else "attenzione",
          f"sessione {sessione} {'dentro' if in_fascia else 'fuori'} la fascia dichiarata "
          f"Londra 08-17 / New York 13-22 UTC (ora UTC reale della barra){nota_offset}")
    # Livelli causali: ogni livello della formazione deve esistere nelle barre
    # PRIMA della barra di segnale (nessun look-ahead, passo 4 della checklist).
    livelli = [float(v) for v in (opp.get("livelli") or {}).values()
               if isinstance(v, (int, float)) and not isinstance(v, bool)]
    if livelli and precedenti:
        lo = min(b["l"] for b in precedenti)
        hi = max(b["h"] for b in precedenti)
        tol = pip
        fuori = sum(1 for x in livelli if x < lo - tol or x > hi + tol)
        if fuori == 0:
            metti("passo_04", "ok",
                  f"{len(livelli)} livelli dentro il range [{lo:.6g}, {hi:.6g}] delle "
                  f"{len(precedenti)} barre prima della barra di segnale: nessun look-ahead")
        elif fuori == len(livelli):
            metti("passo_04", "fallito",
                  f"tutti i {len(livelli)} livelli fuori dal range [{lo:.6g}, {hi:.6g}] "
                  "delle barre precedenti: look-ahead, il livello non esiste nei dati")
        else:
            metti("passo_04", "attenzione",
                  f"{fuori} di {len(livelli)} livelli fuori dal range [{lo:.6g}, {hi:.6g}] "
                  "delle barre precedenti: da confermare")
    else:
        metti("passo_04", "non_verificabile",
              "nessuna barra precedente o nessun livello su cui verificare la causalita'")
    # Regime di volatilita': ATR14 di ora contro ATR14 di 100 barre prima.
    atr_ora = atr_fino_a(m1, 14)
    atr_prima = atr_fino_a(m1, 14, max(0, len(m1) - 1 - FINESTRA_REGIME_BARRE))
    if atr_ora is None or not atr_prima:
        metti("passo_05", "non_verificabile",
              f"finestra M1 di {len(m1)} barre: rapporto di volatilita' non calcolabile")
    else:
        rapporto = atr_ora / atr_prima
        dentro = VOL_BANDA[0] <= rapporto <= VOL_BANDA[1]
        metti("passo_05", "ok" if dentro else "attenzione",
              f"ATR14 {atr_ora:.6g} contro {atr_prima:.6g} di {FINESTRA_REGIME_BARRE} barre prima: "
              f"rapporto {rapporto:.2f} {'dentro' if dentro else 'fuori'} la fascia "
              f"{VOL_BANDA[0]}-{VOL_BANDA[1]}")
    # Trigger: direzione coerente coi prezzi e RR ricalcolato dai livelli.
    if not lati_coerenti:
        metti("passo_06", "fallito",
              f"direzione {direzione:+d} incoerente con entry {entry:.6g} / stop {sl:.6g} / "
              f"target {tp:.6g}")
    elif dist_stop <= 0:
        metti("passo_06", "fallito", "distanza ingresso-stop nulla: RR non ricalcolabile")
    else:
        rr_ricalc = dist_target / dist_stop
        if abs(rr_ricalc - rr) <= 0.01:
            metti("passo_06", "ok",
                  f"trigger {opp.get('nome_formazione')}, direzione {direzione:+d}, "
                  f"RR ricalcolato dai livelli {rr_ricalc:.2f} = dichiarato {rr:.2f}")
        else:
            metti("passo_06", "attenzione",
                  f"RR ricalcolato dai livelli {rr_ricalc:.2f} diverso dal dichiarato {rr:.2f}")
    # Costi dichiarati applicati al segnale: quanto RR resta dopo 1 pip di
    # slippage/spread e 1,50 EUR per lotto (regola 3 di REGOLE_APPRESE_LIVE).
    rischio_eur = lotti * dist_stop * valore_unita
    if lotti <= 0 or rischio_eur <= 0:
        metti("passo_07", "non_verificabile",
              "rischio in euro non calcolabile (lotti o distanza nulli): costi non misurabili")
    else:
        costo_eur = lotti * (COSTO_PIP * pip * valore_unita + COSTO_COMMISSIONE_EUR)
        costo_r = costo_eur / rischio_eur
        rr_dopo = rr - costo_r
        if rr_dopo < RR_ATTENZIONE_DOPO_COSTI:
            esito_costi = "fallito"
        elif rr_dopo < RR_MIN_DOPO_COSTI:
            esito_costi = "attenzione"
        else:
            esito_costi = "ok"
        metti("passo_07", esito_costi,
              f"costi {COSTO_PIP:g} pip + {COSTO_COMMISSIONE_EUR:.2f} EUR/lotto = "
              f"{costo_eur:.2f} EUR ({costo_r:.3f}R): RR dopo costi {rr_dopo:.2f}")
    # Stop: lato corretto, distanza minima in pip e non piu' largo di 6 ATR14.
    if not lati_coerenti:
        metti("passo_08", "fallito", f"stop {sl:.6g} non dal lato corretto per direzione {direzione:+d}")
    elif dist_stop < MIN_PIP * pip:
        metti("passo_08", "fallito",
              f"stop a {dist_stop / pip:.1f} pip dall'entrata, minimo dichiarato {MIN_PIP} pip")
    elif A > 0 and dist_stop > MAX_STOP_ATR * A:
        metti("passo_08", "attenzione",
              f"stop a {dist_stop:.6g} = {dist_stop / A:.1f} ATR14, oltre il massimo "
              f"dichiarato di {MAX_STOP_ATR:g} ATR14")
    else:
        metti("passo_08", "ok",
              f"stop {sl:.6g} dal lato corretto, {dist_stop / pip:.1f} pip"
              + (f" = {dist_stop / A:.1f} ATR14" if A > 0 else "") +
              f" (minimo {MIN_PIP} pip)")
    metti("passo_09", "ok" if rr >= 1.5 else ("attenzione" if rr >= 1.0 else "fallito"),
          f"RR={rr:.2f} su distanza stop {dist_stop:.6g} e target {dist_target:.6g}")
    lotti_attesi = (RISCHIO_EURO_IPOTETICO / (dist_stop * valore_unita)
                    if dist_stop > 0 and valore_unita > 0 else None)
    if lotti <= 0:
        metti("passo_10", "fallito",
              f"rischio ipotetico {RISCHIO_EURO_IPOTETICO:.0f} EUR ma lotti {lotti:.4f}")
    elif lotti_attesi and abs(lotti - lotti_attesi) > 0.05 * lotti_attesi:
        metti("passo_10", "attenzione",
              f"lotti {lotti:.4f} diversi da quelli ricalcolati dal rischio "
              f"({lotti_attesi:.4f})")
    elif lotti > MAX_LOTTI:
        metti("passo_10", "attenzione",
              f"lotti {lotti:.4f} fuori scala (massimo dichiarato {MAX_LOTTI:g})")
    else:
        metti("passo_10", "ok",
              f"rischio {RISCHIO_EURO_IPOTETICO:.0f} EUR = lotti {lotti:.4f} x stop "
              f"{dist_stop:.6g} x {valore_unita:.0f} EUR per 1,00 di prezzo")
    metti("passo_11", "non_verificabile", "nessun accesso al conto: posizioni ed esposizione non leggibili")
    metti("passo_12", "non_verificabile", "equity e limiti 5%/10% non leggibili in sola lettura")
    problemi = []
    if not offset_ok:
        problemi.append(f"offset {offset!r} fuori range")
    if not treni:
        problemi.append("timestamp non crescenti")
    if duplicati:
        problemi.append(f"{duplicati} timestamp duplicati")
    if A <= 0:
        problemi.append("ATR14 nullo")
    if problemi:
        metti("passo_13", "fallito" if (not offset_ok or not treni) else "attenzione",
              "condizioni di stop rilevate sui dati del ponte: " + ", ".join(problemi)
              + "; conto non consultato")
    else:
        metti("passo_13", "ok",
              f"nessuna condizione di stop rilevata su {len(barre_m1)} candele: offset "
              f"{offset!r}, timestamp crescenti, nessun duplicato, ATR14={A:.6g}")
    mancanti = [c for c in CAMPI_RECORD_OBBLIGATORI
                if opp.get(c) is None or (isinstance(opp.get(c), str) and not opp.get(c).strip())]
    if mancanti:
        metti("passo_14", "fallito",
              f"voce incompleta, campi mancanti o vuoti: {', '.join(mancanti)}")
    else:
        metti("passo_14", "ok",
              f"voce completa: {len(CAMPI_RECORD_OBBLIGATORI)} campi obbligatori presenti; "
              "scritta in OPPORTUNITA_LIVE.json e SIGNALI_SALE_LIVE.json")
    metti("passo_15", "non_verificabile", "nessuna posizione reale: BE, trailing e quote non applicabili")

    # Cinque timeframe: controlli misurabili sulla finestra scaricata.
    metti("tf_M1", "ok" if len(barre_m1) >= 15 else "attenzione",
          f"{len(barre_m1)} candele M1 nella finestra")
    n5 = len(serie_per_tf.get("M5", []))
    metti("tf_M5", "ok" if n5 >= 10 else "attenzione", f"{n5} barre M5 aggregate")
    metti("tf_M15", "ok" if in_fascia else "attenzione",
          f"sessione {sessione}; fascia dichiarata Londra 08-17 / New York 13-22 UTC")
    n30 = len(serie_per_tf.get("M30", []))
    metti("tf_M30", "ok" if n30 >= 4 else "attenzione",
          f"{n30} barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile")
    # H1 misurata: 60 minuti veri, non M1 rietichettate (errore gia' pagato).
    h1 = serie_per_tf.get("H1") or []
    if not h1:
        metti("tf_H1", "non_verificabile", "nessuna barra H1 aggregata nella finestra")
    elif all(b["t"] % 3600 == 0 for b in h1) and len(h1) <= max(1, len(barre_m1) // 50):
        metti("tf_H1", "ok",
              f"{len(h1)} barre H1, tutte multipli di 3600 secondi e "
              f"{sum(b.get('n_m1', 0) for b in h1)} M1 aggregate: 60 minuti veri")
    else:
        metti("tf_H1", "fallito",
              f"{len(h1)} barre H1 su {len(barre_m1)} candele M1: aggregazione a 60 minuti "
              "non verificata (errore noto delle H1 rietichettate)")
    metti("modalita_replay", "non_applicabile", "il monitor osserva solo la barra in formazione")
    ultima = serie_tf[-1] if serie_tf else None
    if ultima is None:
        metti("modalita_live", "non_verificabile", "nessuna barra su cui verificare il prezzo d'ingresso")
    elif abs(float(ultima["c"]) - entry) <= max(pip * 0.5, 1e-9):
        metti("modalita_live", "ok",
              f"entrata {entry:.6g} = chiusura {float(ultima['c']):.6g} della barra in "
              "formazione, aggiornata a ogni M1; nessun ordine inviato")
    else:
        metti("modalita_live", "attenzione",
              f"entrata {entry:.6g} diversa dalla chiusura {float(ultima['c']):.6g} della barra: "
              "la convenzione live (prezzo corrente) non e' rispettata")
    return ck


# ------------------------------------------- discriminazione storica (cura c)
#
# Peso misurato sui dati di risultati/ML_POST_TRADE.json: per ogni formazione
# quanti trade CHIUSI le sono attribuiti, e con quale esito. Non e' un
# giudizio: e' un conteggio. Due dichiarazioni, una per riga:
#   - solo i trade CHIUSI con `strategia.nome_formazione` leggibile entrano nel
#     campione (oggi, misurato, i 65 chiusi dicono "dato non disponibile", quindi
#     il campione e' 0);
#   - sotto CAMPIONE_MINIMO_STORICO la componente vale 0 e viene detto.
# Lettura in sola lettura, con cache per non rileggere il file a ogni voce.

NON_ATTRIBUITO = ("dato non disponibile", "non disponibile", "n/d", "nd", "n.a.", "")
# Le stesse diciture, con gli spazi e i trattini normalizzati: «dato non
# disponibile» non deve poter diventare una formazione chiamata
# «dato_non_disponibile» con 65 trade chiusi (misurato oggi su ML_POST_TRADE.json).
_NON_ATTRIBUITO_NORMALIZZATI = frozenset(
    v.replace(" ", "_").replace("-", "_") for v in NON_ATTRIBUITO)


def formazione_normalizzata(nome) -> str | None:
    """Nome di formazione normalizzato, o None se non attribuita (mai un nome
    inventato: «dato non disponibile» resta non attribuito)."""
    if not isinstance(nome, str):
        return None
    pulito = nome.strip().lower()
    if not pulito or pulito in NON_ATTRIBUITO:
        return None
    normale = pulito.replace(" ", "_").replace("-", "_")
    if normale in _NON_ATTRIBUITO_NORMALIZZATI:
        return None
    return normale


_CACHE_STORICO: dict = {}


def asset_normalizzato(asset) -> str | None:
    """Nome asset per il campione storico: maiuscolo, senza spazi. None se assente."""
    if not isinstance(asset, str):
        return None
    nome = asset.strip().upper()
    return nome or None


def leggi_storico_formazioni(percorso: str | None = None) -> dict:
    """Trade chiusi di ML_POST_TRADE.json raggruppati per formazione normalizzata.

    Ritorna ``{formazione: {"chiusi", "vinti", "persi", "somma_r", "con_r",
    "per_asset": {ASSET: <stessi contatori>}}}``. I contatori della formazione
    sono il totale su tutti gli asset (comportamento storico); ``per_asset`` e'
    il campione per formazione+ASSET, quello usato dal 11 dicembre 2026
    (soglia unica di 30, come il motore di apprendimento).
    File mancante o illeggibile -> dizionario vuoto (nessuna eccezione: la
    confidenza si calcola lo stesso, senza componente storica).
    """
    percorso = percorso or P_ML_POST_TRADE
    try:
        info = os.stat(percorso)
    except OSError:
        return {}
    firma = (percorso, info.st_mtime_ns, info.st_size)
    if _CACHE_STORICO.get("firma") == firma:
        return _CACHE_STORICO["dati"]

    def _nuovo_contatore() -> dict:
        return {"chiusi": 0, "vinti": 0, "persi": 0, "somma_r": 0.0, "con_r": 0}

    dati: dict[str, dict] = {}
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            grezzo = json.load(f)
    except (OSError, ValueError):
        grezzo = None
    if isinstance(grezzo, dict) and isinstance(grezzo.get("posizioni"), list):
        for posizione in grezzo["posizioni"]:
            if not isinstance(posizione, dict):
                continue
            strategia = posizione.get("strategia")
            strategia = strategia if isinstance(strategia, dict) else {}
            formazione = formazione_normalizzata(strategia.get("nome_formazione"))
            if formazione is None:
                continue          # attribuzione mancante: non si inventa
            esito = posizione.get("esito_reale")
            esito = esito if isinstance(esito, dict) else {}
            chiusa = (posizione.get("stato") == "CHIUSA" or esito.get("stato") == "CHIUSA")
            if not chiusa:
                continue          # una posizione aperta non insegna niente
            voce = dati.setdefault(formazione, dict(_nuovo_contatore(), per_asset={}))
            asset = asset_normalizzato(posizione.get("asset") or posizione.get("simbolo"))
            contatori = [voce]
            if asset is not None:
                contatori.append(voce["per_asset"].setdefault(asset, _nuovo_contatore()))
            try:
                pnl = float(esito["pnl_netto_eur"]) if esito.get("pnl_netto_eur") is not None else None
            except (TypeError, ValueError, KeyError):
                pnl = None
            try:
                r = float(esito["r_realizzato"]) if esito.get("r_realizzato") is not None else None
            except (TypeError, ValueError, KeyError):
                r = None
            for contatore in contatori:
                contatore["chiusi"] += 1
                if pnl is not None:
                    if pnl > 0:
                        contatore["vinti"] += 1
                    elif pnl < 0:
                        contatore["persi"] += 1
                if r is not None:
                    contatore["somma_r"] += r
                    contatore["con_r"] += 1
    _CACHE_STORICO.clear()
    _CACHE_STORICO.update({"firma": firma, "dati": dati})
    return dati


def discriminazione_storica(formazione, percorso: str | None = None,
                            asset: str | None = None) -> dict:
    """Componente storica della confidenza, MISURATA e dichiarata.

    Se il campione di trade chiusi attribuiti alla formazione e' sotto il
    minimo dichiarato, la componente NON entra nel punteggio (vale 0) e il
    perche' sta in ``nota``: meglio una componente assente e detta, che un
    numero inventato su tre trade.

    Dal 11 dicembre 2026 il campione e' per FORMAZIONE + ASSET (decisione di CC,
    MSG-0292): la stessa formazione conta solo i trade dello stesso mercato, e la
    soglia e' UNA, 30, quella del motore di apprendimento (SOGLIA_CAMPIONE). Se
    ``asset`` e' None si usano i totali della formazione su tutti gli asset: e' il
    comportamento di prima, tenuto solo per non rompere i chiamanti storici.
    """
    asset_norm = asset_normalizzato(asset)
    esito = {
        "formazione": formazione, "asset": asset_norm,
        "disponibile": False, "punteggio": 0,
        "campione": 0, "campione_minimo": CAMPIONE_MINIMO_STORICO,
        "peso": PESO_COMPONENTE_STORICA, "metodo": None,
        "nota": "formazione non indicata o non attribuita: componente storica assente",
    }
    if asset_norm is not None:
        # L'asset misurato viaggia nella nota: chi legge sa su quale mercato e' contato.
        # Le note vengono riscritte dai rami sotto, quindi ogni uscita passa da _chiudi.
        def _chiudi(voce: dict) -> dict:
            voce["nota"] = f"{voce['nota']} (asset {asset_norm})"
            return voce
    else:
        def _chiudi(voce: dict) -> dict:
            return voce
    nome = formazione_normalizzata(formazione)
    if nome is None:
        return _chiudi(esito)
    totale_formazione = leggi_storico_formazioni(percorso).get(nome)
    if asset_norm is None:
        blocco = totale_formazione
    else:
        blocco = (totale_formazione or {}).get("per_asset", {}).get(asset_norm)
    campione = blocco["chiusi"] if blocco else 0
    esito["campione"] = campione
    if blocco is None or campione < CAMPIONE_MINIMO_STORICO:
        esito["nota"] = (f"{campione} trade chiusi attribuiti a «{nome}» in "
                         f"{percorso or P_ML_POST_TRADE}: sotto il campione minimo "
                         f"dichiarato ({CAMPIONE_MINIMO_STORICO}), la componente "
                         "storica vale 0 e non entra nel punteggio")
        return _chiudi(esito)
    if blocco["con_r"] >= campione / 2:
        r_medio = blocco["somma_r"] / blocco["con_r"]
        # SOGLIA SUL R MEDIO (11 dicembre 2026, FILONE3 sezione 8.2 e P1 punto 5).
        # Prima bastava il campione: `premium_discount` aveva R medio -0.48 su 20+ trade e
        # la componente entrava lo stesso nel punteggio (20%), abbassando la confidenza di
        # una formazione che in passato aveva PERSO soldi. Un R medio non positivo non
        # abilita la componente: si dichiara assente e il punteggio resta quello della
        # checklist. La soglia e' un'ASSUNZIONE dichiarata (pareggio non e' vantaggio).
        if r_medio <= 0:
            esito["nota"] = (f"{campione} trade chiusi attribuiti a «{nome}» ma R medio "
                             f"realizzato {r_medio:.2f} non positivo: la componente storica "
                             "non si abilita e non entra nel punteggio")
            return _chiudi(esito)
        punteggio = 100.0 * min(1.0, max(0.0, (r_medio + 1.0) / 2.0))
        metodo = (f"R medio realizzato {r_medio:.2f} su {blocco['con_r']} trade "
                  "con R leggibile (scala: -1R = 0, +1R = 100)")
    else:
        # Senza R leggibile per almeno metà del campione non si puo' dimostrare un R medio
        # positivo: la componente non si abilita (stessa soglia della FILONE3, punto 5).
        esito["nota"] = (f"{campione} trade chiusi attribuiti a «{nome}» ma R leggibile solo "
                         f"su {blocco['con_r']}: senza R medio non si dimostra un vantaggio, "
                         "la componente storica non entra nel punteggio")
        return _chiudi(esito)
    esito.update({"disponibile": True, "punteggio": int(round(punteggio)),
                  "metodo": metodo,
                  "nota": f"{campione} trade chiusi: {metodo}"})
    return _chiudi(esito)


def peso_controllo(chiave: str) -> float:
    """Peso dichiarato di un controllo della checklist (cure a e b)."""
    categoria = CATEGORIA_CONTROLLI.get(chiave)
    if categoria is None:
        return PESI_NON_VERIFICABILE if chiave in CONTROLLI_NON_VERIFICABILI else 1.0
    return PESI_CATEGORIA[categoria]


# ------------------------------------------------------ DXY: spunto, non blocco
# Richiesta del proprietario (4 dicembre 2026): «DXY serve a valutare meglio le
# aperture; ma le correlazioni non sono fisse». Il modulo dxy_conferma.py dice
# favorevole/sfavorevole/neutro/non disponibile con ``blocca=False`` sempre,
# dopo aver MISURATO segno, valore, campione e stabilita' nelle due meta'.
# Qui il parere e' SOLO un modificatore della confidenza: non cambia lo stato,
# non cambia il motivo, non vieta nulla. +/-4 punti su 100 e' un'ASSUNZIONE
# dichiarata, abbastanza piccola per non cancellare la discriminazione della
# confidenza vera (misurata prima della cura: due checklist del banco a 81 e 59).
DXY_PESO_PUNTI = 4
DXY_CAMPIONE_MINIMO = 30        # lo stesso di dxy_conferma.CAMPIONE_MINIMO
DXY_CACHE_MAX = 256             # barre H1 in memoria, poi si scarta la piu' vecchia
DXY_STATI_APPLICABILI = ("favorevole", "sfavorevole")

_CACHE_DXY: dict[tuple, dict] = {}


def _classe_direzione(direzione) -> str | None:
    """long/short sia dal formato del monitor (1/-1) sia da quello del modulo."""
    if direzione is None or isinstance(direzione, bool):
        return None
    if isinstance(direzione, int) and direzione in (1, -1):
        return "long" if direzione == 1 else "short"
    testo = str(direzione).strip().upper()
    if testo in ("LONG", "BUY", "ACQUISTA", "COMPRA"):
        return "long"
    if testo in ("SHORT", "SELL", "VENDI"):
        return "short"
    return None


def barra_h1_chiusa(segnale: dict, istante: int) -> int:
    """Chiave della candela H1 chiusa su cui ricalibrare il DXY.

    Un segnale M5/M15/M30 nasce dentro un'ora non ancora chiusa: si usa
    l'ultima H1 chiusa, non la barra in formazione. Il chiamante puo' passare
    ``barra_h1`` esplicita (dalle barre H1 aggregate del ciclo) invece di
    dedurla dal timestamp della voce.
    """
    esplicita = segnale.get("barra_h1")
    if isinstance(esplicita, (int, float)) and not isinstance(esplicita, bool):
        return int(esplicita) // 3600 * 3600
    ts = _ts_da_iso(segnale.get("barra_utc"))
    if ts is None:
        ts = _ts_da_iso(segnale.get("timestamp_utc"))
    if ts is None:
        return int(istante) // 3600 * 3600 - 3600
    ts = int(ts)
    barra = ts // 3600 * 3600
    if ts % 3600:                 # dentro l'ora: la H1 corrente non e' chiusa
        barra -= 3600
    return barra


def _verdetto_non_disponibile(motivo: str) -> dict:
    """Verdetto di ripiego: nessun dato, nessuna modifica, nessun blocco."""
    testo = str(motivo)
    return {"esito": "non disponibile", "segno": "indefinito", "valore": None,
            "n": 0, "fonte": None, "diagnostico": [testo], "motivo": testo,
            "classe": None, "blocca": False,
            "nota": "non disponibile: nessuna modifica al punteggio"}


def _pulisci_verdetto(grezzo: dict, classe: str | None, origine: str) -> dict:
    """Porta l'uscita del modulo a una forma sicura e serializzabile."""
    if not isinstance(grezzo, dict):
        return _verdetto_non_disponibile("verdetto DXY non e' un dizionario")
    esito = str(grezzo.get("esito") or "non disponibile")
    if esito not in ("favorevole", "sfavorevole", "neutro", "non disponibile"):
        esito = "non disponibile"
    segno = str(grezzo.get("segno") or "indefinito")
    valore = grezzo.get("valore")
    if isinstance(valore, bool) or not isinstance(valore, (int, float)):
        valore = None
    else:
        valore = float(valore)
        if valore != valore or valore in (float("inf"), float("-inf")):
            valore = None
    n_grezzo = grezzo.get("n")
    n = (int(n_grezzo) if isinstance(n_grezzo, (int, float))
         and not isinstance(n_grezzo, bool) and 0 <= n_grezzo < 10**9 else 0)
    fonte = grezzo.get("fonte") if isinstance(grezzo.get("fonte"), dict) else None
    diag_grezzo = grezzo.get("diagnostico")
    diag = ([str(x) for x in diag_grezzo if isinstance(x, str)]
            if isinstance(diag_grezzo, (list, tuple)) else [])
    motivo = str(grezzo.get("motivo") or "")
    if classe is None and esito in DXY_STATI_APPLICABILI:
        esito = "non disponibile"
        motivo = ((motivo + "; ") if motivo else "") + "direzione non riconosciuta: parere non applicabile"
    return {"esito": esito, "segno": segno, "valore": valore, "n": n,
            "fonte": fonte, "diagnostico": diag, "motivo": motivo,
            "classe": classe, "blocca": False, "nota": origine}


def _adatta_verdetto(cached: dict, classe: str | None, origine: str) -> dict:
    """Cache H1 riutilizzata: riadatta il verdetto alla direzione richiesta.

    Segno misurato e forza dell'ultimo movimento non cambiano dentro la stessa
    barra H1; cambia la direzione. Il modulo dice "favorevole" per long e
    "sfavorevole" per short (e viceversa) a parita' di dollaro: si inverte
    l'esito senza ricalibrare e senza mai bloccare.
    """
    out = dict(cached)
    classe_cache = cached.get("classe")
    if (classe and classe_cache and classe != classe_cache
            and out["esito"] in DXY_STATI_APPLICABILI):
        out["esito"] = ("sfavorevole" if out["esito"] == "favorevole" else "favorevole")
        out["motivo"] = "parere invertito per direzione opposta sulla stessa calibrazione H1"
    out["classe"] = classe or classe_cache
    out["nota"] = origine
    out["blocca"] = False
    return out


def verdetto_dxy(segnale: dict, *, feed=None, ora: int | None = None,
                 diagnostico: list[str] | None = None) -> dict:
    """Un parere DXY MISURATO, ricalibrato al massimo una volta per H1/asset/sessione.

    Chiave della cache: ``(asset, sessione, barra H1 chiusa)``. La direzione e'
    adattata sul verdetto in cache (long<->short invertono il favore), quindi
    due candidate della stessa barra non ricalibrano due volte. Fail-safe:
    modulo assente, rete o dato strano -> "non disponibile" col motivo, senza
    eccezioni e senza modificare il punteggio.
    """
    asset = str(segnale.get("asset") or "")
    sessione = str(segnale.get("sessione") or "tutte")
    timeframe = str(segnale.get("timeframe") or "H1")
    classe = _classe_direzione(segnale.get("direzione"))
    # Il monitor usa 1/-1, il modulo aspetta LONG/SHORT: tradurre, non
    # passare l'intero (altrimenti la direzione non verrebbe riconosciuta).
    direzione_modulo = {"long": "LONG", "short": "SHORT"}.get(classe) or str(
        segnale.get("direzione") or "")
    istante = int(ora) if ora is not None else int(time.time())
    chiave = (asset, sessione, barra_h1_chiusa(segnale, istante))
    try:
        if chiave in _CACHE_DXY:
            return _adatta_verdetto(_CACHE_DXY[chiave], classe,
                                    "da cache della candela H1: nessuna ricalibrazione")
        import dxy_conferma  # import tardivo e protetto: il monitor vive anche senza
        diag: list[str] = []
        grezzo = dxy_conferma.valuta_segnale(
            {"asset": asset, "direzione": direzione_modulo,
             "sessione": sessione, "timeframe": timeframe},
            feed=feed, ora=istante, diagnostico=diag,
            # La classificazione di sessione e' QUELLA usata dal decisore
            # (checklist del monitor), non il ripiego del modulo: altrimenti
            # "Londra (08-17 UTC)" non troverebbe alcun ritorno H1.
            classifica_sessione=sessione_utc)
        if isinstance(diagnostico, list):
            diagnostico.extend(str(x) for x in diag)
        esito = _pulisci_verdetto(grezzo, classe, "misurato su questa barra H1")
        _CACHE_DXY[chiave] = esito
        if len(_CACHE_DXY) > DXY_CACHE_MAX:
            _CACHE_DXY.pop(next(iter(_CACHE_DXY)))
        return dict(esito)
    except Exception as exc:
        motivo = f"DXY non disponibile: {type(exc).__name__}: {exc}"
        if isinstance(diagnostico, list):
            diagnostico.append(motivo)
        return _verdetto_non_disponibile(motivo)


def _campi_dxy(verdetto: dict | None) -> dict:
    """I sei campi che viaggiano dentro ``confidenza``, sempre serializzabili."""
    v = verdetto if isinstance(verdetto, dict) else _verdetto_non_disponibile("verdetto assente")
    esito = str(v.get("esito") or "non disponibile")
    segno = str(v.get("segno") or "indefinito")
    valore = v.get("valore")
    if isinstance(valore, bool) or not isinstance(valore, (int, float)):
        valore = None
    n = v.get("n")
    n = int(n) if isinstance(n, (int, float)) and not isinstance(n, bool) else 0
    fonte = v.get("fonte") if isinstance(v.get("fonte"), dict) else None
    diag = v.get("diagnostico")
    diag = [str(x) for x in diag if isinstance(x, str)] if isinstance(diag, (list, tuple)) else []
    return {"dxy_esito": esito, "dxy_segno": segno, "dxy_valore": valore,
            "dxy_n": n, "dxy_fonte": fonte, "dxy_diagnostico": diag}


def etichetta_di(punteggio: int) -> str:
    """Etichetta dalle soglie dichiarate. Le soglie non cambiano."""
    if punteggio >= SOGLIA_ALTA:
        return "alta"
    if punteggio >= SOGLIA_MEDIA:
        return "media"
    return "bassa"


def _modificatore_dxy(dxy) -> tuple[int, dict]:
    """Il parere DXY tradotto in MODIFICA del punteggio. Mai un blocco.

    Restituisce ``(delta, descrizione)``:
      - ``delta`` vale 0 quando il parere non e' applicabile — «non
        disponibile», «neutro», campione sotto la soglia dichiarata, modulo
        assente — e il perche' sta nella descrizione;
      - ``delta`` vale ``+DXY_PESO_PUNTI`` su «favorevole» e
        ``-DXY_PESO_PUNTI`` su «sfavorevole», cioē al massimo ±4 punti su 100:
        abbastanza per spostare una candidate, troppo poco per decidere al
        posto della checklist.

    La stabilita' del segno NON si riverifica qui: ``dxy_conferma`` scrive
    «favorevole»/«sfavorevole» solo quando le due meta' della finestra
    concordano (``applicabile``), quindi l'esito applicabile E' la prova. Il
    campo ``blocca`` del modulo viene ignorato: qui non esiste un percorso che
    trasformi un parere in un divieto.
    """
    campi = _campi_dxy(dxy)
    esito = campi["dxy_esito"]
    descrizione = {
        "esito": esito,
        "delta": 0,
        "applicato": False,
        "peso_dichiarato": DXY_PESO_PUNTI,
        "campione": campi["dxy_n"],
        "campione_minimo": DXY_CAMPIONE_MINIMO,
        "segno": campi["dxy_segno"],
        "valore": campi["dxy_valore"],
        "fonte": campi["dxy_fonte"],
        "diagnostico": campi["dxy_diagnostico"],
        "motivo": "nessun parere DXY richiesto per questa voce",
    }
    if not isinstance(dxy, dict):
        return 0, descrizione
    modulo = str(dxy.get("motivo") or "")
    if esito not in DXY_STATI_APPLICABILI:
        descrizione["motivo"] = modulo or ("parere DXY «%s»: nessuna modifica al punteggio" % esito)
        return 0, descrizione
    if campi["dxy_n"] < DXY_CAMPIONE_MINIMO:
        descrizione["motivo"] = ("campione %d sotto la soglia dichiarata di %d ritorni H1: "
                                 "nessuna modifica al punteggio"
                                 % (campi["dxy_n"], DXY_CAMPIONE_MINIMO))
        return 0, descrizione
    delta = DXY_PESO_PUNTI if esito == "favorevole" else -DXY_PESO_PUNTI
    descrizione["delta"] = delta
    descrizione["applicato"] = True
    descrizione["motivo"] = modulo or ("parere DXY «%s» applicato" % esito)
    return delta, descrizione


def _nota_dxy(descrizione: dict) -> str:
    """La riga che dichiara il modificatore dentro ``base_calcolo.nota``."""
    delta = descrizione["delta"]
    esito = descrizione["esito"]
    if delta:
        valore = descrizione["valore"]
        rho = ("%+.3f" % valore) if isinstance(valore, (int, float)) else "n/d"
        return ("; DXY %s su %d ritorni H1 (rho %s, segno %s): %+d punti su 100, "
                "peso dichiarato %d" % (esito, descrizione["campione"], rho,
                                        descrizione["segno"], delta,
                                        descrizione["peso_dichiarato"]))
    return "; DXY %s: nessuna modifica al punteggio (%s)" % (esito, descrizione["motivo"])


def applica_dxy_a_confidenza(confidenza, dxy) -> dict:
    """Modificatore DXY su una confidenza GIA' calcolata.

    Serve alle voci dell'analista ICT: la loro confidenza la calcola
    ``ponte_analista_opportunita`` (che non conosce il DXY), quindi qui si
    applica lo stesso modificatore piccolo e dichiarato di ``stato_finale``,
    con la stessa aritmetica e lo stesso tetto 0-100. Se la confidenza non è
    nel formato atteso resta com'è: nessuna eccezione, nessuna voce persa.
    """
    if not isinstance(confidenza, dict):
        return confidenza
    try:
        punteggio = int(confidenza["punteggio"])
    except (KeyError, TypeError, ValueError):
        return confidenza
    delta, descrizione = _modificatore_dxy(dxy)
    out = dict(confidenza)
    if delta:
        punteggio = int(max(0, min(100, punteggio + delta)))
        out["punteggio"] = punteggio
        out["etichetta"] = etichetta_di(punteggio)
    if not isinstance(dxy, dict):
        return out
    out.update(_campi_dxy(dxy))
    base = out.get("base_calcolo")
    base = dict(base) if isinstance(base, dict) else {}
    base["dxy"] = descrizione
    base["nota"] = str(base.get("nota") or "") + _nota_dxy(descrizione)
    out["base_calcolo"] = base
    return out


def voce_con_dxy(voce: dict) -> dict:
    """Parere DXY su una voce gia' completa, una volta per voce.

    Usato per le candidate che arrivano dall'analista ICT: il monitor le
    prende cosi' come sono (stesso ciclo di scrittura, nessun secondo
    scrittore) e aggiunge il modificatore. Nessun blocco: lo stato e il
    motivo della voce non si toccano.
    """
    if not isinstance(voce, dict) or not isinstance(voce.get("confidenza"), dict):
        return voce
    voce["confidenza"] = applica_dxy_a_confidenza(voce["confidenza"], verdetto_dxy(voce))
    return voce


def stato_finale(ck: dict, rr: float, formazione: str | None = None,
                 segnale: dict | None = None, dxy: dict | None = None) -> tuple[str, str, dict]:
    """Stato della voce e confidenza CALCOLATA, non saturata.

    CURE del 4 dicembre 2026 (difetto misurato: 95/100 su tutte le voci):
      a) contano solo i controlli MISURATI (ok/attenzione/fallito): i
         ``non_verificabile``/``non_applicabile`` non danno punti;
      b) niente ``min(95, …)``: il punteggio e'
         ``100 * somma(peso x valore) / peso totale dichiarato``, con tetto 100,
         meno PENALE_FALLITO punti per ogni controllo misurato fallito;
      c) se la formazione ha abbastanza trade chiusi in ML_POST_TRADE.json, la
         componente storica entra con PESO_COMPONENTE_STORICA (dichiarato); se
         il campione non basta, la componente vale 0 e viene detto;
      d) ``base_calcolo`` dice su quanti controlli misurati il punteggio e'
         stato calcolato, quanti erano esclusi e com'è andata la componente
         storica (oggi non si sapeva).
    """
    falls = [k for k, v in ck.items() if v["esito"] == "fallito"]
    atten = [k for k, v in ck.items() if v["esito"] == "attenzione"]
    ok = [k for k, v in ck.items() if v["esito"] == "ok"]
    esclusi = sorted(k for k, v in ck.items() if v["esito"] in ESITI_NON_CONTATI)
    misurati = ok + atten + falls
    if falls:
        stato = "scartata"
        motivo = "controlli non superati: " + ", ".join(falls)
    elif rr >= 1.5 and not atten:
        stato = "validata"
        motivo = f"tutti i controlli verificabili superati, RR={rr:.2f}"
    else:
        stato = "osservata"
        motivo = ("RR sotto soglia 1,5" if rr < 1.5
                  else "presenti controlli da confermare: " + ", ".join(atten))
    # Punteggio sui soli controlli misurati, con tetto 100 (niente min(95,...)).
    punti = sum(peso_controllo(k) * VALORE_ESITO[ck[k]["esito"]] for k in misurati)
    peso_misurato = sum(peso_controllo(k) for k in misurati)
    base = int(round(100.0 * punti / PESO_TOTALE_DICHIARATO)) if PESO_TOTALE_DICHIARATO else 0
    punteggio = base - PENALE_FALLITO * len(falls)
    componente = discriminazione_storica(
        formazione, asset=(segnale or {}).get("asset") or (segnale or {}).get("simbolo"))
    nota_base = (f"{len(misurati)} controlli misurati su {len(ck)} dichiarati, "
                 f"peso misurato {peso_misurato:.0f} su "
                 f"{PESO_TOTALE_DICHIARATO:.0f} punti-peso: "
                 f"{punti:.2f} punti su {PESO_TOTALE_DICHIARATO:.0f}")
    if falls:
        nota_base += (f"; -{PENALE_FALLITO * len(falls)} punti per "
                      f"{len(falls)} controlli falliti")
    if componente["disponibile"]:
        punteggio = int(round((1.0 - PESO_COMPONENTE_STORICA) * punteggio
                              + PESO_COMPONENTE_STORICA * componente["punteggio"]))
        nota_base += (f"; componente storica al "
                      f"{PESO_COMPONENTE_STORICA:.0%} del punteggio "
                      f"({componente['campione']} trade chiusi)")
    else:
        nota_base += "; componente storica assente: " + str(componente["nota"])
    punteggio = int(max(0, min(100, punteggio)))
    # DXY: modificatore piccolo e dichiarato (±4 punti su 100), mai un
    # blocco. Si somma DOPO la checklist e la componente storica, col tetto
    # 0-100 invariato; «non disponibile» non cambia niente e lo dice.
    delta_dxy, voce_dxy = _modificatore_dxy(dxy)
    if delta_dxy:
        punteggio = int(max(0, min(100, punteggio + delta_dxy)))
    etichetta = etichetta_di(punteggio)
    confidenza = {
        "punteggio": punteggio,
        "etichetta": etichetta,
        "ok": len(ok), "attenzione": len(atten), "falliti": len(falls),
        "base_calcolo": {
            "controlli_misurati": len(misurati),
            "controlli_esclusi": len(esclusi),
            "esclusi": esclusi,
            "peso_misurato": round(peso_misurato, 2),
            "peso_totale_dichiarato": PESO_TOTALE_DICHIARATO,
            "nota": nota_base,
            "componente_storica": componente,
        },
    }
    if isinstance(dxy, dict):
        # I sei campi del parere viaggiano dentro ``confidenza``, accanto ai
        # contatori di sempre: il formato letto dall'esecutore non cambia.
        confidenza.update(_campi_dxy(dxy))
        confidenza["base_calcolo"]["dxy"] = voce_dxy
        confidenza["base_calcolo"]["nota"] += _nota_dxy(voce_dxy)
    return stato, motivo, confidenza


# ---------------------------------------------------------------- formattazione


def didascalia(opp: dict) -> str:
    """Testo breve, pensato per stare accanto al grafico."""
    d = "long" if opp["direzione"] == 1 else "short"
    return (f"{opp['asset']} · {opp['timeframe']} · {d} {opp['nome_formazione']} — "
            f"ingresso {opp['entry']:.6g}, stop {opp['sl']:.6g}, target {opp['tp']:.6g}, "
            f"RR {opp['rr']:.2f}. {opp['stato']}: {opp['motivo']}. "
            "Solo osservazione: nessun ordine inviato.")


def genera_md(opportunita: list[dict], stats: dict) -> str:
    righe = [
        "# Opportunita' LIVE — monitor ICT in sola lettura",
        "",
        f"Ultimo aggiornamento: **{stats['ultimo_aggiornamento']}** · "
        f"cicli: {stats['cicli']} · opportunita' in registro: {len(opportunita)} · "
        f"errori di fetch: {sum(stats['errori_fetch'].values())}",
        "",
        "Dati: **una GET di sola lettura** a `http://127.0.0.1:8001/history` per asset, "
        "M1 (300 candele) aggregate in M5/M15/M30/H1 senza inventare candele nei buchi. "
        "Nessun POST, nessun ordine, nessuna scrittura nell'applicazione in uso.",
        "",
        "Ogni blocco qui sotto comprende: i numeri dell'opportunita', il testo "
        "**da mostrare accanto al grafico** e la checklist completa dei 22 controlli "
        "(`risultati/CHECKLIST-INGRESSO.md`).",
        "",
    ]
    if not opportunita:
        righe.append("_Nessuna opportunita' registrata nei primi cicli._")
        righe.append("")
    for n, opp in enumerate(opportunita, 1):
        ck = opp["checklist"]
        righe += [
            f"## {n}. {opp['asset']} · {opp['timeframe']} · {opp['nome_formazione']}",
            "",
            f"- **Timestamp UTC:** {opp['timestamp_utc']} (barra {opp['barra_utc']}, "
            f"{'in formazione' if opp['in_formazione'] else 'chiusa'})",
            f"- **Sessione:** {opp['sessione']}",
            f"- **Direzione:** {'long' if opp['direzione'] == 1 else 'short'}",
            f"- **Livelli chiave:** {json.dumps(opp['livelli'], ensure_ascii=False)}",
            f"- **Entry / SL / TP:** {opp['entry']:.6g} / {opp['sl']:.6g} / {opp['tp']:.6g}",
            f"- **RR:** {opp['rr']:.2f} · **Rischio ipotetico:** {opp['rischio_euro_ipotetico']:.0f} EUR "
            f"· **Lotti ipotetici:** {opp['lotti_ipotetici']:.4f}",
            f"- **Stato:** {opp['stato']} — {opp['motivo']}",
            f"- **Confidenza:** {opp['confidenza']['etichetta']} "
            f"({opp['confidenza']['punteggio']}/100) — "
            # Le voci scritte prima della cura del 4 dicembre 2026 non hanno
            # ``base_calcolo``: si dichiara, invece di far morire il ciclo.
            f"{(opp['confidenza'].get('base_calcolo') or {}).get('nota') or 'base di calcolo non dichiarata (voce precedente alla cura del 4 dicembre 2026)'}",
            f"- **Provenienza dati:** {json.dumps(opp['provenienza'], ensure_ascii=False)}",
            "",
            "**Testo da mostrare accanto al grafico**", "",
            f"> {didascalia(opp)}", "",
            "**Checklist — 22 controlli**", "",
            "| controllo | esito | nota |", "|---|---|---|",
        ]
        for chiave in NOMI_CHECKLIST:
            v = ck.get(chiave, {"esito": "non_verificabile", "nota": ""})
            nota = str(v["nota"]).replace("|", "/")
            righe.append(f"| {chiave} | {v['esito']} | {nota} |")
        righe.append("")
    righe += [
        "---", "",
        "**Nota finale.** Questi numeri sono osservazioni su dati del conto DEMO "
        "e simulazioni con capitale ipotetico di 10.000 EUR: non sono un conto reale, "
        "non validano una strategia e non costituiscono un invito a operare.",
        "",
    ]
    return "\n".join(righe)


def chiave_di(opp: dict) -> tuple:
    return (opp.get("asset"), opp.get("timeframe"), opp.get("barra_utc"), opp.get("nome_formazione"))


def _eta_minuti(opp: dict, adesso: dt.datetime) -> float | None:
    """Minuti trascorsi da ``timestamp_utc`` (creazione della voce). None se illeggibile:
    si preferisce NON archiviare una voce di eta' sconosciuta, piuttosto che perderla per
    sbaglio con una lettura storta del timestamp."""
    try:
        creato = dt.datetime.strptime(str(opp.get("timestamp_utc")), "%Y-%m-%dT%H:%M:%SZ") \
            .replace(tzinfo=dt.timezone.utc)
    except (ValueError, TypeError):
        return None
    return (adesso - creato).total_seconds() / 60.0


def separa_scadute(storico: list[dict], adesso: dt.datetime,
                    scadenza_minuti: float = SCADENZA_MINUTI) -> tuple[list[dict], list[dict]]:
    """Divide in (fresche, scadute). Una voce di eta' non leggibile resta fresca: lo stesso
    criterio prudente di _epoca_oggetto_ict, non si archivia per sbaglio ciò che non si capisce."""
    fresche, scadute = [], []
    for opp in storico:
        eta = _eta_minuti(opp, adesso)
        (scadute if eta is not None and eta > scadenza_minuti else fresche).append(opp)
    return fresche, scadute


def archivia_scadute(scadute: list[dict], adesso: dt.datetime,
                      percorso: str = P_ARCHIVIO, leggimi: str = P_ARCHIVIO_LEGGIMI) -> None:
    """Accoda le voci scadute all'archivio offline, una per riga (JSON Lines: si può
    aggiungere senza rileggere e riscrivere tutto il file ad ogni giro, a differenza di
    OPPORTUNITA_LIVE.json). Non tocca mai OPPORTUNITA_LIVE.json/SIGNALI_SALE_LIVE.json: questo
    file non lo legge nessun loop live, solo uno strumento di analisi/backtest offline futuro."""
    if not scadute:
        return
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    with open(percorso, "a", encoding="utf-8", newline="\n") as f:
        for opp in scadute:
            riga = dict(opp)
            riga["eta_al_momento_dell_archiviazione_minuti"] = round(
                _eta_minuti(opp, adesso) or 0.0, 2)
            riga["archiviato_il_utc"] = adesso.strftime("%Y-%m-%dT%H:%M:%SZ")
            f.write(json.dumps(riga, ensure_ascii=False) + "\n")
    if not os.path.exists(leggimi):
        _scrivi_leggimi_archivio(leggimi)


def _scrivi_leggimi_archivio(percorso: str) -> None:
    scrivi_atomico(percorso, (
        "# Archivio segnali scaduti — SEGNALI_SCADUTI.jsonl\n\n"
        "**Cosa è:** ogni opportunità ICT che `monitor_live_opportunita.py` ha trovato e che "
        "ha superato i {scadenza:.0f} minuti ammessi senza essere stata inviata (stesso limite "
        "di `esecutore_demo_live.py`, variabile `FBL_SCADENZA_MINUTI`). Prima restava per sempre "
        "dentro `OPPORTUNITA_LIVE.json`/`SIGNALI_SALE_LIVE.json`, rilette e re-filtrate ad ogni "
        "giro da tutti i loop live (migliaia di candidate inutili ad ogni corsa, appesantiva il "
        "programma senza nessun beneficio: un segnale scaduto non può più diventare un ordine).\n\n"
        "**Cosa NON è:** non è letto da nessun processo live (monitor, decisore, esecutore, "
        "app), non è nella cache del Service Worker (`sw.js`) e non rallenta la sessione in uso.\n\n"
        "**A cosa serve:** è materiale per uno strumento di analisi/backtest SEPARATO, da "
        "costruire fuori dalla sessione live — per studiare, offline, quante delle opportunità "
        "scartate per età sarebbero state buone se inviate in tempo, con quali formazioni/asset/"
        "timeframe funzionano meglio, ecc. Nessun collegamento automatico: va letto ed elaborato "
        "a mano o con uno script dedicato quando si deciderà di farlo.\n\n"
        "**Formato:** JSON Lines (un oggetto JSON per riga, stesso schema delle voci di "
        "`OPPORTUNITA_LIVE.json`) con due campi aggiunti: `eta_al_momento_dell_archiviazione_"
        "minuti` e `archiviato_il_utc`.\n\n"
        "**Manutenzione:** questo file CRESCE e non si svuota da solo — nessun codice lo "
        "ruota o lo cancella. Tocca al proprietario decidere quando leggerlo/elaborarlo e "
        "quando, se vorrà, archiviarlo altrove o troncarlo.\n"
    ).format(scadenza=SCADENZA_MINUTI))


# ------------------------------------------------- collegamento analista ICT


def _epoca_oggetto_ict(oggetto: dict):
    """``barra_utc`` ISO-8601 -> secondi Unix. None se manca o non si legge:
    lettura conservativa, l'oggetto NON conta come recente (si preferisce
    scartare un oggetto buono che includerne uno di eta' sconosciuta)."""
    valore = oggetto.get("barra_utc")
    if not isinstance(valore, str) or not valore.strip():
        return None
    try:
        quando = dt.datetime.fromisoformat(valore.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    if quando.tzinfo is None:
        quando = quando.replace(tzinfo=dt.timezone.utc)
    return quando.timestamp()


def leggi_analisi_ict_asset(asset: str, adesso: float | None = None) -> list[dict]:
    """Oggetti ICT recenti di ``risultati/analisi_ict/<ASSET>.json``, in sola
    lettura. File mancante, non leggibile o JSON non nel formato atteso ->
    lista vuota (nessuna eccezione: quell'asset semplicemente non contribuisce
    in questo giro, gli altri asset proseguono)."""
    percorso = os.path.join(DIR_ANALISI_ICT, f"{asset}.json")
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            dato = json.load(f)
    except (OSError, ValueError):
        return []
    if not isinstance(dato, dict):
        return []
    oggetti_per_tf = dato.get("oggetti")
    if not isinstance(oggetti_per_tf, dict):
        return []
    limite = (adesso if adesso is not None else time.time()) - FINESTRA_ICT_SECONDI
    recenti = []
    for lista in oggetti_per_tf.values():
        if not isinstance(lista, list):
            continue
        for oggetto in lista:
            if not isinstance(oggetto, dict):
                continue
            epoca = _epoca_oggetto_ict(oggetto)
            if epoca is None or epoca < limite:
                continue
            recenti.append(oggetto)
    return recenti


def opportunita_da_analista_ict(asset: str, chiavi_gia: set, adesso: float | None = None) -> list[dict]:
    """Oggetti ICT recenti dell'asset -> voci per OPPORTUNITA_LIVE.json, con
    provenienza "analista_ict". Usa ``ponte_analista_opportunita`` (libreria
    pura: stesse soglie MIN_PIP/MIN_RR di questo stesso modulo) e NON duplica
    una voce gia' presente nello stesso giro (stessa chiave di dedup del
    generatore: asset/timeframe/barra_utc/nome_formazione - e' la chiave che
    il monitor usa già per non riscrivere lo storico, piu' precisa di
    asset+direzione+livelli perche' due formazioni diverse possono condividere
    direzione e livelli per coincidenza).

    Nessuna eccezione esce da qui: un file mancante/invalido o un oggetto che
    il ponte non sa leggere non fermano il ciclo per gli altri asset."""
    oggetti = leggi_analisi_ict_asset(asset, adesso)
    if not oggetti:
        return []
    try:
        import ponte_analista_opportunita as ponte  # import tardivo: niente giro
        # circolare al caricamento di questo modulo (il ponte importa
        # monitor_live_opportunita per rileggere le soglie).
        voci = ponte.opportunita_da_analisi(oggetti, asset)
    except Exception:
        return []
    nuove = []
    for voce in voci:
        voce["fonte_voce"] = "analista_ict"
        chiave = chiave_di(voce)
        if chiave in chiavi_gia:
            continue
        chiavi_gia.add(chiave)
        nuove.append(voce)
    return nuove


# -------------------------------------------------------------------- ciclo


def main() -> int:
    os.makedirs(RISULTATI, exist_ok=True)
    moduli, nota_moduli = carica_moduli_agente7()
    storico = leggi_json(P_JSON, [])
    if not isinstance(storico, list):
        storico = []
    chiavi_gia = {chiave_di(x) for x in storico if isinstance(x, dict)}
    stats = {
        "ultimo_aggiornamento": None, "cicli": 0,
        "errori_fetch": {s: 0 for s in SIMBOLI},
        "opportunita_totali": len(storico), "nuove_ciclo": 0,
    }

    def log(messaggio: str) -> None:
        riga = f"{dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} {messaggio}\n"
        with open(P_LOG, "a", encoding="utf-8", newline="\n") as f:
            f.write(riga)

    log(f"AVVIO monitor — intervallo {INTERVALLO_SECONDI}s — moduli: {nota_moduli}")

    try:
        while True:
            stats["cicli"] += 1
            adesso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            stats["ultimo_aggiornamento"] = adesso
            nuove = 0
            for simbolo in SIMBOLI:
                esito = fetch_m1(simbolo)
                if not esito["ok"]:
                    stats["errori_fetch"][simbolo] += 1
                    log(f"FETCH FAIL {simbolo}: {esito['errore']} "
                        f"(errori totali {stats['errori_fetch'][simbolo]}) — continuo con gli altri asset")
                    continue
                try:
                    pip = pip_di(simbolo, esito["digits"])
                    serie_per_tf = {"M1": esito["bars"]}
                    for tf in TF_DA_LEGGERE:
                        serie_per_tf[tf] = aggrega(esito["bars"], TIMEFRAME[tf])
                    atr14_val = atr(esito["bars"]) or 0.0
                    valore_unita = VALORE_UNITA_EURO.get(simbolo, 100.0)

                    for tf in ("M15", "M30", "H1", "M5"):
                        serie = serie_per_tf[tf]
                        if not serie:
                            continue
                        barra = serie[-1]["t"]
                        for f in rileva(serie, tf, simbolo, moduli, nota_moduli, pip, esito["bars"]):
                            distanza = abs(f["entry"] - f["sl"])
                            if distanza <= 0:
                                continue
                            chiave = (simbolo, tf, iso(barra), f["nome"])
                            if chiave in chiavi_gia:
                                continue  # dedup: non riscrivere lo storico
                            rr = abs(f["tp"] - f["entry"]) / distanza
                            lotti = RISCHIO_EURO_IPOTETICO / (distanza * valore_unita)
                            opp = {
                                "timestamp_utc": adesso,
                                "barra_utc": iso(barra),
                                "asset": simbolo,
                                "timeframe": tf,
                                "sessione": sessione_utc(barra),
                                "nome_formazione": f["nome"],
                                "direzione": f["direzione"],
                                "in_formazione": serie[-1]["in_formazione"],
                                "livelli": f["livelli"],
                                "entry": f["entry"], "sl": f["sl"], "tp": f["tp"],
                                "rr": round(rr, 2),
                                "rischio_euro_ipotetico": RISCHIO_EURO_IPOTETICO,
                                "lotti_ipotetici": round(lotti, 6),
                                "valore_unita_euro": valore_unita,
                                "pip_size": pip,
                                "fonte_voce": "regole_proprie_monitor",
                            }
                            ck = checklist(opp, simbolo, tf, esito, serie_per_tf,
                                           esito["offset"], atr14_val)
                            # La formazione entra nella confidenza solo per la
                            # componente storica (cura c); le soglie di
                            # apertura restano quelle dell'esecutore.
                            # Un parere DXY MISURATO entra come modificatore
                            # piccolo e dichiarato (±4 punti su 100), mai come
                            # blocco: ricalibrato al massimo una volta per
                            # candela H1 chiusa, e «non disponibile» non cambia
                            # niente. Richiesta del proprietario (4 dicembre
                            # 2026): «DXY serve a valutare meglio le aperture;
                            # ma le correlazioni non sono fisse».
                            dxy = verdetto_dxy(opp)
                            stato, motivo, conf = stato_finale(ck, rr, f["nome"], opp, dxy)
                            opp["checklist"] = ck
                            opp["stato"] = stato
                            opp["motivo"] = motivo
                            opp["confidenza"] = conf
                            opp["provenienza"] = {
                                "dati": esito["modo"],
                                "url": esito["url"],
                                "utc_offset_seconds_applied": esito["offset"],
                                "digits": esito["digits"],
                                "candele_m1_ricevute": esito["ricevute"],
                                "candele_m1_scartate": esito["scartate"],
                                "candele_m1_valide": len(esito["bars"]),
                                "formazione_via": f["via"],
                                "moduli": nota_moduli,
                                "dettaglio": f["nota"],
                            }
                            opp["didascalia_grafico"] = didascalia(opp)
                            storico.append(opp)
                            chiavi_gia.add(chiave)
                            nuove += 1
                    try:
                        nuove_ict = opportunita_da_analista_ict(simbolo, chiavi_gia, time.time())
                    except Exception as exc:
                        nuove_ict = []
                        log(f"ANALISTA ICT FAIL {simbolo}: {type(exc).__name__}: {exc} — continuo")
                    for voce_ict in nuove_ict:
                        # Stesso modificatore DXY delle candidate del monitor,
                        # una volta per voce: la confidenza di queste voci la
                        # calcola il ponte, qui si aggiunge solo il parere
                        # misurato. Stato e motivo non si toccano.
                        storico.append(voce_con_dxy(voce_ict))
                        nuove += 1
                except Exception as exc:
                    log(f"ANALISI FAIL {simbolo}: {type(exc).__name__}: {exc} — continuo")

            # RICHIESTO dal proprietario (2 dicembre 2026, notte): i segnali scaduti si
            # archiviano fuori dalla memoria calda invece di restare qui per sempre in attesa
            # del tetto di 500 — nessun loop live può più usarli per aprire un ordine.
            adesso_dt = dt.datetime.now(dt.timezone.utc)
            storico[:], scadute = separa_scadute(storico, adesso_dt)
            if scadute:
                archivia_scadute(scadute, adesso_dt)
                chiavi_gia = {chiave_di(x) for x in storico}
                log(f"CICLO {stats['cicli']} — archiviate {len(scadute)} voci scadute "
                    f"(oltre {SCADENZA_MINUTI:.0f} minuti) in {P_ARCHIVIO}")

            # Tetto: si conservano le 500 piu' recenti, senza riscrivere le esistenti.
            if len(storico) > MAX_OPPORTUNITA:
                storico[:] = storico[-MAX_OPPORTUNITA:]
                chiavi_gia = {chiave_di(x) for x in storico}

            scrivi_json(P_JSON, storico)
            segnali_sala = [{
                "timestamp_utc": x["timestamp_utc"],
                "asset": x["asset"],
                "direzione": "long" if x["direzione"] == 1 else "short",
                "entry": x["entry"], "sl": x["sl"], "tp": x["tp"],
                "motivazione": (f"{x['nome_formazione']} su {x['timeframe']}, "
                                f"{x['sessione']}, RR {x['rr']:.2f}. {x['motivo']}"),
                "confidenza": x["confidenza"]["punteggio"],
                "confidenza_etichetta": x["confidenza"]["etichetta"],
                "stato": x["stato"],
                "timeframe": x["timeframe"],
                "formazione": x["nome_formazione"],
            } for x in storico]
            scrivi_json(P_SALE, segnali_sala)
            scrivi_atomico(P_MD, genera_md(storico, stats))
            stats["opportunita_totali"] = len(storico)
            stats["nuove_ciclo"] = nuove
            errori = ", ".join(f"{k}:{v}" for k, v in stats["errori_fetch"].items())
            log(f"CICLO {stats['cicli']} — ultimo aggiornamento {adesso} — "
                f"nuove {nuove} — totali {len(storico)} — errori fetch [{errori}]")
            time.sleep(INTERVALLO_SECONDI)
    except KeyboardInterrupt:
        log("FERMO richiesto (KeyboardInterrupt)")
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
