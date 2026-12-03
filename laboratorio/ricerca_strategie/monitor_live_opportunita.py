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


def sessione_utc(ts: int) -> str:
    """Fasce UTC della checklist: Sydney 22-07, Tokyo 00-09, Londra 08-17, NY 13-22."""
    ora = dt.datetime.fromtimestamp(int(ts), dt.timezone.utc).hour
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
    if len(serie) < periodo + 1:
        return None
    valori = []
    for a, b in zip(serie[-periodo - 1:-1], serie[-periodo:]):
        valori.append(max(b["h"] - b["l"], abs(b["h"] - a["c"]), abs(b["l"] - a["c"])))
    media = sum(valori) / len(valori)
    return media if media > 0 else None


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
    """22 controlli della CHECKLIST-INGRESSO.md, con esito e nota."""
    ck: dict[str, dict] = {}

    def metti(chiave: str, esito: str, nota: str) -> None:
        ck[chiave] = {"esito": esito, "nota": nota}

    offset_ok = isinstance(offset, (int, float)) and -43200 <= offset <= 50400
    barre_m1 = esito_fetch["bars"]
    treni = all(a["t"] < b["t"] for a, b in zip(barre_m1, barre_m1[1:]))
    A = atr14_val

    metti("passo_01", "ok" if offset_ok else "fallito",
          f"GET /history, utc_offset_seconds_applied={offset!r}; timestamp UTC crescenti={treni}; "
          "nessuna candela inventata nei buchi")
    metti("passo_02", "attenzione" if opp["in_formazione"] else "ok",
          "barra in formazione (live): prezzo provvisorio" if opp["in_formazione"]
          else "barra chiusa")
    metti("passo_03", "ok" if "UTC" in opp["sessione"] else "attenzione",
          f"sessione {opp['sessione']}; DST non ricalcolato a mano, orario UTC esplicito del ponte")
    metti("passo_04", "ok", "livello costruito su barre precedenti la barra di segnale; nessun look-ahead")
    metti("passo_05", "ok" if A > 0 else "attenzione", f"ATR14={A:.6g} su M1")
    metti("passo_06", "ok", f"trigger unico {opp['nome_formazione']}, direzione {opp['direzione']:+d}")
    metti("passo_07", "attenzione",
          "costi 1 pip + 1,50 EUR/lotto dichiarati nel modello; nessun fill reale, nessun ordine inviato")
    metti("passo_08", "ok", f"stop {opp['sl']:.6g} dal lato corretto per direzione {opp['direzione']:+d}")
    rr = opp["rr"]
    metti("passo_09", "ok" if rr >= 1.5 else ("attenzione" if rr >= 1.0 else "fallito"),
          f"RR={rr:.2f}; target {opp['tp']:.6g}")
    metti("passo_10", "ok" if opp["lotti_ipotetici"] > 0 else "fallito",
          f"rischio ipotetico {RISCHIO_EURO_IPOTETICO:.0f} EUR; lotti {opp['lotti_ipotetici']:.4f}; "
          f"{VALORE_UNITA_EURO[simbolo]:.0f} EUR per 1,00 di prezzo")
    metti("passo_11", "non_verificabile", "nessun accesso al conto: posizioni ed esposizione non leggibili")
    metti("passo_12", "non_verificabile", "equity e limiti 5%/10% non leggibili in sola lettura")
    metti("passo_13", "ok" if offset_ok and treni else "fallito",
          "nessuna condizione di stop rilevata sui dati del ponte; conto non consultato")
    metti("passo_14", "attenzione",
          "registrato solo in OPPORTUNITA_LIVE.json / SIGNALI_SALE_LIVE.json; Journal app non accessibile")
    metti("passo_15", "non_verificabile", "nessuna posizione reale: BE, trailing e quote non applicabili")

    # Cinque timeframe: controlli misurabili sulla finestra scaricata.
    metti("tf_M1", "ok" if len(barre_m1) >= 15 else "attenzione",
          f"{len(barre_m1)} candele M1 nella finestra")
    n5 = len(serie_per_tf.get("M5", []))
    metti("tf_M5", "ok" if n5 >= 10 else "attenzione", f"{n5} barre M5 aggregate")
    metti("tf_M15", "ok" if "Londra" in opp["sessione"] or "New York" in opp["sessione"] else "attenzione",
          f"sessione {opp['sessione']}; chiavi prev_day non disponibili sulla finestra di 5 ore")
    n30 = len(serie_per_tf.get("M30", []))
    metti("tf_M30", "ok" if n30 >= 4 else "attenzione",
          f"{n30} barre M30; profilo TPO del giorno precedente approssimato sulla finestra disponibile")
    metti("tf_H1", "ok", "aggregazione a 60 minuti veri, non M1 rietichettato")
    metti("modalita_replay", "non_applicabile", "il monitor osserva solo la barra in formazione")
    metti("modalita_live", "ok", "segnali su barra in formazione aggiornata a ogni M1; nessun ordine inviato")
    return ck


def stato_finale(ck: dict, rr: float) -> tuple[str, str, dict]:
    falls = [k for k, v in ck.items() if v["esito"] == "fallito"]
    atten = [k for k, v in ck.items() if v["esito"] == "attenzione"]
    ok = [k for k, v in ck.items() if v["esito"] == "ok"]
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
    punteggio = max(5, min(95, 50 + 8 * len(ok) - 12 * len(falls) - 3 * len(atten)))
    etichetta = "alta" if punteggio >= 75 else ("media" if punteggio >= 50 else "bassa")
    return stato, motivo, {"punteggio": punteggio, "etichetta": etichetta,
                           "ok": len(ok), "attenzione": len(atten), "falliti": len(falls)}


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
            f"({opp['confidenza']['punteggio']}/100)",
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
                            stato, motivo, conf = stato_finale(ck, rr)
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
                        storico.append(voce_ict)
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
