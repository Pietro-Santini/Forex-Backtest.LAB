# -*- coding: utf-8 -*-
"""Il terzo legge le SLIDE dei post ICT, cioe' fa lui l'estrapolazione dei dati.

ORDINE DEL PROPRIETARIO, 9 dicembre 2026: «tu su Instagram non devi fare assolutamente
nulla. Quello che devi fare e' free LLM. E non tu. Cioe', l'estrapolazione dei dati non lo
devi fare tu. Dalla pagina Instagram. ICT. Ma lo devi fare free LLM.»

Perche' serviva questo strumento. `terzo.py` manda SOLO testo, e `ict_ondata.py` lavora su
file di testo gia' estratti: nessuno dei due puo' leggere un'immagine. Ma nei post ICT
l'insegnamento sta DENTRO le slide, e col solo testo il terzo riceveva la didascalia e
nient'altro. Misurato il 9 dicembre: 16 file in `cervello/ICT-STUDIO/ocr/` stanno sotto i
2500 byte, cioe' sono la didascalia e le slide non sono mai state lette, e fra quelli ci
sono kill zones, power of 3, CRT, turtle soup, liquidity sweep.

Il catalogo del router ha modelli che leggono le immagini (misurato lo stesso giorno:
gemini-*-flash, gpt-4o, qwen2.5-vl-72b, llama-3.2-90b-vision, ling-3.0-flash-vl e altri).
`auto` NON va bene qui: instrada anche su modelli di solo testo, che non vedono l'immagine
e rispondono comunque, inventando. Quindi si chiede un modello con la vista, e se e'
esaurito si passa al successivo della lista, dichiarandolo.

Quello che questo strumento NON fa: non apre Instagram e non scarica niente. Riceve file
di immagine che stanno gia' sul disco. Chi li mette la' e' un altro passo, meccanico.

    python cervello/SQUADRA/strumenti/terzo_immagini.py leggi \\
        --post DV_L7sNiofI --nome ict-kill-zones \\
        --immagini cartella/slide1.png cartella/slide2.png

    python cervello/SQUADRA/strumenti/terzo_immagini.py modelli      # chi ha la vista
"""
import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)
import terzo  # noqa: E402  (sta nella stessa cartella: chiave, porta, giornale)

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(QUI)))
USCITA = os.path.join(RADICE, "cervello", "ICT-STUDIO", "ocr")

# In ordine di preferenza. Il primo che risponde vince; un modello esaurito non e' un guasto.
MODELLI_CON_VISTA = (
    "gemini-3.8-flash",
    "gemini-3.5-flash",
    "gemini-2.5-flash",
    "qwen2.5-vl-72b",
    "llama-3.2-90b-vision",
    "ling-3.0-flash-vl",
    "gpt-4o-mini",
    "gpt-4o",
)

ISTRUZIONI = """Sei davanti alle slide di un post didattico di trading (Inner Circle Trader).
Trascrivi TUTTO il testo che vedi, slide per slide, nell'ordine in cui compaiono.

Regole, e sono vincolanti:
- Riporta le parole che LEGGI. Non riassumere, non tradurre, non correggere.
- Numera le slide: "## Slide 1", "## Slide 2", e cosi' via.
- Se una slide contiene un grafico con etichette (livelli, orari, sigle come FVG, OB, BISI,
  SIBI, POI, killzone), scrivi quelle etichette cosi' come sono.
- Se una slide non ha testo leggibile, scrivi esattamente: "(nessun testo leggibile)".
  NON indovinare: una slide illeggibile dichiarata vale piu' di una slide inventata.
- Alla fine aggiungi una riga "## Cosa NON si legge" con le parti sfocate o tagliate.

Non aggiungere interpretazioni tue: di questo si occupa un altro passo."""

TIPI = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
        ".webp": "image/webp", ".gif": "image/gif"}


def _dato_immagine(percorso):
    ext = os.path.splitext(percorso)[1].lower()
    tipo = TIPI.get(ext)
    if tipo is None:
        raise SystemExit("RIFIUTATO: tipo di immagine non riconosciuto: %s" % percorso)
    with open(percorso, "rb") as f:
        grezzo = f.read()
    if not grezzo:
        raise SystemExit("RIFIUTATO: immagine vuota: %s" % percorso)
    return "data:%s;base64,%s" % (tipo, base64.b64encode(grezzo).decode("ascii"))


def _chiama(modello, immagini, istruzioni, secondi=240):
    contenuto = [{"type": "text", "text": istruzioni}]
    for dato in immagini:
        contenuto.append({"type": "image_url", "image_url": {"url": dato}})
    corpo = {
        "model": modello,
        "messages": [{"role": "user", "content": contenuto}],
        "temperature": 0,
    }
    req = urllib.request.Request(
        "http://127.0.0.1:%d/v1/chat/completions" % terzo.porta(),
        data=json.dumps(corpo).encode("utf-8"),
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer %s" % terzo.chiave()},
    )
    with urllib.request.urlopen(req, timeout=secondi) as r:
        return json.load(r)


def leggi(post, nome, percorsi, modelli=MODELLI_CON_VISTA):
    for p in percorsi:
        if not os.path.isfile(p):
            raise SystemExit("RIFIUTATO: non trovo l'immagine %s" % p)
    immagini = [_dato_immagine(p) for p in percorsi]

    errori = []
    for modello in modelli:
        try:
            d = _chiama(modello, immagini, ISTRUZIONI)
        except urllib.error.HTTPError as e:
            errori.append("%s: HTTP %s %s" % (modello, e.code, e.read()[:200]))
            continue
        except Exception as e:  # rete, timeout, router che chiude
            errori.append("%s: %s" % (modello, e))
            continue
        testo = ((d.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
        if not testo.strip():
            errori.append("%s: risposta vuota" % modello)
            continue
        return modello, testo, errori

    raise SystemExit("NESSUN MODELLO CON LA VISTA HA RISPOSTO:\n  " + "\n  ".join(errori))


def salva(post, nome, modello, testo, quante):
    os.makedirs(USCITA, exist_ok=True)
    f = os.path.join(USCITA, "%s-%s.md" % (post, nome))
    testa = (
        "# %s\n\n"
        "Fonte: https://instagram.com/ict/p/%s/\n"
        "Slide lette: %d. Letto dal terzo (FreeLLMAPI) col modello `%s`.\n"
        "Trascrizione delle slide, non un riassunto: le interpretazioni stanno altrove.\n\n"
        "---\n\n" % (nome.replace("-", " "), post, quante, modello)
    )
    with open(f, "w", encoding="utf-8") as h:
        h.write(testa + testo.rstrip() + "\n")
    return f


def main(argv=None):
    p = argparse.ArgumentParser(description="Il terzo legge le slide dei post ICT.")
    s = p.add_subparsers(dest="cosa", required=True)
    s.add_parser("modelli", help="quali modelli del catalogo potrebbero leggere immagini")
    l = s.add_parser("leggi", help="manda le slide al terzo e salva la trascrizione")
    l.add_argument("--post", required=True, help="identificativo Instagram del post")
    l.add_argument("--nome", required=True, help="slug breve, finisce nel nome del file")
    l.add_argument("--immagini", required=True, nargs="+")
    a = p.parse_args(argv)

    if a.cosa == "modelli":
        req = urllib.request.Request(
            "http://127.0.0.1:%d/v1/models" % terzo.porta(),
            headers={"Authorization": "Bearer %s" % terzo.chiave()})
        d = json.load(urllib.request.urlopen(req, timeout=30))
        presenti = {x.get("id", "") for x in d.get("data", [])}
        for m in MODELLI_CON_VISTA:
            print("%s  %s" % ("c'e'   " if m in presenti else "assente", m))
        return 0

    modello, testo, errori = leggi(a.post, a.nome, a.immagini)
    f = salva(a.post, a.nome, modello, testo, len(a.immagini))
    for e in errori:
        print("saltato ->", e)
    print("letto con:", modello)
    print("scritto  :", f, os.path.getsize(f), "byte")
    if os.path.getsize(f) < 2500:
        print("ATTENZIONE: sotto i 2500 byte. Un file cosi' magro e' il sintomo delle slide")
        print("non lette: NON dichiarare COPERTO questo post, controlla le immagini.")
    terzo._annota("terzo_immagini: %s letto con %s, %d byte"
                  % (a.post, modello, os.path.getsize(f)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
