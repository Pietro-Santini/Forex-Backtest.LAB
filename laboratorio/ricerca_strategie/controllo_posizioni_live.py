#!/usr/bin/env python3
"""Controllo H24 delle posizioni demo, con chiusura automatica su invalidazione misurata.

REGOLA §14, AGGIORNATA il 4 dicembre 2026 per precisa decisione del proprietario:
  «è l'analista che decide come interpretare, io ti sto dando spunti su come deve
   ragionare le chiusure e gli spostamenti, comunque sì chiudi in generale se la
   struttura è rotta e si sta invalidando».
  - la chiusura e' ammessa se: conto demo verificato, struttura INVALIDATA CON MISURA
    (livello rotto, chiusura ultima candela, soglia in pip), interruttore
    FBL_CHIUSURA_AUTOMATICA=1, tetto giornaliero non raggiunto. Decisione dell'analista,
    con motivo numerico scritto; la perdita NON e' piu' un divieto in questo caso;
  - senza invalidazione misurata resta il comportamento predefinito: solo in profitto
    (e solo con segnale di cambio sessione + progresso sufficiente), altrimenti osservato;
  - su conto reale NON si agisce: si scrive il motivo e ci si ferma (fail-closed);
  - ogni esito, anche il rifiuto, viene journalato.

REGOLA DI INVALIDAZIONE (dichiarata, non dedotta):
  si leggono le ultime N candele M1 COMPLETE del broker. Per un BUY, l'ingresso
  e' considerato invalido se la chiusura dell'ultima candela completa scende
  sotto il minimo delle N-1 candele precedenti; per un SELL se sale sopra il
  massimo delle precedenti. La rottura deve superare 0,1 pip (rumore), con pip
  letto dal manifesto; se il pip non e' noto la soglia e' 0 e questo e' scritto
  nel motivo. Con meno della meta' delle candele richieste: "dato non disponibile".

Endpoint usati (letti in sola lettura da installer_build/build/bridge.py):
  GET  :8000/health, /account, /positions
  GET  :8001/history?symbol=...&timeframe=M1&count=...
  POST :8000/order/close  {"ticket": int}

Uso:
  python laboratorio/ricerca_strategie/controllo_posizioni_live.py
  python laboratorio/ricerca_strategie/controllo_posizioni_live.py --selftest
  pytest laboratorio/ricerca_strategie/controllo_posizioni_test.py -q

Variabili d'ambiente (default dichiarati):
  FBL_CHIUSURA_AUTOMATICA   "1" abilita la CHIUSURA; qualsiasi altro valore = solo proposte
  FBL_STOP_AUTOMATICO       "1" abilita gli spostamenti di stop (break-even, trailing,
                             allineamento di gruppo); qualsiasi altro valore = solo proposte
  FBL_MAX_CHIUSURE_AUTO     20  tetto di chiusure automatiche al giorno
  FBL_FINESTRA_CANDELE      20  candele M1 complete usate per la struttura
  FBL_LOGIN_DEMO / FBL_SERVER_DEMO  valori demo attesi (misurati il 30/11/2026)

DUE INTERRUTTORI, NON UNO (4 dicembre 2026): prima del 4 dicembre un solo interruttore
(FBL_CHIUSURA_AUTOMATICA) comandava INSIEME la chiusura anticipata e lo spostamento degli
stop: spento uno, restavano entrambe le cure vere calcolate e mai eseguite. Ora sono due
campi distinti, letti dal pannello da controllo_posizioni_loop.py come gia' faceva
FBL_CHIUSURA_AUTOMATICA: generale.chiusuraAutomatica governa la chiusura,
generale.breakEvenTrailing governa break-even/trailing/allineamento stop. Entrambi ACCESI
di default nel pannello (se il pannello non ha mai salvato nulla, o lo ha salvato prima che
esistesse il secondo interruttore). Dal modulo, anche FBL_CHIUSURA_AUTOMATICA e' ACCESO di
default (4 dicembre 2026, decisione proprietario; allineato al pannello/loop): le guardie
(demo verificata, invalidazione MISURATA, tetto giornaliero) restano obbligatorie. Per una
prova manuale senza scritture impostare esplicitamente FBL_CHIUSURA_AUTOMATICA=0.

GIORNALE DEGLI ESITI, UN FILE PER GIORNO (4 dicembre 2026): salva() accumula in
risultati/controllo_posizioni_eventi_YYYY-MM-DD.json TUTTE le azioni del giorno - tentate,
accettate e rifiutate - con il motivo intero e l'esito HTTP della chiamata (codice e testo),
mai troncati. Misurato il 3 dicembre 2026: controllo_posizioni_eventi.json era `[]` alle
23:35 dopo 9.075 giri dello stesso giorno, perche' salva() lo riscriveva con i SOLI eventi
nuovi del giro (spesso zero): le decisioni RIFIUTATE dal ponte risultavano invisibili (nel
log del loop, che tiene solo le ultime 6 righe di stdout per giro, restano 19 righe
"rifiutato" del 3 dicembre: 14 struttura rotta, 4 break-even, 1 cambio sessione - il totale
vero era piu' alto, ed e' proprio questo il punto). controllo_posizioni_eventi.json resta
com'era (gli eventi dell'ultimo giro) per non cambiare il contratto di chi lo legge; la
verita' completa della giornata sta nel file del giorno.

GIRI SENZA STRUTTURA (4 dicembre 2026): corsa() conta nel rapporto i giri in cui il feed
storico non ha risposto (struttura non valutabile: "dato non disponibile"), cosi'
l'autonomia mancata per mancanza dati si vede invece di sparire - 27 giri su 9.075 il
3 dicembre 2026, con 169 errori di connessione al feed nello stesso giorno. Senza dati non
si agisce (fail-safe), ma il numero deve essere scritto, non dedotto.

NOTA SULLA REGOLA §12 (R48, 2 dicembre 2026): §12 vieta aperture multiple non
dichiarate come scaletta TP per la coppia (strategia, asset, direzione). Questo
script NON apre mai posizioni: chiude (POST /order/close/batch) o sposta lo stop
loss (POST /order/modify) di posizioni che MT5 riporta gia' aperte. §12 quindi
non puo' essere violata da qui, per costruzione - non c'e' nessun punto del
codice che crea una posizione. Resta vero l'equivalente dal lato chiusura: ogni
decisione e' presa PER TICKET (identificativo unico assegnato dal broker), mai
per "strategia+asset" aggregati, cosi' non si chiude/modifica mai una posizione
diversa da quella decisa. L'allineamento SL di gruppo (decidi_allinea_stop) non
crea né chiude posizioni: sposta solo lo stop di ticket gia' esistenti.

NOTA SULLA REGOLA §13 (R48): demo_ok() verifica, prima di qualunque azione,
/health.status, /health.mt5_account.server, /account.reale, /account.trade_mode,
/account.login e /account.server contro i valori demo attesi - fail-closed su
qualunque campo mancante o discorde. E' il controllo PIU' rigido fra quelli del
progetto (esecutore_demo_live.py si ferma su reale/trade_mode; qui si controlla
anche login e server esatti), quindi non e' stato indebolito né duplicato con
una logica diversa.

NOTA SULLE SOGLIE DEL BOT (R48): FBL_RR_MIN, FBL_MAX_POSIZIONI_PER_ASSET,
FBL_MAX_ORDINI_GIORNO e FBL_DISTANZA_MIN_PIP (esecutore_demo_live.py) governano
SE aprire un nuovo ordine (rapporto rischio/rendimento, tetto posizioni per
asset, tetto ordini al giorno, distanza minima entry-stop). Questo script non
apre ordini: non c'e' "rapporto R/R" o "distanza entry-stop" da verificare su
una posizione che esiste gia' con il suo SL/TP dichiarati dal broker, e il suo
MAX_CHIUSURE e' un tetto sulle CHIUSURE automatiche, concettualmente diverso dal
tetto sugli ORDINI nuovi di FBL_MAX_ORDINI_GIORNO. Riusare quei nomi qui
creerebbe un falso collegamento fra due regole indipendenti; si e' preferito
lasciarli dove sono e lo si dichiara qui invece di far credere a una lettura
isolata dal resto del bot.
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
SISTEMA = QUI.parent.parent

sys.path.insert(0, str(QUI))
try:
    from chiudi_sessione_live import (  # noqa: E402
        LOGIN_ATTESO,
        SERVER_ATTESO,
        carica_convenzioni,
        leggi_m1,
        leggi_posizioni,
        numero,
        pl_netto_euro,
        verifica_conto,
    )
except ImportError as exc:  # pratica: se il modulo non c'e', il programma si ferma
    raise SystemExit(f"modello condiviso non importabile: {exc}")

try:
    from cervello_decisioni import decidi_gestione as _cervello_decidi_gestione  # type: ignore
except Exception:  # fail-safe: modulo cervello opzionale, mai bloccare il controllo
    _cervello_decidi_gestione = None

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

BRIDGE = "http://127.0.0.1:8000"
URL_CLOSE = BRIDGE + "/order/close"
URL_CLOSE_BATCH = BRIDGE + "/order/close/batch"
URL_MODIFY = BRIDGE + "/order/modify"
STATO = RISULTATI / "controllo_posizioni_stato.json"
EVENTI_JSON = RISULTATI / "controllo_posizioni_eventi.json"
EVENTI_MD = RISULTATI / "controllo_posizioni_eventi.md"
# CURA del 4 dicembre 2026: un file eventi PER GIORNO, in accumulo (append), cosi' il
# giornale della giornata sopravvive ai giri che non producono eventi nuovi.
EVENTI_GIORNO_PREFISSO = "controllo_posizioni_eventi_"

ABILITATO = os.environ.get("FBL_CHIUSURA_AUTOMATICA", "1") == "1"  # default ACCESO (decisione proprietario 4/12/2026; allineato a loop/pannello)
# Secondo interruttore (4 dicembre 2026): comanda SOLO gli spostamenti di stop
# (break-even, trailing, allineamento di gruppo), non la chiusura.
STOP_ABILITATO = os.environ.get("FBL_STOP_AUTOMATICO", "0") == "1"
MAX_CHIUSURE = int(os.environ.get("FBL_MAX_CHIUSURE_AUTO", "20"))
FINESTRA = int(os.environ.get("FBL_FINESTRA_CANDELE", "20"))
TIMEOUT = 10

SCHEMA_STATO = "controllo-posizioni-stato-1"
SCHEMA_EVENTO = "controllo-posizioni-evento-1"
# Cambia quando cambia la regola di lettura dei campi (es. side invece di type),
# cosi' le nuove decisioni non vengono soppresse dal dedup delle prove precedenti.
VERSIONE_REGOLA = 2
NON_DISP = "dato non disponibile"


# ---------------------------------------------------------------------------
# funzioni pure: testabili senza rete e senza ordini
# ---------------------------------------------------------------------------

def demo_ok(health: object, account: object) -> tuple[bool, list[str]]:
    """Fail-closed: demo solo se /health e /account dichiarano entrambi demo."""
    motivi: list[str] = []
    if not isinstance(health, dict) or str(health.get("status", "")).lower() != "ok":
        motivi.append("/health status non ok")
    else:
        h = health.get("mt5_account")
        if isinstance(h, dict) and h.get("server") and "demo" not in str(h["server"]).lower():
            motivi.append("/health mt5_account.server non demo")
    if not isinstance(account, dict) or not account:
        motivi.append("/account non leggibile")
    else:
        if account.get("reale") is not False:
            motivi.append(f"reale={account.get('reale')!r} non e' False")
        if str(account.get("trade_mode", "")).strip().lower() not in ("0", "demo"):
            motivi.append(f"trade_mode={account.get('trade_mode')!r} non e' 0/demo")
        if "demo" not in str(account.get("server", "")).lower():
            motivi.append("/account server non demo")
        if str(account.get("login") or "") != LOGIN_ATTESO:
            motivi.append(f"login {account.get('login')!r} diverso da quello demo atteso {LOGIN_ATTESO}")
        if str(account.get("server") or "") != SERVER_ATTESO:
            motivi.append(f"server {account.get('server')!r} diverso da quello demo atteso {SERVER_ATTESO}")
    return (not motivi), motivi


def candele_complete(candele: list[dict], ora_ts: int | None = None) -> list[dict]:
    """Solo candele M1 Chiuse: una candela e' completa a time+60 <= adesso."""
    if ora_ts is None:
        ora_ts = int(time.time())
    valide = []
    for c in candele:
        t = numero(c.get("t") if "t" in c else c.get("time"), False)
        h = numero(c.get("h") if "h" in c else c.get("high"))
        low = numero(c.get("l") if "l" in c else c.get("low"))
        close = numero(c.get("c") if "c" in c else c.get("close"))
        if None in (t, h, low, close) or h < low or t + 60 > ora_ts:
            continue
        valide.append({"t": int(t), "h": h, "l": low, "c": close})
    valide.sort(key=lambda x: x["t"])
    return valide


def lato_posizione(pos: dict) -> str | None:
    """Lato letto dal campo dichiarato, mai dedotto dal profitto.

    Il ponte /positions dichiara ``side: "BUY"|"SELL"`` (misurato il 30/11/2026);
    ``type`` e' mantenuto per compatibilita' con altre fonti MT5.
    """
    lato = pos.get("side")
    if isinstance(lato, str):
        s = lato.strip().lower()
        if s in ("buy", "long", "0"):
            return "buy"
        if s in ("sell", "short", "1"):
            return "sell"
    tipo = pos.get("type")
    if isinstance(tipo, str):
        t = tipo.strip().lower()
        if "buy" in t:
            return "buy"
        if "sell" in t:
            return "sell"
    if tipo == 0:
        return "buy"
    if tipo == 1:
        return "sell"
    return None


def valuta_struttura(pos: dict, candele: list[dict], pip: float | None = None,
                     finestra: int = FINESTRA, ora_ts: int | None = None) -> dict:
    """Invalidazione misurata. Ritorna sempre numeri e un motivo esplicito."""
    lato = lato_posizione(pos)
    complete = candele_complete(candele, ora_ts)
    esito = {
        "lato": lato or NON_DISP,
        "candele_complete": len(complete),
        "finestra_richiesta": finestra,
        "invalidata": None,
        "riferimento": None,
        "chiusura_ultima": None,
        "soglia_rumore": (0.1 * pip) if isinstance(pip, (int, float)) and pip > 0 else 0.0,
        "pip": pip,
        "motivo": "",
    }
    if lato is None:
        esito["motivo"] = f"lato della posizione {NON_DISP}: nessuna conclusione"
        return esito
    min_necessarie = max(4, finestra // 2)
    if len(complete) < min_necessarie + 1:
        esito["motivo"] = (f"{NON_DISP}: {len(complete)} candele complete, "
                           f"ne servono {min_necessarie + 1}")
        return esito

    ultima = complete[-1]
    precedenti = complete[-(finestra + 1):-1]
    soglia = esito["soglia_rumore"]
    if lato == "buy":
        riferimento = min(c["l"] for c in precedenti)
        rotta = ultima["c"] < riferimento - soglia
        tipo_rif = "minimo"
    else:
        riferimento = max(c["h"] for c in precedenti)
        rotta = ultima["c"] > riferimento + soglia
        tipo_rif = "massimo"

    esito.update({
        "invalidata": bool(rotta),
        "riferimento": round(riferimento, 8),
        "chiusura_ultima": round(ultima["c"], 8),
        "barra_utc": datetime.fromtimestamp(ultima["t"], tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "motivo": (f"{tipo_rif} delle {len(precedenti)} candele precedenti = {riferimento:.8g}; "
                   f"chiusura ultima completa = {ultima['c']:.8g}; "
                   f"rottura {'sopra' if rotta else 'non raggiunta'} soglia {soglia:.8g} "
                   f"({'0,1 pip' if soglia else 'pip non noto: soglia 0'})"),
    })
    return esito


def invalidazione_misurata(struttura: dict) -> bool:
    """Vero solo se l'invalidazione porta i SUOI NUMERI (livello rotto, chiusura dell'ultima
    candela completa, soglia). Un flag `invalidata: true` senza quei numeri NON è una misura:
    chiudere in perdita su quello sarebbe chiudere su una opinione. Fail-safe esplicito."""
    if not isinstance(struttura, dict) or struttura.get("invalidata") is not True:
        return False
    return (isinstance(struttura.get("riferimento"), (int, float))
            and isinstance(struttura.get("chiusura_ultima"), (int, float)))


def decidi(pl: float, struttura: dict, demo: bool, abilitato: bool,
           cap_rimanente: int, vicino_sessione: bool = False,
           progresso_target: float | None = None,
           chiudi_prima_sessione: bool = False,
           motivo_sessione: str | None = None) -> dict:
    """La decisione: chiusa solo se demo + profitto + invalidazione + interruttore + cap.

    PRECISAZIONE DEL PROPRIETARIO (4 dicembre 2026, notte): «è l'analista che decide come
    interpretare, io ti sto dando spunti su come deve ragionare le chiusure e gli
    spostamenti, comunque sì chiudi in generale se la struttura è rotta e si sta
    invalidando». Quindi con l'invalidazione MISURATA la chiusura è ammessa anche in
    perdita (decisione dell'analista, motivo numerico); il «solo in profitto» resta per
    tutti gli altri casi.
    RICHIESTO DAL PROPRIETARIO (1 dicembre 2026, notte): chiusura anticipata prima del
    cambio sessione (Sydney/Tokyo/Londra/NewYork), «sempre a favore, mai a sfavore» - decido
    io la regola, lasciandogli piena liberta' sul "come": si chiude in anticipo SOLO una
    posizione gia' in profitto che ha gia' percorso almeno il 60% della distanza fino al
    proprio take profit, ed e' per questo gia' esposta al rischio di spread che si allarga
    proprio nei minuti attorno al cambio sessione (fenomeno reale e misurabile su MT5 stesso,
    citato dal proprietario). Non tocca MAI una posizione in perdita (stessa regola 14), ne'
    una appena aperta o lontana dal target (li' chiudere prima non sarebbe "a favore", sarebbe
    rinunciare a un guadagno non ancora maturato) - quelle restano SOLO alla regola di
    invalidazione struttura, gia' sopra. Questa e' una ragione di chiusura IN PIU', mai in
    meno: se la struttura e' gia' rotta, vince quella decisione (motivo piu' specifico)."""
    motivi: list[str] = []
    if not demo:
        return {"azione": "rifiutato", "motivo": "conto non demo verificato: nessuna azione"}
    invalidata = struttura.get("invalidata")
    struttura_rotta = invalidata is True
    if not struttura_rotta:
        # Nessuna rottura di struttura: l'UNICA altra ragione per chiudere in anticipo e' il
        # cambio sessione con un profitto gia' vicino al target, mai altro.
        if (chiudi_prima_sessione and vicino_sessione and pl > 0
                and isinstance(progresso_target, (int, float)) and progresso_target >= SOGLIA_PROGRESSO_SESSIONE):
            if not abilitato:
                return {"azione": "proposta", "motivo":
                        f"cambio sessione imminente, P/L +{pl:.2f} EUR a {progresso_target*100:.0f}% "
                        "del target; chiusura non inviata perche' FBL_CHIUSURA_AUTOMATICA non e' 1"}
            if cap_rimanente <= 0:
                return {"azione": "proposta", "motivo":
                        f"cambio sessione imminente, P/L +{pl:.2f} EUR a {progresso_target*100:.0f}% "
                        f"del target; tetto giornaliero di {MAX_CHIUSURE} chiusure raggiunto"}
            return {"azione": "da_chiudere", "motivo":
                    f"cambio sessione imminente: P/L netto +{pl:.2f} EUR gia' al "
                    f"{progresso_target*100:.0f}% della distanza dal target - si blocca il "
                    "guadagno prima dell'allargamento dello spread, struttura ancora regge"
                    + (f" | segnale sessione: {motivo_sessione}" if motivo_sessione else "")}
        if invalidata is None:
            return {"azione": "osservato", "motivo": struttura.get("motivo") or NON_DISP}
        return {"azione": "osservato", "motivo": "struttura regge: " + struttura["motivo"]}
    if pl <= 0 and not invalidazione_misurata(struttura):
        # Nessuna misura: proposta, non chiusura. Chiudere in perdita qui sarebbe chiudere
        # su un'opinione, e il motivo lo dice.
        return {"azione": "proposta", "motivo":
                "struttura rotta ma invalidazione non MISURATA (mancano livello rotto, "
                "chiusura dell'ultima candela completa o soglia): solo proposta, la "
                "chiusura in perdita richiede la misura"}
    if pl <= 0:
        # PRECISAZIONE DEL PROPRIETARIO (4 dicembre 2026, testuale): «è l'analista che decide
        # come interpretare, io ti sto dando spunti su come deve ragionare le chiusure e gli
        # spostamenti, comunque sì chiudi in generale se la struttura è rotta e si sta
        # invalidando». Quindi la chiusura in perdita NON è più vietata quando l'invalidazione
        # è MISURATA: è una decisione dell'analista, non un interruttore fisso, e il motivo
        # scritto porta i numeri. La regola «solo in profitto» resta per tutti gli altri casi.
        if not abilitato:
            return {"azione": "proposta", "motivo":
                    f"struttura rotta e in invalidazione, P/L {pl:.2f} EUR; chiusura non "
                    "inviata perche' FBL_CHIUSURA_AUTOMATICA non e' 1"}
        if cap_rimanente <= 0:
            return {"azione": "proposta", "motivo":
                    f"struttura rotta e in invalidazione, P/L {pl:.2f} EUR; tetto giornaliero "
                    f"di {MAX_CHIUSURE} chiusure raggiunto"}
        motivi.append("struttura rotta e in invalidazione - decisione analista")
        mis = (f"livello rotto {struttura.get('riferimento')}, "
               f"chiusura ultima candela {struttura.get('chiusura_ultima')}, "
               f"soglia {struttura.get('pip')} pip")
        motivi.append(mis)
        motivi.append(f"P/L {pl:.2f} EUR: chiusura in perdita ammessa per invalidazione "
                      "misurata - decisione dell'analista")
        if motivo_sessione:
            # Il segnale temporale e' un DATO della decisione, non un gate: qui non blocca
            # nulla, entra nel motivo accanto alla misura della struttura.
            motivi.append(f"segnale sessione: {motivo_sessione}")
        return {"azione": "da_chiudere", "motivo": " | ".join(motivi)}
    # 11A+/12A (4 dicembre 2026, decisione proprietario): vicino al TP (progresso >= 60%)
    # e struttura cambia/rotta => take profit anticipato, con motivo NUMERICO. Se non si
    # chiude (interruttore spento / tetto), la proposta porta gli stessi numeri e il PASSO
    # 2ter puo' applicare stop profit di protezione (mai peggiorare lo stop).
    vicino_tp = isinstance(progresso_target, (int, float)) and progresso_target >= SOGLIA_VICINO_TP
    progress_pct = f"{progresso_target * 100:.1f}%" if isinstance(progresso_target, (int, float)) else NON_DISP
    misura = (f"livello rotto {struttura.get('riferimento')}, "
              f"chiusura ultima candela {struttura.get('chiusura_ultima')}, "
              f"soglia {struttura.get('soglia_rumore')}")
    if not abilitato:
        prefisso = "take profit anticipato" if vicino_tp else "struttura rotta"
        return {"azione": "proposta", "motivo":
                f"{prefisso}: progresso verso TP {progress_pct} (soglia {SOGLIA_VICINO_TP*100:.0f}%), "
                f"P/L +{pl:.2f} EUR, {misura}; chiusura non inviata perche' "
                "FBL_CHIUSURA_AUTOMATICA non e' 1"}
    if cap_rimanente <= 0:
        prefisso = "take profit anticipato" if vicino_tp else "struttura rotta"
        return {"azione": "proposta", "motivo":
                f"{prefisso}: progresso verso TP {progress_pct} (soglia {SOGLIA_VICINO_TP*100:.0f}%), "
                f"P/L +{pl:.2f} EUR, {misura}; tetto giornaliero di "
                f"{MAX_CHIUSURE} chiusure raggiunto"}
    if vicino_tp:
        motivi.append("take profit anticipato: vicino al TP e struttura cambiata")
        motivi.append(f"progresso verso TP {progress_pct} >= soglia {SOGLIA_VICINO_TP*100:.0f}%")
    motivi.append(f"struttura rotta: {struttura['motivo']}")
    motivi.append(misura)
    motivi.append(f"P/L netto +{pl:.2f} EUR, demo verificata, interruttore acceso")
    return {"azione": "da_chiudere", "motivo": " | ".join(motivi)}


# Quota minima della distanza verso il take profit gia' percorsa, perche' valga la pena
# bloccare il guadagno prima del cambio sessione invece di lasciar correre la posizione.
# 0.6 = gia' oltre meta' strada: sotto quella soglia chiudere "a favore" non e' credibile
# (si rinuncerebbe a un guadagno ancora tutto da fare), sopra lo spread che si allarga nei
# minuti del cambio sessione pesa di piu' del poco che resta fino al target.
SOGLIA_PROGRESSO_SESSIONE = 0.6
# 12A (4 dicembre 2026, decisione proprietario): "vicino al TP" = progresso verso il target
# >= 60% (0.6). Usato per la chiusura anticipata / stop profit intelligente quando la
# struttura cambia: sotto questa soglia non si anticipa per "vicinanza al TP" (fail-safe).
SOGLIA_VICINO_TP = 0.6
# Finestra temporale attorno al cambio sessione, in minuti, dichiarata in UN posto solo
# (il pannello la cambia, il codice la legge da qui): 1 minuto è il valore salvato oggi dal
# proprietario. La regola è "N minuti PRIMA" del cambio, non dopo.
FINESTRA_MINUTI_SESSIONE_DEFAULT = 1
# Fonte canonica: sessioni_mercato.py (DST-aware, ora Roma). Le costanti UTC qui sotto
# restano SOLO come riferimento invernale/compatibilita'; la decisione usa la conversione
# DST-aware per l'istante, eliminando lo scarto di 1 ora Roma/UTC in CEST.
try:
    from sessioni_mercato import (
        SESSIONI_TRADING_UTC_INVERNALE as _SESSIONI_CANONICHE_INVERNALI,
        vicino_cambio_sessione as _vicino_cambio_sessione_canonico,
    )
    SOGLIE_SESSIONI_UTC_DEFAULT = {
        k: f"{v['start']}-{v['end']}" for k, v in _SESSIONI_CANONICHE_INVERNALI.items()
    }
except Exception:
    SOGLIE_SESSIONI_UTC_DEFAULT = {
        "sydney": "22:00-07:00", "tokyo": "00:00-09:00",
        "londra": "08:00-17:00", "newyork": "13:00-22:00",
    }
    _vicino_cambio_sessione_canonico = None


def progresso_verso_target(pos: dict) -> float | None:
    """Quota (0..1, puo' superare 1 se il prezzo e' andato oltre il TP) della distanza fra
    apertura e take profit gia' percorsa dal prezzo attuale. None se manca un dato dichiarato
    (TP non impostato, o prezzi non numerici): mai un numero inventato."""
    apertura = pos.get("price_open")
    attuale = pos.get("price_current")
    tp = pos.get("tp")
    if not all(isinstance(v, (int, float)) for v in (apertura, attuale, tp)) or not tp:
        return None
    distanza_totale = tp - apertura
    if distanza_totale == 0:
        return None
    return (attuale - apertura) / distanza_totale


def _minuti_da_mezzanotte_utc(hhmm: str) -> int | None:
    try:
        h, m = hhmm.strip().split(":")
        return int(h) * 60 + int(m)
    except (ValueError, AttributeError):
        return None


def vicino_cambio_sessione(ora_ts: int, sessioni: dict | None = None,
                           finestra_minuti: int = 15) -> tuple[bool, str]:
    """True se adesso (UTC) cade nei `finestra_minuti` PRIMA dell'apertura O della chiusura di
    una sessione dichiarata. La regola e' "N minuti PRIMA" del cambio, non dopo. Le finestre
    canoniche sono dichiarate in ora di Roma e convertite in UTC per l'istante (DST-aware),
    eliminando lo scarto CET/CEST di 1 ora. Se il pannello passa sessioni con `dst` che indica
    Roma, i valori HH:MM sono interpretati come ora locale Roma; altrimenti come UTC (compat)."""
    if _vicino_cambio_sessione_canonico is not None:
        return _vicino_cambio_sessione_canonico(ora_ts, sessioni=sessioni,
                                                finestra_minuti=finestra_minuti)
    sessioni = sessioni or SOGLIE_SESSIONI_UTC_DEFAULT
    adesso = datetime.fromtimestamp(ora_ts, tz=timezone.utc)
    adesso_min = adesso.hour * 60 + adesso.minute
    for nome, fascia in sessioni.items():
        if nome in ("finestraMinuti", "dst") or not isinstance(fascia, str) or "-" not in fascia:
            continue
        inizio_s, fine_s = fascia.split("-", 1)
        for confine, etichetta in ((inizio_s, "apertura"), (fine_s, "chiusura")):
            confine_min = _minuti_da_mezzanotte_utc(confine)
            if confine_min is None:
                continue
            mancano = (confine_min - adesso_min) % 1440
            if mancano <= finestra_minuti:
                return True, (f"{etichetta} sessione {nome} tra {mancano} minuti "
                              "(UTC, prima del cambio)")
    return False, "nessun cambio sessione entro la finestra prima del cambio"

def leggi_finestra_sessione(dati_pannello: dict | None) -> int:
    """La finestra in minuti PRIMA del cambio sessione, letta dal pannello se c'è
    (sessioni.finestraMinuti) e limitata a un intervallo credibile (1..240). Senza pannello
    o valore assente/storto resta il DEFAULT dichiarato nel modulo, in un posto solo."""
    valore = None
    if isinstance(dati_pannello, dict):
        sessioni = dati_pannello.get("sessioni")
        if isinstance(sessioni, dict):
            grezzo = sessioni.get("finestraMinuti")
            if isinstance(grezzo, (int, float)) and int(grezzo) > 0:
                valore = int(grezzo)
    if valore is None:
        return FINESTRA_MINUTI_SESSIONE_DEFAULT
    return max(1, min(240, valore))


# ===================== ALLINEAMENTO STOP LOSS DI GRUPPO =====================
# RICHIESTO dal proprietario (1 dicembre 2026, notte fonda): quando piu' posizioni dello
# stesso asset/lato hanno lo stop loss su prezzi DIVERSI e sono gia' in profitto, con la
# struttura ancora confermata valida verso il target, spostare TUTTI gli stop allo stesso
# livello - quello PIU' VICINO all'entrata, cioe' quello che farebbe perdere MENO se il
# trend si invertisse. Un passo intermedio rispetto al break-even: se il BE non e' ancora
# scattato, questo abbassa comunque il rischio residuo. Dichiarato esplicitamente a passi:
# questa e' la PRIMA cura (allineamento); il proprietario ha gia' detto che il resto (quando
# rivalutare, se portare anche oltre l'entrata) resta da affinare in una sessione futura.
SOGLIA_PROGRESSO_ALLINEA_STOP = 0.3


def livello_sl_piu_vicino(gruppo: list[dict]) -> float | None:
    """Fra le posizioni di un gruppo (stesso asset, stesso lato), lo stop loss PIU' VICINO
    all'entrata = quello che perderebbe MENO se toccato. Per un BUY e' lo SL piu' alto
    (piu' vicino al prezzo attuale dall'alto); per un SELL e' lo SL piu' basso. None se
    nessuna posizione del gruppo ha uno stop loss dichiarato - mai un numero inventato."""
    if not gruppo:
        return None
    lato = lato_posizione(gruppo[0])
    if lato is None:
        return None
    sl_validi = [p.get("sl") for p in gruppo if isinstance(p.get("sl"), (int, float)) and p.get("sl")]
    if not sl_validi:
        return None
    return max(sl_validi) if lato == "buy" else min(sl_validi)


def decidi_allinea_stop(gruppo: list[dict], invalidata_per_ticket: dict,
                        progresso_per_ticket: dict) -> dict | None:
    """Decide se allineare gli stop loss del gruppo (stesso asset+lato). None = non fare
    niente, per uno qualunque di questi motivi (dichiarati nel codice, mai un'eccezione
    silenziosa): meno di 2 posizioni; stop gia' tutti sullo stesso livello o nessuno
    dichiarato; ANCHE UNA SOLA posizione del gruppo in perdita (mai muovere SL "a favore" se
    il gruppo nel complesso non lo e'); struttura non confermata esplicitamente valida per
    ANCHE UNA SOLA posizione (None = dato non disponibile conta come "non valida": fail-safe,
    non si tocca senza conferma); progresso verso il target sotto SOGLIA_PROGRESSO_ALLINEA_STOP
    per anche una sola posizione."""
    if len(gruppo) < 2:
        return None
    sl_attuali = {p.get("ticket"): p.get("sl") for p in gruppo}
    sl_distinti = {v for v in sl_attuali.values() if isinstance(v, (int, float)) and v}
    if len(sl_distinti) < 2:
        return None
    for p in gruppo:
        ticket = p.get("ticket")
        if pl_netto_euro(p) <= 0:
            return None
        if invalidata_per_ticket.get(ticket) is not False:
            return None
        progresso = progresso_per_ticket.get(ticket)
        if not isinstance(progresso, (int, float)) or progresso < SOGLIA_PROGRESSO_ALLINEA_STOP:
            return None
    nuovo_sl = livello_sl_piu_vicino(gruppo)
    if nuovo_sl is None:
        return None
    tickets_da_spostare = [t for t, sl in sl_attuali.items() if sl != nuovo_sl]
    if not tickets_da_spostare:
        return None
    return {
        "nuovo_sl": nuovo_sl, "tickets": tickets_da_spostare,
        "motivo": (f"allineamento stop loss: tutte le posizioni del gruppo gia' in profitto, "
                   f"struttura confermata valida verso il target, stop spostato al livello "
                   f"gia' usato da almeno una posizione del gruppo e piu' vicino all'entrata "
                   f"({nuovo_sl:.5g}) per ridurre il rischio residuo"),
    }


# ===================== BREAK-EVEN E TRAILING AUTOMATICI =====================
# RICHIESTO dal proprietario (3 dicembre 2026): break-even e trailing stop VERI e automatici
# su ogni posizione, non solo per il gruppo. Alla domanda su quale soglia usare per il
# break-even, la risposta e' stata esplicita: «non è mai una regola fissa [...] deve seguire
# degli schemi, validità, seguire il trend e far riferimento ai punti importanti sul mercato
# del posizionamento delle candele nello storico, punti di liquidità» — quindi NESSUNA
# percentuale fissa del target (quella era solo una mia proposta, scartata). La regola usa
# invece l'unita' di rischio GIA' dichiarata dal broker per quella posizione (distanza
# apertura-stop, il classico "1R"), misurata su quanto e' stato percorso A FAVORE, insieme
# alla struttura (lo stesso riferimento usato per l'invalidazione, §14 sopra: il punto di
# liquidita'/swing piu' recente) — mai un numero isolato dal resto della regola.
#
# Alla domanda sul trailing, la risposta e' stata netta: «Segue la struttura ICT
# (intelligente)» — quindi NON una distanza fissa in pip, ma lo stesso riferimento di
# struttura di valuta_struttura(), che si stringe solo quando il mercato avanza a favore
# (mai un passo all'indietro).
SOGLIA_R_BREAKEVEN = float(os.environ.get("FBL_SOGLIA_R_BREAKEVEN", "1.0"))


def distanza_r(pos: dict) -> float | None:
    """|price_open - sl| dichiarato ORA dal broker per questa posizione: l'unita' di rischio
    (1R) su cui si misura l'avanzamento verso il break-even. None se il broker non ha (piu')
    un SL dichiarato - mai un numero inventato: senza uno stop non esiste un'unita' di
    rischio da cui misurare, e un trade senza stop non puo' andare in break-even da solo."""
    apertura = pos.get("price_open")
    sl = pos.get("sl")
    if not isinstance(apertura, (int, float)) or not isinstance(sl, (int, float)) or not sl:
        return None
    return abs(apertura - sl)


def progresso_r(pos: dict) -> float | None:
    """Quanti multipli di R si sono gia' percorsi A FAVORE (negativo = contro). None se manca
    il prezzo attuale, il lato o l'unita' di rischio (vedi distanza_r)."""
    r = distanza_r(pos)
    if r is None or r == 0:
        return None
    apertura, attuale = pos.get("price_open"), pos.get("price_current")
    if not isinstance(apertura, (int, float)) or not isinstance(attuale, (int, float)):
        return None
    lato = lato_posizione(pos)
    if lato is None:
        return None
    segno = 1 if lato == "buy" else -1
    return segno * (attuale - apertura) / r


def leggi_cambi(fetch, valuta_conto: str | None) -> dict:
    """I cambi dalla valuta del conto a quelle in cui gli strumenti quotano.

    Serve per tradurre una commissione in EUR in una distanza di PREZZO (vedi costi_uscita.py).
    Si chiede al ponte una coppia per valuta, e quello che non risponde resta FUORI dal dict: a
    quel punto `distanza_pareggio_netto` ritorna None e il break-even torna al comportamento di
    prima, dichiarato nel motivo. Mai un cambio inventato: su USDJPY usare EURUSD invece di
    EURJPY sbaglia il pareggio di centosessanta volte, e senza dare errore.
    """
    conto = (valuta_conto or "EUR").strip().upper() or "EUR"
    cambi = {conto: 1.0}
    for valuta in ("USD", "JPY", "GBP", "CHF"):
        if valuta == conto:
            continue
        try:
            q = get_json(fetch, f"{BRIDGE}/quote?symbol={conto}{valuta}")
        except Exception:
            continue
        prezzo = q.get("bid") if isinstance(q, dict) else None
        if isinstance(prezzo, (int, float)) and prezzo > 0:
            cambi[valuta] = float(prezzo)
    return cambi


# Il controllo delle posizioni legge SOLO candele M1 (vedi `leggi_m1`): il timeframe con cui
# misurare la scala del mercato per il guadagno di break-even e' quindi M1, dichiarato qui e non
# indovinato dentro la chiamata. Se un giorno questo giro leggesse un altro timeframe, questa
# costante va cambiata con esso, altrimenti il guadagno resterebbe tarato sul timeframe sbagliato.
TIMEFRAME_CONTROLLO = "M1"


def movimento_a_favore(pos: dict) -> float | None:
    """Quanto prezzo la posizione ha GIA' percorso A FAVORE, in prezzo. None se manca un dato,
    0 o negativo se e' in perdita.

    Serve come TETTO al guadagno di break-even: si blocca una frazione di quello che il mercato
    ha concesso, non di quello che si spera (vedi QUOTA_PERCORSO in costi_uscita.py)."""
    apertura, attuale = pos.get("price_open"), pos.get("price_current")
    lato = lato_posizione(pos)
    if lato is None or not isinstance(apertura, (int, float)) or not isinstance(attuale, (int, float)):
        return None
    segno = 1 if lato == "buy" else -1
    return segno * (attuale - apertura)


def calcola_stop_di_pareggio(asset, lato: str, apertura: float, pip: float | None,
                             cambi, timeframe: str | None = None,
                             movimento_percorso: float | None = None):
    """Lo stop di pareggio NETTO da costi_uscita, o None se non e' calcolabile.

    L'import sta dentro la funzione di proposito: questo file gira H24 sul PC del proprietario,
    e un modulo in piu' importato in testa che un giorno non c'e' fermerebbe la gestione delle
    posizioni aperte. Senza costi_uscita si torna al comportamento di prima, dichiarato nel
    motivo, invece di non girare affatto.
    """
    try:
        from costi_uscita import stop_di_pareggio
    except Exception:
        return None
    try:
        return stop_di_pareggio(asset, lato, apertura, pip, cambi,
                                timeframe=timeframe or TIMEFRAME_CONTROLLO,
                                movimento_percorso=movimento_percorso)
    except Exception:
        return None


def decidi_breakeven(pos: dict, struttura: dict, pip: float | None,
                     cambi=None) -> dict | None:
    """None = nessuna azione. Sposta lo stop all'entrata (+ un margine minimo di 0,1 pip A
    FAVORE, mai contro: altrimenti lo spread da solo potrebbe far risultare una piccola
    perdita netta su un trade "a pareggio") quando: sono stati percorsi almeno
    SOGLIA_R_BREAKEVEN multipli di rischio A FAVORE, la struttura e' confermata valida
    (invalidata is False: con il dato mancante non si agisce, fail-safe, stessa regola di
    decidi_allinea_stop) e lo stop non e' GIA' all'entrata o oltre (in quel caso e' il
    trailing, sotto, a doversene occupare)."""
    if struttura.get("invalidata") is not False:
        return None
    r = progresso_r(pos)
    if r is None or r < SOGLIA_R_BREAKEVEN:
        return None
    lato = lato_posizione(pos)
    apertura = pos.get("price_open")
    if lato is None or not isinstance(apertura, (int, float)):
        return None
    # IL PAREGGIO NON E' IL PREZZO DI ENTRATA (8 dicembre 2026, richiesta del proprietario:
    # «devi calcolare la distanza fra il livello 0 euro assoluto e il vero prezzo di chiusura
    # che sarebbe al prezzo di entrata», e sopra quello «un livello magari di guadagno di 10
    # pip o 20 pip o 30 pip»). Il margine di 0,1 pip che c'era prima era misurato insufficiente
    # su XAUUSD di cinquantadue volte: il pareggio netto la' vale 5,18 pip, perche' deve coprire
    # 4,77 EUR di commissione per lotto su un contratto da 100 oz. Lo spread NON si somma: e'
    # gia' dentro il prezzo di apertura (misurato su 14 deal veri, vedi costi_uscita.py).
    # Dove l'asset non e' fra quelli con costi dichiarati si tiene il comportamento di prima,
    # scritto nel motivo, invece di inventare un costo che non e' stato misurato.
    simbolo = pos.get("symbol")
    percorso = movimento_a_favore(pos)
    netto = calcola_stop_di_pareggio(simbolo, lato, apertura, pip, cambi,
                                     TIMEFRAME_CONTROLLO, percorso)
    if netto is not None:
        nuovo_sl = netto["stop"]
        motivo_costi = netto["motivo"]
    else:
        margine = 0.1 * pip if isinstance(pip, (int, float)) and pip > 0 else 0.0
        nuovo_sl = apertura + margine if lato == "buy" else apertura - margine
        motivo_costi = (f"costi di uscita non dichiarati per {simbolo!r}: margine storico di "
                        f"0,1 pip ({margine:.5g}), che NON copre commissioni misurate")
    sl_attuale = pos.get("sl")
    if isinstance(sl_attuale, (int, float)) and sl_attuale:
        gia_oltre = (sl_attuale >= nuovo_sl) if lato == "buy" else (sl_attuale <= nuovo_sl)
        if gia_oltre:
            return None
    return {
        "nuovo_sl": nuovo_sl,
        "motivo": (f"break-even: {r:.2f}R percorsi a favore (soglia {SOGLIA_R_BREAKEVEN:.1f}R "
                   "di rischio, non una percentuale fissa del target), struttura confermata "
                   f"valida verso il target - stop portato a pareggio ({nuovo_sl:.5g}). "
                   + motivo_costi),
    }


def decidi_trailing(pos: dict, struttura: dict, pip: float | None) -> dict | None:
    """None = nessuna azione. Si applica SOLO a una posizione GIA' in pareggio o meglio
    (altrimenti e' decidi_breakeven, sopra, la prima cura: mai le due nello stesso giro).
    Lo stop segue l'ULTIMO punto di struttura confermato dal mercato (lo stesso riferimento
    di valuta_struttura: minimo/massimo delle candele precedenti, il punto di liquidita'/
    swing piu' recente) — mai una distanza fissa in pip. Non allarga MAI lo stop (solo un
    passo avanti, un ratchet)."""
    if struttura.get("invalidata") is not False:
        return None
    riferimento = struttura.get("riferimento")
    if not isinstance(riferimento, (int, float)):
        return None
    lato = lato_posizione(pos)
    apertura, sl_attuale = pos.get("price_open"), pos.get("sl")
    if (lato is None or not isinstance(apertura, (int, float))
            or not isinstance(sl_attuale, (int, float)) or not sl_attuale):
        return None
    in_pareggio = (sl_attuale >= apertura) if lato == "buy" else (sl_attuale <= apertura)
    if not in_pareggio:
        return None
    margine = 0.1 * pip if isinstance(pip, (int, float)) and pip > 0 else 0.0
    nuovo_sl = riferimento - margine if lato == "buy" else riferimento + margine
    migliora = (nuovo_sl > sl_attuale) if lato == "buy" else (nuovo_sl < sl_attuale)
    if not migliora:
        return None
    return {
        "nuovo_sl": nuovo_sl,
        "motivo": (f"trailing stop: spostato al punto di struttura confermato dal mercato "
                   f"({riferimento:.5g}), piu' vicino al prezzo di quello attuale - segue la "
                   "struttura ICT, mai una distanza fissa, mai all'indietro"),
    }



def _livelli_precedenti_da_struttura(struttura: dict) -> dict:
    """Estrae livelli precedenti/strutturali disponibili dal contesto struttura (misurati)."""
    if not isinstance(struttura, dict):
        return {}
    livelli = {}
    if isinstance(struttura.get("riferimento"), (int, float)):
        livelli["livello_invalido"] = float(struttura["riferimento"])
        livelli["livello_struttura"] = float(struttura["riferimento"])
    if isinstance(struttura.get("chiusura_ultima"), (int, float)):
        livelli["chiusura_ultima"] = float(struttura["chiusura_ultima"])
    return livelli


def _contesto_gestione_cervello(pos: dict, struttura: dict, progresso_target: float | None,
                                asset: str | None = None) -> dict:
    """Costruisce il contesto per il cervello unico di gestione (tracciato, senza I/O)."""
    lato = lato_posizione(pos)
    struttura_invalida = struttura.get("invalidata") is True
    misura_ok = invalidazione_misurata(struttura)
    livelli = _livelli_precedenti_da_struttura(struttura)
    sl_attuale = pos.get("sl")
    apertura = pos.get("price_open")
    prezzo = pos.get("price_current")
    be_attivo = False
    if isinstance(sl_attuale, (int, float)) and isinstance(apertura, (int, float)):
        if lato == "buy":
            be_attivo = sl_attuale >= apertura
        elif lato == "sell":
            be_attivo = sl_attuale <= apertura
    return {
        "asset": asset or pos.get("symbol"),
        "direzione": lato.upper() if isinstance(lato, str) else lato,
        "entry": apertura,
        "tp": pos.get("tp"),
        "sl": sl_attuale,
        "prezzo_attuale": prezzo,
        "progresso_tp": progresso_target,
        "struttura_invalida": struttura_invalida,
        "struttura_valida": (struttura.get("invalidata") is False),
        "invalidazione_misurata": misura_ok,
        "livelli_precedenti": livelli,
        "livello_invalido": livelli.get("livello_invalido"),
        "profitto_eur": pl_netto_euro(pos),
        "be_attivo": be_attivo,
        "trailing_attivo": False,  # non noto qui: gestito dalle regole locali
        "stop_profit_attivo": False,
        "soglia_chiusura_anticipata": SOGLIA_VICINO_TP,
    }


def decidi_stop_profit(pos: dict, struttura: dict, progresso_target: float | None,
                       pip: float | None) -> dict | None:
    """Stop profit di protezione (11A+/12A, 4 dicembre 2026).

    Si attiva quando il prezzo e' vicino al TP (progresso >= SOGLIA_VICINO_TP) ma la
    struttura e' cambiata/rotta con INVALIDAZIONE MISURATA: se la chiusura anticipata non
    parte (interruttore spento/tetto), almeno si protegge il guadagno spostando lo stop.
    Livello: almeno break-even (apertura +/- margine 0.1 pip a favore), mai peggio dello SL
    attuale, mai oltre il prezzo attuale. Nessuna azione senza misura/numeri (fail-safe)."""
    if not isinstance(progresso_target, (int, float)) or progresso_target < SOGLIA_VICINO_TP:
        return None
    if not invalidazione_misurata(struttura):
        return None
    if pl_netto_euro(pos) <= 0:
        return None
    lato = lato_posizione(pos)
    apertura = pos.get("price_open")
    sl_attuale = pos.get("sl")
    prezzo = pos.get("price_current")
    if (lato is None or not isinstance(apertura, (int, float))
            or not isinstance(sl_attuale, (int, float)) or not sl_attuale
            or not isinstance(prezzo, (int, float))):
        return None
    margine = 0.1 * pip if isinstance(pip, (int, float)) and pip > 0 else 0.0
    be = apertura + margine if lato == "buy" else apertura - margine
    # livello protettivo: almeno BE; mai arretrare rispetto allo SL attuale
    nuovo_sl = max(be, sl_attuale) if lato == "buy" else min(be, sl_attuale)
    # Livelli precedenti/struttura (misurati): usa il livello invalido come ancora
    # strutturale solo se migliora la protezione e resta dalla parte sicura del prezzo.
    livelli = _livelli_precedenti_da_struttura(struttura)
    livello_struttura = livelli.get("livello_struttura")
    livello_usato = "break_even"
    if isinstance(livello_struttura, (int, float)):
        candidato = livello_struttura - margine if lato == "buy" else livello_struttura + margine
        if lato == "buy" and candidato > nuovo_sl and candidato < prezzo:
            nuovo_sl = candidato
            livello_usato = "livello_struttura_precedente"
        elif lato == "sell" and candidato < nuovo_sl and candidato > prezzo:
            nuovo_sl = candidato
            livello_usato = "livello_struttura_precedente"
    # mai oltre il prezzo attuale (sarebbe chiusura immediata/ordine invalido)
    if lato == "buy" and nuovo_sl >= prezzo:
        nuovo_sl = sl_attuale  # non peggiorare/non forzare
    if lato == "sell" and nuovo_sl <= prezzo:
        nuovo_sl = sl_attuale
    migliora = (nuovo_sl > sl_attuale) if lato == "buy" else (nuovo_sl < sl_attuale)
    if not migliora:
        return None
    progress_pct = progresso_target * 100.0
    misura = (f"livello rotto {struttura.get('riferimento')}, "
              f"chiusura ultima candela {struttura.get('chiusura_ultima')}, "
              f"soglia {struttura.get('soglia_rumore')}")
    livelli_txt = ", ".join(f"{k}={v:.5g}" for k, v in livelli.items()) or NON_DISP
    return {
        "nuovo_sl": nuovo_sl,
        "prima": sl_attuale,
        "dopo": nuovo_sl,
        "livello_usato": livello_usato,
        "livelli_precedenti": livelli,
        "motivo": (f"stop profit di protezione: progresso verso TP {progress_pct:.1f}% "
                   f">= soglia {SOGLIA_VICINO_TP*100:.0f}%, struttura cambiata/rotta "
                   f"({misura}) - stop portato a {nuovo_sl:.5g} (base {livello_usato}, "
                   f"livelli precedenti: {livelli_txt}) per proteggere il guadagno "
                   f"(mai peggio dello SL precedente {sl_attuale:.5g})"),
    }

def chiave_evento(ticket: object, barra: object, azione: str) -> str:
    return f"v{VERSIONE_REGOLA}|{ticket}@{barra}@{azione}"


# ---------------------------------------------------------------------------
# Attribuzione strategia per il registro condiviso (lettura, mai scrittura)
# ---------------------------------------------------------------------------
# RICHIESTA R48 del proprietario: il registro di questo script deve lasciare gli
# STESSI campi che ml_post_trade.py / apprendimento_ict.py si aspettano per imparare
# dall'esito, cosi' l'apprendimento non trova buchi quando la chiusura arriva da qui
# invece che dal normale esito broker. ml_post_trade.py attribuisce la strategia
# leggendo REGISTRO_TRADE_LIVE.json (scritto da esecutore_demo_live.py) e cercando il
# ticket esatto nei "tentativi" (vedi attribuisci_strategia(), riga ~539 di
# ml_post_trade.py): stessa fonte, stesso campo "nome_formazione", qui in SOLA LETTURA.
REGISTRO_TRADE_LIVE = RISULTATI / "REGISTRO_TRADE_LIVE.json"


def posizione_opposta_per_ticket(ticket: object, percorso: Path | None = None) -> dict | None:
    """La posizione nel verso OPPOSTO sullo stesso asset che l'esecutore aveva trovato
    aperta quando ha aperto `ticket` (campo `posizione_opposta_aperta` scritto da
    `esecutore_demo_live.py`). Serve a DICHIARARE, prima di chiudere, se quella posizione
    viene mantenuta o chiusa e perche' (precisazione del proprietario, 4 dicembre 2026).
    Ritorna il dizionario o None: file assente/illeggibile o campo assente -> None, mai
    un numero inventato."""
    if ticket is None:
        return None
    if percorso is None:
        percorso = REGISTRO_TRADE_LIVE
    try:
        dati = json.loads(Path(percorso).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(dati, dict):
        return None
    for riga in dati.get("tentativi") or []:
        if isinstance(riga, dict) and riga.get("ticket") == ticket:
            campo = riga.get("posizione_opposta_aperta")
            return campo if isinstance(campo, dict) and campo.get("ticket") else None
    return None


def strategia_per_ticket(ticket: object, percorso: Path | None = None) -> str:
    """Nome della formazione/strategia che ha aperto ``ticket``, letto da
    REGISTRO_TRADE_LIVE.json (stessa fonte di ml_post_trade.attribuisci_strategia).
    NON_DISP se il file non c'e', e' illeggibile, o il ticket non vi compare: mai
    un nome inventato - e' esattamente quello che il proprietario ha chiesto di
    evitare quando ha scritto la regola §13/§14 su "nessuna conclusione senza dato".

    Il percorso di default si legge dal MODULO (non da un default fissato alla
    definizione), cosi' i banchi di prova possono sostituire
    ``cpl.REGISTRO_TRADE_LIVE`` con monkeypatch, come fanno per STATO/EVENTI_*."""
    if ticket is None:
        return NON_DISP
    if percorso is None:
        percorso = REGISTRO_TRADE_LIVE
    try:
        dati = json.loads(Path(percorso).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return NON_DISP
    if not isinstance(dati, dict):
        return NON_DISP
    for riga in dati.get("tentativi") or []:
        if isinstance(riga, dict) and str(riga.get("ticket") or "") == str(ticket):
            nome = riga.get("nome_formazione")
            if nome:
                return str(nome)
    return NON_DISP


# ---------------------------------------------------------------------------
# I/O del ponte e journal
# ---------------------------------------------------------------------------

def leggi_impostazioni_bot(fetch=None, timeout: int = 6) -> dict | None:
    """GET /impostazioni-bot in sola lettura, stesso schema di esecutore_demo_loop.py. None
    se non c'e' niente salvato o il ponte non risponde: il chiamante allora NON cambia nulla
    (le sessioni standard e chiudiPrimaSessione=False restano, nessuna regressione)."""
    try:
        if fetch is not None:
            corpo = get_json(fetch, BRIDGE + "/impostazioni-bot")
        else:
            with urllib.request.urlopen(BRIDGE + "/impostazioni-bot", timeout=timeout) as r:
                corpo = json.loads(r.read().decode("utf-8", errors="replace"))
    except Exception:
        return None
    if not isinstance(corpo, dict) or not corpo.get("ok") or not isinstance(corpo.get("dati"), dict):
        return None
    return corpo["dati"]


def get_json(fetch, url: str):
    dati = fetch(url)
    if not isinstance(dati, (dict, list)):
        raise ValueError(f"GET {url}: risposta non JSON")
    return dati


def post_close(fetch_post, ticket, abilitato: bool, motivo: str = ""):
    """L'unico punto che puo' scrivere sul conto. Demo e interruttore gia' verificati."""
    if not abilitato:
        raise RuntimeError("POST bloccata: interruttore FBL_CHIUSURA_AUTOMATICA non attivo")
    corpo = {"ticket": int(ticket)}
    # Il MOTIVO dichiarato viaggia con la chiusura: il ponte lo ricorda e lo restituisce al
    # posto dell'etichetta "EA" (richiesta R53 del proprietario, 1 dicembre 2026).
    if motivo:
        corpo["motivo"] = str(motivo)
    return fetch_post(URL_CLOSE, corpo)


def post_close_batch(fetch_post, tickets: list, abilitato: bool, motivo: str = ""):
    """CHIUSURA A BLOCCO (richiesta esplicita del proprietario, 1 dicembre 2026 notte): quando
    piu' posizioni dello stesso asset vanno chiuse nello stesso giro - es. piu' SELL su XAUUSD
    con la struttura che cambia prima del target - una sola chiamata invece di una per
    ticket. Demo e interruttore gia' verificati dal chiamante, come per post_close()."""
    if not abilitato:
        raise RuntimeError("POST bloccata: interruttore FBL_CHIUSURA_AUTOMATICA non attivo")
    corpo = {"tickets": [int(t) for t in tickets]}
    if motivo:
        corpo["motivo"] = str(motivo)
    return fetch_post(URL_CLOSE_BATCH, corpo)


def post_modify(fetch_post, ticket, sl: float, abilitato: bool):
    """Sposta lo stop loss di UNA posizione (allineamento di gruppo, break-even, trailing).

    CURA del 4 dicembre 2026: questo e' l'UNICO punto di scrittura degli spostamenti di
    stop e ha il SUO interruttore, FBL_STOP_AUTOMATICO (default spento senza variabili,
    acceso dal pannello): prima passava di qui ANCHE il controllo della chiusura
    (FBL_CHIUSURA_AUTOMATICA) e spegnevo uno restavano fermate tutte e due le cure. Il
    chiamante passa STOP_ABILITATO, non ABILITATO. Non tocca mai il take profit:
    /order/modify lascia il TP esistente quando il campo non e' inviato."""
    if not abilitato:
        raise RuntimeError("POST bloccata: interruttore FBL_STOP_AUTOMATICO non attivo")
    return fetch_post(URL_MODIFY, {"ticket": int(ticket), "sl": float(sl)})


def fetch_reale(url: str):
    richiesta = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(richiesta, timeout=TIMEOUT) as risposta:
        if risposta.status != 200:
            raise ValueError(f"HTTP {risposta.status}")
        return json.loads(risposta.read().decode("utf-8", errors="replace"))


def post_reale(url: str, corpo: dict):
    if url not in (URL_CLOSE, URL_CLOSE_BATCH, URL_MODIFY):
        raise ValueError(f"URL di scrittura non autorizzato: {url}")
    dati = json.dumps(corpo).encode("utf-8")
    richiesta = urllib.request.Request(
        url, data=dati, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(richiesta, timeout=TIMEOUT) as risposta:
        return {"http": risposta.status, "corpo": json.loads(risposta.read().decode("utf-8", "replace"))}


def carica_stato() -> dict:
    if not STATO.exists():
        return {"schema": SCHEMA_STATO, "eventi": [], "chiusure": {},
                "giri_senza_struttura": {}}
    try:
        dati = json.loads(STATO.read_text(encoding="utf-8"))
        if not isinstance(dati, dict) or dati.get("schema") != SCHEMA_STATO:
            raise ValueError("schema stato sconosciuto")
        dati.setdefault("eventi", [])
        dati.setdefault("chiusure", {})
        dati.setdefault("giri_senza_struttura", {})
        if not isinstance(dati["giri_senza_struttura"], dict):
            dati["giri_senza_struttura"] = {}
        return dati
    except (OSError, ValueError, TypeError):
        return {"schema": SCHEMA_STATO, "eventi": [], "chiusure": {},
                "giri_senza_struttura": {}}


def percorso_eventi_giorno(giorno: str) -> Path:
    """File eventi del giorno: ``controllo_posizioni_eventi_YYYY-MM-DD.json``.

    Il percorso si calcola al momento della chiamata (non alla definizione del modulo)
    cosi' una prova puo' spostare RISULTATI e non scrivere mai nel raccoglimento vero.
    """
    return RISULTATI / f"{EVENTI_GIORNO_PREFISSO}{giorno}.json"


def carica_eventi_giorno(giorno: str) -> list[dict]:
    """Tutti gli eventi gia' scritti per ``giorno``. Lista vuota se il file non c'e' o
    non e' leggibile: mai un'eccezione, mai un evento inventato."""
    percorso = percorso_eventi_giorno(giorno)
    if not percorso.exists():
        return []
    try:
        dati = json.loads(percorso.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(dati, list):
        return []
    return [e for e in dati if isinstance(e, dict)]


def salva(stato: dict, eventi: list[dict], giorno: str | None = None) -> None:
    """Scrive stato, eventi dell'ultimo giro (come prima) e il file del GIORNO in accumulo.

    CURA del 4 dicembre 2026: ``eventi`` qui dentro sono SOLO gli eventi nuovi del giro
    (spesso zero). Scriverli e basta faceva perdere le decisioni rifiutate del 3 dicembre
    2026 (controllo_posizioni_eventi.json a `[]` alle 23:35 dopo 9.075 giri), perche' ogni
    giro riscriveva il file da vuoto. Ora il file del giorno si LEGGE prima e si RI-riscrive
    con i nuovi in coda: motivo intero piu' esito HTTP, senza troncamenti, cosi' un rifiuto
    del ponte resta leggibile per sempre.
    """
    RISULTATI.mkdir(parents=True, exist_ok=True)
    STATO.write_text(json.dumps(stato, ensure_ascii=False, indent=2), encoding="utf-8")
    EVENTI_JSON.write_text(json.dumps(eventi, ensure_ascii=False, indent=2), encoding="utf-8")
    if giorno is None:
        giorno = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    accumulo = carica_eventi_giorno(giorno) + list(eventi)
    percorso_eventi_giorno(giorno).write_text(
        json.dumps(accumulo, ensure_ascii=False, indent=2), encoding="utf-8")
    righe = [
        f"# Controllo posizioni H24 - giornata {giorno} (chiusura automatica solo demo "
        "e solo in profitto)",
        "",
        "Regola 14: conto demo verificato, P/L netto > 0, struttura invalidata, "
        "interruttore acceso, tetto giornaliero. In perdita solo proposta.",
        "",
        "| UTC | Ticket | Asset | Lato | Strategia | Azione | P/L EUR | Motivo | Esito |",
        "|---|---|---|---|---|---|---:|---|---|",
    ]
    for e in accumulo:
        righe.append("| {at} | {ticket} | {asset} | {lato} | {strategia} | {azione} | {pl} | {motivo} | {esito} |".format(
            at=e.get("at", NON_DISP), ticket=e.get("ticket", NON_DISP),
            asset=e.get("asset", NON_DISP), lato=e.get("lato", NON_DISP),
            strategia=str(e.get("strategia") or NON_DISP).replace("|", "/"),
            azione=e.get("azione", NON_DISP),
            pl=("-" if e.get("pl_netto_eur") is None else f"{e['pl_netto_eur']:.2f}"),
            motivo=str(e.get("motivo", "")).replace("|", "/"),
            esito=str(e.get("esito", "")).replace("|", "/"),
        ))
    EVENTI_MD.write_text("\n".join(righe) + "\n", encoding="utf-8")


def corsa(fetch=fetch_reale, fetch_post=post_reale, ora_ts: int | None = None,
          scrivi: bool = True) -> dict:
    """Un giro completo. Nessuna eccezione di rete deve interrompere il journal."""
    if ora_ts is None:
        ora_ts = int(time.time())
    adesso = datetime.fromtimestamp(ora_ts, tz=timezone.utc)
    oggi = adesso.strftime("%Y-%m-%d")
    rapporto = {
        "schema": SCHEMA_EVENTO, "at": adesso.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "giorno": oggi,
        "demo": False, "abilitato": ABILITATO, "stop_abilitato": STOP_ABILITATO,
        "posizioni_viste": 0, "nuovi_eventi": 0, "chiusure_inviate": 0,
        # CURA del 4 dicembre 2026: i giri senza struttura valutabile (feed storico che non
        # risponde) si contano e si pubblicano, invece di sparire nel silenzio.
        "posizioni_senza_struttura": 0, "giri_senza_struttura": 0,
        "giri_senza_struttura_oggi": 0, "errori": [], "eventi": [],
    }
    stato = carica_stato()
    chiavi = set(stato.get("eventi", []))
    eventi = []
    try:
        health = get_json(fetch, BRIDGE + "/health")
        account = get_json(fetch, BRIDGE + "/account")
    except Exception as exc:
        rapporto["errori"].append(f"GET iniziale: {type(exc).__name__}: {exc}")
        if scrivi:
            salva(stato, eventi, oggi)
        return rapporto

    ok_demo, motivi = demo_ok(health, account)
    rapporto["demo"] = ok_demo
    if not ok_demo:
        rapporto["errori"].extend(motivi)
        evento = {
            "at": rapporto["at"], "ticket": "-", "asset": "-", "lato": "-",
            "azione": "rifiutato", "pl_netto_eur": None,
            "motivo": "; ".join(motivi), "esito": "nessuna posizione toccata",
            "chiave": chiave_evento("conto", oggi, "rifiutato"),
        }
        if evento["chiave"] not in chiavi:
            eventi.append(evento)
            chiavi.add(evento["chiave"])
        rapporto["eventi"] = eventi
        rapporto["nuovi_eventi"] = len(eventi)
        if scrivi:
            stato["eventi"] = sorted(chiavi)
            salva(stato, eventi, oggi)
        return rapporto

    login = str(account.get("login") or "")
    posizioni, errore, _ = leggi_posizioni(login)
    if errore or posizioni is None:
        rapporto["errori"].append(f"/positions: {errore}")
        if scrivi:
            salva(stato, eventi, oggi)
        return rapporto
    rapporto["posizioni_viste"] = len(posizioni)

    convenzioni = carica_convenzioni()
    pip = convenzioni.get("pip_size_dichiarati", {})
    # I cambi servono a tradurre la commissione (in valuta del conto) in distanza di prezzo per
    # il break-even netto. Si leggono UNA volta per giro, non per posizione.
    cambi = leggi_cambi(fetch, account.get("currency"))
    chiuse_oggi = int(stato.get("chiusure", {}).get(oggi, 0))
    cap = max(0, MAX_CHIUSURE - chiuse_oggi)

    # Impostazioni del pannello, in sola lettura (sessioni + chiudiPrimaSessione): senza
    # pannello salvato restano le fasce standard e chiudiPrimaSessione=False, nessuna
    # regressione per chi non ha mai aperto quella scheda.
    impostazioni_bot = leggi_impostazioni_bot(fetch)
    generale = (impostazioni_bot or {}).get("generale") or {}
    sessioni_bot = (impostazioni_bot or {}).get("sessioni") or {}
    chiudi_prima_sessione = bool(generale.get("chiudiPrimaSessione"))
    finestra_sessione_min = sessioni_bot.get("finestraMinuti")
    if not isinstance(finestra_sessione_min, (int, float)) or finestra_sessione_min <= 0:
        finestra_sessione_min = 15
    vicino_sessione, motivo_sessione = vicino_cambio_sessione(
        ora_ts, sessioni_bot or None, int(finestra_sessione_min))

    # CURA del 4 dicembre 2026: quante posizioni di questo giro NON hanno una struttura
    # valutabile (feed storico muto, candele complete < il minimo, lato sconosciuto,
    # errore sul /history). Senza dati non si agisce - e ora lo si conta.
    senza_struttura = 0
    # PASSO 1: una decisione per ciascuna posizione, SENZA scrivere ancora niente. Il tetto
    # giornaliero si consuma sulla DECISIONE (come prima), non sull'esito reale: cosi' non si
    # promettono piu' chiusure di quelle che il tetto permette, anche se l'esecuzione a
    # blocco qui sotto le raggruppa per asset.
    cache: dict[str, tuple[dict | None, str | None]] = {}
    decisioni = []
    cap_residuo = cap
    for pos in posizioni:
        ticket = pos.get("ticket")
        asset = str(pos.get("symbol") or NON_DISP)
        pl = pl_netto_euro(pos)
        if asset not in cache:
            cache[asset] = leggi_m1(asset, convenzioni)
        m1, err_m1 = cache[asset]
        candele = m1["candele"] if isinstance(m1, dict) else []
        struttura = valuta_struttura(pos, candele, pip.get(asset), FINESTRA, ora_ts)
        if err_m1:
            struttura["motivo"] += f"; {err_m1} ({NON_DISP})"
            struttura["invalidata"] = None
        progresso = progresso_verso_target(pos)
        decisione = decidi(pl, struttura, True, ABILITATO, cap_residuo,
                           vicino_sessione=vicino_sessione, progresso_target=progresso,
                           chiudi_prima_sessione=chiudi_prima_sessione,
                           motivo_sessione=motivo_sessione if vicino_sessione else None)
        # Cervello unico (14B/16A): decisione tracciata di gestione.
        decisione_cervello = None
        if _cervello_decidi_gestione is not None:
            try:
                contesto_g = _contesto_gestione_cervello(pos, struttura, progresso, asset=asset)
                decisione_cervello = _cervello_decidi_gestione(contesto_g)
            except Exception as exc:
                decisione_cervello = {"errore": f"{type(exc).__name__}: {exc}"}
        if decisione_cervello:
            decisione["decisione_cervello"] = decisione_cervello
            # 11A+/12A: se il cervello chiede CHIUDI_ANTICIPATA e la misura e' ok, chiudi
            # (take profit anticipato). Fail-safe: mai chiusura in perdita senza misura.
            if (isinstance(decisione_cervello, dict)
                    and decisione_cervello.get("azione") == "CHIUDI_ANTICIPATA"
                    and invalidazione_misurata(struttura)
                    and isinstance(progresso, (int, float))
                    and progresso >= SOGLIA_VICINO_TP
                    and pl > 0):
                if decisione.get("azione") == "osservato":
                    # cervello piu' prudente del caso "struttura regge" non dovrebbe accadere,
                    # ma non forzare senza le guardie di decidi(); qui solo traccia.
                    pass
                elif decisione.get("azione") in ("da_chiudere", "proposta"):
                    decisione["motivo"] = (
                        decisione.get("motivo", "") + " | decisione_cervello="
                        + str(decisione_cervello.get("perche")))
            # Per chiusura in perdita con invalidazione misurata (regola proprietario),
            # se il cervello non ha emesso CHIUDI_ANTICIPATA (manca progresso>=soglia) la
            # decisione resta quella di decidi() (fail-safe gia' misurato).
        if decisione["azione"] == "da_chiudere":
            cap_residuo -= 1
        if struttura.get("invalidata") is None:
            senza_struttura += 1
        decisioni.append({"ticket": ticket, "asset": asset, "pl": pl, "pos": pos,
                          "struttura": struttura, "decisione": decisione,
                          "progresso_tp": progresso, "decisione_cervello": decisione_cervello,
                          "pip": pip.get(asset)})

    # CURA del 4 dicembre 2026: il giro viene contato come "senza struttura" se anche una
    # sola posizione aperta non e' stata valutabile. Fail-safe (non si agisce) e visibilita'
    # (il numero si vede) sono due esigenze diverse, tutte e due richieste dal proprietario.
    rapporto["posizioni_senza_struttura"] = senza_struttura
    rapporto["giri_senza_struttura"] = 1 if senza_struttura else 0
    contatore_giorno = dict(stato.get("giri_senza_struttura") or {})
    contatore_giorno[oggi] = int(contatore_giorno.get(oggi, 0) or 0) + rapporto["giri_senza_struttura"]
    stato["giri_senza_struttura"] = contatore_giorno
    rapporto["giri_senza_struttura_oggi"] = contatore_giorno[oggi]

    # PASSO 2: ESECUZIONE A BLOCCO (RICHIESTO dal proprietario, 1 dicembre 2026 notte): piu'
    # posizioni dello STESSO asset da chiudere in questo giro -> UNA sola chiamata
    # POST /order/close/batch invece di una per ticket (es. piu' SELL su XAUUSD quando la
    # struttura cambia prima del target). Una sola verifica demo per l'intero giro, non una
    # per ticket - era gia' cosi' prima, solo spostata qui fuori dal ciclo per asset.
    da_eseguire = [d for d in decisioni if d["decisione"]["azione"] == "da_chiudere"]
    esiti: dict[object, tuple[str, str]] = {}
    if da_eseguire:
        ok2, m2 = demo_ok(get_json(fetch, BRIDGE + "/health"), get_json(fetch, BRIDGE + "/account"))
        if not ok2:
            motivo_rifiuto = "; ".join(m2)
            for d in da_eseguire:
                esiti[d["ticket"]] = ("rifiutato", motivo_rifiuto)
        else:
            per_asset: dict[str, list[dict]] = {}
            for d in da_eseguire:
                per_asset.setdefault(d["asset"], []).append(d)
            for asset, gruppo in per_asset.items():
                tickets_gruppo = [g["ticket"] for g in gruppo]
                # CURA del 4 dicembre 2026 (precisazione del proprietario): la posizione nel
                # verso OPPOSTO sullo stesso asset si VALUTA prima di chiudere. Se la sua
                # struttura e' invalidata in modo misurato, si chiude insieme a questa; se
                # regge, viene MANTENUTA e il motivo lo dice. La dichiarazione entra nel POST
                # e nel giornale: chiudere una posizione senza dire che fine fa l'altra e'
                # il difetto che il proprietario ha fotografato (BUY e SELL aperte insieme).
                note_opposte: list[str] = []
                for g in list(gruppo):
                    opposta = posizione_opposta_per_ticket(g["ticket"])
                    if not opposta:
                        continue
                    t_opp = opposta.get("ticket")
                    pos_opp = next((p for p in posizioni if isinstance(p, dict)
                                    and p.get("ticket") == t_opp), None)
                    if pos_opp is None:
                        continue          # non e' piu' aperta: nulla da dichiarare
                    lato_opp = (lato_posizione(pos_opp) or "?").upper()
                    m1_opp, _ = cache.get(asset, (None, None))
                    cand_opp = m1_opp["candele"] if isinstance(m1_opp, dict) else []
                    str_opp = valuta_struttura(pos_opp, cand_opp, pip.get(asset), FINESTRA, ora_ts)
                    if invalidazione_misurata(str_opp):
                        tickets_gruppo.append(t_opp)
                        note_opposte.append(
                            f"posizione opposta ticket {t_opp} ({lato_opp}) CHIUSA insieme: "
                            + str_opp["motivo"])
                    else:
                        note_opposte.append(
                            f"posizione opposta ticket {t_opp} ({lato_opp}) MANTENUTA: struttura regge - "
                            + (str_opp.get("motivo") or "motivo non dichiarato"))
                motivo_gruppo = (gruppo[0]["decisione"]["motivo"] if len(gruppo) == 1 else
                                 f"chiusura a blocco di {len(gruppo)} posizioni su {asset}: "
                                 + gruppo[0]["decisione"]["motivo"])
                if note_opposte:
                    motivo_gruppo += " | " + " | ".join(note_opposte)
                    # La stessa dichiarazione finisce nell'evento del giornale (oltre che nel
                    # POST a blocco): il difetto segnalato dal proprietario era proprio che il
                    # giornale non diceva mai che fine aveva fatto l'altra direzione.
                    for g in gruppo:
                        g["decisione"]["motivo"] += " | " + " | ".join(note_opposte)
                # senza duplicati e nell'ordine: chiudere due volte lo stesso ticket in una
                # chiamata a blocco e' un doppio invio, non una cura
                ticket_visti: set = set()
                tickets_gruppo = [t for t in tickets_gruppo
                                  if not (t in ticket_visti or ticket_visti.add(t))]
                try:
                    risposta = post_close_batch(fetch_post, tickets_gruppo, ABILITATO, motivo_gruppo)
                    code = risposta.get("http") if isinstance(risposta, dict) else NON_DISP
                    corpo = risposta.get("corpo") if isinstance(risposta, dict) else None
                    righe = (corpo.get("risultati") if isinstance(corpo, dict) else None) or []
                    per_ticket = {r.get("ticket"): r for r in righe if isinstance(r, dict)}
                    for g in gruppo:
                        esito_ticket = per_ticket.get(g["ticket"])
                        if str(code) == "200" and isinstance(esito_ticket, dict) and esito_ticket.get("ok"):
                            esiti[g["ticket"]] = ("chiuso",
                                f"HTTP {code} retcode={esito_ticket.get('retcode')}"
                                + (f" (a blocco di {len(gruppo)})" if len(gruppo) > 1 else ""))
                            cap -= 1
                            chiuse_oggi += 1
                        else:
                            dettaglio = (esito_ticket.get("errore") if isinstance(esito_ticket, dict)
                                        else "nessun esito per questo ticket nella risposta")
                            esiti[g["ticket"]] = ("rifiutato", f"HTTP {code}: {dettaglio}")
                except Exception as exc:
                    for g in gruppo:
                        esiti[g["ticket"]] = ("rifiutato", f"{type(exc).__name__}: {exc}")

    # PASSO 2bis: ALLINEAMENTO STOP LOSS DI GRUPPO (RICHIESTO dal proprietario, 1 dicembre
    # 2026 notte fonda). Solo sulle posizioni NON appena chiuse in questo stesso giro -
    # raggruppate per asset+lato, non solo per asset: un BUY e un SELL sullo stesso simbolo
    # non condividono la stessa logica di rischio.
    ancora_aperte = [d for d in decisioni if esiti.get(d["ticket"], (None,))[0] != "chiuso"]
    per_asset_lato: dict[tuple[str, str | None], list[dict]] = {}
    for d in ancora_aperte:
        lato = d["struttura"].get("lato")
        per_asset_lato.setdefault((d["asset"], lato), []).append(d)
    eventi_sl: list[dict] = []
    for (asset, lato), gruppo_d in per_asset_lato.items():
        if lato in (None, NON_DISP) or len(gruppo_d) < 2:
            continue
        gruppo_pos = [d["pos"] for d in gruppo_d]
        invalidata_per_ticket = {d["ticket"]: d["struttura"].get("invalidata") for d in gruppo_d}
        progresso_per_ticket = {d["ticket"]: progresso_verso_target(d["pos"]) for d in gruppo_d}
        azione_sl = decidi_allinea_stop(gruppo_pos, invalidata_per_ticket, progresso_per_ticket)
        if azione_sl is None:
            continue
        nuovo_sl = azione_sl["nuovo_sl"]
        for ticket in azione_sl["tickets"]:
            chiave = chiave_evento(ticket, nuovo_sl, "sl_allineato")
            if chiave in chiavi:
                continue
            if not STOP_ABILITATO:
                azione, esito = "proposta", (f"{azione_sl['motivo']}; non inviato perche' "
                                             "FBL_STOP_AUTOMATICO non e' 1")
            else:
                try:
                    risposta = post_modify(fetch_post, ticket, nuovo_sl, STOP_ABILITATO)
                    code = risposta.get("http") if isinstance(risposta, dict) else NON_DISP
                    if str(code) == "200":
                        azione, esito = "sl_allineato", f"HTTP {code}: SL spostato a {nuovo_sl:.5g}"
                    else:
                        corpo = risposta.get("corpo") if isinstance(risposta, dict) else None
                        azione, esito = "rifiutato", f"HTTP {code}: {corpo}"
                except Exception as exc:
                    azione, esito = "rifiutato", f"{type(exc).__name__}: {exc}"
            chiavi.add(chiave)
            nome_formazione = strategia_per_ticket(ticket)
            pos_ticket = next((d["pos"] for d in gruppo_d if d["ticket"] == ticket), {})
            sl_prima = pos_ticket.get("sl") if isinstance(pos_ticket, dict) else None
            eventi_sl.append({
                "at": rapporto["at"], "ticket": ticket, "asset": asset, "lato": lato,
                "azione": azione, "pl_netto_eur": next(
                    (d["pl"] for d in gruppo_d if d["ticket"] == ticket), None),
                "strategia": nome_formazione, "nome_formazione": nome_formazione,
                "motivo": azione_sl["motivo"], "esito": esito, "struttura": None, "chiave": chiave,
                "prima": {"sl": sl_prima},
                "dopo": {"sl": nuovo_sl},
                "perche": azione_sl["motivo"],
            })

    # PASSO 2ter: BREAK-EVEN E TRAILING AUTOMATICI (RICHIESTO dal proprietario, 3 dicembre
    # 2026 notte). Per-posizione, non per gruppo: ogni ticket e' indipendente. Esclude i
    # ticket GIA' toccati in questo stesso giro dall'allineamento di gruppo qui sopra (PASSO
    # 2bis), per non spedire due POST /order/modify in conflitto sullo stesso ticket nello
    # stesso giro - quello di gruppo vince, perche' e' la cura RICHIESTA prima (1 dicembre).
    tickets_gia_modificati = {e["ticket"] for e in eventi_sl}
    for d in ancora_aperte:
        ticket = d["ticket"]
        if ticket in tickets_gia_modificati:
            continue
        struttura = d["struttura"]
        cervello = d.get("decisione_cervello") if isinstance(d, dict) else None
        azione_cervello = cervello.get("azione") if isinstance(cervello, dict) else None
        progresso = d.get("progresso_tp")
        if progresso is None:
            progresso = progresso_verso_target(d["pos"])
        # Cervello unico (14B/16A): usa la decisione tracciata per orientare la gestione.
        azione_be = None
        azione_tr = None
        azione_sp = None
        if azione_cervello == "MUOVI_BE":
            azione_be = decidi_breakeven(d["pos"], struttura, d["pip"], cambi)
        elif azione_cervello == "ATTIVA_TRAILING":
            azione_tr = decidi_trailing(d["pos"], struttura, d["pip"])
            if azione_tr is None:
                azione_be = decidi_breakeven(d["pos"], struttura, d["pip"], cambi)
        elif azione_cervello == "CHIUDI_ANTICIPATA":
            # Non chiusa (interruttore/tetto/proposta): applica stop profit di protezione
            # basato su livelli precedenti/struttura, mai peggiore (11A+/12A).
            azione_sp = decidi_stop_profit(d["pos"], struttura, progresso, d.get("pip"))
        else:
            # fallback compatibile: logica locale esistente
            azione_be = decidi_breakeven(d["pos"], struttura, d["pip"], cambi)
            azione_tr = None if azione_be is not None else decidi_trailing(d["pos"], struttura, d["pip"])
        # 11A+/12A: se non si chiude ma la posizione e' vicina al TP e la struttura e'
        # rotta in modo misurato, almeno proteggi con stop profit (mai peggiorare SL).
        if azione_be is None and azione_tr is None and azione_sp is None:
            azione_sp = decidi_stop_profit(d["pos"], struttura, progresso, d.get("pip"))
        azione_be_tr = azione_be or azione_tr or azione_sp
        if azione_be_tr is None:
            continue
        if azione_be is not None:
            nome_azione = "break_even"
        elif azione_tr is not None:
            nome_azione = "trailing_stop"
        else:
            nome_azione = "stop_profit"
        nuovo_sl = azione_be_tr["nuovo_sl"]
        chiave = chiave_evento(ticket, nuovo_sl, nome_azione)
        if chiave in chiavi:
            continue
        if not STOP_ABILITATO:
            azione, esito = "proposta", (f"{azione_be_tr['motivo']}; non inviato perche' "
                                         "FBL_STOP_AUTOMATICO non e' 1")
        else:
            try:
                risposta = post_modify(fetch_post, ticket, nuovo_sl, STOP_ABILITATO)
                code = risposta.get("http") if isinstance(risposta, dict) else NON_DISP
                if str(code) == "200":
                    azione, esito = nome_azione, f"HTTP {code}: SL spostato a {nuovo_sl:.5g}"
                else:
                    corpo = risposta.get("corpo") if isinstance(risposta, dict) else None
                    azione, esito = "rifiutato", f"HTTP {code}: {corpo}"
            except Exception as exc:
                azione, esito = "rifiutato", f"{type(exc).__name__}: {exc}"
        chiavi.add(chiave)
        nome_formazione = strategia_per_ticket(ticket)
        motivo_finale = azione_be_tr["motivo"]
        if isinstance(cervello, dict) and cervello.get("perche"):
            motivo_finale += f" | decisione_cervello={cervello.get('azione')}: {cervello.get('perche')}"
        eventi_sl.append({
            "at": rapporto["at"], "ticket": ticket, "asset": d["asset"],
            "lato": struttura.get("lato"), "azione": azione, "pl_netto_eur": d["pl"],
            "strategia": nome_formazione, "nome_formazione": nome_formazione,
            "motivo": motivo_finale, "esito": esito, "struttura": None,
            "chiave": chiave,
            "prima": {"sl": d["pos"].get("sl")},
            "dopo": {"sl": nuovo_sl},
            "perche": motivo_finale,
            "livelli_precedenti": azione_be_tr.get("livelli_precedenti") or _livelli_precedenti_da_struttura(struttura),
            "decisione_cervello": cervello,
        })

    # PASSO 3: un evento per posizione, nello stesso ordine e con la stessa forma di prima.
    for d in decisioni:
        ticket, asset, pl = d["ticket"], d["asset"], d["pl"]
        struttura, decisione = d["struttura"], d["decisione"]
        azione = decisione["azione"]
        esito = "nessuna chiamata"
        if azione == "da_chiudere":
            azione, esito = esiti.get(ticket, ("rifiutato", "esito mancante dopo l'esecuzione"))
        chiave = chiave_evento(ticket, struttura.get("barra_utc", rapporto["at"]), azione)
        if chiave in chiavi:
            continue
        chiavi.add(chiave)
        nome_formazione = strategia_per_ticket(ticket)
        evento = {
            "at": rapporto["at"], "ticket": ticket, "asset": asset,
            "lato": struttura.get("lato"), "azione": azione,
            # "strategia"/"nome_formazione" duplicati apposta: stesso dato, due nomi, perche'
            # i moduli di apprendimento (ml_post_trade.py, apprendimento_ict.py) leggono
            # indifferentemente l'uno o l'altro secondo il punto del codice (vedi commento
            # sopra strategia_per_ticket()). NON_DISP se il ticket non e' nel registro, mai
            # un nome inventato.
            "strategia": nome_formazione,
            "nome_formazione": nome_formazione,
            "pl_netto_eur": pl, "motivo": decisione["motivo"], "esito": esito,
            "struttura": struttura, "chiave": chiave,
            "decisione_cervello": d.get("decisione_cervello"),
            "progresso_tp": d.get("progresso_tp"),
        }
        eventi.append(evento)
    eventi.extend(eventi_sl)

    rapporto["eventi"] = eventi
    rapporto["nuovi_eventi"] = len(eventi)
    rapporto["chiusure_inviate"] = sum(1 for e in eventi if e["azione"] in ("chiuso", "da_chiudere"))
    if scrivi:
        stato["eventi"] = sorted(chiavi)
        stato["chiusure"][oggi] = chiuse_oggi
        salva(stato, eventi, oggi)
    return rapporto


def riga_evento(e: dict) -> str:
    """La riga stampata a video per un evento.

    CURA del 4 dicembre 2026: motivo INTERO, mai troncato. Prima era ``motivo[:150]``, e
    misurato il 3 dicembre 2026 questo e' uno dei due punti in cui una decisione rifiutata
    diventava illeggibile: il motivo diceva "break-even: 1.09R percorsi..." e poi tacito,
    senza dire quale stop fosse stato rifiutato e perche'. Il log del loop tiene solo le
    ultime 6 righe di stdout: quello che la stampa tagliava era perso per sempre.
    """
    pl = e.get("pl_netto_eur")
    return (f"  {e.get('azione', '?'):11s} {e.get('asset', '?'):8s} "
            f"ticket={e.get('ticket', '?')} "
            f"PL={('-' if pl is None else format(pl, '.2f'))} :: {e.get('motivo', '')}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selftest", action="store_true", help="esegue le prove locali")
    args = parser.parse_args()
    if args.selftest:
        return selftest()
    r = corsa()
    print(json.dumps({k: v for k, v in r.items() if k != "eventi"}, ensure_ascii=False, indent=2))
    for e in r["eventi"]:
        print(riga_evento(e))
    return 0 if not r["errori"] else 2


def selftest() -> int:
    """Prove locali rapide; le prove complete stanno in controllo_posizioni_test.py."""
    pos = {"ticket": 1, "symbol": "XAUUSD", "type": 0, "profit": 10.0}
    candele = [{"t": 1000 + 60 * i, "h": 100.0, "l": 99.0, "c": 99.5} for i in range(40)]
    v = valuta_struttura(pos, candele, pip=0.1, ora_ts=1000 + 60 * 60)
    assert v["invalidata"] is None or isinstance(v["invalidata"], bool)
    assert decidi(10.0, {"invalidata": True, "motivo": "rotta"}, False, True, 5)["azione"] == "rifiutato"
    assert decidi(-1.0, {"invalidata": True, "motivo": "rotta"}, True, True, 5)["azione"] == "proposta"
    # Due interruttori distinti (4 dicembre 2026): spento quello degli stop, la scrittura
    # /order/modify e' bloccata da post_modify, non da un controllo della chiusura.
    try:
        post_modify(lambda url, corpo: {"http": 200}, 1, 100.0, False)
        raise AssertionError("post_modify ha scritto con l'interruttore stop spento")
    except RuntimeError as exc:
        assert "FBL_STOP_AUTOMATICO" in str(exc)
    # Il motivo stampato non e' piu' troncato a 150 caratteri.
    lungo = "x" * 400
    assert lungo in riga_evento({"azione": "rifiutato", "asset": "XAUUSD", "ticket": 1,
                                "pl_netto_eur": 1.0, "motivo": lungo})
    print("selftest: 6/6 verifiche rapide ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
