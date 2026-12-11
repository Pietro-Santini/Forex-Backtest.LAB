#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
motore_apprendimento.py — impara dalle posizioni demo chiuse e corregge i parametri.

SOLA LETTURA dei dati del trade journal: nessun ordine, nessuna modifica diretta a MT5,
nessuna chiamata di rete. Legge:
  risultati/ML_POST_TRADE.json      (motivo reale di chiusura dal broker, sessione,
                                      R realizzato — vedi ml_post_trade.py)
  risultati/REGISTRO_TRADE_LIVE.json (strategia dichiarata all'apertura, regola §12)

L'UNICA scrittura che l'esecutore legge e' risultati/PARAMETRI_STRATEGIA.json: un file
di soli numeri (RR minimo, distanza minima, acceso/spento) per (strategia, asset) e,
quando i dati lo mostrano, per (strategia, asset, sessione). esecutore_demo_live.py lo
legge con parametri_strategia() prima di valutare ogni candidata; se il file manca o non
contiene quella chiave, il comportamento resta IDENTICO a oggi (nessuna regressione).
Questo motore non invia e non modifica nessun ordine da solo.

Richiesta del proprietario (2 dicembre 2026): "fai un'azione, la impari, la metti da
parte, la correggi, la replichi" — un ciclo di apprendimento sulle operazioni reali del
conto demo. Autorizzato a creare varianti nuove di una strategia esistente quando il
campione lo mostra (es. condizionata alla sessione), MAI a inventare indicatori o
pattern dal nulla: ogni variante resta un sottoinsieme misurato di una strategia che
esiste gia' e che ha generato il campione.

Soglia di campione (regola 11, LISTA MAIN): almeno 30 operazioni per indicatore/strategia
prima di qualsiasi miglioramento (correzione, parametro, variante). Sotto soglia il motore
scrive solo la lezione misurata, MAI un parametro: non si corregge nulla sul rumore di
pochi trade. Il valore e' configurabile via env ma ha un pavimento fisso (mai sotto 30).

Uscite (scritte SOLO qui):
  risultati/APPRENDIMENTO_STRATEGIE.json   (tutti i gruppi, misurati, anche sotto soglia)
  risultati/APPRENDIMENTO_STRATEGIE.md     (stessa cosa, leggibile)
  risultati/PARAMETRI_STRATEGIA.json       (SOLO le chiavi prudenti, vedi "tetto di
                                              prudenza" piu' sotto; rigenerato per intero
                                              a ogni corsa — e' generato, non va mai
                                              modificato a mano)

MISURATO (4 dicembre 2026, prima delle cure qui sotto):
- IL MOTORE NON ERA AGGANCIATO A NESSUN CICLO. L'unica esecuzione era il suo selftest
  dentro collauda.sh, che non scrive niente: risultati/PARAMETRI_STRATEGIA.json NON
  esisteva, quindi parametri_strategia() dell'esecutore rispondeva sempre {} e il blocco
  "strategia disattivata dal motore di apprendimento" era codice morto. Cura:
  motore_apprendimento_loop.py (H24, ogni 900 s), registrato nel custode
  (custode_processi.json, voce "motore_apprendimento").
- CHIAVI CHE NON SI INCONTRANO. Il motore raggruppava per
  posizioni[].strategia.nome_formazione, che oggi vale 'dato non disponibile' per tutte le
  65 chiuse: unico gruppo sopra soglia NON_ATTRIBUITA::XAUUSD. L'esecutore cerca invece il
  nome reale della formazione (regola, nome_regola, strategia, nome_formazione). Le due
  chiavi non si incontrerebbero MAI. Misurato: con i dati di oggi il motore generava due
  parametri NON_ATTRIBUITA, uno dei quali "attiva: false" — inutili oggi, pericolosi il
  giorno in cui una chiave simile avesse incontrato un'opportunita' reale. Cura: UNA SOLA
  funzione chiave_strategia() con lo STESSO ordine di campi dell'esecutore, il
  collegamento ticket->segnale col registro, e l'elenco "chiavi_non_corrispondenti" nel
  report: il disallineamento diventa visibile invece che silenzioso.
- NESSUN TETTO DI PRUDENZA. Cura: decidi_gruppo() qui sotto — una chiave NON_ATTRIBUITA,
  un campione sotto soglia, o un nome che non corrisponde a nessuna formazione reale nota
  non generano MAI un parametro; il motivo resta scritto in "parametri_non_generati".

IPOTESI DICHIARATA (4 dicembre 2026): i 7442 tentativi di REGISTRO_TRADE_LIVE.json hanno
tutti ticket nullo — il canale ordini non segna mai ne' INVIATO ne' ticket (voce aperta in
cervello/LISTA-MAIN-PROPRIETARIO.md, in cura in parallelo). Il collegamento
ticket->segnale qui sotto e' scritto e provato: funziona quando i ticket compaiono, e oggi
non attribuisce niente perche' non c'e' niente da collegare.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import os
import statistics
import sys

# Cervello unico di decisione (16A): ogni parametro passa da qui.
try:
    from .cervello_decisioni import applica_guardrail as _applica_guardrail_cervello
    from .cervello_decisioni import decidi_parametri as _decidi_parametri_cervello
except ImportError:  # esecuzione diretta dalla cartella ricerca_strategie
    from cervello_decisioni import applica_guardrail as _applica_guardrail_cervello
    from cervello_decisioni import decidi_parametri as _decidi_parametri_cervello

NON_DISP = "dato non disponibile"
SCHEMA = "motore-apprendimento-1"
NON_ATTRIBUITA = "NON_ATTRIBUITA"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RISULTATI = os.path.join(BASE_DIR, "risultati")
P_ML_POST_TRADE = os.path.join(RISULTATI, "ML_POST_TRADE.json")
P_REGISTRO = os.path.join(RISULTATI, "REGISTRO_TRADE_LIVE.json")
P_OPPORTUNITA = os.path.join(RISULTATI, "OPPORTUNITA_LIVE.json")
OUT_JSON = os.path.join(RISULTATI, "APPRENDIMENTO_STRATEGIE.json")
OUT_MD = os.path.join(RISULTATI, "APPRENDIMENTO_STRATEGIE.md")
OUT_PARAMETRI = os.path.join(RISULTATI, "PARAMETRI_STRATEGIA.json")
DIR_PARAMETRI_STORICO = os.path.join(RISULTATI, "parametri_strategia_storico")
INDICE_PARAMETRI = "INDICE.json"

# Regola 11 (LISTA MAIN): guardia minima per qualsiasi miglioramento.
# La soglia vale per (indicatore/strategia, asset) e anche per le varianti per sessione.
MINIMO_OPERAZIONI_PRIMA_DI_MIGLIORARE = 30
SOGLIA_CAMPIONE = max(
    MINIMO_OPERAZIONI_PRIMA_DI_MIGLIORARE,
    int(os.environ.get("FBL_SOGLIA_APPRENDIMENTO", str(MINIMO_OPERAZIONI_PRIMA_DI_MIGLIORARE))),
)
SOGLIA_CAMPIONE_VARIANTE = max(
    MINIMO_OPERAZIONI_PRIMA_DI_MIGLIORARE,
    int(os.environ.get("FBL_SOGLIA_APPRENDIMENTO_VARIANTE", str(MINIMO_OPERAZIONI_PRIMA_DI_MIGLIORARE))),
)
DIFFERENZA_WINRATE_VARIANTE = 0.15   # 15 punti percentuali, per creare una variante per sessione
RR_MIN_BASE = float(os.environ.get("FBL_RR_MIN", "1.5"))
RR_MIN_TETTO = 3.0
DISTANZA_MIN_PIP_BASE = float(os.environ.get("FBL_DISTANZA_MIN_PIP", "3"))
SOGLIA_SL_SISTEMATICO = 0.60   # frequenza SL sopra cui, con R medio negativo, si spegne

CHIAVE_SEP = "::"

# L'UNICA funzione che decide il nome della strategia. STESSO ordine di campi
# dell'esecutore (esecutore_demo_live.py: campo_strategia / nome_strategia, che poi
# chiamano parametri_strategia()): se i due leggessero campi diversi, le chiavi generate
# qui non incontrerebbero mai quelle cercate di la', e nessun parametro avrebbe effetto.
CAMPI_STRATEGIA = ("regola", "nome_regola", "strategia", "nome_formazione")
# Sottocontenitori in cui lo stesso campo puo' stare, nelle due forme di dato lette qui:
#   - record piatto: un'opportunita' o un tentativo del registro (campo in testa);
#   - record annidato: una posizione di ML_POST_TRADE.json (strategia.nome_formazione,
#     extra.nome_formazione quando la posizione viene dal registro dei tentativi).
CONTENITORI_STRATEGIA = ("", "strategia", "extra")
# Stessi campi di tempo dell'esecutore (tempo_assoluto_candela): il tempo della candela
# e' l'identita' del segnale, mai un indice relativo.
CAMPI_TEMPO_CANDELA = ("barra_utc", "barra_tempo_utc", "candela_utc", "time_open_utc")


def chiave(strategia: str, asset: str, sessione: str | None = None) -> str:
    base = f"{strategia}{CHIAVE_SEP}{asset}"
    return f"{base}{CHIAVE_SEP}{sessione}" if sessione else base


def _leggi_json(percorso: str) -> dict | None:
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def _testo(valore) -> str:
    return valore.strip() if isinstance(valore, str) else ""


def chiave_strategia(record) -> str:
    """Nome della strategia di UN record —- l'unica definizione, condivisa con l'esecutore.

    Legge i campi nell'ordine dichiarato (regola, nome_regola, strategia,
    nome_formazione) sia in testa al record sia dentro ``strategia``/``extra``, cosi'
    funziona con la forma piatta (opportunita', tentativo del registro) e con quella
    annidata (posizione di ML_POST_TRADE.json). Un nome mancante, vuoto o
    'dato non disponibile' NON e' una strategia: resta NON_ATTRIBUITA — mai un nome
    indovinato da altri campi.
    """
    if not isinstance(record, dict):
        return NON_ATTRIBUITA
    for campo in CAMPI_STRATEGIA:
        for contenitore in CONTENITORI_STRATEGIA:
            sorgente = record if not contenitore else record.get(contenitore)
            if not isinstance(sorgente, dict):
                continue
            nome = _testo(sorgente.get(campo))
            if nome and nome != NON_DISP:
                return nome
    return NON_ATTRIBUITA


def e_non_attribuita(nome: str) -> bool:
    """True se il nome NON identifica una strategia reale: e' il tetto di prudenza."""
    t = _testo(nome)
    return (not t) or t == NON_ATTRIBUITA or t == NON_DISP


def normale_direzione(valore) -> int:
    """Direzione normalizzata: 1 BUY/LONG, -1 SELL/SHORT, 0 sconosciuta."""
    if isinstance(valore, bool):
        return 0
    if isinstance(valore, (int, float)) and int(valore) in (1, -1):
        return int(valore)
    testo = str(valore or "").strip().upper()
    if testo in ("1", "LONG", "BUY"):
        return 1
    if testo in ("-1", "SHORT", "SELL"):
        return -1
    return 0


def tempo_assoluto_candela(record: dict) -> str | None:
    """Tempo ASSOLUTO della candela. Mai un indice relativo (barra 0, 1, 2...)."""
    for campo in CAMPI_TEMPO_CANDELA:
        valore = record.get(campo)
        if isinstance(valore, bool) or valore is None:
            continue
        if isinstance(valore, (int, float)):
            return dt.datetime.fromtimestamp(int(valore), dt.timezone.utc).strftime(
                "%Y-%m-%dT%H:%M:%SZ")
        if isinstance(valore, str) and valore.strip():
            testo = valore.strip()
            try:
                dt.datetime.strptime(testo, "%Y-%m-%dT%H:%M:%SZ")
                return testo
            except ValueError:
                continue
    return None


def famiglia_segnale(record: dict) -> tuple | None:
    """Identita' del segnale: (tempo della candela, direzione, strategia con asset).

    STESSA forma di esecutore_demo_live.py::famiglia_segnale: due righe del registro con
    la stessa famiglia sono lo STESSO segnale (due step della scaletta TP), non due segnali
    diversi. Serve a dare un nome stabile al segnale collegato a un ticket.
    """
    if not isinstance(record, dict):
        return None
    tempo = tempo_assoluto_candela(record)
    direzione = normale_direzione(record.get("direzione") or record.get("direzione_testo"))
    strategia = chiave_strategia(record)
    asset = _testo(record.get("asset"))
    if not tempo or direzione not in (1, -1) or e_non_attribuita(strategia) or not asset:
        return None
    return tempo, direzione, f"{strategia}|{asset}"


def indice_registro(tentativi) -> dict:
    """Indice dei segnali del registro: per ticket esatto e per famiglia.

    Conta anche quanti tentativi hanno il ticket e quanti no: e' la misura del canale
    ordini di oggi (tutti nulli), che sta scritta nel report invece di essere un'assenza
    silenziosa.
    """
    per_ticket: dict[str, dict] = {}
    famiglie: dict[tuple, int] = collections.Counter()
    con_ticket = senza_ticket = 0
    for t in tentativi or []:
        if not isinstance(t, dict):
            continue
        ticket = t.get("ticket")
        if ticket in (None, "") or _testo(ticket) == NON_DISP:
            senza_ticket += 1
        else:
            con_ticket += 1
            per_ticket[str(ticket)] = t
        fam = famiglia_segnale(t)
        if fam:
            famiglie[fam] += 1
    return {"per_ticket": per_ticket, "famiglie": dict(famiglie),
            "tentativi": con_ticket + senza_ticket,
            "con_ticket": con_ticket, "senza_ticket": senza_ticket}


def nome_formazione_del_segnale(segnale) -> str:
    """Nome della formazione di un segnale del REGISTRO, letto con la stessa funzione
    condivisa.

    Attenzione, misurato sul registro vero (7493 tentativi): li' il campo ``strategia`` NON
    e' il nome della formazione, e' la CHIAVE §12 'nome|asset' (regola §12, esattamente
    quello che esecutore_demo_live.py::chiave_strategia costruisce). Usare la funzione
    condivisa cosi' com'e' su quel record darebbe "premium_discount|XAUUSD", una chiave che
    l'esecutore non cercherebbe mai. Per leggere il NOME si toglie quel campo: la funzione
    resta UNA sola (stesso ordine regola/nome_regola/strategia/nome_formazione), cambia
    solo il record in ingresso — e su un'opportunita' (che di campo 'strategia' non ha)
    le due danno lo stesso risultato.
    """
    if not isinstance(segnale, dict):
        return NON_ATTRIBUITA
    ripulito = {k: v for k, v in segnale.items() if k != "strategia"}
    return chiave_strategia(ripulito)


def attribuisci_da_registro(posizione: dict, indice: dict | None) -> tuple[str, str] | None:
    """Collega una posizione chiusa al suo segnale nel registro, PER TICKET.

    Restituisce (nome strategia, fonte) oppure None. Strettissimo di proposito: senza il
    ticket esatto non si attribuisce niente — un'opportunita' scelta "perche' i prezzi
    ci assomigliano" e' gia' tentata da ml_post_trade.attribuisci_strategia, che oggi non
    ne trova nessuna, e qui non la si duplica per non inventare attribuzioni.

    Il ticket basta da solo solo se asset e direzione coincidono: un ticket che punta a un
    segnale di un altro asset o dall'altra parte e' un registro sporco, non
    un'attribuzione.
    """
    if not indice or not isinstance(posizione, dict):
        return None
    ticket = posizione.get("ticket")
    if ticket in (None, "") or _testo(ticket) == NON_DISP:
        return None
    segnale = indice["per_ticket"].get(str(ticket))
    if not isinstance(segnale, dict):
        return None
    asset_pos = _testo(posizione.get("asset"))
    asset_reg = _testo(segnale.get("asset"))
    if asset_pos and asset_reg and asset_pos != asset_reg:
        return None
    dir_pos = normale_direzione(posizione.get("direzione"))
    dir_reg = normale_direzione(segnale.get("direzione") or segnale.get("direzione_testo"))
    if dir_pos and dir_reg and dir_pos != dir_reg:
        return None
    nome = nome_formazione_del_segnale(segnale)
    if e_non_attribuita(nome):
        return None
    return nome, "REGISTRO_TRADE_LIVE.json (ticket esatto, asset e direzione verificati)"


def nomi_formazione_reali(opportunita=(), tentativi=()) -> set[str]:
    """I nomi di formazione che esistono DAVVERO oggi: dalle opportunita' del monitor e dai
    tentativi del registro. Se non si conosce nessun nome (file assenti) l'insieme e'
    vuoto e la regola "nome sconosciuto" NON si applica: niente di noto, niente da
    bloccare (fail-safe, nessuna regressione)."""
    nomi: set[str] = set()
    for o in opportunita or []:
        if isinstance(o, dict):
            nome = chiave_strategia(o)
            if not e_non_attribuita(nome):
                nomi.add(nome)
    for t in tentativi or []:
        if isinstance(t, dict):
            nome = nome_formazione_del_segnale(t)
            if not e_non_attribuita(nome):
                nomi.add(nome)
    return nomi


def _opportunita_come_lista(dati) -> list:
    if isinstance(dati, list):
        return dati
    if isinstance(dati, dict):
        return dati.get("opportunita") or []
    return []


def sessione_apertura(pos: dict) -> str | None:
    sess = (pos.get("perche_aperta") or {}).get("sessione")
    if not sess or sess == NON_DISP:
        return None
    return str(sess)


def posizioni_chiuse(ml_post_trade: dict | None) -> list[dict]:
    if not isinstance(ml_post_trade, dict):
        return []
    pos = ml_post_trade.get("posizioni") or []
    return [p for p in pos if isinstance(p, dict) and p.get("stato") == "CHIUSA"
            and isinstance(p.get("esito_reale"), dict)]


def raggruppa(chiuse: list[dict], indice: dict | None = None) -> dict[tuple[str, str], list[dict]]:
    """Raggruppa per (strategia, asset) con la chiave condivisa chiave_strategia().

    Quando il registro collega la posizione a un segnale per ticket esatto, il gruppo usa
    il nome del SEGNALE (il nome vero della formazione): e' l'unico modo perche' la chiave
    generata qui incontri quella che l'esecutore cerca. Senza collegamento la posizione
    resta NON_ATTRIBUITA — mai un nome indovinato da altri campi."""
    gruppi: dict[tuple[str, str], list[dict]] = collections.defaultdict(list)
    for p in chiuse:
        asset = str(p.get("asset") or "")
        if not asset:
            continue
        collegamento = attribuisci_da_registro(p, indice)
        nome = collegamento[0] if collegamento else chiave_strategia(p)
        gruppi[(nome, asset)].append(p)
    return dict(gruppi)


def _motivo_norm(motivo) -> str:
    return str(motivo or "").strip().lower()


def _e_sl(motivo, esito_dichiarato) -> bool:
    m = _motivo_norm(motivo)
    e = str(esito_dichiarato or "").strip().upper()
    if e == "LOSS":
        return True
    if m == "sl":
        return True
    return ("stop loss" in m) or m.startswith("sl ") or m.endswith(" sl") or (" sl " in f" {m} ")


def _e_tp(motivo, esito_dichiarato) -> bool:
    m = _motivo_norm(motivo)
    e = str(esito_dichiarato or "").strip().upper()
    if e == "WIN":
        if m in ("", "none", "null"):
            return True
        return ("tp" in m) or ("take profit" in m) or ("takeprofit" in m) or m == "tp"
    if m == "tp":
        return True
    return ("take profit" in m) or ("takeprofit" in m) or m.startswith("tp ") or m.endswith(" tp") or (" tp " in f" {m} ")


def _e_win(trade: dict) -> bool:
    er = trade.get("esito_reale") or {}
    esito = str(er.get("esito_dichiarato") or "").strip().upper()
    if esito == "WIN":
        return True
    if esito == "LOSS":
        return False
    pnl = er.get("pnl_netto_eur")
    if isinstance(pnl, (int, float)):
        return pnl > 0
    r = er.get("r_realizzato")
    if isinstance(r, (int, float)):
        return r > 0
    return _e_tp(er.get("motivo_broker"), esito) and not _e_sl(er.get("motivo_broker"), esito)


def statistiche(trades: list[dict]) -> dict:
    """Numeri misurati su un gruppo di posizioni chiuse. Nessuna stima oltre il
    campione dato: con 0 trade ogni percentuale e' NON_DISP, non 0%."""
    n = len(trades)
    out = {
        "n_chiuse": n,
        "win_rate": NON_DISP, "sl_rate": NON_DISP, "tp_rate": NON_DISP,
        "r_medio": NON_DISP, "pnl_netto_totale_eur": NON_DISP,
        "durata_media_minuti": NON_DISP,
    }
    if n == 0:
        return out
    r = [t.get("esito_reale", {}).get("r_realizzato") for t in trades
         if isinstance(t.get("esito_reale", {}).get("r_realizzato"), (int, float))]
    pnl = [t.get("esito_reale", {}).get("pnl_netto_eur") for t in trades
           if isinstance(t.get("esito_reale", {}).get("pnl_netto_eur"), (int, float))]
    durate = [t.get("esito_reale", {}).get("durata_minuti") for t in trades
              if isinstance(t.get("esito_reale", {}).get("durata_minuti"), (int, float))]
    win_n = sum(1 for t in trades if _e_win(t))
    sl_n = sum(1 for t in trades if _e_sl((t.get("esito_reale") or {}).get("motivo_broker"), (t.get("esito_reale") or {}).get("esito_dichiarato")))
    tp_n = sum(1 for t in trades if _e_tp((t.get("esito_reale") or {}).get("motivo_broker"), (t.get("esito_reale") or {}).get("esito_dichiarato")))
    out["win_rate"] = round(win_n / n, 4)
    out["sl_rate"] = round(sl_n / n, 4)
    out["tp_rate"] = round(tp_n / n, 4)
    if r:
        out["r_medio"] = round(statistics.fmean(r), 4)
    if pnl:
        out["pnl_netto_totale_eur"] = round(sum(pnl), 2)
    if durate:
        out["durata_media_minuti"] = round(statistics.fmean(durate), 2)
    return out


def decidi_parametro(stat: dict, base_rr_min: float = RR_MIN_BASE,
                      base_distanza: float = DISTANZA_MIN_PIP_BASE) -> dict | None:
    """Decide una correzione per un gruppo SOPRA soglia. None = nessuna correzione
    (campione buono com'e'). Non decide nulla sotto SOGLIA_CAMPIONE: lo verifica il
    chiamante, non questa funzione, cosi' resta testabile in isolamento.

    Regole (dichiarate, nessuna euristica nascosta):
      1) r_medio negativo E sl_rate >= 60% -> spegni (campione mostra perdita
         sistematica, non rumore: sl_rate alto e R medio negativo insieme).
      2) r_medio positivo ma sotto 60% del RR minimo dichiarato -> alza rr_min di
         0,5 (fino al tetto 3.0): il campione mostra che si entra con un target
         raramente raggiunto rispetto al rischio preso.
      3) altrimenti -> nessuna correzione, il campione non giustifica un cambio.
    """
    r_medio = stat.get("r_medio")
    sl_rate = stat.get("sl_rate")
    if not isinstance(r_medio, (int, float)):
        return None
    if r_medio < 0 and isinstance(sl_rate, (int, float)) and sl_rate >= SOGLIA_SL_SISTEMATICO:
        return {"attiva": False,
                "motivo": (f"campione di {stat['n_chiuse']} trade: R medio {r_medio:.2f} negativo "
                           f"con il {sl_rate*100:.0f}% chiuse a stop loss - perdita sistematica, "
                           "non rumore")}
    if 0 <= r_medio < base_rr_min * 0.6:
        nuovo_rr = min(base_rr_min + 0.5, RR_MIN_TETTO)
        if nuovo_rr <= base_rr_min:
            return None
        return {"rr_min": nuovo_rr,
                "motivo": (f"campione di {stat['n_chiuse']} trade: R medio {r_medio:.2f} sotto il "
                           f"60% dell'RR minimo dichiarato ({base_rr_min}) - si restringe l'ingresso "
                           f"a RR >= {nuovo_rr}")}
    return None


def variante_per_sessione(trades: list[dict], stat_gruppo: dict) -> tuple[str, dict, dict] | None:
    """Cerca una sessione con campione sufficiente e winrate chiaramente migliore del
    gruppo intero. Se la trova, resta un SOTTOINSIEME misurato della stessa strategia
    (mai un pattern nuovo inventato). None se nessuna sessione si distingue."""
    win_rate_gruppo = stat_gruppo.get("win_rate")
    if not isinstance(win_rate_gruppo, (int, float)):
        return None
    per_sessione: dict[str, list[dict]] = collections.defaultdict(list)
    for t in trades:
        sess = sessione_apertura(t)
        if sess:
            per_sessione[sess].append(t)
    migliore: tuple[str, dict, dict] | None = None
    for sess, sotto in per_sessione.items():
        if len(sotto) < SOGLIA_CAMPIONE_VARIANTE:
            continue
        stat_sotto = statistiche(sotto)
        wr = stat_sotto.get("win_rate")
        if not isinstance(wr, (int, float)):
            continue
        if wr - win_rate_gruppo >= DIFFERENZA_WINRATE_VARIANTE:
            if migliore is None or wr > migliore[2]["win_rate"]:
                migliore = (sess, stat_sotto, stat_sotto)
    if migliore is None:
        return None
    sess, stat_sotto, _ = migliore
    return sess, stat_sotto, {
        "motivo": (f"sessione {sess}: winrate {stat_sotto['win_rate']*100:.0f}% su "
                   f"{stat_sotto['n_chiuse']} trade, contro {win_rate_gruppo*100:.0f}% del gruppo "
                   "intero - variante creata, resta la stessa strategia solo con il filtro di "
                   "sessione in piu'")
    }


def motivo_blocco_prudenza(strategia: str, stat: dict, nomi_reali: set[str],
                            sopra_soglia: bool) -> str | None:
    """TETTO DI PRUDENZA: perche' QUESTO gruppo non deve generare nessun parametro.

    Restituisce il motivo, oppure None se il gruppo puo' essere parametrizzato. Tre regole,
    tutte dichiarate, nessuna euristica nascosta:
      1. chiave NON_ATTRIBUITA (nome mancante o 'dato non disponibile'): un gruppo senza
         strategia non PUO' decidere niente su una strategia — ed e' il caso in cui una
         decisione automatica spegnerebbe una strategia reale per sbaglio;
      2. campione sotto SOGLIA_CAMPIONE (regola 11: almeno 30 operazioni): non si corregge
         nulla sul rumore di pochi trade (richiesta del proprietario);
      3. nome che non corrisponde a nessuna formazione reale nota: la chiave non
         incontrerebbe mai quella cercata dall'esecutore, quindi il parametro sarebbe
         lettera morta. Se NON si conosce nessun nome reale (file delle opportunita' e
         registro assenti o vuoti) la regola non si applica: niente di noto, niente da
         bloccare — nessuna regressione per chi non ha quei file.
    """
    if e_non_attribuita(strategia):
        return ("chiave NON_ATTRIBUITA: nessun parametro puo' nascere da un gruppo senza "
                "strategia dichiarata (tetto di prudenza)")
    if not sopra_soglia:
        return (f"campione sotto soglia: {stat['n_chiuse']} posizioni chiuse su "
                f"{SOGLIA_CAMPIONE} richieste")
    if nomi_reali and strategia not in nomi_reali:
        return ("nome non presente fra le formazioni reali note: la chiave non corrisponde "
                "a nessuna opportunita' reale")
    return None


# Mappa nomi parametri del motore -> nomi accettati dal cervello (15A).
_PARAMETRO_CERVELLO = {
    "pausa_dopo_stop_minuti": "pausa_dopo_stop",
}
_PRIMA_DEFAULT = {
    "attiva": True,
    "rr_min": RR_MIN_BASE,
    "distanza_min_pip": DISTANZA_MIN_PIP_BASE,
    "pausa_dopo_stop": 0,
    "pausa_dopo_stop_minuti": 0,
}


def _nome_parametro_cervello(parametro: str) -> str:
    return _PARAMETRO_CERVELLO.get(parametro, parametro)


def _prima_default(parametro: str):
    if parametro in _PRIMA_DEFAULT:
        return _PRIMA_DEFAULT[parametro]
    return _PRIMA_DEFAULT.get(_nome_parametro_cervello(parametro))


def decisione_parametro_via_cervello(*, parametro: str, prima, dopo, campione: int,
                                      asset: str, strategia: str, sessione: str | None = None,
                                      motivo: str = "", campione_minimo: int | None = None) -> dict:
    """Passa dal cervello (15A/16A): decisione tracciata con prima/dopo/perche'.

    Il cervello decide se applicare (campione minimo + guardrail). Poi si applica
    anche il guardrail esplicito come cintura di sicurezza. Ritorna la decisione
    finale (mai mutata in place dall'originale del cervello).
    """
    parametro_cervello = _nome_parametro_cervello(parametro)
    soglia = SOGLIA_CAMPIONE if campione_minimo is None else int(campione_minimo)
    contesto = {
        "asset": asset,
        "strategia": strategia,
        "sessione": sessione,
        "parametro": parametro_cervello,
        "prima": prima,
        "dopo": dopo,
        "campione": int(campione),
        "campione_minimo": soglia,
        "motivo": motivo,
        "modulo_origine": "motore_apprendimento",
    }
    decisione = _decidi_parametri_cervello(contesto)
    # 16A: guardrail esplicito come secondo livello (difesa in profondita').
    decisione = _applica_guardrail_cervello(decisione, {
        "campione_minimo": soglia,
    })
    # Manteniamo anche il nome parametro originale per tracciabilita' nel report.
    decisione["parametro_richiesto"] = parametro
    decisione["parametro_cervello"] = parametro_cervello
    decisione["chiave_gruppo"] = chiave(strategia, asset, sessione)
    return decisione


def _applica_correzione_via_cervello(correzione: dict, *, strategia: str, asset: str,
                                      campione: int, sessione: str | None = None,
                                      campione_minimo: int | None = None) -> tuple[dict, list[dict]]:
    """Filtra una correzione attraverso il cervello: ritorna (parametri_applicabili, decisioni).

    Ogni parametro proposto (attiva/rr_min/distanza_min_pip/pausa_dopo_stop_minuti)
    genera una decisione tracciata. Solo quelli approvati entrano nei parametri.
    """
    motivo = str(correzione.get("motivo") or "")
    applicabili: dict = {}
    decisioni: list[dict] = []
    for parametro, valore in correzione.items():
        if parametro == "motivo":
            continue
        prima = _prima_default(parametro)
        decisione = decisione_parametro_via_cervello(
            parametro=parametro,
            prima=prima,
            dopo=valore,
            campione=campione,
            asset=asset,
            strategia=strategia,
            sessione=sessione,
            motivo=motivo,
            campione_minimo=campione_minimo,
        )
        decisioni.append(decisione)
        if decisione.get("applicata"):
            applicabili[parametro] = valore
    # Il motivo resta leggibile accanto ai parametri applicati.
    if applicabili and motivo:
        applicabili["motivo"] = motivo
    return applicabili, decisioni


def costruisci_report(ml_post_trade: dict | None, registro: dict | None = None,
                       opportunita: list | None = None) -> dict:
    """Costruisce il report completo.

    ``registro`` e' il REGISTRO_TRADE_LIVE.json gia' letto; se e' None viene letto da disco
    (P_REGISTRO). Prima veniva letto solo quando mancava l'attribuzione per nome, ma questo
    azzerava le metriche di collegamento ticket anche quando le 104 posizioni erano gia'
    attribuite per nome (bug misurato: 104/104 attribuibili per ticket, report a 0).
    Il registro e' grande ma il motore e' un job batch/manuale.
    ``opportunita`` sono le opportunita' del monitor gia' lette; None = leggerle da disco
    (P_OPPORTUNITA). Servono solo a sapere quali nomi di formazione esistono davvero.
    """
    chiuse = posizioni_chiuse(ml_post_trade)
    if registro is None:
        registro = _leggi_json(P_REGISTRO)
    tentativi = (registro or {}).get("tentativi") or []
    indice = indice_registro(tentativi) if tentativi else None
    if opportunita is None:
        opportunita = _opportunita_come_lista(_leggi_json(P_OPPORTUNITA))
    nomi_reali = nomi_formazione_reali(opportunita, tentativi)
    gruppi = raggruppa(chiuse, indice)
    righe = []
    parametri: dict[str, dict] = {}
    bloccati: list[dict] = []
    corrispondenti: list[dict] = []
    decisioni_cervello: list[dict] = []
    n_collegati = sum(1 for p in chiuse if attribuisci_da_registro(p, indice))
    for (strategia, asset), trades in sorted(gruppi.items()):
        stat = statistiche(trades)
        sopra_soglia = stat["n_chiuse"] >= SOGLIA_CAMPIONE
        correzione = decidi_parametro(stat) if sopra_soglia else None
        riga = {
            "strategia": strategia, "asset": asset, "statistiche": stat,
            "sopra_soglia_campione": sopra_soglia, "soglia_campione": SOGLIA_CAMPIONE,
            "correzione": correzione, "chiave": chiave(strategia, asset),
        }
        motivo_blocco = motivo_blocco_prudenza(strategia, stat, nomi_reali, sopra_soglia)
        riga["motivo_blocco_parametro"] = motivo_blocco
        decisioni_gruppo: list[dict] = []
        variante = None
        if sopra_soglia and not motivo_blocco:
            variante = variante_per_sessione(trades, stat)
            if variante:
                sess, stat_sotto, info = variante
                riga["variante_sessione_creata"] = {
                    "sessione": sess, "statistiche": stat_sotto, **info,
                }
                correzione_variante = {
                    "attiva": True,
                    "rr_min": (decidi_parametro(stat_sotto) or {}).get("rr_min", RR_MIN_BASE),
                    "motivo": info["motivo"],
                }
                applicabili_var, decisioni_var = _applica_correzione_via_cervello(
                    correzione_variante,
                    strategia=strategia,
                    asset=asset,
                    campione=int(stat_sotto.get("n_chiuse") or 0),
                    sessione=sess,
                    campione_minimo=SOGLIA_CAMPIONE_VARIANTE,
                )
                decisioni_gruppo.extend(decisioni_var)
                decisioni_cervello.extend(decisioni_var)
                if applicabili_var:
                    parametri[chiave(strategia, asset, sess)] = applicabili_var
                riga["variante_sessione_creata"]["decisioni_cervello"] = decisioni_var
                riga["variante_sessione_creata"]["parametri_applicati"] = applicabili_var
        if correzione is not None:
            if motivo_blocco:
                bloccati.append({"chiave": chiave(strategia, asset), "strategia": strategia,
                                 "asset": asset, "n_chiuse": stat["n_chiuse"],
                                 "correzione_che_sarebbe_stata": correzione,
                                 "motivo": motivo_blocco})
            else:
                applicabili, decisioni = _applica_correzione_via_cervello(
                    correzione,
                    strategia=strategia,
                    asset=asset,
                    campione=int(stat.get("n_chiuse") or 0),
                )
                decisioni_gruppo.extend(decisioni)
                decisioni_cervello.extend(decisioni)
                riga["decisioni_cervello"] = decisioni
                if applicabili:
                    parametri[chiave(strategia, asset)] = applicabili
                else:
                    # Cervello/guardrail ha bloccato: traccia come non generato.
                    bloccati.append({
                        "chiave": chiave(strategia, asset), "strategia": strategia,
                        "asset": asset, "n_chiuse": stat["n_chiuse"],
                        "correzione_che_sarebbe_stata": correzione,
                        "motivo": "bloccata dal cervello/guardrail",
                        "decisioni_cervello": decisioni,
                    })
        elif motivo_blocco:
            bloccati.append({"chiave": chiave(strategia, asset), "strategia": strategia,
                             "asset": asset, "n_chiuse": stat["n_chiuse"],
                             "motivo": motivo_blocco})
        if e_non_attribuita(strategia) or (nomi_reali and strategia not in nomi_reali):
            corrispondenti.append({
                "chiave": chiave(strategia, asset), "strategia": strategia, "asset": asset,
                "n_chiuse": stat["n_chiuse"],
                "motivo": ("gruppo senza strategia attribuita" if e_non_attribuita(strategia)
                           else "nessuna formazione con questo nome nelle opportunita' e nel "
                                "registro di oggi"),
                "parametro_generato": chiave(strategia, asset) in parametri,
            })
        riga["decisioni_cervello"] = decisioni_gruppo
        righe.append(riga)
    return {
        "schema": SCHEMA,
        "soglia_campione": SOGLIA_CAMPIONE,
        "soglia_campione_variante": SOGLIA_CAMPIONE_VARIANTE,
        "n_posizioni_chiuse_totali": len(chiuse),
        "n_posizioni_collegate_al_segnale": n_collegati,
        "nomi_formazione_reali": sorted(nomi_reali),
        "registro": {"tentativi": indice["tentativi"], "con_ticket": indice["con_ticket"],
                     "senza_ticket": indice["senza_ticket"]} if indice else
                    {"tentativi": 0, "con_ticket": 0, "senza_ticket": 0},
        "gruppi": righe,
        "parametri_generati": parametri,
        "parametri_non_generati": bloccati,
        "chiavi_non_corrispondenti": corrispondenti,
        "decisioni_cervello": decisioni_cervello,
    }


def scrivi_md(report: dict) -> str:
    righe = ["# Apprendimento dalle strategie — generato automaticamente", "",
             f"Posizioni chiuse analizzate: **{report['n_posizioni_chiuse_totali']}**. "
             f"Soglia di campione per correggere un parametro: **{report['soglia_campione']}** trade "
             f"per (strategia, asset); per creare una variante per sessione: "
             f"**{report['soglia_campione_variante']}**.", "",
             f"Posizioni collegate al segnale per ticket esatto: "
             f"**{report['n_posizioni_collegate_al_segnale']}**. "
             f"Formazioni reali note oggi: **{len(report['nomi_formazione_reali'])}** "
             f"({', '.join(sorted(report['nomi_formazione_reali'])[:12])}"
             f"{', ...' if len(report['nomi_formazione_reali']) > 12 else ''}).", ""]
    for g in report["gruppi"]:
        s = g["statistiche"]
        righe.append(f"## {g['strategia']} — {g['asset']}")
        righe.append(f"- Trade chiusi: {s['n_chiuse']} "
                      f"({'sopra' if g['sopra_soglia_campione'] else 'sotto'} soglia)")
        righe.append(f"- Win rate: {s['win_rate']} · SL: {s['sl_rate']} · TP: {s['tp_rate']} · "
                      f"R medio: {s['r_medio']} · P/L netto: {s['pnl_netto_totale_eur']} EUR")
        if g.get("correzione"):
            if g.get("motivo_blocco_parametro"):
                righe.append(f"- **Correzione NON applicata** "
                             f"({g['motivo_blocco_parametro']}): {g['correzione']}")
            else:
                righe.append(f"- **Correzione applicata**: {g['correzione']}")
        elif g["sopra_soglia_campione"]:
            righe.append("- Nessuna correzione: il campione non la giustifica.")
        else:
            righe.append("- Nessuna correzione: campione sotto soglia, solo lezione misurata.")
        if g.get("variante_sessione_creata"):
            v = g["variante_sessione_creata"]
            righe.append(f"- **Variante creata per sessione {v['sessione']}**: {v['motivo']}")
        righe.append("")
    if report["chiavi_non_corrispondenti"]:
        righe.append("## Chiavi che non corrispondono a nessuna opportunita' reale")
        righe.append("")
        righe.append("Qui il disallineamento fra il motore e l'esecutore si vede, invece di "
                     "sparire in silenzio: sono i gruppi la cui chiave l'esecutore non "
                     "cerchera' mai.")
        righe.append("")
        for v in report["chiavi_non_corrispondenti"]:
            righe.append(f"- `{v['chiave']}` — {v['n_chiuse']} trade, {v['motivo']}; "
                         f"parametro generato: {'si' if v['parametro_generato'] else 'no'}")
        righe.append("")
    if not report["parametri_generati"]:
        righe.append("## Nessun parametro generato")
        righe.append("")
        righe.append("Nessun gruppo ha superato insieme la soglia di campione e il tetto di "
                     "prudenza: il file dei parametri resta vuoto e il comportamento "
                     "dell'esecutore e' IDENTICO a quello di prima.")
        righe.append("")
    return "\n".join(righe)


def _sha256_testo(testo: str) -> str:
    import hashlib
    return hashlib.sha256(testo.encode("utf-8")).hexdigest()


def _json_dump_atomico(percorso: str, dati: dict) -> None:
    os.makedirs(os.path.dirname(percorso) or ".", exist_ok=True)
    tmp = percorso + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, percorso)


def _leggi_indice(dir_storico: str) -> dict:
    percorso = os.path.join(dir_storico, INDICE_PARAMETRI)
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            dati = json.load(f)
        if isinstance(dati, dict) and isinstance(dati.get("versioni"), list):
            return dati
    except (OSError, ValueError):
        pass
    return {"schema": "parametri-strategia-indice-1", "versione_corrente": 0, "versioni": []}


def _scrivi_indice(dir_storico: str, indice: dict) -> None:
    os.makedirs(dir_storico, exist_ok=True)
    _json_dump_atomico(os.path.join(dir_storico, INDICE_PARAMETRI), indice)


def lista_versioni(dir_storico: str | None = None) -> list:
    dir_storico = dir_storico or DIR_PARAMETRI_STORICO
    indice = _leggi_indice(dir_storico)
    versioni = indice.get("versioni")
    return versioni if isinstance(versioni, list) else []


def _nome_snapshot(versione: int) -> str:
    return f"v{int(versione):04d}.json"


def scrivi_parametri_versionato(report: dict, percorso_parametri: str | None = None,
                                dir_storico: str | None = None) -> dict:
    """Scrive PARAMETRI_STRATEGIA.json in modo versionato e reversibile.

    - mantiene il campo top-level parametri invariato (compatibilita esecutore);
    - aggiunge versione/generato_utc/fonte_sha256/conteggi;
    - salva snapshot in storico + INDICE.json append-only;
    - scrittura atomica (temp + replace).

    Comportamento deciso (MSG-0314): un report VALIDO con 0 parametri sovrascrive a vuoto.
    Ora e reversibile via rollback.
    """
    percorso_parametri = percorso_parametri or OUT_PARAMETRI
    dir_storico = dir_storico or DIR_PARAMETRI_STORICO
    if not isinstance(report, dict):
        raise ValueError("report non valido (non dict)")
    parametri = report.get("parametri_generati")
    if not isinstance(parametri, dict):
        raise ValueError("report non valido: parametri_generati mancante o non dict")

    os.makedirs(os.path.dirname(percorso_parametri) or ".", exist_ok=True)
    os.makedirs(dir_storico, exist_ok=True)
    indice = _leggi_indice(dir_storico)
    versione = int(indice.get("versione_corrente") or 0) + 1
    generato_utc = dt.datetime.now(dt.timezone.utc).isoformat()
    fonte_sha256 = _sha256_testo(json.dumps(report, ensure_ascii=False, sort_keys=True, default=str))
    payload = {
        "schema": SCHEMA,
        "versione": versione,
        "generato_utc": generato_utc,
        "fonte_sha256": fonte_sha256,
        "conteggi": {
            "parametri_generati": len(parametri),
            "gruppi": len(report.get("gruppi") or []),
            "parametri_non_generati": len(report.get("parametri_non_generati") or []),
        },
        "parametri": parametri,
    }
    nome_snap = _nome_snapshot(versione)
    snap_path = os.path.join(dir_storico, nome_snap)
    _json_dump_atomico(snap_path, payload)
    _json_dump_atomico(percorso_parametri, payload)
    voce_indice = {
        "versione": versione,
        "generato_utc": generato_utc,
        "tipo": "applicazione",
        "file": nome_snap,
        "fonte_sha256": fonte_sha256,
        "n_parametri": len(parametri),
    }
    indice["versione_corrente"] = versione
    indice.setdefault("versioni", []).append(voce_indice)
    _scrivi_indice(dir_storico, indice)
    return {"versione": versione, "snapshot": snap_path, "parametri": len(parametri)}


def rollback_parametri(versione_target, percorso_parametri: str | None = None,
                       dir_storico: str | None = None) -> dict:
    """Ripristina una versione precedente (atomico) creando una NUOVA versione di rollback."""
    percorso_parametri = percorso_parametri or OUT_PARAMETRI
    dir_storico = dir_storico or DIR_PARAMETRI_STORICO
    indice = _leggi_indice(dir_storico)
    versioni = indice.get("versioni") or []
    if not versioni:
        raise ValueError("nessuna versione disponibile per il rollback")
    corrente = int(indice.get("versione_corrente") or versioni[-1]["versione"])
    if versione_target == "ultima":
        precedenti = [int(v["versione"]) for v in versioni if int(v["versione"]) < corrente]
        if not precedenti:
            raise ValueError("nessuna versione precedente alla corrente")
        target = max(precedenti)
    else:
        target = int(versione_target)
    snap_path = os.path.join(dir_storico, _nome_snapshot(target))
    try:
        with open(snap_path, "r", encoding="utf-8") as f:
            snap = json.load(f)
    except (OSError, ValueError) as e:
        raise ValueError(f"snapshot versione {target} non leggibile: {e}") from e
    if not isinstance(snap, dict) or not isinstance(snap.get("parametri"), dict):
        raise ValueError(f"snapshot versione {target} non valido")

    nuova_versione = corrente + 1
    generato_utc = dt.datetime.now(dt.timezone.utc).isoformat()
    payload = {
        "schema": SCHEMA,
        "versione": nuova_versione,
        "generato_utc": generato_utc,
        "fonte_sha256": _sha256_testo(json.dumps(snap.get("parametri"), ensure_ascii=False, sort_keys=True, default=str)),
        "conteggi": {
            "parametri_generati": len(snap.get("parametri") or {}),
            "gruppi": (snap.get("conteggi") or {}).get("gruppi"),
            "parametri_non_generati": (snap.get("conteggi") or {}).get("parametri_non_generati"),
        },
        "parametri": snap["parametri"],
        "rollback_da_versione": corrente,
        "rollback_a_versione": target,
    }
    nome_snap = _nome_snapshot(nuova_versione)
    _json_dump_atomico(os.path.join(dir_storico, nome_snap), payload)
    _json_dump_atomico(percorso_parametri, payload)
    voce_indice = {
        "versione": nuova_versione,
        "generato_utc": generato_utc,
        "tipo": "rollback",
        "file": nome_snap,
        "ripristinata_versione": target,
        "rollback_da_versione": corrente,
        "n_parametri": len(snap.get("parametri") or {}),
    }
    indice["versione_corrente"] = nuova_versione
    indice.setdefault("versioni", []).append(voce_indice)
    _scrivi_indice(dir_storico, indice)
    return {"versione": nuova_versione, "ripristinata_versione": target, "rollback_da_versione": corrente}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--lista-versioni", action="store_true", help="Elenca le versioni dei parametri")
    ap.add_argument("--rollback", metavar="N|ultima", help="Ripristina una versione precedente dei parametri")
    ap.add_argument("--ispeziona", action="store_true", help="Mostra la decisione esecutore per strategia/asset (read-only)")
    ap.add_argument("--strategia", default=None, help="Nome formazione per --ispeziona")
    ap.add_argument("--asset", default=None, help="Asset per --ispeziona")
    ap.add_argument("--sessione", default=None, help="Sessione opzionale per --ispeziona")
    args = ap.parse_args(argv)

    if args.selftest:
        return _selftest()

    if args.lista_versioni:
        versioni = lista_versioni()
        if not versioni:
            print("Nessuna versione parametri trovata.")
            return 0
        for v in versioni:
            print(json.dumps(v, ensure_ascii=False))
        return 0

    if args.rollback:
        target = args.rollback
        if target != "ultima":
            try:
                target = int(target)
            except ValueError:
                raise SystemExit(f"versione rollback non valida: {args.rollback}")
        esito = rollback_parametri(target)
        print(json.dumps(esito, ensure_ascii=False))
        return 0

    if args.ispeziona:
        if not args.strategia or not args.asset:
            raise SystemExit("--ispeziona richiede --strategia e --asset")
        dati = _leggi_json(OUT_PARAMETRI)
        parametri = dati.get("parametri") if isinstance(dati, dict) and isinstance(dati.get("parametri"), dict) else {}
        chiave_spec = f"{args.strategia}::{args.asset}::{args.sessione}" if args.sessione else None
        chiave_asset = f"{args.strategia}::{args.asset}"
        voce = {}
        chiave_usata = None
        if chiave_spec and chiave_spec in parametri and isinstance(parametri.get(chiave_spec), dict):
            voce = parametri[chiave_spec]
            chiave_usata = chiave_spec
        elif chiave_asset in parametri and isinstance(parametri.get(chiave_asset), dict):
            voce = parametri[chiave_asset]
            chiave_usata = chiave_asset
        bloccata = bool(isinstance(voce, dict) and voce.get("attiva") is False)
        out = {
            "strategia": args.strategia,
            "asset": args.asset,
            "sessione": args.sessione,
            "chiave_usata": chiave_usata,
            "bloccata": bloccata,
            "voce": voce,
            "versione_parametri": dati.get("versione") if isinstance(dati, dict) else None,
        }
        print(json.dumps(out, ensure_ascii=False))
        return 0

    ml_post_trade = _leggi_json(P_ML_POST_TRADE)
    report = costruisci_report(ml_post_trade)
    os.makedirs(RISULTATI, exist_ok=True)
    _json_dump_atomico(OUT_JSON, report)
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write(scrivi_md(report))
    esito_param = scrivi_parametri_versionato(report)
    print(f"Gruppi analizzati: {len(report['gruppi'])} . "
          f"parametri generati: {len(report['parametri_generati'])} . "
          f"posizioni chiuse: {report['n_posizioni_chiuse_totali']} . "
          f"collegate al segnale: {report['n_posizioni_collegate_al_segnale']} . "
          f"chiavi senza riscontro: {len(report['chiavi_non_corrispondenti'])} . "
          f"versione parametri: {esito_param['versione']}")
    return 0


# ------------------------------------------------------------------ selftest


def _trade(esito, motivo_broker, r, sessione="Londra (08-13)", asset="XAUUSD",
           strategia=NON_DISP, pnl=10.0, durata=30.0, ticket=None):
    return {
        "stato": "CHIUSA", "asset": asset, "ticket": ticket,
        "strategia": {"nome_formazione": strategia},
        "perche_aperta": {"sessione": sessione},
        "esito_reale": {"esito_dichiarato": esito, "motivo_broker": motivo_broker,
                         "r_realizzato": r, "pnl_netto_eur": pnl, "durata_minuti": durata},
    }


def _tentativo(ticket, nome_formazione, asset="XAUUSD", direzione="SELL",
               barra="2026-12-03T10:00:00Z"):
    """Forma VERA di un tentativo del registro: `strategia` e' la chiave §12 'nome|asset',
    NON il nome della formazione (misurato: 4788 tentativi su 7442 la portano)."""
    return {
        "ticket": ticket, "asset": asset, "direzione_testo": direzione,
        "barra_utc": barra, "nome_formazione": nome_formazione,
        "strategia": f"{nome_formazione}|{asset}",
    }


def _selftest() -> int:
    casi = []

    def prova(nome, cond):
        casi.append((nome, bool(cond)))

    # 1) chiave() e NON_ATTRIBUITA
    prova("01 chiave senza sessione", chiave("StrategiaX", "XAUUSD") == "StrategiaX::XAUUSD")
    prova("02 chiave con sessione",
          chiave("StrategiaX", "XAUUSD", "Londra") == "StrategiaX::XAUUSD::Londra")

    # 2bis) chiave_strategia(): UNA sola funzione, lo STESSO ordine di campi dell'esecutore
    prova("03 campo piatto: nome_formazione",
          chiave_strategia({"nome_formazione": "choch_mss"}) == "choch_mss")
    prova("04 campo piatto: regola vince su nome_formazione",
          chiave_strategia({"regola": "regola_madre", "nome_regola": "seconda",
                            "strategia": "terza", "nome_formazione": "quarta"}) == "regola_madre")
    prova("05 campo piatto: nome_regola vince su strategia e nome_formazione",
          chiave_strategia({"nome_regola": "seconda", "strategia": "terza",
                            "nome_formazione": "quarta"}) == "seconda")
    prova("06 campo piatto: strategia vince su nome_formazione",
          chiave_strategia({"strategia": "terza", "nome_formazione": "quarta"}) == "terza")
    prova("07 record annidato di ML_POST_TRADE",
          chiave_strategia({"strategia": {"nome_formazione": "sweep_liquidita"}}) == "sweep_liquidita")
    prova("08 record del registro: extra.nome_formazione",
          chiave_strategia({"extra": {"nome_formazione": "fvg_ifvg"}}) == "fvg_ifvg")
    prova("09 nome assente -> NON_ATTRIBUITA", chiave_strategia({}) == NON_ATTRIBUITA)
    prova("10 'dato non disponibile' -> NON_ATTRIBUITA",
          chiave_strategia({"strategia": {"nome_formazione": NON_DISP}}) == NON_ATTRIBUITA)
    prova("11 e_non_attribuita riconosce i nomi vuoti",
          e_non_attribuita("") and e_non_attribuita(NON_DISP) and e_non_attribuita(NON_ATTRIBUITA)
          and not e_non_attribuita("choch_mss"))

    # 5) statistiche su zero trade: NON_DISP, non 0
    s0 = statistiche([])
    prova("05 zero trade -> win_rate non disponibile", s0["win_rate"] == NON_DISP)

    # 6) statistiche misurate
    trades = [_trade("WIN", "TP", 2.0), _trade("WIN", "TP", 2.0), _trade("LOSS", "SL", -1.0)]
    s = statistiche(trades)
    prova("06 win_rate 2/3", abs(s["win_rate"] - 2 / 3) < 1e-3)
    prova("07 sl_rate 1/3", abs(s["sl_rate"] - 1 / 3) < 1e-3)
    prova("08 r_medio", abs(s["r_medio"] - (2.0 + 2.0 - 1.0) / 3) < 1e-9)

    # 9) decidi_parametro: perdita sistematica -> spegni
    stat_persa = {"n_chiuse": 30, "r_medio": -0.4, "sl_rate": 0.7}
    corr = decidi_parametro(stat_persa)
    prova("09 perdita sistematica -> attiva False", corr is not None and corr["attiva"] is False)

    # 10) decidi_parametro: R medio basso ma positivo -> alza RR minimo
    stat_debole = {"n_chiuse": 30, "r_medio": 0.5, "sl_rate": 0.3}
    corr2 = decidi_parametro(stat_debole, base_rr_min=1.5)
    prova("10 R medio debole -> rr_min alzato", corr2 is not None and corr2["rr_min"] == 2.0)

    # 11) decidi_parametro: buon campione -> nessuna correzione
    stat_buona = {"n_chiuse": 30, "r_medio": 2.0, "sl_rate": 0.2}
    prova("11 buon campione -> nessuna correzione", decidi_parametro(stat_buona) is None)

    # 12) decidi_parametro: R medio None -> nessuna correzione (dato non disponibile)
    prova("12 r_medio non numerico -> nessuna correzione",
          decidi_parametro({"n_chiuse": 30, "r_medio": NON_DISP, "sl_rate": 0.5}) is None)

    # 13) variante per sessione: una sessione molto migliore -> variante creata
    # (regola 11: la sessione deve avere almeno SOGLIA_CAMPIONE_VARIANTE operazioni)
    molti = ([_trade("WIN", "TP", 2.0, sessione="Londra (08-13)") for _ in range(SOGLIA_CAMPIONE_VARIANTE)]
             + [_trade("LOSS", "SL", -1.0, sessione="Tokyo (00-08)") for _ in range(12)]
             + [_trade("WIN", "TP", 2.0, sessione="Tokyo (00-08)") for _ in range(3)])
    stat_molti = statistiche(molti)
    v = variante_per_sessione(molti, stat_molti)
    prova("13 variante trovata per Londra", v is not None and v[0] == "Londra (08-13)")

    # 14) variante per sessione: nessuna differenza -> nessuna variante
    uniforme = [_trade("WIN", "TP", 2.0, sessione="Londra (08-13)") for _ in range(10)] + \
               [_trade("WIN", "TP", 2.0, sessione="Tokyo (00-08)") for _ in range(10)]
    prova("14 nessuna differenza -> nessuna variante",
          variante_per_sessione(uniforme, statistiche(uniforme)) is None)

    # 15) raggruppa: NON_ATTRIBUITA e asset diversi separati
    misti = [_trade("WIN", "TP", 1.0, asset="XAUUSD"), _trade("WIN", "TP", 1.0, asset="EURUSD")]
    gr = raggruppa(misti, indice=None)
    prova("15 raggruppa per asset separa i gruppi", len(gr) == 2)

    # 15bis) collegamento ticket -> segnale
    indice = indice_registro([_tentativo("T1", "choch_mss", asset="XAUUSD", direzione="SELL"),
                              _tentativo("T2", "sweep_liquidita", asset="XAUUSD"),
                              _tentativo(None, "nessun_ticket", asset="EURUSD")])
    prova("16 ticket esatto -> attribuisce",
          attribuisci_da_registro(_trade("LOSS", "SL", -1.0, ticket="T1"),
                                  indice)[0] == "choch_mss")
    prova("17 ticket assente -> nessuna attribuzione",
          attribuisci_da_registro(_trade("LOSS", "SL", -1.0, ticket=None), indice) is None)
    prova("18 ticket sconosciuto -> nessuna attribuzione",
          attribuisci_da_registro(_trade("LOSS", "SL", -1.0, ticket="T99"), indice) is None)
    prova("19 ticket di un altro asset -> nessuna attribuzione",
          attribuisci_da_registro(_trade("LOSS", "SL", -1.0, asset="EURUSD", ticket="T1"),
                                  indice) is None)
    prova("20 indice conta i tentativi senza ticket",
          indice["tentativi"] == 3 and indice["con_ticket"] == 2 and indice["senza_ticket"] == 1)

    # 21) costruisci_report: sotto soglia -> nessun parametro generato
    report_sotto = costruisci_report({"posizioni": trades}, registro={}, opportunita=[])
    prova("21 sotto soglia -> nessun parametro", report_sotto["parametri_generati"] == {})

    # 22) TETTO DI PRUDENZA: sopra soglia ma chiave NON_ATTRIBUITA -> nessun parametro
    persi = [_trade("LOSS", "SL", -1.0, asset="GBPUSD") for _ in range(SOGLIA_CAMPIONE)]
    report_sopra = costruisci_report({"posizioni": persi}, registro={}, opportunita=[])
    prova("22 sopra soglia ma NON_ATTRIBUITA -> nessun parametro",
          report_sopra["parametri_generati"] == {})
    bloccati = report_sopra["parametri_non_generati"]
    prova("23 il blocco e' dichiarato, non silenzioso",
          len(bloccati) == 1 and "NON_ATTRIBUITA" in bloccati[0]["motivo"])
    prova("24 il disallineamento e' scritto nel report",
          any(v["strategia"] == NON_ATTRIBUITA for v in
              report_sopra["chiavi_non_corrispondenti"]))
    prova("25 il report dichiara le formazioni reali note",
          report_sopra["nomi_formazione_reali"] == [])

    # 26) con il registro che collega i ticket, il parametro ha la chiave della strategia VERA
    collegati = [_trade("LOSS", "SL", -1.0, asset="GBPUSD", ticket=f"P{i}") for i in range(SOGLIA_CAMPIONE)]
    registro_collegato = {"tentativi": [_tentativo(f"P{i}", "choch_mss", asset="GBPUSD",
                                                   direzione="SELL") for i in range(SOGLIA_CAMPIONE)]}
    report_collegato = costruisci_report({"posizioni": collegati}, registro=registro_collegato)
    prova("26 ticket collegato -> gruppo con il nome vero",
          any(g["strategia"] == "choch_mss" for g in report_collegato["gruppi"]))
    prova("27 posizioni collegate contate",
          report_collegato["n_posizioni_collegate_al_segnale"] == SOGLIA_CAMPIONE)
    prova("28 con il nome vero e nomi noti il parametro nasce",
          "choch_mss" in report_collegato["nomi_formazione_reali"] and
          report_collegato["parametri_generati"])

    # 29) nome che non corrisponde a nessuna formazione reale -> lettera morta, bloccato
    sconosciuto = [_trade("LOSS", "SL", -1.0, asset="GBPUSD", strategia="fantasia")
                   for _ in range(SOGLIA_CAMPIONE)]
    report_fantasia = costruisci_report({"posizioni": sconosciuto}, registro={},
                                    opportunita=[{"nome_formazione": "choch_mss"}])
    prova("29 nome sconosciuto -> nessun parametro", report_fantasia["parametri_generati"] == {})
    prova("30 motivo: formazione reale non trovata",
          any("formazioni reali" in str(v.get("motivo", "")) for v in
              report_fantasia["parametri_non_generati"]))

    # 31) ml_post_trade assente/malformato -> report vuoto, nessun crash
    report_vuoto = costruisci_report(None, registro={}, opportunita=[])
    prova("31 input assente -> nessun gruppo", report_vuoto["gruppi"] == [])
    prova("32 report vuoto ha comunque i campi nuovi",
          report_vuoto["chiavi_non_corrispondenti"] == [] and
          report_vuoto["parametri_non_generati"] == [])

    # 33) scrivi_md non lancia eccezioni e contiene il nome strategia
    md = scrivi_md(report_sopra)
    prova("33 md contiene la strategia", NON_ATTRIBUITA in md)
    prova("34 md elenca le chiavi senza riscontro", "non corrispondono" in md.lower())

    passati = sum(1 for _, ok in casi if ok)
    for nome, ok in casi:
        print(f"{'PASS' if ok else 'FAIL'}  {nome}")
    print(f"SELFTEST: {passati}/{len(casi)} passati")
    return 0 if passati == len(casi) else 1


if __name__ == "__main__":
    sys.exit(main())
