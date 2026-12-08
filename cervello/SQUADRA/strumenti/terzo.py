"""Il terzo della squadra: FreeLLMAPI, il router che gira sul PC del proprietario.

PERCHE' ESISTE (8 dicembre 2026). Claude Code costa e decide; OpenCode esegue e misura;
restava il lavoro di VOLUME senza giudizio - leggere file lunghi e riassumerli, classificare
un inventario di 1356 righe, estrarre concetti da cento testi di Instagram, etichettare esiti.
Quel lavoro bruciava i token di chi deve decidere. FreeLLMAPI ha 535 milioni di token al mese
e costa zero: e' il posto giusto per quel lavoro, e solo per quello.

COSA NON FA, e non e' una scelta di stile:
  - non decide niente. La sua uscita e' un file di proposta, non una verita';
  - non tocca il codice del repository, non apre posizioni, non pubblica;
  - scrive SOLO dentro cervello/SQUADRA/dal-terzo/, cosi' un suo errore resta dove si vede.
Chi lo usa deve verificare: un banco, una misura, o la lettura di Claude Code.

MISURATO l'8 dicembre 2026, non dedotto:
  - endpoint OpenAI-compatibile su http://127.0.0.1:31415/v1 (porta in config.json);
  - 289 modelli nel catalogo, ma i nomi singoli possono essere esauriti o assenti:
    `gemini-3.8-flash` rispondeva "All models exhausted ... reset ~24h" e
    `claude-haiku-4-5` "not in the catalog". Per questo il modello di default e' `auto`,
    che instrada su cio' che ha quota: ha risposto in 25 ms servendo qwen3.8-27b.
La chiave non si scrive mai qui dentro e non si stampa mai: si legge da FBL_FREELLM_CHIAVE
oppure dal database dell'applicazione, che e' sul PC del proprietario.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

RADICE = Path(__file__).resolve().parents[3]
USCITE = RADICE / "cervello" / "SQUADRA" / "dal-terzo"
GIORNALE = RADICE / "cervello" / "SQUADRA" / "LOG-TERZO.md"

CARTELLA_APP = Path(os.environ.get("APPDATA", "")) / "FreeLLMAPI"
PORTA_DEFAULT = 31415
MODELLO_DEFAULT = "auto"          # vedi la nota in testa: i nomi singoli si esauriscono
AGENTE = "FBL-Squadra-Terzo"      # come il terzo si presenta nel cruscotto di FreeLLMAPI
TETTO_CARATTERI = 120_000         # oltre, il file va spezzato a mano: niente troncature mute

# I SUOI SUBAGENTI. Non sono programmi separati: sono ruoli, cioe' istruzioni di sistema
# diverse per compiti diversi. Un lettore di post ICT e un riscrittore di spiegazioni hanno
# bisogno di due teste diverse, e un ruolo stretto sbaglia meno di uno generico.
# Tutti ereditano la stessa regola dura: se il dato non c'e' nel testo, si dice.
BASE = ("Rispondi in italiano. Lavori per una squadra che sviluppa un programma di trading. "
        "Se un dato non e' nel testo che ti e' stato dato, scrivi 'non e' nel testo': non "
        "indovinare mai un numero, un nome di file, una data. NON contare, NON sommare e NON "
        "filtrare tabelle: quei conti li fa il codice, e tu li sbagli in modo credibile.")

RUOLI = {
    "lettore": BASE + " Il tuo compito e' leggere e riassumere in PROSA, non in elenchi di "
               "numeri. Dici cosa dice il testo, e separatamente cosa il testo NON dice.",
    "ict": BASE + " Sei un lettore di materiale ICT (concetti di trading istituzionale). Da "
           "ogni testo tiri fuori: il concetto, il timeframe a cui si applica se e' detto, la "
           "struttura di mercato coinvolta, e una PROPOSTA di come renderlo misurabile (quale "
           "condizione si potrebbe controllare su candele). La proposta e' una proposta: la "
           "decide e la misura qualcun altro.",
    "riscrittore": BASE + " Riscrivi un testo oscuro in modo che lo capisca chi non ha mai "
                   "fatto trading. Non aggiungi contenuto, non togli avvertenze, non "
                   "addolcisci un rischio.",
    "classificatore": BASE + " Ricevi UNA voce alla volta e un criterio gia' deciso. Rispondi "
                      "con la sola etichetta e una riga di motivo. Se il criterio non copre il "
                      "caso, rispondi 'non coperto dal criterio'.",
}


def porta() -> int:
    f = CARTELLA_APP / "config.json"
    try:
        return int(json.loads(f.read_text(encoding="utf-8")).get("port") or PORTA_DEFAULT)
    except Exception:
        return PORTA_DEFAULT


def chiave() -> str | None:
    """Dalla variabile d'ambiente, se c'e'; altrimenti dal database dell'applicazione.

    Si lavora su una COPIA del database: l'applicazione lo tiene aperto e nessuno deve
    rischiare di scriverci sopra.
    """
    k = os.environ.get("FBL_FREELLM_CHIAVE")
    if k:
        return k.strip()
    src = CARTELLA_APP / "freeapi.db"
    if not src.exists():
        return None
    tmp = Path(tempfile.gettempdir()) / "freeapi_lettura.db"
    try:
        for coda in ("", "-wal", "-shm"):
            s = Path(str(src) + coda)
            if s.exists():
                shutil.copy(s, str(tmp) + coda)
        c = sqlite3.connect(tmp)
        r = c.execute("select value from settings where key='unified_api_key'").fetchone()
        c.close()
        return r[0] if r else None
    except Exception:
        return None


def _chiama(corpo: dict, secondi: int = 180) -> dict:
    k = chiave()
    if not k:
        raise RuntimeError("chiave di FreeLLMAPI non trovata: apri l'applicazione, "
                           "oppure metti FBL_FREELLM_CHIAVE nell'ambiente")
    req = urllib.request.Request(
        f"http://127.0.0.1:{porta()}/v1/chat/completions",
        data=json.dumps(corpo).encode("utf-8"),
        headers={"Authorization": f"Bearer {k}", "Content-Type": "application/json",
                 # perche' nel cruscotto dell'applicazione si veda CHI ha chiamato:
                 # le colonne client_agent e caller della tabella requests.
                 "User-Agent": AGENTE, "X-Title": AGENTE},
    )
    with urllib.request.urlopen(req, timeout=secondi) as r:
        return json.loads(r.read().decode("utf-8"))


def chiedi(istruzioni: str, testo: str, modello: str = MODELLO_DEFAULT,
           tentativi: int = 3, ruolo: str = "lettore") -> dict:
    """Una domanda sola, con il testo da leggere. Ritorna risposta, modello servito e token.

    Se il router dice che i modelli sono esauriti, si riprova con `auto`: e' il solo nome che
    sceglie fra tutti quelli che hanno ancora quota.
    """
    if len(testo) > TETTO_CARATTERI:
        raise ValueError(f"testo di {len(testo)} caratteri, oltre il tetto di {TETTO_CARATTERI}: "
                         "spezzalo, non lo taglio io di nascosto")
    corpo = {
        "model": modello,
        "messages": [
            {"role": "system", "content": RUOLI.get(ruolo, RUOLI["lettore"])},
            {"role": "user", "content": f"{istruzioni}\n\n--- TESTO ---\n{testo}"},
        ],
    }
    ultimo = None
    for n in range(tentativi):
        try:
            d = _chiama(corpo)
            if "choices" in d:
                u = d.get("usage") or {}
                return {
                    "risposta": d["choices"][0]["message"]["content"],
                    "modello_servito": d.get("model"),
                    "token": u.get("total_tokens"),
                }
            ultimo = json.dumps(d)[:300]
        except urllib.error.HTTPError as e:
            ultimo = e.read().decode("utf-8", "replace")[:300]
        except Exception as e:  # rete, applicazione chiusa
            ultimo = f"{type(e).__name__}: {e}"
        corpo["model"] = MODELLO_DEFAULT
        time.sleep(2 * (n + 1))
    raise RuntimeError(f"il terzo non ha risposto dopo {tentativi} tentativi: {ultimo}")


def _scrivi_uscita(nome: str, testo: str) -> Path:
    """Solo dentro dal-terzo/: un errore del terzo deve restare dove si vede."""
    pulito = "".join(ch for ch in nome if ch.isalnum() or ch in "-_.")
    if not pulito or pulito != nome:
        raise ValueError(f"nome di file non accettato: {nome!r}")
    USCITE.mkdir(parents=True, exist_ok=True)
    f = USCITE / pulito
    f.write_text(testo, encoding="utf-8", newline="")
    return f


def _annota(riga: str) -> None:
    GIORNALE.parent.mkdir(parents=True, exist_ok=True)
    if not GIORNALE.exists():
        GIORNALE.write_text("# Giornale del terzo (FreeLLMAPI)\n\n"
                            "Ogni turno dato al terzo, con il modello che ha servito e i token.\n\n",
                            encoding="utf-8", newline="")
    with GIORNALE.open("a", encoding="utf-8", newline="") as f:
        f.write(riga + "\n")


def apri_sessione(titolo: str, primo_messaggio: str,
                  modello: str = MODELLO_DEFAULT) -> dict:
    """Apre una conversazione VISIBILE nel Playground dell'applicazione.

    Richiesta del proprietario l'8 dicembre 2026: «su free LLM devi aprire una nuova sessione
    come su open code, cosa che non ho visto verificarsi». Chiamare `/v1/chat/completions` fa
    passare il lavoro e lo registra nelle statistiche, ma NON lascia una sessione che si possa
    aprire e leggere nel Playground: quella vive nella tabella `playground_conversations`.

    Lo scambio e' vero: la domanda passa dal router come tutte le altre, e nel Playground
    finisce quello che il modello ha davvero risposto, non un testo preparato.
    """
    r = chiedi(primo_messaggio, "(nessun testo allegato: e' l'apertura della sessione)", modello)
    ora = int(time.time() * 1000)
    messaggi = [
        {"role": "user", "content": primo_messaggio},
        {"role": "assistant", "content": r["risposta"]},
    ]
    db = CARTELLA_APP / "freeapi.db"
    c = sqlite3.connect(db, timeout=15)
    try:
        c.execute("pragma journal_mode=WAL")
        cur = c.execute(
            "insert into playground_conversations "
            "(title, messages_json, model, system_prompt, created_at_ms, updated_at_ms) "
            "values (?,?,?,?,?,?)",
            (titolo, json.dumps(messaggi, ensure_ascii=False), modello, None, ora, ora))
        c.commit()
        ident = cur.lastrowid
    finally:
        c.close()
    return {"id": ident, "titolo": titolo, "modello_servito": r["modello_servito"],
            "token": r["token"], "risposta": r["risposta"]}


def stato() -> dict:
    k = chiave()
    if not k:
        return {"vivo": False, "motivo": "chiave non trovata"}
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{porta()}/v1/models",
                                     headers={"Authorization": f"Bearer {k}"})
        with urllib.request.urlopen(req, timeout=15) as r:
            d = json.loads(r.read().decode("utf-8"))
        return {"vivo": True, "porta": porta(), "modelli": len(d.get("data", []))}
    except Exception as e:
        return {"vivo": False, "motivo": f"{type(e).__name__}: {e}"}


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Il terzo della squadra: lavoro di volume, gratis.")
    s = p.add_subparsers(dest="cosa", required=True)
    s.add_parser("stato", help="l'applicazione risponde? quanti modelli?")
    c = s.add_parser("chiedi", help="un compito di lettura o riordino")
    c.add_argument("--compito", required=True, help="nome breve, finisce nel giornale")
    c.add_argument("--istruzioni", required=True)
    c.add_argument("--file", help="il testo da leggere (altrimenti da standard input)")
    c.add_argument("--uscita", help="nome del file in cervello/SQUADRA/dal-terzo/")
    c.add_argument("--modello", default=MODELLO_DEFAULT)
    c.add_argument("--ruolo", default="lettore", choices=sorted(RUOLI),
                   help="il subagente: lettore, ict, riscrittore, classificatore")
    ses = s.add_parser("sessione", help="apre una conversazione visibile nel Playground")
    ses.add_argument("--titolo", required=True)
    ses.add_argument("--messaggio", required=True)
    ses.add_argument("--modello", default=MODELLO_DEFAULT)
    a = p.parse_args(argv)

    if a.cosa == "sessione":
        r = apri_sessione(a.titolo, a.messaggio, a.modello)
        _annota(f"- {datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%MZ')} "
                f"sessione aperta nel Playground #{r['id']} \"{r['titolo']}\": "
                f"{r['modello_servito']}, {r['token']} token")
        print(json.dumps({k: v for k, v in r.items() if k != "risposta"}, ensure_ascii=False))
        print("--- ha risposto ---")
        print(r["risposta"][:600])
        return 0

    if a.cosa == "stato":
        print(json.dumps(stato(), ensure_ascii=False))
        return 0

    testo = Path(a.file).read_text(encoding="utf-8", errors="replace") if a.file else sys.stdin.read()
    t0 = time.time()
    r = chiedi(a.istruzioni, testo, a.modello, ruolo=a.ruolo)
    quando = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    dove = ""
    if a.uscita:
        f = _scrivi_uscita(a.uscita, r["risposta"])
        dove = f" -> {f.relative_to(RADICE).as_posix()}"
    _annota(f"- {quando} {a.compito} [{a.ruolo}]: {r['modello_servito']}, {r['token']} token, "
            f"{time.time() - t0:.1f}s{dove}")
    print(r["risposta"] if not a.uscita else f"scritto in {dove.strip(' ->')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
