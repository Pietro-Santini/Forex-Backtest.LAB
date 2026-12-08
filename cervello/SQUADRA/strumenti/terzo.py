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
TETTO_CARATTERI = 120_000         # oltre, il file va spezzato a mano: niente troncature mute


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
        headers={"Authorization": f"Bearer {k}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=secondi) as r:
        return json.loads(r.read().decode("utf-8"))


def chiedi(istruzioni: str, testo: str, modello: str = MODELLO_DEFAULT,
           tentativi: int = 3) -> dict:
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
            {"role": "system", "content":
             "Rispondi in italiano. Sei il terzo di una squadra che lavora su un programma di "
             "trading. Il tuo compito e' leggere e riordinare, non decidere. Se un dato non c'e' "
             "nel testo che ti e' stato dato, scrivi 'non e' nel testo': non indovinare mai un "
             "numero, un nome di file o una data."},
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
    a = p.parse_args(argv)

    if a.cosa == "stato":
        print(json.dumps(stato(), ensure_ascii=False))
        return 0

    testo = Path(a.file).read_text(encoding="utf-8", errors="replace") if a.file else sys.stdin.read()
    t0 = time.time()
    r = chiedi(a.istruzioni, testo, a.modello)
    quando = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    dove = ""
    if a.uscita:
        f = _scrivi_uscita(a.uscita, r["risposta"])
        dove = f" -> {f.relative_to(RADICE).as_posix()}"
    _annota(f"- {quando} {a.compito}: {r['modello_servito']}, {r['token']} token, "
            f"{time.time() - t0:.1f}s{dove}")
    print(r["risposta"] if not a.uscita else f"scritto in {dove.strip(' ->')}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
