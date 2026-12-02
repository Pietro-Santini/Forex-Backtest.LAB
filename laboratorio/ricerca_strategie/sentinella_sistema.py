"""La SENTINELLA DI SISTEMA: un solo posto che dice se tutto il sistema sta davvero lavorando,
non solo se i processi sono vivi.

RICHIESTA DEL PROPRIETARIO (2 dicembre 2026): «implementa anche delle sentinelle, così almeno
monitorano tutto», dopo aver chiesto piu' volte, a mano, "lanci una sentinella" per sapere se
analisi/esecutore/decisore stessero davvero scrivendo qualcosa o solo sembrando di lavorare.

Il custode (custode_processi.py) gia' riavvia un processo morto o con il dato stantio: questo
file NON lo sostituisce e non riavvia nulla. Aggiunge i controlli che il custode non fa:
- il conto collegato e' DAVVERO una demo (regola 13, cervello/REGOLE.md: mai un conto reale);
- i file dati che l'app legge dal vivo (opportunita', analisi ICT, registro trade, decisione
  Python) sono aggiornati, non solo i log dei processi;
- un processo VIVO che scrive nel log puo' comunque fallire in silenzio: MISURATO (2 dicembre
  2026) il decisore scriveva "Voci valutate: 0" con un HTTP 400 su /positions nel suo log, e
  nessun controllo di freschezza lo vedeva perche' il log restava comunque fresco a ogni giro.

Scrive un rapporto leggibile in risultati/SENTINELLA_SISTEMA.json e .md, ad ogni giro: tre stati
per ogni controllo, OK / ATTENZIONE / GUASTO, mai una lista di "dato non disponibile".
Sola lettura: nessun POST, nessun ordine, nessuna credenziale, nessun riavvio.

Uso:
    python laboratorio/ricerca_strategie/sentinella_sistema.py             # gira H24
    python laboratorio/ricerca_strategie/sentinella_sistema.py --un-giro   # un giro solo (prove)

Prove: laboratorio/ricerca_strategie/sentinella_sistema_test.py
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

QUI = Path(__file__).resolve().parent
RADICE = QUI.parent.parent
RISULTATI = QUI / "risultati"
REPORT_JSON = RISULTATI / "SENTINELLA_SISTEMA.json"
REPORT_MD = RISULTATI / "SENTINELLA_SISTEMA.md"
SCHEMA = "sentinella-sistema-1"

sys.path.insert(0, str(QUI))
import custode_processi as cp  # noqa: E402

PONTE_HEALTH = "http://127.0.0.1:8000/health"
PONTE_ACCOUNT = "http://127.0.0.1:8000/account"
FEED_HEALTH = "http://127.0.0.1:8001/health"

# Nome, percorso dalla radice del repository, quanti secondi senza aggiornarsi sono "troppi".
FILE_DATI_VITALI = [
    ("opportunita_live", "laboratorio/ricerca_strategie/risultati/OPPORTUNITA_LIVE.json", 180),
    ("analisi_ict_live", "laboratorio/ricerca_strategie/risultati/ANALISI_ICT_LIVE.json", 600),
    ("registro_trade_live", "laboratorio/ricerca_strategie/risultati/REGISTRO_TRADE_LIVE.json", 900),
    ("decisione_finale_py", "laboratorio/ricerca_strategie/risultati/DECISIONE_FINALE_PY.json", 900),
]

# Un errore vero, non una riga di log qualunque: codici HTTP di errore o un traceback intero.
MOTIVO_ERRORE_NEI_LOG = re.compile(r"HTTP Error (4\d\d|5\d\d)|Traceback \(most recent call last\)")


def ora_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _get_json(url: str, timeout: int = 8):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return True, json.loads(r.read().decode("utf-8")), ""
    except Exception as exc:
        return False, None, f"{type(exc).__name__}: {exc}"


def controllo_ponte_e_conto() -> dict:
    """/health risponde e il conto collegato e' davvero una demo: il controllo di sicurezza
    che precede tutti gli altri, perche' un conto reale scambiato per una demo e' il solo
    guasto che questo progetto non puo' permettersi (regola 13)."""
    ok_h, salute, errore_h = _get_json(PONTE_HEALTH)
    if not ok_h:
        return {"nome": "ponte_e_conto", "stato": "GUASTO", "motivo": f"/health non risponde: {errore_h}"}
    if not salute.get("mt5_connesso"):
        return {"nome": "ponte_e_conto", "stato": "ATTENZIONE", "motivo": "MT5 non e' collegato"}
    ok_a, conto, errore_a = _get_json(PONTE_ACCOUNT)
    if not ok_a:
        return {"nome": "ponte_e_conto", "stato": "ATTENZIONE",
                "motivo": f"/health ok ma /account non risponde: {errore_a}"}
    if conto.get("reale") is not False:
        return {"nome": "ponte_e_conto", "stato": "GUASTO",
                "motivo": f"conto NON dichiarato demo (reale={conto.get('reale')!r}): fermare tutto"}
    return {"nome": "ponte_e_conto", "stato": "OK",
            "motivo": f"demo, login {conto.get('login')}, server {conto.get('server')}, "
                      f"equity {conto.get('equity')}"}


def controllo_feed() -> dict:
    ok, _, errore = _get_json(FEED_HEALTH)
    if not ok:
        return {"nome": "feed", "stato": "ATTENZIONE", "motivo": f"/health non risponde: {errore}"}
    return {"nome": "feed", "stato": "OK", "motivo": "risponde"}


def controllo_processi_custode(config: dict | None = None, stato: dict | None = None) -> list[dict]:
    """Rilegge la stessa configurazione e lo stesso stato del custode, in sola lettura: un
    processo morto o un dato stantio qui e' la stessa cosa che il custode starebbe gia' per
    curare, vista da fuori invece che nel suo log.

    MISURATO (2 dicembre 2026): su Windows `cp.pid_vivo()` solleva sempre OSError WinError 87
    ("Parametro non corretto") perche' Python non supporta il segnale 0 su questa piattaforma
    — torna sempre False, anche per un pid vivo davvero. Lo stesso custode (un_giro) non ne
    soffre perche' ha un ripiego, script_in_esecuzione(), che qui si ripete apposta: senza,
    questo controllo griderebbe GUASTO per ogni processo vivo."""
    cfg = config if config is not None else cp.carica_config()
    st = stato if stato is not None else cp.leggi_stato()
    out = []
    for voce in cfg.get("processi", []):
        nome, script = voce.get("nome"), voce.get("script")
        if not nome:
            continue
        pid = st.get("processi", {}).get(nome, {}).get("pid")
        vivo = cp.pid_vivo(pid) or (bool(script) and cp.script_in_esecuzione(script) is not None)
        fresco = cp.dato_fresco(voce.get("dato"), voce.get("freschezza_max_sec") or 0)
        if not vivo:
            out.append({"nome": nome, "stato": "GUASTO", "motivo": f"processo morto (pid {pid})"})
        elif not fresco:
            out.append({"nome": nome, "stato": "ATTENZIONE", "motivo": "dato non fresco"})
        else:
            out.append({"nome": nome, "stato": "OK", "motivo": f"vivo (pid {pid}), dato fresco"})
    return out


def controllo_file_vitali(radice: Path | None = None) -> list[dict]:
    base = radice or RADICE
    out = []
    for nome, percorso, max_sec in FILE_DATI_VITALI:
        p = base / percorso
        if not p.exists():
            out.append({"nome": nome, "stato": "ATTENZIONE", "motivo": "file non trovato"})
            continue
        eta = time.time() - p.stat().st_mtime
        if eta > max_sec:
            out.append({"nome": nome, "stato": "ATTENZIONE",
                        "motivo": f"non aggiornato da {int(eta)}s (soglia {max_sec}s)"})
        else:
            out.append({"nome": nome, "stato": "OK", "motivo": f"aggiornato {int(eta)}s fa"})
    return out


def controllo_errori_recenti_nei_log(radice: Path | None = None, righe_per_log: int = 200) -> list[dict]:
    """Un processo vivo che scrive puo' comunque stare fallendo in silenzio: qui si leggono le
    ultime righe di ogni *_loop.log in cerca di un errore HTTP o un traceback vero."""
    base = radice or RADICE
    cartella = base / "laboratorio" / "ricerca_strategie" / "risultati"
    out = []
    if not cartella.is_dir():
        return out
    for log_path in sorted(cartella.glob("*_loop.log")):
        try:
            righe = log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-righe_per_log:]
        except OSError:
            continue
        trovati = [r for r in righe if MOTIVO_ERRORE_NEI_LOG.search(r)]
        if trovati:
            out.append({"nome": log_path.stem, "stato": "ATTENZIONE",
                        "motivo": f"{len(trovati)} riga/e con errore nelle ultime {righe_per_log}: "
                                  f"{trovati[-1][:200]}"})
    return out


def esegui_giro() -> dict:
    """Nessuna eccezione di un singolo controllo deve far saltare gli altri: la sentinella che
    si ferma a meta' e' peggio di una che segnala un controllo come GUASTO e continua."""
    controlli: list[dict] = []
    for funzione, nome_controllo in (
        (controllo_ponte_e_conto, "ponte_e_conto"),
        (controllo_feed, "feed"),
    ):
        try:
            controlli.append(funzione())
        except Exception as exc:
            controlli.append({"nome": nome_controllo, "stato": "GUASTO",
                              "motivo": f"controllo stesso in errore: {type(exc).__name__}: {exc}"})
    for funzione, nome_gruppo in (
        (controllo_processi_custode, "processi_custode"),
        (controllo_file_vitali, "file_vitali"),
        (controllo_errori_recenti_nei_log, "errori_nei_log"),
    ):
        try:
            controlli.extend(funzione())
        except Exception as exc:
            controlli.append({"nome": nome_gruppo, "stato": "GUASTO",
                              "motivo": f"controllo stesso in errore: {type(exc).__name__}: {exc}"})
    peggiore = "OK"
    for c in controlli:
        if c["stato"] == "GUASTO":
            peggiore = "GUASTO"
            break
        if c["stato"] == "ATTENZIONE" and peggiore == "OK":
            peggiore = "ATTENZIONE"
    return {"schema": SCHEMA, "at": ora_iso(), "stato_generale": peggiore, "controlli": controlli}


def scrivi_report(rapporto: dict, cartella: Path | None = None) -> None:
    dest = cartella or RISULTATI
    dest.mkdir(parents=True, exist_ok=True)
    (dest / "SENTINELLA_SISTEMA.json").write_text(
        json.dumps(rapporto, ensure_ascii=False, indent=2), encoding="utf-8")
    simbolo = {"OK": "✅", "ATTENZIONE": "⚠️", "GUASTO": "❌"}
    righe = [f"# Sentinella di sistema — {rapporto['at']} — stato generale: "
             f"{simbolo.get(rapporto['stato_generale'], '?')} {rapporto['stato_generale']}", ""]
    for c in rapporto["controlli"]:
        righe.append(f"- {simbolo.get(c['stato'], '?')} {c['nome']}: {c['motivo']}")
    (dest / "SENTINELLA_SISTEMA.md").write_text("\n".join(righe) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--un-giro", action="store_true", help="un giro solo, poi esce (prove)")
    ap.add_argument("--intervallo", type=int, default=90)
    args = ap.parse_args()
    while True:
        try:
            rapporto = esegui_giro()
            scrivi_report(rapporto)
            if args.un_giro:
                print(json.dumps(rapporto, ensure_ascii=False, indent=2))
        except Exception as exc:
            print(f"[sentinella_sistema] giro interrotto (resta viva): {type(exc).__name__}: {exc}",
                  file=sys.stderr)
        if args.un_giro:
            return 0
        time.sleep(args.intervallo)


if __name__ == "__main__":
    raise SystemExit(main())
