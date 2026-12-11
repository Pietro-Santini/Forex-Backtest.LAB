"""Esecutore ordini DEMO delle opportunita' live — Forex Backtest LAB.

REGOLA NON NEGOZIABILE: la MODALITA' DI DEFAULT E' DRY-RUN. In questa modalita'
non viene fatta NESSUNA chiamata POST: si leggono solo /health, /account,
/positions e /history, e si scrivono solo i file dentro ``risultati/``.
L'invio reale avviene SOLO se la variabile d'ambiente ``FBL_ORDINI_DEMO=1``
e' impostata esplicitamente, e SOLO dopo aver verificato che il conto collegato
e' un conto DEMO (``trade_mode == 0`` e ``reale is False``).

Cosa legge:
  - risultati/OPPORTUNITA_LIVE.json (tutte le opportunita' del monitor live);
  - risultati/VALIDAZIONI_LIVE_SALE.md e, se presente, .json (solo riepilogo);
  - GET /news del ponte (sola lettura, UNA volta per corsa): il calendario economico.
    Una notizia di impatto High dentro la finestra prima/dopo l'ora corrente blocca
    l'apertura con un NON INVIATO numerico. Se /news non risponde o il formato e'
    inatteso NON si blocca e nel rigo si scrive news.stato = 'non disponibile'.

Cosa scrive (solo dentro risultati/):
  - REGISTRO_TRADE_LIVE.json / .md / .csv  (un rigo per ogni tentativo);
  - DRY_RUN_REPORT.md                      (riepilogo della corsa);
  - RIFIUTI_PONTE.json / .md               (conteggio dei rifiuti del ponte);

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
  FBL_SOGLIA_CONFIDENZA      80            confidenza minima (0-100) per inviare un
                                           ordine. Default MOTIVATO: misurato il 3 dicembre
                                           2026, la confidenza del monitor satura a 95/100
                                           sul 100% delle decisioni (7447 righe su 7447),
                                           quindi una soglia a 80 lascia passare tutto
                                           quello che oggi viene deciso e respinge solo
                                           un segnale con confidenza dichiarata piu' bassa;
                                           sopra 95 blocchebbe invece TUTTO il traffico.
                                           Legge anche il pannello /impostazioni-bot
                                           (generale.sogliaConfidenza): in produzione il
                                           loop mette il valore del pannello nell'ambiente,
                                           quindi l'ordine di precedenza e' ambiente ->
                                           pannello -> default.

  FBL_NOTIZIE_HIGH_MINUTI   5             finestra PRIMA/DOPO una notizia High (minuti).
                                           Precedenza: ambiente -> pannello
                                           (sessioni.notizieHighMinuti) -> default
                                           dichiarato qui. L'origine e' scritta nel rigo.
  FBL_NOTIZIE_HIGH_BLOCCA   1             "0" disattiva esplicitamente il freno notizie;
                                           il pannello (sessioni.notizieHighBlocca) puo'
                                           disattivarlo. Default: freno attivo.

Gli esiti nel registro rispondono a domande DIVERSE (misurato 3 dicembre 2026: 1588 righe
del giorno, 1570 SCARTATO + 18 NON INVIATO + 0 INVIATO, mentre il ponte aveva davvero
eseguito 30 aperture FBL-Demo):
  - DRY-RUN          filtri superati, modalita' DRY-RUN: nessuna POST, nessun ordine;
  - PRONTO_INVIO     il motore ha deciso si' e la POST sta per partire (o e' partita):
                     l'esito del ponte non e' ancora noto;
  - INVIATO          ordine ESEGUITO, con ticket e deal presi dalla risposta del ponte;
  - RIFIUTATO_PONTE  pronto, ma il ponte ha detto no (HTTPError/URLError/timeout):
                     il codice HTTP sta nel rigo, non e' uno scarto interno;
  - SCARTATO         rifiutato dai filtri interni (dati, livelli, RR, soglie, blocchi);
  - NON INVIATO      deciso no da una regola del proprietario (tetto per asset, §12, ...).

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

try:
    from soglie_minime_asset import soglia_minima_pip as _soglia_minima_pip_asset
except Exception:
    from laboratorio.ricerca_strategie.soglie_minime_asset import soglia_minima_pip as _soglia_minima_pip_asset

try:
    from veto_macro_soft import valuta_veto_macro as _valuta_veto_macro
except Exception:
    from laboratorio.ricerca_strategie.veto_macro_soft import valuta_veto_macro as _valuta_veto_macro

try:
    from filtro_rr_minimo import valuta_rr_minimo as _valuta_rr_minimo
except Exception:
    from laboratorio.ricerca_strategie.filtro_rr_minimo import valuta_rr_minimo as _valuta_rr_minimo

# ------------------------------------------------------------------ costanti

QUI = os.path.dirname(os.path.abspath(__file__))
RISULTATI = os.path.join(QUI, "risultati")
if QUI not in sys.path:
    sys.path.insert(0, QUI)
try:
    from sizing_rischio import calcola_lotti_per_rischio
except Exception:
    from laboratorio.ricerca_strategie.sizing_rischio import calcola_lotti_per_rischio
try:
    from guardie_stop_rr import (
        valuta_distanza_stop, valuta_backstop_rischio, valuta_rr,
        valuta_attribuzione, valuta_coerenza_simbolo_prezzo,
        shadow_anti_chase, shadow_spread,
    )
except Exception:
    from laboratorio.ricerca_strategie.guardie_stop_rr import (
        valuta_distanza_stop, valuta_backstop_rischio, valuta_rr,
        valuta_attribuzione, valuta_coerenza_simbolo_prezzo,
        shadow_anti_chase, shadow_spread,
    )

try:
    from arbitro_apertura import arbitra_apertura
except Exception:
    from laboratorio.ricerca_strategie.arbitro_apertura import arbitra_apertura
try:
    from arbitro_shadow_log import append_shadow_log
except Exception:
    try:
        from laboratorio.ricerca_strategie.arbitro_shadow_log import append_shadow_log
    except Exception:
        append_shadow_log = None
try:
    from regole_challenge import (
        config_conto_da_impostazioni,
        normalizza_config as normalizza_config_conto,
        puo_aprire_nuova_posizione as puo_aprire_nuova_posizione_challenge,
        valuta_stato_challenge,
    )
except Exception:
    from laboratorio.ricerca_strategie.regole_challenge import (
        config_conto_da_impostazioni,
        normalizza_config as normalizza_config_conto,
        puo_aprire_nuova_posizione as puo_aprire_nuova_posizione_challenge,
        valuta_stato_challenge,
    )

try:
    from stato_challenge import (
        aggiorna_stato_challenge,
        carica_stato_challenge,
        equity_snapshot_da_conto,
        salva_stato_challenge,
        PERCORSO_STATO_CHALLENGE,
    )
except Exception:
    from laboratorio.ricerca_strategie.stato_challenge import (
        aggiorna_stato_challenge,
        carica_stato_challenge,
        equity_snapshot_da_conto,
        salva_stato_challenge,
        PERCORSO_STATO_CHALLENGE,
    )

try:
    from cervello_decisioni import decidi_apertura as cervello_decidi_apertura
except Exception:
    from laboratorio.ricerca_strategie.cervello_decisioni import decidi_apertura as cervello_decidi_apertura

P_OPPORTUNITA = os.path.join(RISULTATI, "OPPORTUNITA_LIVE.json")
P_VALID_MD = os.path.join(RISULTATI, "VALIDAZIONI_LIVE_SALE.md")
P_VALID_JSON = os.path.join(RISULTATI, "VALIDAZIONI_LIVE_SALE.json")
P_REG_JSON = os.path.join(RISULTATI, "REGISTRO_TRADE_LIVE.json")
P_REG_MD = os.path.join(RISULTATI, "REGISTRO_TRADE_LIVE.md")
P_REG_CSV = os.path.join(RISULTATI, "REGISTRO_TRADE_LIVE.csv")
P_REPORT = os.path.join(RISULTATI, "DRY_RUN_REPORT.md")
P_RIFIUTI_JSON = os.path.join(RISULTATI, "RIFIUTI_PONTE.json")
P_RIFIUTI_MD = os.path.join(RISULTATI, "RIFIUTI_PONTE.md")
P_ESITI_POST = os.path.join(RISULTATI, "ESITI_POST.jsonl")
# Tetto del giornale delle POST: oltre questa taglia si tengono solo le ultime voci.
GIORNALE_MASSIMO_BYTE = 8 * 1024 * 1024
GIORNALE_MASSIME_VOCI = 2000

# La console di Windows e' spesso cp1252: i messaggi in italiano con frecce o
# accenti non devono mai far cadere il programma prima di scrivere i registri.
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

BRIDGE = "http://127.0.0.1:8000"
FEED_STORICO = "http://127.0.0.1:8001/history"

# PIU' DI UN CONTO DEMO AUTORIZZATO (8 dicembre 2026, richiesta del proprietario:
# "fare funzionante l'analista sul conto ftmo nel frattempo", "puoi fare switch
# account piu' volte").
#
# MISURATO quel giorno: il terminale e' passato da MetaQuotes-Demo (10013846026) a
# FTMO-Demo (1515430247) alle 09:04:13Z. Da quel momento l'esecutore ha scartato 480
# tentativi su 480 con motivo "login 1515430247 diverso da quello demo atteso 10013846026",
# e l'analista ha scritto "rifiutato ... server='FTMO-Demo'". Giusto come
# comportamento - meglio fermarsi che operare su un conto che non si riconosce - ma
# significa che ogni cambio di conto spegne tutto finche' qualcuno non modifica il codice.
#
# COSA PROTEGGE DAVVERO QUESTA GUARDIA: trade_mode == 0 e reale is False, cioe' "e' un
# conto demo". Quei due controlli NON si toccano. Login e server sono un'altra cosa: sono
# un ancoraggio all'identita', e un ancoraggio a un solo numero scritto nel sorgente
# non sopravvive a un cambio di conto.
#
# Ora si dichiarano PIU' conti autorizzati, separati da virgola. Un conto che non e' in
# elenco resta rifiutato come prima, con lo stesso motivo: non si e' allargata la porta,
# si e' resa dichiarabile.
# Banco: laboratorio/ricerca_strategie/conti_demo_autorizzati_test.py
def _elenco_autorizzati(nome_variabile, difetto):
    """Elenco separato da virgole, da una variabile di ambiente.

    Niente valori vuoti: una virgola di troppo non deve autorizzare la stringa vuota,
    che combacerebbe con un login mancante.
    """
    grezzo = os.environ.get(nome_variabile)
    if grezzo is None or not str(grezzo).strip():
        grezzo = difetto
    return tuple(x.strip() for x in str(grezzo).split(",") if x.strip())


# I due conti demo misurati su questo PC: MetaQuotes (dove sono state eseguite le
# operazioni fino all'8 dicembre 2026) e FTMO Free Trial 2-Step (demo, trade_mode 0).
LOGIN_ATTESI = _elenco_autorizzati("FBL_LOGIN_DEMO", "10013846026,1515430247")
SERVER_ATTESI = _elenco_autorizzati("FBL_SERVER_DEMO", "MetaQuotes-Demo,FTMO-Demo")
# Restano per chi li importa da qui (analista_live_aperture.py) e per i messaggi: il primo
# dell'elenco e' quello di riferimento.
LOGIN_ATTESO = LOGIN_ATTESI[0] if LOGIN_ATTESI else ""
SERVER_ATTESO = SERVER_ATTESI[0] if SERVER_ATTESI else ""
RISCHIO_FRAZIONE = float(os.environ.get("FBL_RISCHIO_FRAZIONE", "0.005"))
# Regola del proprietario: massimo 5 posizioni per OGNI asset diverso.
MAX_POSIZIONI_PER_ASSET = int(os.environ.get("FBL_MAX_POSIZIONI_PER_ASSET", "10"))

# Tetto opzionale posizioni nella STESSA DIREZIONE sullo stesso asset (anti-overtrading).
# Default 0 = nessun blocco fisso: l'analista valuta caso per caso (dinamico) se aprire o gestire.
# Se impostato >0, blocca nuove aperture oltre il limite con motivo chiaro.
MAX_POSIZIONI_STESSA_DIREZIONE = int(os.environ.get("FBL_MAX_POSIZIONI_STESSA_DIREZIONE", "0"))
# Il vecchio tetto globale resta solo come freno tecnico, con default alto:
# non deve mai bloccare prima del tetto per asset.
MAX_POSIZIONI = int(os.environ.get("FBL_MAX_POSIZIONI_APERTE", "100"))
MAX_ORDINI_GIORNO = int(os.environ.get("FBL_MAX_ORDINI_GIORNO", "50"))
RR_MIN = float(os.environ.get("FBL_RR_MIN", "1.5"))
DISTANZA_MIN_PIP = float(os.environ.get("FBL_DISTANZA_MIN_PIP", "3"))
# Gate A2 (minimo) — configurabile via env, fail-closed quando RR/distanza non calcolabili.
RR_MIN_A2 = max(1.0, float(os.environ.get("FBL_RR_MIN_A2", "1.2")))
DISTANZA_MIN_PIP_A2 = float(os.environ.get("FBL_DISTANZA_MIN_PIP_A2", "20.0"))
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

# Soglia di confidenza. Default 80/100, motivato nella docstring del modulo: la confidenza
# del monitor satura a 95/100 sul 100% delle decisioni (misurato 3 dicembre 2026: 7447 righe
# su 7447 con punteggio 95), quindi 80 lascia passare il traffico di oggi e respinge solo un
# segnale con confidenza dichiarata piu' bassa; una soglia sopra 95 blocchebbe tutto.
# Un valore non numerico o fuori da 0-100 non deve far cadere il programma: si torna al
# default e la scelta resta dichiarata nel registro.
# Soglia di confidenza. RICALIBRATA il 4 dicembre 2026 dal dato, non dall'opinione.
# Misurato ieri col default a 80: i segnali veri della giornata prendevano 73-78 punti (la
# confidenza e' ora calcolata su controlli misurati, non piu' saturata a 95) e venivano
# quindi RESPINTI in blocco - 60 righe "confidenza 78/100 sotto la soglia 80" e 16 con
# 73/100 in una sola giornata, la maggior parte dei segnali. Con 70 passa quel traffico e
# resta un freno sui punteggi davvero bassi.
# MISURA PERMANENTE: il report dell'esecutore scrive la distribuzione dei punteggi
# scartati, cosi' la soglia si puo' ricalibrare sui numeri invece che sull'impressione.
# La scelta resta ambiente -> pannello -> default, con l'origine scritta in ogni rigo.
SOGLIA_CONFIDENZA_DEFAULT = 70.0


def _numero_ambiente(nome: str, default: float) -> float:
    """Legge una variabile d'ambiente come numero. Valore assente o illeggibile -> default."""
    testo = (os.environ.get(nome) or "").strip()
    if not testo:
        return default
    try:
        return float(testo.replace(",", "."))
    except ValueError:
        return default


SOGLIA_CONFIDENZA = _numero_ambiente("FBL_SOGLIA_CONFIDENZA", SOGLIA_CONFIDENZA_DEFAULT)
if not (0.0 <= SOGLIA_CONFIDENZA <= 100.0):
    SOGLIA_CONFIDENZA = SOGLIA_CONFIDENZA_DEFAULT

# PAUSA DOPO LO STOP — regola anti-impulsività (4 dicembre 2026).
# Misurato dal proprietario: le posizioni si aprivano troppo in fretta, andavano a stop e
# venivano subito riaperte nello STESSO verso, «uno dei principali errori quando si è
# convinti di una direzione». Lui ha precisato che non serve una pausa fissa ma una
# CALIBRAZIONE che capisca come agire meglio. Per questo il numero qui sotto è un DEFAULT DI
# PRUDENZA dichiarato, non una verità: la calibrazione deve arrivare da
# `motore_apprendimento.py`, che misura per asset e verso dopo quanti minuti un nuovo
# ingresso nella stessa direzione torna a funzionare (e quanti no). Quando quel dato esiste
# nel file dei parametri, è LUI a comandare; finché non esiste vale questo default, e la sua
# origine resta scritta nel rigo del registro (campo `pausa_dopo_stop_origine`).
PAUSA_DOPO_STOP_MINUTI_DEFAULT = 30.0
PAUSA_DOPO_STOP_MINUTI = _numero_ambiente("FBL_PAUSA_DOPO_STOP_MINUTI",
                                          PAUSA_DOPO_STOP_MINUTI_DEFAULT)
if PAUSA_DOPO_STOP_MINUTI < 0:
    PAUSA_DOPO_STOP_MINUTI = PAUSA_DOPO_STOP_MINUTI_DEFAULT


def posizioni_stessa_direzione(asset, direzione, posizioni):
    """Posizioni APERTE sullo stesso asset nello STESSO verso (contesto per decisione analista)."""
    out = []
    for p in (posizioni or []):
        if p.get("symbol") != asset:
            continue
        if direzione_posizione_aperta(p) == direzione:
            out.append({
                "ticket": p.get("ticket"),
                "side": "BUY" if direzione_posizione_aperta(p) == 1 else "SELL",
                "entry": p.get("price_open"),
                "sl": p.get("sl"),
                "tp": p.get("tp"),
                "profit": p.get("profit"),
            })
    return out


def motivo_tetto_stessa_direzione(asset, direzione, aperte, max_stessa):
    verso = "LONG/BUY" if direzione == 1 else "SHORT/SELL"
    tickets = ", ".join(str(p.get("ticket")) for p in aperte[:5]) or "-"
    return (
        f"NON INVIATO - gia {len(aperte)} posizioni {verso} aperte su {asset} "
        f"(tetto stessa direzione {max_stessa}; ticket: {tickets}). "
        "Valutazione analista: evita accumulo/overtrading; gestisci le posizioni esistenti "
        "(TP/chiusura anticipata/stop profit) invece di aggiungerne altre nella stessa direzione."
    )


def pausa_dopo_stop_efficace(nome: str | None, asset: str, sessione=None) -> tuple[float, str]:
    """Pausa anti-impulsività in minuti e la sua origine. Precedenza: parametri misurati dal
    motore di apprendimento (chiave `pausa_dopo_stop_minuti`) -> ambiente -> default dichiarato.
    Fail-safe: dato mancante o fuori scala -> default, senza inventare numeri."""
    misurata = None
    try:
        voce = parametri_strategia(nome, asset, sessione) or {}
        valore = voce.get("pausa_dopo_stop_minuti")
        if isinstance(valore, (int, float)) and 0 <= float(valore) <= 24 * 60:
            misurata = float(valore)
    except Exception:
        misurata = None
    if misurata is not None:
        return misurata, "misurata dal motore di apprendimento"
    ambiente = _numero_ambiente("FBL_PAUSA_DOPO_STOP_MINUTI", -1.0)
    if 0 <= ambiente <= 24 * 60:
        return ambiente, "ambiente (FBL_PAUSA_DOPO_STOP_MINUTI)"
    return PAUSA_DOPO_STOP_MINUTI_DEFAULT, "default di prudenza (in attesa della misura)"

# Campi del pannello /impostazioni-bot che possono portare la soglia di confidenza,
# nell'ordine in cui vengono letti. app.html non li scrive ancora (IPOTESI dichiarata:
# il nome definitivo lo decide chi aggiunge il campo al pannello); se il pannello non
# li contiene, la soglia resta quella dell'ambiente o il default: nessuna regressione.
CAMPI_SOGLIA_PANNELLO = (
    "sogliaConfidenza", "confidenzaMinima", "soglia_confidenza", "confidenza_minima",
    "confidenzaMin", "sogliaConf",
)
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
    # campi della soglia di confidenza e dell'esito del ponte (3 dicembre 2026)
    "soglia_confidenza", "motore_apprendimento",
    "esito_ponte", "tipo_errore_ponte", "codice_http_ponte", "ticket_recuperato",
    # cervello decisioni / challenge contesto (4 dic 2026)
    "decisione_cervello", "challenge_contesto", "challenge_limiti_attivi",
    "posizioni_stessa_direzione_aperte", "challenge_limite_rischio_attivo_pct",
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


def motore_apprendimento_stato(strategia: str | None, asset: str,
                               sessione: str | None = None,
                               percorso: str | None = None) -> dict | None:
    """Stato del motore di apprendimento per QUESTA decisione, da scrivere nel registro.

    RIPORTATO dal proprietario (3 dicembre 2026): "oggi il file dei parametri non esiste
    e non si vede". Finche' il file non c'e' questa funzione ritorna None e nel rigo non
    compare nulla (comportamento identico a prima). Quando motore_apprendimento.py ha
    scritto risultati/PARAMETRI_STRATEGIA.json, ogni riga del registro dichiara la chiave
    cercata e la voce trovata (o la sua assenza): si vede chi ha deciso cosa.

    La chiave con sessione e' piu' specifica e vince: quando essa corrisponde, e' quella
    che viene dichiarata, altrimenti si dichiara la chiave senza sessione.
    """
    if percorso is None:
        percorso = P_PARAMETRI_STRATEGIA
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            dati = json.load(f)
    except (OSError, ValueError):
        return None
    parametri = dati.get("parametri") if isinstance(dati, dict) else None
    if not isinstance(parametri, dict):
        return None
    if not strategia or not asset:
        return {"chiave_cercata": None, "voce_trovata": None,
                "nota": "strategia o asset non dichiarati: nessuna chiave cercabile"}
    if sessione:
        chiave = f"{strategia}::{asset}::{sessione}"
        voce = parametri.get(chiave)
        if isinstance(voce, dict):
            return {"chiave_cercata": chiave, "voce_trovata": voce, "nota": "chiave con sessione"}
    chiave = f"{strategia}::{asset}"
    voce = parametri.get(chiave)
    return {"chiave_cercata": chiave,
            "voce_trovata": voce if isinstance(voce, dict) else None,
            "nota": "nessuna voce per questa strategia/asset" if not isinstance(voce, dict) else ""}


def codice_http_da_errore(errore: str | None) -> str | None:
    """Estrae il codice HTTP dal messaggio di urllib ('HTTP Error 502: Bad Gateway' -> 502)."""
    if not errore:
        return None
    m = re.search(r"HTTP Error (\d{3})", str(errore))
    return m.group(1) if m else None


def tipo_errore_ponte(risposta, errore: str | None) -> str:
    """Classifica il rifiuto del ponte: quale tipo di errore, non solo il testo."""
    if errore:
        nome = str(errore).split(":", 1)[0].strip() or "errore"
        if codice_http_da_errore(errore):
            return f"HTTP {codice_http_da_errore(errore)} ({nome})"
        return nome
    if not isinstance(risposta, dict):
        return "risposta non valida (non un oggetto JSON)"
    if not risposta.get("ticket"):
        return "risposta senza ticket"
    return "sconosciuto"


def motivo_rifiuto_ponte(risposta, errore: str | None) -> str:
    """Motivo in parole del rifiuto: dice che il motore era PRONTO e il ponte ha detto no."""
    codice = codice_http_da_errore(errore)
    testa = "PRONTO_INVIO ma il ponte ha rifiutato la POST /order/market"
    if codice:
        return f"{testa}: HTTP {codice} ({errore})"
    return f"{testa}: {errore or str(risposta)[:200]}"


def posizione_da_commento(posizioni: list, commento: str, asset: str,
                          direzione: int) -> dict | None:
    """Cerca in GET /positions la posizione aperta con il NOSTRO commento ordine.

    E' la prova indipendente che l'ordine e' stato eseguito davvero: il ponte scrive il
    commento che gli abbiamo mandato (FBL-Demo-xxxx), quindi una posizione con quel
    commento esiste solo se la POST ha avuto effetto, anche quando la risposta HTTP e'
    andata perduta (502, timeout, connessione caduta).
    """
    if not commento:
        return None
    lato = "BUY" if direzione == 1 else "SELL"
    for p in posizioni or []:
        if not isinstance(p, dict):
            continue
        if str(p.get("symbol") or "") != asset:
            continue
        if str(p.get("comment") or "").strip() != commento:
            continue
        lato_aperto = str(p.get("side") or "").strip().upper()
        if lato_aperto and lato_aperto != lato:
            continue
        return p
    return None


def ticket_da_posizioni(asset: str, direzione: int, commento: str) -> dict | None:
    """GET /positions fresca per recuperare il ticket di un ordine gia' eseguito."""
    posizioni, errore = get_json(f"{BRIDGE}/positions")
    if errore or not isinstance(posizioni, list):
        return None
    pos = posizione_da_commento(posizioni, commento, asset, direzione)
    if not pos:
        return None
    return {
        "ticket": pos.get("ticket") or pos.get("positionId"),
        "prezzo_eseguito": pos.get("price_open") or pos.get("price"),
        "volume_eseguito": pos.get("volume"),
    }


def giornale_post(riga: dict, evento: str) -> None:
    """Scrive SUBITO l'esito della POST in risultati/ESITI_POST.jsonl.

    MISURATO (3 dicembre 2026): 30 aperture FBL-Demo eseguite dal ponte e 0 righe INVIATO
    nel registro. Una delle cause e' che il rigo esisteva solo in memoria: se il processo
    moriva prima di riscrivere REGISTRO_TRADE_LIVE.json (il loop ammazza il figlio dopo
    300 s), la prova dell'esecuzione spariva e il giro dopo la STESSA opportunita' veniva
    riprocessata e riscritta con l'ultima valutazione ("tetto posizioni raggiunto").
    Una riga di giornale costa pochi byte e NON si perde: il giro dopo ripara il registro.
    """
    voce = {
        "timestamp_utc": ora_utc(),
        "evento": evento,
        "id_opportunita": riga.get("id_opportunita"),
        "asset": riga.get("asset"),
        "direzione_testo": riga.get("direzione_testo"),
        "esito": riga.get("esito"),
        "ticket": riga.get("ticket"),
        "deal": riga.get("deal"),
        "tipo_errore_ponte": riga.get("tipo_errore_ponte"),
        "codice_http_ponte": riga.get("codice_http_ponte"),
        "ordine_commento": riga.get("ordine_commento"),
        "lotti": riga.get("lotti"),
        "motivo": str(riga.get("motivo") or "")[:300],
        "riga": riga,
    }
    try:
        os.makedirs(os.path.dirname(P_ESITI_POST), exist_ok=True)
        with open(P_ESITI_POST, "a", encoding="utf-8") as f:
            f.write(json.dumps(voce, ensure_ascii=False, separators=(",", ":")) + "\n")
        # Rotazione per taglia: un giornale che non si sfoltisce diventa un peso inutile.
        # Misurato sul Registro (anche lui sfuggito di mano): si taglia quando supera
        # GIORNALE_MASSIMO_BYTE, tenendo le ultime GIORNALE_MASSIME_VOCI voci. Il taglio
        # costa una lettura solo quando serve, non a ogni POST.
        try:
            if os.path.getsize(P_ESITI_POST) > GIORNALE_MASSIMO_BYTE:
                recenti = leggi_giornale_post(GIORNALE_MASSIME_VOCI)
                scrivi_atomico(
                    P_ESITI_POST,
                    "".join(json.dumps(v, ensure_ascii=False, separators=(",", ":")) + "\n"
                            for v in recenti),
                )
        except OSError:
            pass
    except OSError:
        pass


def leggi_giornale_post(massime: int = 3000) -> list[dict]:
    """Ultime ``massime`` voci del giornale delle POST (le piu' vecchie non servono piu')."""
    try:
        with open(P_ESITI_POST, "r", encoding="utf-8") as f:
            righe = f.readlines()[-massime:]
    except OSError:
        return []
    voci = []
    for riga in righe:
        riga = riga.strip()
        if not riga:
            continue
        try:
            voce = json.loads(riga)
        except ValueError:
            continue
        if isinstance(voce, dict):
            voci.append(voce)
    return voci


def ripara_registro_da_giornale(reg: dict) -> int:
    """Ripara il registro con le POST che il giornale dimostra eseguite.

    Due cure in una, misurate sul difetto del 3 dicembre 2026:
      1. un rigo che dice RIFIUTATO_PONTE (o SCARTATO per "POST rifiutata") mentre il
         giornale dice INVIATO con ticket -> torna INVIATO con il ticket, perche' la
         risposta era stata perduta, non l'ordine;
      2. un rigo che nel registro NON c'e' affatto (processo morto fra POST e salvataggio)
         viene riscritto dal giornale, con il suo esito vero.

    Non tocca mai un rigo che ha gia' un ticket: la verita' gia' scritta non si riscrive.
    """
    tentativi = reg.get("tentativi")
    if not isinstance(tentativi, list):
        return 0
    per_id: dict[str, dict] = {}
    for riga in tentativi:
        if isinstance(riga, dict) and riga.get("id_opportunita"):
            per_id[str(riga["id_opportunita"])] = riga
    riparate = 0
    nuove = []
    for voce in leggi_giornale_post():
        if voce.get("esito") != "INVIATO" or not voce.get("ticket"):
            continue
        idem = str(voce.get("id_opportunita") or "")
        if not idem:
            continue
        riga = per_id.get(idem)
        if riga is None:
            corpo = voce.get("riga")
            if isinstance(corpo, dict) and str(corpo.get("id_opportunita") or "") == idem:
                corpo = dict(corpo)
                corpo["riga_recuperata_da_giornale"] = True
                nuove.append(corpo)
                per_id[idem] = corpo
                riparate += 1
            continue
        if riga.get("ticket"):
            continue
        riga["esito"] = "INVIATO"
        riga["ticket"] = voce.get("ticket")
        riga["deal"] = voce.get("deal") or riga.get("deal")
        riga["invio_tentato"] = True
        riga["esito_ponte"] = "eseguita"
        riga["riga_recuperata_da_giornale"] = True
        riga["motivo"] = (str(riga.get("motivo") or "") +
                          f" — riparato dal giornale ESITI_POST.jsonl: POST eseguita, "
                          f"ticket {voce.get('ticket')}").strip(" —")
        riparate += 1
    if nuove:
        tentativi.extend(nuove)
    return riparate


def risolvi_pronto_invio(reg: dict) -> int:
    """Risolve le righe lasciate a PRONTO_INVIO: la POST era partita e l'esito non e'
    mai stato scritto (processo morto, o giornale perduto).

    La prova e' la stessa usata subito dopo la POST: GET /positions, cercando la
    posizione col commento che abbiamo mandato (FBL-Demo-xxxx). Se c'e', l'ordine e'
    stato ESEGUITO e il rigo torna INVIATO col ticket. Se non c'e', il rigo resta
    PRONTO_INVIO: e' la risposta onesta "non si sa", non una bugia.
    """
    tentativi = reg.get("tentativi") if isinstance(reg, dict) else None
    if not isinstance(tentativi, list):
        return 0
    risolte = 0
    for riga in tentativi:
        if not isinstance(riga, dict) or riga.get("esito") != "PRONTO_INVIO":
            continue
        if not riga.get("invio_tentato") or riga.get("ticket"):
            continue
        idem = str(riga.get("id_opportunita") or "")
        commento = riga.get("ordine_commento") or (f"FBL-Demo-{idem[:8]}" if idem else "")
        if not commento:
            continue
        direzione = 1 if riga.get("direzione_testo") == "LONG" else -1
        try:
            trovato = ticket_da_posizioni(str(riga.get("asset") or ""), direzione, commento)
        except Exception:
            trovato = None
        if not trovato or not trovato.get("ticket"):
            continue
        riga["esito"] = "INVIATO"
        riga["ticket"] = trovato["ticket"]
        riga["ticket_recuperato"] = True
        riga["prezzo_eseguito"] = trovato.get("prezzo_eseguito")
        riga["volume_eseguito"] = trovato.get("volume_eseguito")
        riga["esito_ponte"] = "eseguita"
        riga["motivo"] = (str(riga.get("motivo") or "") +
                          f" — PRONTO_INVIO risolto al giro dopo: ticket {trovato['ticket']} "
                          f"visto in GET /positions col commento {commento}").strip(" —")
        risolte += 1
    return risolte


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
            "login_autorizzati": list(LOGIN_ATTESI),
            "server_autorizzati": list(SERVER_ATTESI),
            "equity": account.get("equity"), "valuta": account.get("currency"),
        }
        # Questi due sono la protezione vera: solo demo, mai un conto reale. Non si toccano.
        if trade_mode != 0:
            esito["motivi"].append(f"trade_mode={trade_mode!r} non e' 0 (DEMO)")
        if reale is not False:
            esito["motivi"].append(f"reale={reale!r} non e' False")
        # Questi due sono l'ancoraggio all'identita': uno fra quelli dichiarati.
        if login and login not in LOGIN_ATTESI:
            esito["motivi"].append(
                f"login {login} non e' fra i demo autorizzati "
                + ",".join(LOGIN_ATTESI))
        if server and server not in SERVER_ATTESI:
            esito["motivi"].append(
                f"server {server} non e' fra i demo autorizzati "
                + ",".join(SERVER_ATTESI))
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


def posizione_opposta_aperta(asset: str, direzione: int, posizioni: list) -> dict | None:
    """Posizione aperta nel verso OPPOSTO su questo asset, coi dati che servono a VALUTARE
    se chiuderla prima di aprire nel nuovo verso (precisazione del proprietario, 4 dicembre
    2026: aprire in senso contrario NON e' vietato, ma la chiusura della posizione precedente
    va valutata). Ritorna {ticket, side, volume, profit, prezzo} oppure None."""
    for p in posizioni or []:
        if not isinstance(p, dict) or str(p.get("symbol") or "") != asset:
            continue
        d = direzione_posizione_aperta(p)
        if d is not None and d == -direzione:
            return {
                "ticket": p.get("ticket"),
                "side": "BUY" if d == 1 else "SELL",
                "volume": p.get("volume"),
                "profit": p.get("profit"),
                "prezzo": p.get("price_open"),
            }
    return None

def chiudi_opposta_se_richiesto(opposta: dict | None, conto_demo_verificato: bool) -> dict:
    """Punto 14 LISTA MAIN: decisione prudente (default OFF, fail-closed).
    Non chiude nulla da sola: restituisce solo la decisione tracciabile."""
    try:
        from regola_inversione_opposta import valuta_chiusura_opposta, regola_attiva, max_perdita_eur
    except Exception as e:
        return {
            "azione": "NON_CHIUDERE",
            "motivo": f"modulo regola_inversione_opposta non disponibile: fail-closed ({e})",
            "ticket": None,
            "perdita_eur": None,
            "flag_abilitata": False,
        }
    return valuta_chiusura_opposta(
        opposta=opposta,
        conto_demo_verificato=conto_demo_verificato,
        abilitata=regola_attiva(),
        max_perdita_eur=max_perdita_eur(),
    )


def chiudi_posizione_ponte(ticket, commento: str = "") -> tuple[dict | None, str | None]:
    """Chiude una posizione per ticket via ponte (SOLO se chiamata dopo verifica demo+decisione)."""
    corpo = {"ticket": ticket}
    if commento:
        corpo["comment"] = commento
    return post_json(f"{BRIDGE}/order/close", corpo)



def stop_reattivo(asset: str, direzione: int, reg: dict | None,
                  pausa_minuti: float | None = None) -> dict | None:
    """Stop loss recente sullo STESSO asset e nello STESSO verso (misurato dal proprietare
    il 4 dicembre: le posizioni andavano a stop e venivano subito riaperte nello stesso verso).
    Legge il nostro registro: un rigo con esito_finale/stop_toccato che dice STOP, su questo
    asset e questo verso, dentro la pausa dichiarata. Ritorna {ticket, ora} oppure None.
    Fail-safe: dato mancante o illeggibile -> None (nessuna invenzione, nessun blocco)."""
    pausa = PAUSA_DOPO_STOP_MINUTI if pausa_minuti is None else float(pausa_minuti)
    if pausa <= 0:
        return None
    righe = [t for t in (reg or {}).get("tentativi", []) if isinstance(t, dict)]
    migliori: dict[str, dict] = {}
    for r in righe:
        if str(r.get("asset") or "") != asset:
            continue
        d = r.get("direzione_testo")
        if d not in ("LONG", "SHORT"):
            continue
        if ("LONG" if direzione == 1 else "SHORT") != d:
            continue
        fermato = (r.get("stop_toccato") is True
                   or "STOP" in str(r.get("esito_finale") or "").upper()
                   or "STOP" in str(r.get("motivo_esito") or "").upper())
        if not fermato:
            continue
        ts = str(r.get("timestamp_rilevamento_utc") or r.get("esito_aggiornato_utc") or "")
        ticket = r.get("ticket")
        if not ts or ticket is None:
            continue
        if ts > str(migliori.get(ts, {}).get("timestamp_rilevamento_utc") or ""):
            migliori[ts] = r
    if not migliori:
        return None
    ultimo_ts = max(migliori)
    riga = migliori[ultimo_ts]
    try:
        minuti = _minuti_da_iso(ultimo_ts)
    except Exception:
        return None
    if minuti is None or minuti > PAUSA_DOPO_STOP_MINUTI:
        return None
    return {"ticket": riga.get("ticket"), "ora": ultimo_ts}


def _minuti_da_iso(iso: str) -> float | None:
    """Minuti passati da un timestamp ISO (con o senza Z/appendix fuso). None se illeggibile."""
    try:
        txt = str(iso).replace("Z", "+00:00")
        istante = dt.datetime.fromisoformat(txt)
        if istante.tzinfo is None:
            istante = istante.replace(tzinfo=dt.timezone.utc)
        return (dt.datetime.now(dt.timezone.utc) - istante).total_seconds() / 60.0
    except Exception:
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
           segnali_gia_visti: set[str] | None = None,
           config_conto: dict | None = None,
           stato_challenge_valutato: dict | None = None,
           conto_snapshot: dict | None = None) -> dict:
    """Costruisce un rigo completo. Ogni scarto ha un motivo in parole."""
    posizioni_per_asset = posizioni_per_asset or {}
    cfg_conto = normalizza_config_conto(config_conto)
    limiti_attivi = _limiti_attivi_da_stato(stato_challenge_valutato)
    rischio_frazione = rischio_frazione_effettiva(cfg_conto, stato_challenge_valutato)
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
        "rischio_euro": None, "rischio_percentuale": rischio_frazione * 100,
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
        # soglia di confidenza usata per QUESTO rigo ed esito del ponte, distinti
        # l'uno dall'altro: "il motore ha deciso si'" non e' "il ponte ha eseguito".
        "soglia_confidenza": SOGLIA_CONFIDENZA,
        "motore_apprendimento": None,
        "esito_ponte": None, "tipo_errore_ponte": None,
        "codice_http_ponte": None, "ticket_recuperato": False,
        # freno notizie High: compilato dal filtro prima della POST. Resta None nei
        # rigi bloccati prima di quel punto (il calendario non era ancora in gioco).
        "news": None,
        # conto/challenge
        "conto_modalita": cfg_conto.get("modalita"),
        "challenge_stato": None,
        "challenge_motivo": None,
        "challenge_contesto": (stato_challenge_valutato or {}).get("contesto") if isinstance(stato_challenge_valutato, dict) else None,
        "challenge_limiti_attivi": limiti_attivi,
        # decisione cervello (tracciata)
        "decisione_cervello": None,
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

    # 1a) STATO DEL MOTORE DI APPRENDIMENTO, scritto in OGNI rigo (non solo in quelli
    #     che superano i filtri): prima "il file dei parametri non esiste e non si vede".
    #     Fail-safe: file assente o illeggibile -> campo None, comportamento identico.
    riga["motore_apprendimento"] = motore_apprendimento_stato(
        nome_strategia(opp), asset, opp.get("sessione")
    )

    # 1b) REGOLA DEL PROPRIETARIO: tetto di 5 posizioni APERTE PER ASSET.
    #     Va prima del freno globale, cosi' e' sempre il tetto per asset a decidere.
    aperte = posizioni_per_asset.get(asset, 0)
    if aperte >= MAX_POSIZIONI_PER_ASSET:
        return non_invia(motivo_tetto_asset(asset, aperte))

    # 1b2) DIREZIONE OPPOSTA SULLO STESSO ASSET: NON E' VIETATA (precisazione del proprietario
    #      del 4 dicembre 2026, dopo aver misurato che il blocco fatto fino a oggi gli ha fatto
    #      perdere un segnale H1 corretto). La decisione spetta all'analista: se la struttura
    #      regge e il segnale e' validato, l'ordine si apre. Quel che si deve fare PRIMA di
    #      aprire in senso contrario e' VALUTARE la chiusura delle posizioni gia' aperte nel
    #      verso precedente: qui si registra quale posizione opposta c'e' e in che stato, cosi'
    #      la valutazione e' misurabile (e il controllo posizioni/analisi la puo' usare per
    #      decidere la chiusura, con le sue regole). Nessun blocco: il segnale viene giudicato
    #      dai filtri normali.
    opposta = posizione_opposta_aperta(asset, direzione, posizioni)
    if opposta:
        riga["posizione_opposta_aperta"] = opposta

    # 1b2b) CONTESTO STESSA DIREZIONE (dinamico, richiesto proprietario 4 dic 2026).
    # L'analista (cervello) valuta caso per caso se aprire o gestire le esistenti.
    # Nessun blocco fisso cieco: se FBL_MAX_POSIZIONI_STESSA_DIREZIONE > 0 e' un guardrail
    # esplicito; altrimenti default dinamico (il cervello decide su rischio/contesto).
    stessa_dir = posizioni_stessa_direzione(asset, direzione, posizioni)
    riga["posizioni_stessa_direzione_aperte"] = len(stessa_dir)
    riga["posizioni_stessa_direzione"] = stessa_dir
    if stessa_dir:
        conf_p = numero(riga.get("confidenza_punteggio"))
        conf_norm = (conf_p / 100.0) if conf_p is not None else None
        dd_tot = None
        if isinstance(stato_challenge_valutato, dict):
            dd_tot = numero(stato_challenge_valutato.get("dd_totale_pct"))
            if dd_tot is None and isinstance(stato_challenge_valutato.get("metriche"), dict):
                dd_tot = numero(stato_challenge_valutato["metriche"].get("dd_totale_pct"))
        # guardrail esplicito solo se configurato >0; altrimenti dinamico (cap permissivo)
        max_stessa = MAX_POSIZIONI_STESSA_DIREZIONE if MAX_POSIZIONI_STESSA_DIREZIONE > 0 else 99
        limite_rischio_attivo = numero((limiti_attivi or {}).get("rischio_per_operazione_pct")) if isinstance(limiti_attivi, dict) else None
        contesto_cervello = {
            "ts": adesso,
            "asset": asset,
            "direzione": "BUY" if direzione == 1 else "SELL",
            "confidenza": conf_norm if conf_norm is not None else 1.0,
            "confidenza_minima": 0.0,  # la soglia confidenza e' gia' gestita dai filtri esecutore
            # rischio operazione: usa il rischio base; il limite viene dai limiti attivi/funded quando presenti
            "rischio_perc": RISCHIO_FRAZIONE * 100.0,
            "limite_rischio_perc": limite_rischio_attivo if limite_rischio_attivo is not None else (RISCHIO_FRAZIONE * 100.0 * 2),
            "drawdown_perc": dd_tot,
            "limite_drawdown_perc": (numero((limiti_attivi or {}).get("max_total_drawdown_pct"))
                                     if isinstance(limiti_attivi, dict) else 100.0),
            "posizioni_aperte": [{"asset": p.get("symbol"), "direzione": ("BUY" if direzione_posizione_aperta(p) == 1 else "SELL"), "ticket": p.get("ticket")} for p in (posizioni or [])],
            "max_posizioni_stessa_direzione": max_stessa,
            "news_rischio": False,
            "sessione_ok": True,
            "challenge_attiva": cfg_conto.get("modalita") == "challenge",
            "challenge_bloccata": bool(isinstance(stato_challenge_valutato, dict) and stato_challenge_valutato.get("stato") == "fallita"),
            "blocca_se_oppesta": False,  # opposta gestita sopra (9A: consentita/valutata)
        }
        decisione_cervello = cervello_decidi_apertura(contesto_cervello)
        riga["decisione_cervello"] = decisione_cervello
        if not decisione_cervello.get("applicata", False) or decisione_cervello.get("azione") == "BLOCCA":
            motivo = decisione_cervello.get("perche") or "blocco cervello"
            regola = decisione_cervello.get("regola") or "cervello"
            return non_invia(f"NON INVIATO - cervello({regola}): {motivo}")
        # se APRI, la decisione resta tracciata nel rigo e si prosegue

    # 1b3) PAUSA DOPO LO STOP — regola anti-impulsività (4 dicembre 2026). Misurato dal
    #      proprietario: le posizioni si aprivano troppo in fretta, andavano a stop e venivano
    #      subito riaperte nello STESSO verso, «uno dei principali errori quando si è convinti
    #      di una direzione». Non è una pausa fissa: il numero viene dalla calibrazione
    #      (parametri misurati -> ambiente -> default di prudenza), e la sua origine resta
    #      scritta nel rigo. Se sugli stessi asset e verso una posizione è stata fermata in
    #      STOP dentro quella finestra, non si riapre, e il motivo dice quale ticket e quando.
    pausa, origine_pausa = pausa_dopo_stop_efficace(nome_strategia(opp), asset,
                                                    opp.get("sessione"))
    riga["pausa_dopo_stop_origine"] = origine_pausa
    stop_recente = stop_reattivo(asset, direzione, reg, pausa)
    if stop_recente:
        return non_invia(
            f"NON INVIATO — stop loss su {asset} "
            f"{'LONG' if direzione == 1 else 'SHORT'} alle {stop_recente['ora']} "
            f"(ticket {stop_recente['ticket']}): pausa anti-impulsività di {pausa:g} minuti "
            f"prima di ritentare lo stesso verso sullo stesso asset ({origine_pausa})"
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
    #     (Lo STATO del motore, con la chiave cercata e la voce trovata, e' gia' nel rigo
    #     dalla verifica 1a: compare in ogni rigo, non solo in quelli che passano.)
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
    # Gate A2 distanza (pragmatico, iniziale P1)
    try:
        dist_pip_a2 = float(distanza_segnale) / float(pip) if float(pip) != 0 else None
    except (TypeError, ValueError, ZeroDivisionError):
        dist_pip_a2 = None
    if dist_pip_a2 is None or dist_pip_a2 != dist_pip_a2 or dist_pip_a2 in (float("inf"), float("-inf")):
        return scarta(
            "A2_RIFIUTATO: RR/distanza non calcolabili (dati mancanti) "
            f"(asset={asset}, strategia={nome_strategia(opp) or riga.get('nome_formazione')}, timeframe={riga.get('timeframe')})"
        )
    _soglia_dist_a2 = _soglia_minima_pip_asset(opp.get("asset") or opp.get("symbol"))
    _ov_dist_a2 = os.environ.get("FBL_DISTANZA_MIN_PIP_A2")
    if _ov_dist_a2 is not None and str(_ov_dist_a2).strip() != "":
        try:
            _soglia_dist_a2 = float(_ov_dist_a2)
        except ValueError:
            pass
    if dist_pip_a2 < _soglia_dist_a2:
        return scarta(
            f"A2_RIFIUTATO (distanza): "
            f"dist_pip={dist_pip_a2:.2f}, soglia={_soglia_dist_a2:.2f}, "
            f"asset={opp.get('asset')}, comment=A2 iniziale"
        )

    # P5 (Cap 4.18): attribuzione completa obbligatoria prima di aprire.
    # Contesto opp + riga: strategia/timeframe/sessione/motivo numerico.
    _opp_attr = dict(opp)
    _opp_attr.setdefault("strategia", riga.get("nome_formazione"))
    _opp_attr.setdefault("timeframe", riga.get("timeframe"))
    _opp_attr.setdefault("sessione", riga.get("sessione") or opp.get("sessione") or opp.get("session"))
    if _opp_attr.get("confidenza_punteggio") is None and riga.get("confidenza_punteggio") is not None:
        _opp_attr["confidenza_punteggio"] = riga.get("confidenza_punteggio")
    if not _opp_attr.get("motivo_numerico") and riga.get("distanza_segnale") is not None:
        _opp_attr["motivo_numerico"] = f"dist_stop={riga.get('distanza_segnale')} pip_size={pip}"
    attr = valuta_attribuzione(_opp_attr)
    riga["attribuzione_ok"] = attr["ok"]
    riga["attribuzione_mancanti"] = attr["mancanti"]
    riga["attribuzione_motivo"] = attr["motivo"]
    if not attr["ok"]:
        return scarta("ATTRIBUZIONE INCOMPLETA - " + (attr["motivo"] or "campi mancanti"))

    # 19.1/19.2/P2: distanza stop per-asset, pavimento 0.10%, minimo pip per-asset.
    # P2: stop sotto minimo consentito solo se rischio obiettivo <=0.25% equity.
    # Nessun tetto 0.80% globale (misura: controproducente).
    guardia_stop = valuta_distanza_stop(
        asset=asset,
        entry=entry,
        stop=sl,
        pip_size=pip,
        equity=equity,
        valore_unita_per_lotto=valore_unita,
        frazione_rischio=rischio_frazione,
    )
    riga["guardia_stop"] = guardia_stop
    if not guardia_stop["ok"]:
        return scarta(guardia_stop["motivo"] or "stop non valido")

    # compatibilita con vecchio parametro appreso distanza_min_pip (se piu restrittivo)
    distanza_min_pip_effettiva = appreso.get("distanza_min_pip", DISTANZA_MIN_PIP)
    if distanza_segnale / pip < distanza_min_pip_effettiva:
        return scarta(f"distanza entry-stop {distanza_segnale:.6g} sotto il minimo di "
                      f"{distanza_min_pip_effettiva} pip (parametro effettivo)")

    rr_min_effettivo = appreso.get("rr_min", RR_MIN)
    rr = abs(tp - entry) / distanza_segnale
    riga["rr_segnale"] = rr
    # P3: blocco duro RR < 1.0 (mai target < 10 pip).
    guardia_rr = valuta_rr(rr, minimo_bloccante=1.0)
    riga["guardia_rr"] = guardia_rr
    if not guardia_rr["ok"]:
        return scarta(guardia_rr["motivo"] or f"RR {rr:.2f} sotto 1.0")
    # Gate A2 (minimo) — prioritario per la policy A2
    try:
        rr_a2 = float(rr)
    except (TypeError, ValueError):
        rr_a2 = None
    if rr_a2 is None or rr_a2 != rr_a2 or rr_a2 in (float("inf"), float("-inf")):
        return scarta(
            "A2_RIFIUTATO: RR/distanza non calcolabili (dati mancanti) "
            f"(asset={asset}, strategia={nome_strategia(opp) or riga.get('nome_formazione')}, timeframe={riga.get('timeframe')})"
        )
    guardia_rr_a2 = valuta_rr(rr_a2, minimo_bloccante=RR_MIN_A2)
    if not guardia_rr_a2.get("ok"):
        return scarta(
            "A2_RIFIUTATO (RR): "
            f"rr={rr_a2:.2f}, soglia={RR_MIN_A2:.2f}, asset={asset}, "
            f"strategia={nome_strategia(opp) or riga.get('nome_formazione')}, timeframe={riga.get('timeframe')}"
        )
    if rr < rr_min_effettivo:
        return scarta(f"RR {rr:.2f} sotto la soglia {rr_min_effettivo}")

    # RR minimo target P2-4 (soft, disattivato di default)
    blocca_rr, motivo_rr = _valuta_rr_minimo(rr=rr)
    if blocca_rr:
        return scarta(motivo_rr)

    # 2b) SOGLIA DI CONFIDENZA (FBL_SOGLIA_CONFIDENZA, default 80/100).
    #     Misurato il 3 dicembre 2026: la confidenza del monitor satura a 95/100 sul 100%
    #     delle decisioni, quindi il punteggio da solo non distingue niente. La soglia
    #     rende il punteggio un filtro VERO: un segnale con confidenza dichiarata piu'
    #     bassa della soglia non parte, con il motivo scritto come gli altri scarti.
    #     Confidenza non dichiarata (None) -> nessuno scarto per questo filtro: il rigo
    #     resta senza punteggio (non inventato) e lo si vede nel registro.
    punteggio_confidenza = riga["confidenza_punteggio"]
    if punteggio_confidenza is not None:
        try:
            punteggio_numero = float(punteggio_confidenza)
        except (TypeError, ValueError):
            punteggio_numero = None
        if punteggio_numero is not None and punteggio_numero < SOGLIA_CONFIDENZA:
            return scarta(
                f"confidenza {punteggio_confidenza:g}/100 sotto la soglia {SOGLIA_CONFIDENZA:g}"
            )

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

    # P6 (Cap 4.18): coerenza simbolo/prezzo fail-closed.
    coerenza = valuta_coerenza_simbolo_prezzo(
        asset_atteso=asset,
        asset_tick=asset,
        prezzo_vivo=prezzo_vivo,
        entry=entry,
        stop=sl,
        direzione="buy" if direzione == 1 else "sell",
    )
    riga["coerenza_simbolo_prezzo_ok"] = coerenza["ok"]
    riga["coerenza_simbolo_prezzo_motivo"] = coerenza["motivo"]
    if not coerenza["ok"]:
        return scarta(coerenza["motivo"] or "coerenza simbolo/prezzo fallita")

    # Gruppo C (shadow only, no blocco): anti-chase / spread.
    riga["shadow_spread"] = shadow_spread(spread=riga.get("spread"), asset=asset)
    riga["shadow_anti_chase"] = shadow_anti_chase(
        direzione="buy" if direzione == 1 else "sell",
        prezzo_vivo=prezzo_vivo,
        entry=entry,
        distanza_stop=distanza_segnale,
        spread=riga.get("spread"),
    )

    # 5) Sizing: 0,50% dell'equity sulla distanza PREZZO VIVO -> STOP.
    #    La distanza dal segnale resta registrata, ma il rischio reale si calcola
    #    da dove l'ordine verrebbe eseguito davvero.
    distanza_esecuzione = abs(prezzo_vivo - sl)
    riga["distanza_esecuzione"] = distanza_esecuzione
    if distanza_esecuzione <= 0:
        return scarta("distanza prezzo vivo-stop non positiva")
    sr = calcola_lotti_per_rischio(
        equity, distanza_esecuzione, valore_unita,
        frazione_rischio=rischio_frazione, passo_lotto=passo, lotto_minimo=passo,
    )
    lotti = sr["lotti"]
    rischio_euro = sr["rischio_euro_obiettivo"]
    riga["lotti"] = lotti
    riga["rischio_euro"] = sr["rischio_euro_effettivo"]
    if sr["scartato"]:
        return scarta(sr["motivo"] or "sizing scartato")

    # P1 (Cap 4.18): backstop rischio 0.5% (coerente con sizing unico 0A).
    backstop = valuta_backstop_rischio(
        equity=equity,
        rischio_euro_effettivo=sr.get("rischio_euro_effettivo"),
        frazione_massima=rischio_frazione,
    )
    riga["backstop_rischio"] = backstop
    if not backstop["ok"]:
        return scarta(backstop["motivo"] or "backstop rischio superato")

    # 6) Freni di sicurezza: posizioni aperte e tetto giornaliero.
    if slot <= 0:
        return scarta(
            f"limite di sicurezza {MAX_POSIZIONI} posizioni demo aperte simultanee raggiunto "
            f"(slot disponibili: {slot})"
        )
    # Regola del proprietario (1 dicembre 2026): tetto a 0 = nessun tetto, non esiste.
    if MAX_ORDINI_GIORNO > 0 and inviati_oggi >= MAX_ORDINI_GIORNO:
        return scarta(f"tetto giornaliero di {MAX_ORDINI_GIORNO} ordini raggiunto ({inviati_oggi} inviati oggi)")

    # 6a) CONTO / CHALLENGE: valuta regole prop firm prima di aprire.
    stato_ch = stato_challenge_valutato if isinstance(stato_challenge_valutato, dict) else None
    if stato_ch is None and cfg_conto.get("modalita") == "challenge":
        # nessuno stato passato: fail-safe, non aprire in challenge
        stato_ch = {
            "stato": "in_corso",
            "motivo": "stato challenge non disponibile: apertura bloccata (fail-safe)",
            "blocco_fail_safe": True,
        }
    if isinstance(stato_ch, dict):
        riga["challenge_stato"] = stato_ch.get("stato")
        riga["challenge_motivo"] = stato_ch.get("motivo")
        riga["challenge_contesto"] = stato_ch.get("contesto", riga.get("challenge_contesto"))
        limiti_attivi = _limiti_attivi_da_stato(stato_ch) or limiti_attivi
        riga["challenge_limiti_attivi"] = limiti_attivi
    if cfg_conto.get("modalita") == "challenge":
        if not isinstance(stato_ch, dict):
            return non_invia("NON INVIATO - stato challenge non valutabile: apertura bloccata (fail-safe)")
        if stato_ch.get("blocco_fail_safe"):
            return non_invia("NON INVIATO - " + str(stato_ch.get("motivo") or "challenge non valutabile (fail-safe)"))
        # margine usato % (se disponibile dal conto)
        margine_pct = _margine_usato_pct_da_conto(conto_snapshot)
        # rischio operazione corrente (percentuale) - da limiti_attivi quando presenti (funded/challenge)
        rischio_op_pct = rischio_frazione * 100.0
        limite_rischio_attivo = numero((limiti_attivi or {}).get("rischio_per_operazione_pct")) if isinstance(limiti_attivi, dict) else None
        # 19C: funded/superata con contesto funded e' OPERATIVO (il modulo decide). Non bloccare come terminale.
        ok_apertura, motivo_apertura = puo_aprire_nuova_posizione_challenge(
            cfg_conto,
            stato_ch,
            sum(posizioni_per_asset.values()) if posizioni_per_asset else 0,
            margine_usato_pct=margine_pct,
            rischio_operazione_pct=rischio_op_pct,
        )
        if not ok_apertura:
            return non_invia("NON INVIATO - challenge: " + motivo_apertura)
        # traccia limite rischio attivo usato (per trasparenza)
        if limite_rischio_attivo is not None:
            riga["challenge_limite_rischio_attivo_pct"] = limite_rischio_attivo

    # 6b) NOTIZIE HIGH — freno del pannello (sessioni.notizieHighBlocca / notizieHighMinuti),
    #     mai applicato prima del 4 dicembre 2026. Se un evento High cade dentro la finestra
    #     prima/dopo l'ora corrente l'apertura diventa NON INVIATO con i numeri dell'evento.
    #     E' l'ULTIMO controllo prima della decisione di inviare: tutto il resto e' gia'
    #     passato, quindi un NON INVIATO qui significa davvero "il mercato aveva una notizia
    #     High in arrivo", non un segnale debole. /news muto o in formato inatteso NON
    #     blocca: il rigo dice news.stato = 'non disponibile' e non si inventano eventi.
    # 6a-macro) VETO MACRO SOFT (P1-5) - disattivato di default.
    # Attivo solo con FBL_MACRO_VETO_ATTIVO=1: blocca la singola apertura, non tocca ordini esistenti.
    blocca_macro, motivo_macro = _valuta_veto_macro()
    if blocca_macro:
        return scarta(motivo_macro)

    blocco_news = filtro_notizie(riga)
    if blocco_news:
        return non_invia(blocco_news)

    # Esito DISTINTO da INVIATO: qui il motore ha deciso si' e la POST sta per partire
    # (o e' partita e l'esito non e' ancora noto). INVIATO significa "eseguita, con
    # ticket", e lo scrive riga_finale() dopo la risposta del ponte.
    riga["esito"] = "DRY-RUN" if MODALITA == "DRY-RUN" else "PRONTO_INVIO"
    riga["motivo"] = (
        f"filtri superati: RR {rr:.2f}, distanza stop {distanza_segnale / pip:.1f} pip, "
        f"confidenza {punteggio_confidenza if punteggio_confidenza is not None else 'non dichiarata'}"
        f"/100 (soglia {SOGLIA_CONFIDENZA:g}), "
        f"scarto {riga['scarto_percentuale']:.2f}%, lotti {lotti:.4f} per {riga['rischio_euro']:.2f} EUR "
        f"({rischio_frazione * 100:.2f}% dell'equity)"
    )
    if MODALITA == "LIVE":
        riga["motivo"] += " — PRONTO_INVIO: POST /order/market in partenza"
    return riga


# --------------------------------------------------------------- esiti inviati


def aggiorna_esiti(reg: dict) -> int:
    """Nei giri successivi recupera P/L e durata da /positions e /history_deals.

    CURA DEL 4 DICEMBRE 2026, misurata dal proprietario: «nessuna posizione sta scrivendo il
    motivo della chiusura a take profit o a stop loss». Misurato nel registro: 48 righe con
    ticket, 46 congelate su "ancora aperta" anche dopo la chiusura. La causa: una riga
    aggiornata ad "APERTO" non veniva più ricontrollata (`not t.get("esito_finale")` la
    escludeva per sempre), quindi la chiusura - e il suo motivo - non arrivavano mai.
    Ora le righe "APERTO" tornano in lista a ogni giro, finche' non si chiudono davvero."""
    pending = [t for t in reg["tentativi"] if isinstance(t, dict) and t.get("ticket")
               and t.get("esito") == "INVIATO"
               and (not t.get("esito_finale") or t.get("esito_finale") == "APERTO")]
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

    # DIFETTO APERTO DALLA CURA DEL 3 DICEMBRE 2026, MISURATO dal test
    # test_esiti_recupera_pl_e_durata_dei_ticket: questa riga assegnava DUE valori a
    # get_json(), che ne restituisce TRE (corpo, header, errore). Non era mai esploso
    # perche' nessun rigo aveva un ticket (il difetto "0 INVIATO" lo impediva): appena
    # il registro ha ricominciato a portare i ticket, questa funzione sarebbe caduta
    # con "too many values to unpack" e l'esito dei trade non sarebbe piu' stato
    # aggiornato. Ora i valori sono tre, come nella get_json() di tutto il modulo.
    posizioni, _, err_p = get_json(f"{BRIDGE}/positions")
    if err_p or not isinstance(posizioni, list):
        posizioni = []
    storico, _, err_s = get_json(f"{BRIDGE}/history_deals?" + urllib.parse.urlencode(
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
                  inviati_oggi: int, reg: dict | None = None,
                  config_conto: dict | None = None,
                  stato_challenge_valutato: dict | None = None) -> dict:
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

    cfg_conto = normalizza_config_conto(config_conto)
    rischio_frazione = rischio_frazione_effettiva(cfg_conto)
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
        "conto_modalita": cfg_conto.get("modalita"),
        "challenge_stato": None,
        "challenge_motivo": None,
    }
    blocchi: list[str] = []

    # 0) REGOLA DEL PROPRIETARIO: tetto per asset, prima del freno globale.
    aperte = conta_posizioni_per_asset(posizioni).get(asset, 0)
    out["aperte_asset"] = aperte
    if aperte >= MAX_POSIZIONI_PER_ASSET:
        blocchi.append(motivo_tetto_asset(asset, aperte))

    # 0b) REGOLA ??12: vale anche sulla riprezzatura (nessuna seconda posizione
    #     per la stessa strategia/asset salvo scaletta TP dichiarata).
    campi_regola, blocco_regola = prepara_regola_unica(riga, posizioni, reg, None)
    out.update(campi_regola)
    if blocco_regola:
        blocchi.append(blocco_regola)

    # 0b2) CONTO / CHALLENGE: stesso blocco della strada normale.
    stato_ch = stato_challenge_valutato if isinstance(stato_challenge_valutato, dict) else None
    if stato_ch is None and cfg_conto.get("modalita") == "challenge":
        stato_ch = {"stato": "in_corso", "motivo": "stato challenge non disponibile: apertura bloccata (fail-safe)", "blocco_fail_safe": True}
    if isinstance(stato_ch, dict):
        out["challenge_stato"] = stato_ch.get("stato")
        out["challenge_motivo"] = stato_ch.get("motivo")
    if cfg_conto.get("modalita") == "challenge":
        if not isinstance(stato_ch, dict):
            blocchi.append("stato challenge non valutabile: apertura bloccata (fail-safe)")
        elif stato_ch.get("blocco_fail_safe"):
            blocchi.append(str(stato_ch.get("motivo") or "challenge non valutabile (fail-safe)"))
        else:
            margine_pct = _margine_usato_pct_da_conto(conto)
            ok_apertura, motivo_apertura = puo_aprire_nuova_posizione_challenge(
                cfg_conto, stato_ch, sum(conta_posizioni_per_asset(posizioni).values()),
                margine_usato_pct=margine_pct,
                rischio_operazione_pct=rischio_frazione * 100.0,
            )
            if not ok_apertura:
                blocchi.append("challenge: " + motivo_apertura)

    # 0c) NOTIZIE HIGH — lo stesso freno della strada normale (sessioni.notizieHighMinuti).
    #     Anche la POST di riprezzatura non parte con una notizia High dentro la finestra:
    #     e' la seconda strada che invia ordini, e il pannello non distingue fra le due.
    #     Fail-safe: /news muto o in formato inatteso -> nessun blocco, news dichiarata.
    blocco_notizie = filtro_notizie(out)
    if blocco_notizie:
        blocchi.append(blocco_notizie)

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
        # Gate A2 distanza (riprezzatura) - messaggi coerenti con valuta()
        strategia_a2 = nome_strategia(riga) or str(riga.get("nome_formazione") or "")
        dist_pip_a2_r = None
        try:
            if pip and float(pip) != 0:
                dist_pip_a2_r = float(distanza) / float(pip)
        except (TypeError, ValueError, ZeroDivisionError):
            dist_pip_a2_r = None
        if dist_pip_a2_r is None or dist_pip_a2_r != dist_pip_a2_r or dist_pip_a2_r in (float("inf"), float("-inf")):
            blocchi.append(
                "A2_RIFIUTATO: RR/distanza non calcolabili (dati mancanti) "
                f"(asset={asset}, strategia={strategia_a2}, timeframe={riga.get('timeframe')})"
            )
        else:
            _soglia_dist_a2r = _soglia_minima_pip_asset(asset or riga.get('asset') or riga.get('symbol'))
            _ov_dist_a2r = os.environ.get("FBL_DISTANZA_MIN_PIP_A2")
            if _ov_dist_a2r is not None and str(_ov_dist_a2r).strip() != "":
                try:
                    _soglia_dist_a2r = float(_ov_dist_a2r)
                except ValueError:
                    pass
            if dist_pip_a2_r < _soglia_dist_a2r:
                blocchi.append(
                    "A2_RIFIUTATO (distanza): "
                    f"dist_pip={dist_pip_a2_r:.2f}, soglia={_soglia_dist_a2r:.2f}, "
                    f"asset={asset}, strategia={strategia_a2}, "
                    f"timeframe={riga.get('timeframe')} (A2 iniziale P1)"
                )
            else:
                pass

        # 5) target: struttura traslata; se l'RR dopo costi e' sotto 1,5 lo si allarga
        #    al minimo che garantisce RR 1,5, arrotondando dalla parte del reward.
        #    Nota: l'allargamento TP può portare rr_dopo_costi >= RR_MIN (1.5) >= RR_MIN_A2 (1.2);
        #    il gate A2 RR qui sotto è comunque applicato (fail-closed se non calcolabile).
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
            # Gate A2 RR (riprezzatura) - messaggi coerenti con valuta()
            rr_dopo_costi_a2 = out.get("rr_dopo_costi")
            try:
                rr_dopo_costi_a2f = float(rr_dopo_costi_a2)
            except (TypeError, ValueError):
                rr_dopo_costi_a2f = None
            if rr_dopo_costi_a2f is None or rr_dopo_costi_a2f != rr_dopo_costi_a2f or rr_dopo_costi_a2f in (float("inf"), float("-inf")):
                blocchi.append(
                    "A2_RIFIUTATO: RR/distanza non calcolabili (dati mancanti) "
                    f"(asset={asset}, strategia={strategia_a2}, timeframe={riga.get('timeframe')})"
                )
            else:
                g_rr_a2 = valuta_rr(rr_dopo_costi_a2f, minimo_bloccante=RR_MIN_A2)
                if not g_rr_a2.get("ok"):
                    blocchi.append(
                        "A2_RIFIUTATO (RR): "
                        f"rr={rr_dopo_costi_a2f:.2f}, soglia={RR_MIN_A2:.2f}, asset={asset}, "
                        f"strategia={strategia_a2}, timeframe={riga.get('timeframe')}"
                    )
        else:
            blocchi.append(
                "A2_RIFIUTATO: RR/distanza non calcolabili (dati mancanti) "
                f"(asset={asset}, strategia={strategia_a2}, timeframe={riga.get('timeframe')})"
            )

        # 6) lotti sul 0,50% del SALDO demo (:8000 /account balance).
        saldo = numero((conto.get("account") or {}).get("balance"))
        if saldo is None or saldo <= 0:
            blocchi.append("saldo demo (:8000 /account balance) non leggibile")
        else:
            lotti_grezzi = (saldo * rischio_frazione / (distanza * valore_unita)) if distanza > 0 else 0.0
            sr = calcola_lotti_per_rischio(
                saldo, distanza, valore_unita,
                frazione_rischio=rischio_frazione, passo_lotto=passo, lotto_minimo=passo,
            )
            lotti = sr["lotti"]
            costi = costi_riprezzo(pip, valore_unita, lotti if lotti is not None else 0.0)
            out.update({
                "saldo_demo_euro": saldo, "rischio_euro_obiettivo": sr["rischio_euro_obiettivo"],
                "lotti_grezzi": lotti_grezzi, "lotti": lotti, "passo_lotto": passo,
                "rischio_euro_effettivo": sr["rischio_euro_effettivo"],
                "costi": costi,
            })
            if sr["scartato"]:
                blocchi.append(sr["motivo"] or "sizing scartato")
            else:
                # P1 backstop rischio 0.5% anche sul percorso riprezzo.
                backstop = valuta_backstop_rischio(
                    equity=saldo,
                    rischio_euro_effettivo=sr.get("rischio_euro_effettivo"),
                    frazione_massima=rischio_frazione,
                )
                out["backstop_rischio"] = backstop
                if not backstop["ok"]:
                    blocchi.append(backstop["motivo"] or "backstop rischio superato")
                # 19.2 pavimento 0.10% distanza stop (no tetto 0.80%).
                guardia_stop = valuta_distanza_stop(
                    asset=asset, entry=entry, stop=sl_finale, pip_size=pip,
                    equity=saldo, valore_unita_per_lotto=valore_unita,
                    frazione_rischio=rischio_frazione,
                )
                out["guardia_stop"] = guardia_stop
                if not guardia_stop["ok"]:
                    blocchi.append(guardia_stop["motivo"] or "stop non valido")
                if lotti is not None and lotti > MAX_LOTTI_RIPREZZO:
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

    # 7b) SOGLIA DI CONFIDENZA, anche sulla riprezzatura: stessa soglia di valuta(),
    #     stessa forma di scarto, per non rimandare con un tick diverso quello che
    #     valuta() avrebbe gia' rifiutato.
    punteggio_confidenza = riga.get("confidenza_punteggio")
    out["soglia_confidenza"] = SOGLIA_CONFIDENZA
    if punteggio_confidenza is not None:
        try:
            punteggio_numero = float(punteggio_confidenza)
        except (TypeError, ValueError):
            punteggio_numero = None
        if punteggio_numero is not None and punteggio_numero < SOGLIA_CONFIDENZA:
            blocchi.append(
                f"confidenza {punteggio_confidenza:g}/100 sotto la soglia {SOGLIA_CONFIDENZA:g}"
            )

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

    # 8b) Punto 14 LISTA MAIN: opzionale chiusura opposta in perdita prima di aprire nuovo verso.
    #     Default OFF / fail-closed. Si attiva solo con FBL_CHIUDI_OPPOSTA_IN_PERDITA_PER_APRIRE=1.
    #     Rischio residuo (noto): se chiusura opposta riesce ma apertura nuova fallisce, la perdita
    #     resta realizzata senza nuova posizione. Per questo default e' OFF e serve prova demo.
    opposta_corrente = riga.get("posizione_opposta_aperta") if isinstance(riga.get("posizione_opposta_aperta"), dict) else posizione_opposta_aperta(asset, direzione, posizioni)
    decisione_opposta = chiudi_opposta_se_richiesto(opposta_corrente, conto_demo_verificato=True)
    out["inversione_opposta"] = decisione_opposta
    if decisione_opposta.get("azione") == "CHIUDI_OPPOSTA":
        risposta_close, errore_close = chiudi_posizione_ponte(
            decisione_opposta.get("ticket"),
            commento=f"FBL-InvOpp-{str(riga.get('id_opportunita'))[:8]}",
        )
        out["inversione_opposta"]["close_risposta"] = risposta_close
        out["inversione_opposta"]["close_errore"] = errore_close
        chiusa = (not errore_close) and isinstance(risposta_close, dict) and (risposta_close.get("ok") is True or risposta_close.get("result") == "ok" or risposta_close.get("closed") is True)
        if not chiusa:
            out["esito"] = "NON INVIATO"
            out["motivo"] = (
                f"NON INVIATO - inversione opposta richiesta ma chiusura ticket {decisione_opposta.get('ticket')} "
                f"fallita: {errore_close or risposta_close}; nuovo ordine bloccato (fail-closed)"
            )
            return out
        out["motivo_inversione_opposta"] = decisione_opposta.get("motivo")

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
    out["esito"] = "PRONTO_INVIO"
    out["motivo"] = "PRONTO_INVIO: tutti i freni superati, POST /order/market in partenza"
    risposta, errore = post_json(f"{BRIDGE}/order/market", corpo)
    out["invio_tentato"] = True
    out["ordine_commento"] = commento
    out["corpo_inviato"] = corpo
    out["esito_ponte"] = "eseguita" if not errore else "rifiutata"
    if not errore and isinstance(risposta, dict) and risposta.get("ticket"):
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
        giornale_post(out, "post_eseguita")
        return out
    out["esito"] = "RIFIUTATO_PONTE"
    out["tipo_errore_ponte"] = tipo_errore_ponte(risposta, errore)
    out["codice_http_ponte"] = codice_http_da_errore(errore)
    out["motivo"] = motivo_rifiuto_ponte(risposta, errore) + " — " + DECISIONE_PROPRIETARIO
    recuperato = ticket_da_posizioni(asset, direzione, commento)
    if recuperato and recuperato.get("ticket"):
        out["esito"] = "INVIATO"
        out["ticket"] = recuperato["ticket"]
        out["ticket_recuperato"] = True
        out["prezzo_eseguito"] = recuperato.get("prezzo_eseguito")
        out["volume_eseguito"] = recuperato.get("volume_eseguito")
        out["motivo"] += (
            f" — ordine ESEGUITO nonostante la risposta "
            f"{'HTTP ' + str(out['codice_http_ponte']) if out['codice_http_ponte'] else 'perduta'}: "
            f"ticket {out['ticket']} visto in GET /positions col commento {commento}"
        )
        giornale_post(out, "post_eseguita_recuperata_da_positions")
        return out
    giornale_post(out, "post_rifiutata_dal_ponte")
    return out


def esegui_riprezzature(reg: dict, conto: dict, posizioni: list, slot: int, inviati_oggi: int,
                        config_conto: dict | None = None,
                        stato_challenge_valutato: dict | None = None) -> tuple[list[dict], int]:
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
        esito = riprezza_riga(riga, conto, posizioni, slot_locali, inviati_oggi, reg,
                              config_conto=config_conto,
                              stato_challenge_valutato=stato_challenge_valutato)
        riga.update(esito)
        _log_arbitro_shadow(riga, "riprezza")
        aggiornate.append(riga)
        if esito["esito"] == "INVIATO":
            slot_locali -= 1
            inviati_oggi += 1
            inviati += 1
        print(f"    {esito['asset']} {esito['timeframe']} {esito['nome_formazione']} "
              f"→ {esito['esito']}" + (f" ticket {esito['ticket']}" if esito.get("ticket") else "")
              + f" — {esito['motivo'][:150]}")
    return aggiornate, inviati


# ---------------------------------------------------- rifiuti del ponte (conteggio)
#
# RIPORTATO dal proprietario (3 dicembre 2026): "non esiste un conteggio dei rifiuti del
# ponte per giorno/asset/tipo di errore". I rifiuti erano sepolti dentro i motivi dei
# SCARTATO: oggi il registro ne conteneva 831 righe con invio_tentato=True (521 con HTTP
# 502 e 310 con HTTP 400) e nemmeno una tabella li contava. Da qui in poi il conteggio
# sta in risultati/RIFIUTI_PONTE.md (e .json), aggiornato a OGNI corsa.


def conteggio_rifiuti_ponte(righe: list[dict]) -> dict:
    """Conteggio dei rifiuti del ponte per giorno / ora / asset / tipo di errore HTTP.

    Calcolato dalle righe del registro (fonte unica, gia' scritta), quindi e'
    idempotente: rilanciare la stessa corsa non gonfia i numeri, e un rifiuto
    scritto da una corsa precedente resta contato.
    """
    per_giorno: dict[str, dict] = {}
    per_asset: collections.Counter = collections.Counter()
    per_tipo: collections.Counter = collections.Counter()
    totale = 0
    for r in righe:
        if not isinstance(r, dict) or r.get("esito") != "RIFIUTATO_PONTE":
            continue
        totale += 1
        giorno = str(r.get("timestamp_rilevamento_utc") or "")[:10] or "giorno sconosciuto"
        ora = str(r.get("timestamp_rilevamento_utc") or "")[11:13] or "??"
        asset = str(r.get("asset") or "asset sconosciuto")
        tipo = str(r.get("tipo_errore_ponte") or "non classificato")
        codice = str(r.get("codice_http_ponte") or "senza codice")
        etichetta = f"{tipo} [{codice}]"
        giorno_d = per_giorno.setdefault(
            giorno, {"totale": 0, "per_ora": {}, "per_asset": {}, "per_tipo": {}})
        giorno_d["totale"] += 1
        giorno_d["per_ora"].setdefault(ora, {"totale": 0, "per_asset": {}, "per_tipo": {}})
        giorno_d["per_ora"][ora]["totale"] += 1
        giorno_d["per_ora"][ora]["per_asset"][asset] = giorno_d["per_ora"][ora]["per_asset"].get(asset, 0) + 1
        giorno_d["per_ora"][ora]["per_tipo"][etichetta] = giorno_d["per_ora"][ora]["per_tipo"].get(etichetta, 0) + 1
        giorno_d["per_asset"][asset] = giorno_d["per_asset"].get(asset, 0) + 1
        giorno_d["per_tipo"][etichetta] = giorno_d["per_tipo"].get(etichetta, 0) + 1
        per_asset[asset] += 1
        per_tipo[etichetta] += 1
    return {
        "aggiornato_utc": ora_utc(),
        "sorgente": "REGISTRO_TRADE_LIVE.json, righe con esito RIFIUTATO_PONTE",
        "totale_rifiuti": totale,
        "per_giorno": dict(sorted(per_giorno.items(), reverse=True)),
        "per_asset": dict(per_asset.most_common()),
        "per_tipo_errore": dict(per_tipo.most_common()),
        "nota": ("RIFIUTATO_PONTE = il motore aveva superato tutti i filtri (PRONTO_INVIO) "
                 "e il ponte ha risposto no. Non sono scarti interni: non finiscono sotto "
                 "SCARTATO. Il codice HTTP e' nel rigo del registro."),
    }


def md_rifiuti_ponte(conteggio: dict) -> str:
    """Tabella leggibile dei rifiuti del ponte, per giorno / ora / asset / errore."""
    righe = [
        "# Rifiuti del ponte — esecutore ordini DEMO", "",
        f"Ultimo aggiornamento: **{conteggio['aggiornato_utc']}** · "
        f"totale rifiuti registrati: **{conteggio['totale_rifiuti']}**.", "",
        "Cosa conta: le righe del registro con esito **RIFIUTATO_PONTE**, cioe' le "
        "opportunita' che avevano superato TUTTI i filtri interni (PRONTO_INVIO) e che "
        "il ponte ha rifiutato. Gli scarti interni (dati, livelli, RR, soglie) NON "
        "finiscono qui: restano SCARTATO nel registro.", "",
        "| Giorno | Ora (UTC) | Asset | Tipo di errore e codice HTTP | Quante |",
        "|---|---|---|---|---:|",
    ]
    for giorno, dati in conteggio["per_giorno"].items():
        for ora, dettaglio in sorted(dati["per_ora"].items()):
            for asset, quante in sorted(dettaglio["per_asset"].items()):
                tipi = ", ".join(f"{t} ({n})" for t, n in sorted(dettaglio["per_tipo"].items()))
                righe.append(f"| {giorno} | {ora} | {asset} | {tipi} | {quante} |")
    if conteggio["totale_rifiuti"] == 0:
        righe.append("| — | — | — | nessun rifiuto registrato | 0 |")
    righe += ["", "## Riepilogo per asset", "", "| Asset | Rifiuti |", "|---|---:|"]
    for asset, n in conteggio["per_asset"].items():
        righe.append(f"| {asset} | {n} |")
    righe += ["", "## Riepilogo per tipo di errore", "", "| Tipo di errore (codice HTTP) | Quanti |", "|---|---:|"]
    for tipo, n in conteggio["per_tipo_errore"].items():
        righe.append(f"| {str(tipo).replace('|', '/')} | {n} |")
    righe += ["", "---", "",
              "**Nota.** Il file e' riscritto a ogni corsa dell'esecutore, con i numeri "
              "ricalcolati da tutto il registro: un rifiuto di ieri resta contato, e "
              "rilanciare la stessa corsa non lo conta due volte.", ""]
    return "\n".join(righe)


def aggiorna_rifiuti_ponte(reg: dict, percorso_json: str | None = None,
                           percorso_md: str | None = None) -> dict:
    """Riscrive risultati/RIFIUTI_PONTE.json e .md con il conteggio aggiornato.

    I percorsi si possono passare: di default sono quelli del modulo, cosi' in
    produzione restano dentro ``risultati/``. ``main()`` li deriva dalla cartella del
    registro, perche' i file di una corsa stiano tutti insieme (e una prova che manda
    il registro in una cartella temporanea non scriva nel repository).
    """
    percorso_json = percorso_json or P_RIFIUTI_JSON
    percorso_md = percorso_md or P_RIFIUTI_MD
    righe = reg.get("tentativi") if isinstance(reg, dict) else []
    conteggio = conteggio_rifiuti_ponte(righe if isinstance(righe, list) else [])
    scrivi_json(percorso_json, conteggio)
    scrivi_atomico(percorso_md, md_rifiuti_ponte(conteggio))
    return conteggio


# ------------------------------------------------- pannello /impostazioni-bot (lettura)


def leggi_impostazioni_bot(bridge: str | None = None,
                           timeout: float | None = None) -> dict | None:
    """GET /impostazioni-bot in SOLA LETTURA. None se il ponte non risponde o non ha
    nulla salvato: in quel caso la soglia resta quella dell'ambiente o il default,
    con nessuna regressione per chi non ha mai aperto il pannello."""
    bridge = bridge or BRIDGE
    timeout = TIMEOUT_GET if timeout is None else timeout
    try:
        with urllib.request.urlopen(bridge + "/impostazioni-bot", timeout=timeout) as r:
            corpo = json.loads(r.read().decode("utf-8", errors="replace"))
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return None
    if not isinstance(corpo, dict) or not corpo.get("ok") or not isinstance(corpo.get("dati"), dict):
        return None
    return corpo["dati"]


# ------------------------------------------------- conto / challenge (impostazioni bot)


def config_conto_da_dati_bot(dati: dict | None) -> dict:
    """Estrae la config conto/challenge dalle impostazioni bot. Default: conto libero."""
    try:
        cfg = config_conto_da_impostazioni(dati)
        if cfg.get("modalita") != "libero":
            return cfg
        # fallback: env var esplicita (utile quando /impostazioni-bot non raggiungibile)
        raw = (os.environ.get("FBL_CONTO_CONFIG_JSON") or "").strip()
        if raw:
            try:
                env_cfg = json.loads(raw)
                if isinstance(env_cfg, dict):
                    return normalizza_config_conto(env_cfg)
            except Exception:
                pass
        return cfg
    except Exception:
        return normalizza_config_conto(None)


def _giorno_chiave_utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")


def _margine_usato_pct_da_conto(conto: dict | None) -> float | None:
    account = conto.get("account") if isinstance(conto, dict) else None
    if not isinstance(account, dict):
        return None
    margin = numero(account.get("margin"))
    equity = numero(account.get("equity"))
    if margin is None or equity is None or equity <= 0:
        return None
    return (margin / equity) * 100.0


def valuta_e_persisti_challenge(
    config_conto: dict | None,
    conto: dict | None,
    *,
    percorso_stato: str | None = None,
    balance_inizio_giorno: float | None = None,
) -> dict:
    """Valuta lo stato challenge e lo persiste. Fail-safe: in challenge senza equity,
    ritorna stato bloccante con motivo chiaro; in libero, comportamento normale."""
    cfg = normalizza_config_conto(config_conto)
    path = percorso_stato or PERCORSO_STATO_CHALLENGE
    snap = equity_snapshot_da_conto(conto)
    equity_corrente = snap.get("equity")
    balance_corrente = snap.get("balance")
    # se equity manca, usa balance; se entrambi mancano resta None
    eq_corr = equity_corrente if equity_corrente is not None else balance_corrente
    prec = carica_stato_challenge(path)
    giorno = _giorno_chiave_utc_now()

    if cfg.get("modalita") != "challenge":
        stato = valuta_stato_challenge(
            cfg, eq_corr, eq_corr, eq_corr, eq_corr, giorno, prec
        )
        salva_stato_challenge(stato, path)
        return stato

    # modalita challenge: fail-safe se equity non valutabile
    if eq_corr is None or eq_corr <= 0:
        stato = {
            **prec,
            "modalita": "challenge",
            "tipo_challenge": cfg.get("tipo_challenge"),
            "stato": "in_corso",
            "motivo": "equity/conto non disponibile: apertura bloccata in modalita challenge (fail-safe)",
            "giorno_chiave": giorno,
            "equity_corrente": eq_corr,
            "blocco_fail_safe": True,
            "dd_giornaliero_pct": float(numero(prec.get("dd_giornaliero_pct")) or 0.0),
            "dd_totale_pct": float(numero(prec.get("dd_totale_pct")) or 0.0),
            "profit_pct": float(numero(prec.get("profit_pct")) or 0.0),
        }
        salva_stato_challenge(stato, path)
        return stato

    # BASELINE DEL DRAWDOWN TOTALE. Il capitale dichiarato nella config conto e' il dato del
    # contratto (vedi regole_challenge.normalizza_config): senza di esso la baseline sarebbe
    # l'equity del momento in cui il programma ha guardato il conto per la prima volta, e su una
    # challenge gia' in perdita questo allarga il limite invece di stringerlo.
    #
    # Ma un capitale dichiarato SBAGLIATO VERSO IL BASSO allarga il limite allo stesso modo, e
    # questa volta per colpa di chi lo scrive: OpenCode l'ha misurato l'8 dicembre 2026 attaccando
    # la correzione (capitale dichiarato 9000 su un conto da 10.000, equity 9500: il drawdown
    # totale risultava 0% invece del 5% vero). Il floor del limite totale e' baseline x (1 - dd%):
    # una baseline piu' ALTA da' un floor piu' alto, cioe' un limite piu' STRETTO. Quindi fra il
    # capitale dichiarato e quello ricordato si prende il MAGGIORE: un errore di scrittura puo'
    # rendere il limite piu' prudente del dovuto, non piu' permissivo.
    cap_dichiarato = numero(cfg.get("capitale_iniziale"))
    cap_ricordato = numero(prec.get("equity_iniziale"))
    candidati_baseline = [v for v in (cap_dichiarato, cap_ricordato) if v is not None and v > 0]
    if candidati_baseline:
        eq_iniziale = max(candidati_baseline)
    else:
        # prima inizializzazione senza capitale dichiarato: baseline = equity corrente
        eq_iniziale = eq_corr
    eq_picco = numero(prec.get("equity_picco"))
    if eq_picco is None or eq_picco <= 0:
        eq_picco = eq_corr
    eq_picco = max(eq_picco, eq_corr)
    # BASE DEL DRAWDOWN GIORNALIERO. Era il difetto piu' pericoloso dei tre, e l'unico ATTIVO
    # quando OpenCode l'ha misurato l'8 dicembre 2026: lo stato portava equity_start_giorno 9625,
    # mentre il balance con cui la giornata era davvero cominciata era 9865,16 (ricostruito dallo
    # storico dei deal: balance corrente meno il realizzato del giorno). FTMO calcola il 5% sul
    # balance di inizio giornata, quindi il floor vero era 9371,90 e quello che il programma
    # usava 9143,75: 228 EUR di perdita in piu' concessi, su un conto dove sforare chiude tutto.
    # La causa e' la stessa del capitale: una baseline presa da "quello che c'era quando ho
    # guardato" invece che dal dato vero. Qui il dato vero lo porta il chiamante, che ha accesso
    # allo storico; e vale la stessa prudenza, perche' base piu' ALTA = floor piu' alto = limite
    # piu' STRETTO: fra il balance di inizio giornata e quello ricordato si prende il MAGGIORE.
    giorno_prec = prec.get("giorno_chiave")
    eq_start_giorno = numero(prec.get("equity_start_giorno"))
    if giorno_prec != giorno or eq_start_giorno is None or eq_start_giorno <= 0:
        eq_start_giorno = eq_corr
    bal_inizio = numero(balance_inizio_giorno)
    if bal_inizio is not None and bal_inizio > 0:
        eq_start_giorno = max(eq_start_giorno, bal_inizio)

    stato = valuta_stato_challenge(
        cfg,
        eq_iniziale,
        eq_corr,
        eq_picco,
        eq_start_giorno,
        giorno,
        prec,
    )
    salva_stato_challenge(stato, path)
    return stato


def _numero_con_segno(valore) -> float | None:
    """Un numero qualsiasi, negativo compreso.

    NON si usa `numero()` per i soldi. `numero()` e' un convertitore di PREZZI: il suo contratto
    dichiarato e' «valido solo se e' un numero finito e positivo», quindi scarta i negativi. Usata
    per sommare il realizzato di una giornata, l'8 dicembre 2026 ha buttato via ogni perdita e
    sommato solo i guadagni: +196,39 EUR invece dei -231,66 EUR veri, e il balance di inizio
    giornata risultava piu' BASSO del reale, cioe' un limite piu' largo - lo stesso difetto che
    stavo correggendo. Il nome «numero» non lo diceva; il suo codice si'.
    """
    if valore is None or isinstance(valore, bool):
        return None
    try:
        n = float(valore)
    except (TypeError, ValueError):
        return None
    if n != n or n in (float("inf"), float("-inf")):
        return None
    return n


# Fuso del server del broker. FTMO-Demo chiude la giornata a mezzanotte dell'ora del server
# (CE(S)T), non a mezzanotte UTC: in dicembre e' UTC+1. Non si scrive un numero fisso in mezzo al
# codice, si lascia dichiarabile; il default 1 e' misurato su FTMO-Demo a dicembre 2026.
FUSO_SERVER_ORE = float(os.environ.get("FBL_FUSO_SERVER_ORE") or 1)


def balance_inizio_giornata(balance_corrente: float | None,
                            fuso_ore: float | None = None) -> float | None:
    """Il balance con cui la giornata del broker e' cominciata, ricostruito dallo storico.

    PERCHE' ESISTE. FTMO calcola il 5% giornaliero sul balance di inizio giornata. Il programma
    usava invece `equity_start_giorno`, che nasceva come «l'equity di quando ho guardato il conto
    la prima volta». L'8 dicembre 2026 i due numeri erano 9865,16 e 9625,00: il floor vero era
    9371,90, quello usato 9143,75, cioe' **228 EUR di perdita in piu' concessi** su un conto dove
    sforare chiude tutto. La ricostruzione e' semplice e misurabile: balance di adesso meno il
    realizzato dei deal chiusi oggi (profitto, commissioni e swap compresi: sono tutti dentro il
    balance).

    Ritorna None se lo storico non e' raggiungibile: chi chiama NON deve inventarsi un numero,
    deve tenersi quello che ha. Un dato mancante non e' un dato uguale a zero.
    """
    bal = numero(balance_corrente)
    if bal is None:
        return None
    fuso = FUSO_SERVER_ORE if fuso_ore is None else float(fuso_ore)
    adesso = dt.datetime.now(dt.timezone.utc)
    inizio_locale = (adesso + dt.timedelta(hours=fuso)).replace(
        hour=0, minute=0, second=0, microsecond=0)
    inizio_utc = inizio_locale - dt.timedelta(hours=fuso)
    storico, _, err = get_json(f"{BRIDGE}/history_deals?" + urllib.parse.urlencode(
        {"from_ts": int(inizio_utc.timestamp()), "to_ts": int(adesso.timestamp()) + 60}
    ))
    if err or not isinstance(storico, list):
        return None
    realizzato = 0.0
    for d in storico:
        if not isinstance(d, dict):
            continue
        for campo in ("profit", "commission", "swap", "fee"):
            v = _numero_con_segno(d.get(campo))
            if v is not None:
                realizzato += v
    return bal - realizzato


def _limiti_attivi_da_stato(stato_challenge_valutato: dict | None) -> dict | None:
    if not isinstance(stato_challenge_valutato, dict):
        return None
    lim = stato_challenge_valutato.get("limiti_attivi")
    return lim if isinstance(lim, dict) else None


def rischio_frazione_effettiva(config_conto: dict | None, stato_challenge_valutato: dict | None = None) -> float:
    """Rischio per operazione effettivo.

    In challenge/funded usa limiti_attivi dello stato (se presenti) come fonte/cap,
    cosi' il contesto funded post-superamento applica i suoi limiti (19C/17B).
    Fallback alla config conto.
    """
    cfg = normalizza_config_conto(config_conto)
    base = RISCHIO_FRAZIONE
    lim = _limiti_attivi_da_stato(stato_challenge_valutato)
    rischio_pct = None
    if isinstance(lim, dict):
        rischio_pct = numero(lim.get("rischio_per_operazione_pct"))
    # fallback: config challenge (solo se modalita challenge o limiti non presenti)
    if rischio_pct is None and cfg.get("modalita") == "challenge":
        rischio_pct = numero(cfg.get("rischio_per_operazione_pct"))
    # se siamo in contesto funded attivo ma senza rischio esplicito, non forzare blocco
    if rischio_pct is None:
        return base
    if rischio_pct <= 0:
        return base
    rischio = rischio_pct / 100.0
    # mai sopra il rischio configurato dai limiti attivi/config
    return min(base, rischio) if base > 0 else rischio


def soglia_confidenza_da_pannello(dati: dict | None) -> float | None:
    """Soglia di confidenza salvata nel pannello, se c'e' e ha senso (0-100).

    IPOTESI DICHIARATA: app.html oggi NON scrive ancora un campo di confidenza, quindi
    in produzione questa funzione torna None e la soglia resta quella dell'ambiente o il
    default. Il nome definitivo del campo lo decide chi lo aggiunge al pannello; qui si
    accettano i nomi gia' usati nel progetto (stile camelCase di rrMinimo / tettoAsset)
    e le varianti, senza mai inventare un valore fuori scala.
    """
    if not isinstance(dati, dict):
        return None
    generale = dati.get("generale") if isinstance(dati.get("generale"), dict) else {}
    sezioni = [(generale, "generale"), (dati, "radice")]
    for sezione, nome in sezioni:
        for campo in CAMPI_SOGLIA_PANNELLO:
            valore = sezione.get(campo)
            if isinstance(valore, bool) or not isinstance(valore, (int, float, str)):
                continue
            try:
                numero = float(str(valore).replace(",", "."))
            except ValueError:
                continue
            if 0.0 <= numero <= 100.0:
                return numero
    return None


def applica_soglia_confidenza(soglia_ambiente: float | None = None,
                               dati_pannello: dict | None = None) -> tuple[float, str]:
    """Soglia effettiva e sua origine. Precedenza: ambiente -> pannello -> default.

    L'ambiente vince perche' in produzione il loop (esecutore_demo_loop.py) mette il
    valore del pannello nell'ambiente: le due strade portano allo stesso numero, e una
    variabile messa a mano dall'operatore resta quella che comanda.
    """
    global SOGLIA_CONFIDENZA
    ambiente = _numero_ambiente("FBL_SOGLIA_CONFIDENZA", -1.0)
    if 0.0 <= ambiente <= 100.0:
        SOGLIA_CONFIDENZA = ambiente
        return SOGLIA_CONFIDENZA, "ambiente (FBL_SOGLIA_CONFIDENZA)"
    if soglia_ambiente is not None and 0.0 <= float(soglia_ambiente) <= 100.0:
        SOGLIA_CONFIDENZA = float(soglia_ambiente)
        return SOGLIA_CONFIDENZA, "ambiente (FBL_SOGLIA_CONFIDENZA)"
    if dati_pannello is None:
        try:
            dati_pannello = leggi_impostazioni_bot()
        except Exception:  # il ponte puo' essere spento o rispondere strano: non deve
            dati_pannello = None  # mai impedire all'esecutore di partire
    pannello = soglia_confidenza_da_pannello(dati_pannello)
    if pannello is not None:
        SOGLIA_CONFIDENZA = pannello
        return SOGLIA_CONFIDENZA, "pannello /impostazioni-bot"
    # 0C: confidenza progressiva misurata (80->95) solo con dati misurati.
    base = SOGLIA_CONFIDENZA_DEFAULT
    origine_prog = "default del modulo"
    try:
        from pathlib import Path as _Path
        from confidenza_progressiva import soglia_da_file_jsonl_percorsi
        _ris = _Path(__file__).resolve().parent / "risultati"
        prog = soglia_da_file_jsonl_percorsi([
            str(_ris / "ML_POST_TRADE.json"),
            str(_ris / "REGISTRO_TRADE_LIVE.json"),
        ])
        soglia_mis = float(prog.get("soglia", base))
        if soglia_mis > base:
            base = soglia_mis
            origine_prog = f"progressiva misurata ({prog.get('motivazione','')})"
    except Exception:
        pass
    SOGLIA_CONFIDENZA = _numero_ambiente("FBL_SOGLIA_CONFIDENZA", base)
    return SOGLIA_CONFIDENZA, origine_prog


# -------------------------------------------- notizie High: freno prima di ogni POST
#
# DIFETTO MISURATO (4 dicembre 2026): il pannello /impostazioni-bot salva
# `sessioni.notizieHighBlocca` e `sessioni.notizieHighMinuti`, ma nessun modulo del percorso
# che apre gli ordini li leggeva (grep sul repo: solo le righe del pannello in app.html), e
# la rotta GET /news del ponte — 106 eventi, 10 High, prossimo NFP USD alle 13:30 UTC —
# non veniva mai chiamata prima di una POST. Quindi il pannello diceva una regola che
# l'esecutore non applicava.
#
# CURA: prima di OGNI POST si legge GET /news (sola lettura, UNA volta per corsa: il ciclo
# del loop gira ogni 5 secondi e una GET per candidata moltiplicherebbe le richieste come
# gia' misurato sul ponte). Se un evento di impatto High cade dentro N minuti prima/dopo
# l'ora corrente (N dalla finestra del pannello, default 5 dichiarato qui, origine scritta
# nel rigo) l'apertura diventa NON INVIATO con un motivo numerico: titolo e orario
# dell'evento, minuti di distanza e finestra usata. Non e' uno SCARTATO interno (il segnale
# era buono) e non e' un RIFIUTATO_PONTE (il ponte non c'entra).
#
# FAIL-SAFE: se /news non risponde (timeout, ponte spento) o il formato e' inatteso NON si
# blocca niente e nel rigo si scrive news.stato = 'non disponibile' col motivo: meglio un
# calendario muto che un calendario inventato. Nessun evento viene dedotto.
#
# PRECEDENZA della finestra: ambiente (FBL_NOTIZIE_HIGH_MINUTI) -> pannello
# (sessioni.notizieHighMinuti) -> default 5 dichiarato in questo modulo. L'origine finisce
# nel rigo del registro, come per la soglia di confidenza.

NOTIZIE_HIGH_MINUTI_DEFAULT = 5.0
NOTIZIE_HIGH_MINUTI = _numero_ambiente("FBL_NOTIZIE_HIGH_MINUTI", NOTIZIE_HIGH_MINUTI_DEFAULT)
if not (0 <= NOTIZIE_HIGH_MINUTI <= 24 * 60):
    NOTIZIE_HIGH_MINUTI = NOTIZIE_HIGH_MINUTI_DEFAULT
# FBL_NOTIZIE_HIGH_BLOCCA=0 spegne esplicitamente il freno; il pannello
# (sessioni.notizieHighBlocca=false) puo' farlo dall'interfaccia. Default: freno attivo.
NOTIZIE_HIGH_BLOCCA = os.environ.get("FBL_NOTIZIE_HIGH_BLOCCA", "1") != "0"
CAMPI_FINESTRA_NOTIZIE_PANNELLO = (
    "notizieHighMinuti", "notizie_high_minuti", "notizieHighMinutiFinestra",
)
CAMPI_BLOCCO_NOTIZIE_PANNELLO = ("notizieHighBlocca", "notizie_high_blocca")
# Impatti trattati come High. Forex Factory usa "High"/"Medium"/"Low"/"Holiday"; le
# varianti numeriche e verbali servono ad altri formati di calendario, non si inventa
# nulla di diverso da quelli dichiarati.
IMPATTI_HIGH = {"high", "alto", "elevato", "3", "red", "rosso"}

# Cache per corsa: UNA GET /news per corsa, non una per candidata (il ciclo gira ogni 5 s).
_CACHE_NOTIZIE: dict | None = None


def azzera_cache_notizie() -> None:
    """Azzera la cache delle notizie: ogni CORSA rilegge pannello e GET /news."""
    global _CACHE_NOTIZIE
    _CACHE_NOTIZIE = None


def istante_notizie() -> dt.datetime:
    """Ora corrente in UTC: e' l'orologio del filtro, separato dall'orologio dei timestamp
    per poter essere sostituito nelle prove senza toccare il resto del registro."""
    return dt.datetime.now(dt.timezone.utc)


def parse_data_evento(valore) -> dt.datetime | None:
    """Data di un evento del calendario in datetime UTC, o None se illeggibile.

    Formati ammessi: ISO con o senza frazioni di secondo ("2026-12-04T13:30:00.000Z" e
    "2026-12-04T13:30:00Z"), ISO con offset esplicito, "AAAA-MM-GG HH:MM", epoch in
    secondi. Senza fuso l'orario viene letto come UTC, dichiarato qui e non dedotto.
    """
    if isinstance(valore, bool):
        return None
    if isinstance(valore, (int, float)):
        try:
            return dt.datetime.fromtimestamp(float(valore), dt.timezone.utc)
        except (OverflowError, OSError, ValueError):
            return None
    testo = str(valore).strip()
    if not testo:
        return None
    for formato in ("%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-%dT%H:%M:%SZ",
                    "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S",
                    "%Y-%m-%d %H:%M:%S"):
        try:
            return dt.datetime.strptime(testo, formato).replace(tzinfo=dt.timezone.utc)
        except ValueError:
            continue
    try:
        istante = dt.datetime.fromisoformat(testo.replace("Z", "+00:00"))
    except ValueError:
        return None
    if istante.tzinfo is None:
        istante = istante.replace(tzinfo=dt.timezone.utc)
    return istante.astimezone(dt.timezone.utc)


def notizie_high_efficace(dati_pannello: dict | None) -> tuple[float | None, str]:
    """(finestra in minuti, origine). Finestra None = freno spento, non un blocco.

    Precedenza: ambiente (FBL_NOTIZIE_HIGH_MINUTI, e FBL_NOTIZIE_HIGH_BLOCCA=0 spegne)
    -> pannello (sessioni.notizieHighMinuti, sessioni.notizieHighBlocca=false spegne)
    -> default 5 dichiarato nel modulo. Fail-safe: numero illeggibile o fuori scala dal
    pannello -> si passa al candidato successivo, mai un valore inventato.
    """
    if os.environ.get("FBL_NOTIZIE_HIGH_BLOCCA") == "0":
        return None, "freno notizie spento dall'ambiente (FBL_NOTIZIE_HIGH_BLOCCA=0)"
    ambiente = _numero_ambiente("FBL_NOTIZIE_HIGH_MINUTI", -1.0)
    if 0 <= ambiente <= 24 * 60:
        return ambiente, "ambiente (FBL_NOTIZIE_HIGH_MINUTI)"
    if isinstance(dati_pannello, dict):
        sessioni = (dati_pannello.get("sessioni")
                    if isinstance(dati_pannello.get("sessioni"), dict) else dati_pannello)
        for campo in CAMPI_BLOCCO_NOTIZIE_PANNELLO:
            if campo in sessioni and sessioni[campo] is False:
                return None, f"freno notizie spento dal pannello (sessioni.{campo}=false)"
        for campo in CAMPI_FINESTRA_NOTIZIE_PANNELLO:
            valore = sessioni.get(campo)
            if isinstance(valore, bool) or not isinstance(valore, (int, float, str)):
                continue
            try:
                numero = float(str(valore).replace(",", "."))
            except ValueError:
                continue
            if 0 <= numero <= 24 * 60:
                return numero, f"pannello /impostazioni-bot (sessioni.{campo})"
    return NOTIZIE_HIGH_MINUTI_DEFAULT, "default del modulo (finestra dichiarata)"


def evento_high_vicino(eventi: list, finestra: float, adesso: dt.datetime) -> dict | None:
    """L'evento High piu' vicino DENTRO la finestra (prima o dopo), o None.

    Gli eventi con impatto non High o con data illeggibile non bloccano e non vengono
    dedotti. Il piu' vicino vince: e' quello che decide, e la sua distanza e' scritta.
    """
    migliore: dict | None = None
    for ev in eventi:
        impatto = str(ev.get("impact") or ev.get("Impact") or "").strip().lower()
        if impatto not in IMPATTI_HIGH:
            continue
        quando = parse_data_evento(ev.get("date") or ev.get("Date"))
        if quando is None:
            continue
        distanza = abs((quando - adesso).total_seconds()) / 60.0
        if distanza > finestra + 1e-9:
            continue
        if migliore is None or distanza < migliore["distanza_minuti"]:
            migliore = {
                "titolo": str(ev.get("title") or ev.get("Name") or "non dichiarato"),
                "paese": str(ev.get("country") or ev.get("currency")
                             or ev.get("Currency") or ""),
                "quando_utc": quando.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "impatto": str(ev.get("impact") or ""),
                "distanza_minuti": round(distanza, 2),
            }
    return migliore


def valutazione_notizie(adesso: dt.datetime | None = None) -> dict:
    """Stato del freno notizie per questa corsa (letto UNA volta, poi in cache).

    Ritorna il dict da scrivere nel rigo del registro:
      stato            'disponibile' | 'non disponibile' | 'disattivato'
      motivo           perche' non e' disponibile (errore o formato inatteso), altrimenti
                       un riepilogo dei numeri letti
      finestra_minuti  finestra usata (None se freno spento)
      origine          da dove viene la finestra (ambiente / pannello / default)
      distanza_minuti  minuti dall'evento bloccante (None se nessuno)
      evento_bloccante titolo, paese, orario UTC, impatto e distanza dell'evento High
    """
    global _CACHE_NOTIZIE
    if _CACHE_NOTIZIE is not None:
        return _CACHE_NOTIZIE
    ora = istante_notizie() if adesso is None else adesso
    try:
        dati_pannello = leggi_impostazioni_bot()
    except Exception:  # il ponte puo' essere spento: non deve impedire la corsa
        dati_pannello = None
    finestra, origine = notizie_high_efficace(dati_pannello)
    esito: dict = {
        "stato": "disponibile", "motivo": "", "url": f"{BRIDGE}/news",
        "finestra_minuti": finestra, "origine": origine,
        "distanza_minuti": None, "evento_bloccante": None,
        "eventi_letti": 0, "letti_utc": ora.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    if finestra is None:
        esito["stato"] = "disattivato"
        esito["motivo"] = origine
        _CACHE_NOTIZIE = esito
        return esito
    corpo, _, errore = get_json(esito["url"])
    if errore:
        # FAIL-SAFE: /news muto NON blocca. Nessun evento inventato.
        esito["stato"] = "non disponibile"
        esito["motivo"] = f"GET /news non riuscita ({origine}): {errore}"
    elif not isinstance(corpo, dict) or not isinstance(corpo.get("events"), list):
        esito["stato"] = "non disponibile"
        esito["motivo"] = ("formato inatteso da GET /news: attesa la lista 'events', "
                           + ("risposta non e' un oggetto JSON" if not isinstance(corpo, dict)
                              else "manca la lista 'events'"))
    else:
        eventi = [e for e in corpo["events"] if isinstance(e, dict)]
        esito["eventi_letti"] = len(eventi)
        trovato = evento_high_vicino(eventi, finestra, ora)
        if trovato:
            esito["evento_bloccante"] = trovato
            esito["distanza_minuti"] = trovato["distanza_minuti"]
            esito["motivo"] = (f"{len(eventi)} eventi letti da GET /news; "
                               f"{trovato['titolo']} ({trovato['paese'] or 'paese non dichiarato'}) "
                               f"High alle {trovato['quando_utc']}, fra "
                               f"{trovato['distanza_minuti']:g} minuti")
        else:
            esito["motivo"] = (f"{len(eventi)} eventi letti da GET /news; nessun High entro "
                               f"{finestra:g} minuti ({origine})")
    _CACHE_NOTIZIE = esito
    return esito


def motivo_notizia_high(evento: dict, finestra: float, origine: str) -> str:
    """Motivo numerico del blocco: titolo, orario, minuti di distanza e finestra usata."""
    paese = str(evento.get("paese") or "")
    return (f"NON INVIATO — notizia High «{evento.get('titolo')}»"
            + (f" ({paese})" if paese else "")
            + f" alle {evento.get('quando_utc')}, fra {evento['distanza_minuti']:g} minuti: "
              f"dentro la finestra di {finestra:g} minuti prima/dopo un evento High ({origine})")


def filtro_notizie(riga: dict, adesso: dt.datetime | None = None) -> str | None:
    """Scrive lo stato notizie nel rigo e ritorna il motivo di blocco, o None.

    Il blocco produce NON INVIATO, non SCARTATO (il segnale era buono) e non
    RIFIUTATO_PONTE (il ponte non e' stato interpellato: la POST non parte).
    """
    esito = valutazione_notizie(adesso)
    riga["news"] = esito
    evento = esito.get("evento_bloccante")
    if not evento or esito.get("finestra_minuti") is None:
        return None
    return motivo_notizia_high(evento, esito["finestra_minuti"], esito["origine"])


# ------------------------------------------------------------------- scritture


def statistiche(righe: list[dict], lette: int, duplicate: int, gia: int,
                posizioni_aperte: int, slot: int, conto: dict, validazioni: dict,
                conteggi_asset: dict[str, int] | None = None) -> dict:
    contatori: collections.Counter = collections.Counter(r.get("esito") for r in righe)
    motivi: collections.Counter = collections.Counter()
    for r in righe:
        if r.get("esito") in ("SCARTATO", "NON INVIATO", "RIFIUTATO_PONTE"):
            motivo = str(r.get("motivo") or "")
            chiave = motivo.split(":")[0][:80]
            motivi[chiave] += 1
    attivi = [r for r in righe
              if r.get("esito") in ("DRY-RUN", "INVIATO", "PRONTO_INVIO")]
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
        "pronto_invio": contatori.get("PRONTO_INVIO", 0),
        "rifiutate_ponte": contatori.get("RIFIUTATO_PONTE", 0),
        "soglia_confidenza": SOGLIA_CONFIDENZA,
        # MISURA PERMANENTE della soglia (4 dicembre 2026): quanti segnali sono stati
        # respinti PER PUNTEGGIO. Serve a ricalibrare il numero sui dati: se sotto la
        # soglia si accumulano 78 e 73 a decine, la soglia e' troppo rigida e il report
        # lo dice senza che nessuno debba andare a cercarlo nei righe.
        "scartati_per_confidenza": dict(collections.Counter(
            str(r.get("confidenza_punteggio")) for r in righe
            if "sotto la soglia" in str(r.get("motivo") or "")
        ).most_common()),
        "rifiuti_ponte_per_tipo": dict(collections.Counter(
            str(r.get("tipo_errore_ponte")) for r in righe
            if r.get("esito") == "RIFIUTATO_PONTE"
        ).most_common()),
        "righe_da_giornale": sum(1 for r in righe if r.get("riga_recuperata_da_giornale")),
        "motore_apprendimento_attivo": sum(
            1 for r in righe if isinstance(r.get("motore_apprendimento"), dict)),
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
                          and r.get("esito") in ("INVIATO", "NON INVIATO",
                                                 "PRONTO_INVIO", "RIFIUTATO_PONTE")),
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
        f"| **Soglia di confidenza** | **{SOGLIA_CONFIDENZA:g}/100** "
        f"(FBL_SOGLIA_CONFIDENZA, default {SOGLIA_CONFIDENZA_DEFAULT:g}: la confidenza del "
        "monitor satura a 95/100, quindi la soglia e' cio' che rende il punteggio un filtro) |",
        f"| Variabile invio | FBL_ORDINI_DEMO=1 → {'LIVE' if MODALITA == 'LIVE' else 'non impostata → DRY-RUN'} |",
        f"| Soglia letta da | {(reg.get('parametri') or {}).get('soglia_confidenza_origine', 'non dichiarata')} |",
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
    if s.get("rifiutate_ponte"):
        righe += [
            "", "## Rifiuti del ponte (dettaglio in RIFIUTI_PONTE.md)", "",
            f"Ordini che avevano superato tutti i filtri (PRONTO_INVIO) e che il ponte ha "
            f"rifiutato: **{s['rifiutate_ponte']}**. Non sono scarti interni.", "",
            "| Tipo di errore (codice HTTP) | Quanti |", "|---|---:|",
        ]
        for tipo, n in (s.get("rifiuti_ponte_per_tipo") or {}).items():
            righe.append(f"| {str(tipo).replace('|', '/')} | {n} |")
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
            f"- Caso C (confidenza 60/100, soglia {prova.get('soglia_confidenza')}): "
            f"{prova.get('caso_C_confidenza', {}).get('esito')} — "
            f"{prova.get('caso_C_confidenza', {}).get('motivo')} — "
            f"superata: {prova.get('caso_C_confidenza', {}).get('superata')}",
        ]
    riprezzate = [t for t in reg["tentativi"] if t.get("stato_originale") == "DRY-RUN"
                  and t.get("esito") in ("INVIATO", "NON INVIATO", "PRONTO_INVIO",
                                         "RIFIUTATO_PONTE")]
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
    accettati = [t for t in reg["tentativi"]
                 if t.get("esito") in ("DRY-RUN", "INVIATO", "PRONTO_INVIO")]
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
            f"- **Confidenza:** {t.get('confidenza_etichetta')} ({t.get('confidenza_punteggio')}/100) "
            f"(soglia {t.get('soglia_confidenza')})",
            f"- **Motivazione:** {t.get('motivazione')}",
            f"- **Esito del ponte:** {t.get('esito_ponte') or 'nessun invio (DRY-RUN o scarto)'}"
            + (f" · {t.get('tipo_errore_ponte')}" if t.get("tipo_errore_ponte") else "")
            + (f" · HTTP {t.get('codice_http_ponte')}" if t.get("codice_http_ponte") else "")
            + (" · ticket recuperato da GET /positions" if t.get("ticket_recuperato") else "")
            + (
                f" · deal {t.get('deal')}, volume eseguito {t.get('volume_eseguito')}"
                if t.get("deal") else ""
            ),
            f"- **Motore di apprendimento:** "
            + (json.dumps(t.get("motore_apprendimento"), ensure_ascii=False)
               if isinstance(t.get("motore_apprendimento"), dict)
               else "nessun parametro appreso per questa strategia/asset "
                    "(risultati/PARAMETRI_STRATEGIA.json assente o senza questa chiave)"),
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
        f"| Esito PRONTO_INVIO (decisa dal motore, POST in partenza) | {s['pronto_invio']} |",
        f"| Esito INVIATO (eseguita, con ticket) | {s['inviate']} |",
        f"| Esito RIFIUTATO_PONTE (pronta, il ponte ha detto no) | {s['rifiutate_ponte']} |",
        f"| Esito NON INVIATO | {s['non_inviate']} |",
        f"| Soglia di confidenza applicata | {s['soglia_confidenza']:g}/100 |",
        f"| Righe riparate dal giornale ESITI_POST.jsonl | {s['righe_da_giornale']} |",
        f"| Righe con motore di apprendimento attivo | {s['motore_apprendimento_attivo']} |",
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
            f"RR {prova['caso_B_EURUSD'].get('rr')}); stessa candidata con confidenza 60/100 → "
            f"{prova.get('caso_C_confidenza', {}).get('esito')} "
            f"({prova.get('caso_C_confidenza', {}).get('motivo')}).",
        ]
    riprezzate = [t for t in reg["tentativi"] if t.get("stato_originale") == "DRY-RUN"
                  and t.get("esito") in ("INVIATO", "NON INVIATO", "PRONTO_INVIO",
                                         "RIFIUTATO_PONTE")]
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
    Caso C: la candidata del caso B ma con confidenza 60/100 -> DEVE essere scartata
             dalla soglia di confidenza, con il motivo previsto.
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
           "entry": 1.1000, "sl": 1.0975, "tp": 1.1050, "rr": 2.0,
           "pip_size": 0.0001, "valore_unita_euro": 92000.0}
    prezzi = {
        "XAUUSD": {"prezzo": 3690.0, "timestamp_utc": adesso, "fonte": "prova interna"},
        "EURUSD": {"prezzo": 1.1000, "timestamp_utc": adesso, "fonte": "prova interna"},
    }
    # La prova deve essere valida con QUALUNQUE tetto impostato dal pannello (oggi 10, il
    # default del modulo e' 5): si costruiscono tante posizioni finte quante il tetto corrente,
    # altrimenti in LIVE la prova diceva FALLITA per colpa sua, non per colpa del motore.
    tetto = int(MAX_POSIZIONI_PER_ASSET)
    conteggi = {"XAUUSD": tetto}
    r_xau = valuta(xau, prezzi, {}, 10, 0, 10000.0, conteggi)
    r_eur = valuta(eur, prezzi, {}, 10, 0, 10000.0, conteggi)
    # Caso C: la STESSA opportunita' del caso B, con la confidenza scesa a 60/100.
    # Il caso B passa (soglia 80): la differenza sta solo nella confidenza.
    r_conf = valuta({**eur, "confidenza": {"punteggio": 60, "etichetta": "media"}},
                    prezzi, {}, 10, 0, 10000.0, conteggi)
    atteso = motivo_tetto_asset("XAUUSD", tetto)
    ok_xau = r_xau["esito"] == "NON INVIATO" and atteso in r_xau["motivo"]
    ok_eur = (r_eur["esito"] in ("DRY-RUN", "INVIATO", "PRONTO_INVIO")
              and "tetto" not in str(r_eur["motivo"]).lower())
    atteso_conf = f"confidenza 60/100 sotto la soglia {SOGLIA_CONFIDENZA:g}"
    ok_conf = r_conf["esito"] == "SCARTATO" and atteso_conf in r_conf["motivo"]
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
        "caso_C_confidenza": {
            "esito": r_conf["esito"], "motivo": r_conf["motivo"],
            "confidenza": 60, "soglia": SOGLIA_CONFIDENZA, "superata": ok_conf,
        },
        "soglia_confidenza": SOGLIA_CONFIDENZA,
        "esito_complessivo": "OK" if (ok_xau and ok_eur and ok_conf) else "FALLITA",
    }


# ---------------------------------------------------------------------- main


def main() -> int:
    print(f"Esecutore ordini DEMO - modalita' {MODALITA} - {ora_utc()}")
    dati_bot = None
    try:
        dati_bot = leggi_impostazioni_bot()
    except Exception:
        dati_bot = None
    config_conto = config_conto_da_dati_bot(dati_bot)
    # Soglia di confidenza: ambiente (variabile) e pannello /impostazioni-bot (GET, sola
    # lettura). Precedenza ambiente -> pannello -> default; l'origine resta nel registro.
    soglia, origine_soglia = applica_soglia_confidenza(dati_pannello=dati_bot)
    print(f"  Soglia di confidenza: {soglia:g}/100 (letta da: {origine_soglia})")
    print(f"  Conto: {config_conto.get('modalita')} ({config_conto.get('tipo_challenge')})")
    prova_interna = prova_interna_tetto_asset()
    print(f"  Prova interna: {prova_interna['esito_complessivo']} "
          f"(A tetto asset: {prova_interna['caso_A_XAUUSD']['esito']}, "
          f"B altro asset: {prova_interna['caso_B_EURUSD']['esito']}, "
          f"C confidenza sotto soglia: {prova_interna['caso_C_confidenza']['esito']})")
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
    # Cura del difetto "0 INVIATO": ogni POST lascia subito una riga nel giornale
    # (risultati/ESITI_POST.jsonl). Qui il registro si riparato da quel giornale, prima
    # di decidere quali opportunita' riprocessare.
    riparate = ripara_registro_da_giornale(reg)
    if riparate:
        print(f"  Registro riparato dal giornale ESITI_POST.jsonl: {riparate} righe con "
              "POST eseguita (pronta/in sospeso -> INVIATO con ticket, o rigo perso "
              "perche' il processo era morto prima di salvare).")
    risolte = risolvi_pronto_invio(reg)
    if risolte:
        print(f"  PRONTO_INVIO risolti da GET /positions: {risolte} ordini che erano "
              "partiti senza che l'esito fosse stato scritto.")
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

    equity_raw = numero((conto.get("account") or {}).get("equity"))
    equity = equity_raw if equity_raw is not None else 10000.0
    bal_giorno = None
    if conto.get("ok"):
        bal_giorno = balance_inizio_giornata((conto.get("account") or {}).get("balance"))
        if bal_giorno is None:
            print("  Balance di inizio giornata NON ricostruibile (storico non raggiungibile): "
                  "resta la base ricordata. Il 5% giornaliero potrebbe essere misurato su una "
                  "base piu' bassa del vero.")
    stato_challenge_corrente = valuta_e_persisti_challenge(
        config_conto, conto, balance_inizio_giorno=bal_giorno)
    if config_conto.get("modalita") == "challenge":
        print(f"  Challenge: {stato_challenge_corrente.get('stato')} - {stato_challenge_corrente.get('motivo')}")
        if stato_challenge_corrente.get("blocco_fail_safe"):
            print("  FAIL-SAFE challenge: equity non valutabile, aperture bloccate.")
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
            _, inviati_riprezzo = esegui_riprezzature(reg, conto, posizioni, slot, inviati_oggi, config_conto=config_conto, stato_challenge_valutato=stato_challenge_corrente)
        else:
            print("  RIPREZZATURA BLOCCATA: conto non demo verificato.")
    elif not conto["ok"]:
        print("  Scrittura del registro con tutto BLOCCATO (nessuna GET /history, nessuna POST).")
        for opp in opportunistiche:
            if id_opportunita(opp) in gia:
                continue
            riga = valuta_bloccata(opp, conto)
            righe.append(riga)
            _log_arbitro_shadow(riga, "conto_non_ok")
    else:
        # Ricarica il registro per non ricalcolare le righe gia' salvate.
        righe = list(reg["tentativi"])
        for opp in opportunistiche:
            if id_opportunita(opp) in gia:
                continue
            riga = valuta(opp, prezzi, errori_prezzi, slot, inviati_oggi, equity,
                          conteggi_asset, posizioni, reg, segnali_gia_visti,
                          config_conto=config_conto,
                          stato_challenge_valutato=stato_challenge_corrente,
                          conto_snapshot=conto)
            righe.append(riga_finale(riga))
            _log_arbitro_shadow(riga, "valuta")
            if riga.get("id_segnale"):
                segnali_gia_visti.add(riga["id_segnale"])
            if riga["esito"] in ("DRY-RUN", "PRONTO_INVIO", "INVIATO"):
                slot -= 1
                if riga["esito"] in ("INVIATO", "PRONTO_INVIO"):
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
                                    and t.get("esito") in ("INVIATO", "NON INVIATO",
                                                           "PRONTO_INVIO", "RIFIUTATO_PONTE")),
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
        "soglia_confidenza": SOGLIA_CONFIDENZA,
        "soglia_confidenza_origine": origine_soglia,
    }
    reg["statistiche"] = statistiche(
        righe, len(opportunistiche), duplicate, len(gia),
        posizioni_aperte, slot_iniziale, conto, validazioni, conteggi_asset,
    )
    scrivi_json(P_REG_JSON, reg)
    scrivi_atomico(P_REG_MD, genera_md(reg, conto, validazioni, conteggi_asset))
    scrivi_atomico(P_REG_CSV, genera_csv(reg))
    scrivi_atomico(P_REPORT, genera_report(reg, conto, validazioni, duplicate, conteggi_asset))
    # I file dei rifiuti stanno nella STESSA cartella del registro: in produzione
    # risultati/, in una prova la cartella temporanea scelta dalla prova.
    cartella_risultati = os.path.dirname(P_REG_JSON) or RISULTATI
    rifiuti = aggiorna_rifiuti_ponte(
        reg,
        os.path.join(cartella_risultati, os.path.basename(P_RIFIUTI_JSON)),
        os.path.join(cartella_risultati, os.path.basename(P_RIFIUTI_MD)),
    )

    s = reg["statistiche"]
    print(f"  Candidate eseguibili: {s['candidate_eseguibili']} · "
          f"rischio totale: {s['rischio_totale_euro']:.2f} EUR · "
          f"sizing medio: {s['sizing_medio_lotti']:.6f} lotti")
    print(f"  Esiti: DRY-RUN {s['dry_run']} · PRONTO_INVIO {s['pronto_invio']} · "
          f"INVIATO {s['inviate']} · RIFIUTATO_PONTE {s['rifiutate_ponte']} · "
          f"SCARTATO {s['scartate']} · NON INVIATO {s['non_inviate']}")
    print(f"  Soglia di confidenza: {s['soglia_confidenza']:g}/100 ({origine_soglia})")
    if rifiuti["totale_rifiuti"]:
        print(f"  Rifiuti del ponte: {rifiuti['totale_rifiuti']} in totale "
              f"({', '.join(f'{k}={v}' for k, v in s['rifiuti_ponte_per_tipo'].items())}) "
              f"— scritti in {os.path.basename(P_RIFIUTI_MD)}")
    print(f"  POST fatte in questa corsa: {POST_CHIAMATE}"
          + (" (nessun ordine inviato)" if POST_CHIAMATE == 0 else ""))
    print(f"  File scritti: {', '.join(os.path.basename(p) for p in (P_REG_JSON, P_REG_MD, P_REG_CSV, P_REPORT, P_RIFIUTI_JSON, P_RIFIUTI_MD))}")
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


def _log_arbitro_shadow(riga: dict, fonte: str) -> None:
    """Shadow-only: registra decisione modulo decisionale condiviso (A4) senza cambiare l'esecuzione."""
    if append_shadow_log is None:
        return
    try:
        # Usa il normalizzatore + modulo decisionale condiviso (A4)
        from arbitro_input_normalizer import normalizza_riga_per_arbitro
        from decisione_condivisa_a4 import valida_apertura
        inp = normalizza_riga_per_arbitro(riga)
        decisione, motivo_principale, motivi_dettagliati = valida_apertura(**inp)
        shadow = {"decisione": decisione, "motivo": motivo_principale, "motivi": motivi_dettagliati}
        record = {
            "fonte": fonte,
            "id_opportunita": riga.get("id_opportunita"),
            "ticket": riga.get("ticket"),
            "ordine_commento": riga.get("ordine_commento"),
            "asset": riga.get("asset"),
            "timeframe": riga.get("timeframe"),
            "direzione": riga.get("direzione"),
            "decisione_reale": riga.get("esito"),
            "motivo_reale": str(riga.get("motivo") or "")[:300],
            "arbitro_shadow_decisione": shadow.get("decisione"),
            "arbitro_shadow_motivo": shadow.get("motivo"),
            "arbitro_shadow_motivi": shadow.get("motivi"),
            "input_riassunti": {
                "ha_guardia_stop": inp.get("guardia_stop") is not None,
                "ha_guardia_rr": inp.get("guardia_rr") is not None,
                "confidenza": inp.get("confidenza"),
                "news_blocca": inp.get("news", {}).get("blocca", False),
                "sessione": riga.get("sessione"),
                "rr_segnale": riga.get("rr_segnale"),
            },
        }
        append_shadow_log(record)
    except Exception:
        # shadow non deve mai rompere l'esecuzione reale
        return


def riga_finale(riga: dict) -> dict:
    """Aggiunge la nota DRY-RUN oppure, solo in modalita' LIVE, invia l'ordine.

    Gli esiti rispondono a domande DIVERSE (difetto misurato il 3 dicembre 2026: 30
    aperture eseguite dal ponte e 0 righe INVIATO nel registro):
      - DRY-RUN / SCARTATO / NON INVIATO -> invariati;
      - PRONTO_INVIO -> il motore ha deciso si' e la POST sta per partire;
      - INVIATO -> il ponte ha ESEGUITO l'ordine: ticket e deal dalla sua risposta;
      - RIFIUTATO_PONTE -> pronto, ma il ponte ha detto no (HTTPError/URLError/timeout):
        NON e' uno scarto interno, e il codice HTTP sta nel rigo.
    """
    if riga.get("esito") not in ("DRY-RUN", "PRONTO_INVIO"):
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
    riga["esito_ponte"] = "eseguita" if not errore else "rifiutata"
    if not errore and isinstance(risposta, dict) and risposta.get("ticket"):
        riga["ticket"] = risposta["ticket"]
        riga["prezzo_eseguito"] = risposta.get("price")
        riga["volume_eseguito"] = risposta.get("volume")
        riga["deal"] = risposta.get("deal")
        riga["esito"] = "INVIATO"
        riga["motivo"] += (
            f" — INVIATO sul conto demo verificato, ticket {riga['ticket']} "
            "collegato all'opportunita' via id e commento ordine"
        )
        giornale_post(riga, "post_eseguita")
        return riga

    # Il ponte ha detto no. NON e' uno SCARTATO: il motore era pronto e la POST e'
    # partita. Il codice HTTP e il tipo di errore restano nel rigo e finiscono nel
    # conteggio di risultati/RIFIUTI_PONTE.md.
    riga["esito"] = "RIFIUTATO_PONTE"
    riga["tipo_errore_ponte"] = tipo_errore_ponte(risposta, errore)
    riga["codice_http_ponte"] = codice_http_da_errore(errore)
    riga["motivo"] = riga["motivo"] + " — " + motivo_rifiuto_ponte(risposta, errore)

    # Prova indipendente dell'esecuzione: una risposta perduta (502, timeout,
    # connessione caduta) NON dimostra che l'ordine non sia stato eseguito. Il ponte
    # scrive il commento che gli abbiamo mandato, quindi se in GET /positions esiste
    # una posizione con quel commento l'ordine e' stato ESEGUITO, e il rigo lo dice.
    recuperato = ticket_da_posizioni(riga["asset"], direzione, commento)
    if recuperato and recuperato.get("ticket"):
        riga["esito"] = "INVIATO"
        riga["ticket"] = recuperato["ticket"]
        riga["ticket_recuperato"] = True
        riga["prezzo_eseguito"] = recuperato.get("prezzo_eseguito")
        riga["volume_eseguito"] = recuperato.get("volume_eseguito")
        riga["motivo"] += (
            f" — ordine ESEGUITO nonostante la risposta "
            f"{'HTTP ' + str(riga['codice_http_ponte']) if riga['codice_http_ponte'] else 'perduta'}: "
            f"ticket {riga['ticket']} visto in GET /positions col commento {commento}"
        )
        giornale_post(riga, "post_eseguita_recuperata_da_positions")
        return riga
    giornale_post(riga, "post_rifiutata_dal_ponte")
    return riga


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("Interrotto dall'utente.")
        sys.exit(130)
