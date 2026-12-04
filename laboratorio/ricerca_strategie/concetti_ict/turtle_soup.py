"""Turtle Soup — il falso breakout che non riesce a continuare.

REGOLA IN PAROLE SEMPLICI
Il prezzo buca un massimo o un minimo precedente (sembra un breakout) ma NON riesce
a continuare: chiude di nuovo dentro e, pezzo per pezzo, la struttura gira dall'altra
parte. È uno sweep con l'enfasi sul FALLIMENTO della continuazione, non sullo sweep
in sé: il segnale è il rigetto rapido, confermato da un cambio di struttura (BOS o
CHoCH) nella direzione opposta a quella del falso breakout.

Questo modulo distingue il Turtle Soup dal CHoCH generico del motore con tre
controlli in sequenza temporale:
1. falso breakout — l'ombra buca uno swing recente, il corpo no;
2. nessuna prosecuzione — entro poche barre nessuna chiusura oltre il livello rotto;
3. inversione — un BOS o un CHoCH nella direzione opposta, subito dopo.

FONTE
cervello/ICT-STUDIO/quattro-modelli-ict-unicorn-silver-bullet-po3-turtle-soup.md
("si concentra sui falsi breakout attorno a livelli di liquidità significativi...
quando il prezzo spazza un massimo o un minimo precedente ma non riesce a
continuare"); sintesi in cervello/ICT-STUDIO/REGOLE-OPERATIVE.md.
"""

from __future__ import annotations

from bisect import bisect_right
from typing import Optional

from ._base import Contesto, iso, limita, oggetto


def _candidati_inversione(stato: Contesto, direzione: int) -> dict:
    """BOS e CHoCH di una direzione, ordinati per istante (cache del ciclo).

    MISURATO (4 dicembre) il COSTO, non il comportamento: `_inversione` rifaceva, per
    OGNI barra della finestra, un giro su tutti i bos/choch dello stato (3140 + 2330 su
    una M1 da 2000 barre) con due chiamate a iso() per candidato: 73 ms su M1, quasi
    cento volte il tetto dichiarato (30 ms). Qui i candidati si preparano una volta per
    direzione e si cercano con bisect: stesso ordine cronologico, stesso risultato,
    costo che non cresce con il numero di oggetti.
    """
    chiave = ("turtle_soup_inversione", direzione)
    cache = stato.cache.get(chiave)
    if cache is not None:
        return cache
    cache = {}
    for nome in ("bos", "choch"):
        lista = []
        for o in stato.oggetti(nome):
            if int(o.get("direzione", 0) or 0) != direzione:
                continue
            utc = str(o.get("barra_utc") or "")
            if not utc:
                continue
            lista.append((utc, float(o.get("livello_rotto") or o.get("prezzo_a") or 0)))
        lista.sort(key=lambda x: x[0])   # sort stabile: a parità di istante vince il primo
        cache[nome] = ([u for u, _ in lista], lista)
    stato.cache[chiave] = cache
    return cache

# ─── attivazione e parametri ───
ATTIVO = True
NOME = "turtle_soup"
FAMIGLIA = "falsi_breakout"
DESCRIZIONE = "falso breakout di uno swing recente, senza prosecuzione, con inversione subito dopo"
FONTE_POST = ("Studio ICT-STUDIO quattro-modelli-ict-unicorn-silver-bullet-po3-turtle-soup.md; "
              "REGOLE-OPERATIVE.md (Silver Bullet, Power of Three, Turtle Soup)")
TETTO_MS = 30.0
FINESTRA_BARRE = 100
MAX_OGGETTI = 4
INCREMENTALE = True

FINESTRA_LIVELLO = 30        # barre prima della candela per definire lo swing recente
MAX_BARRE_SENZA_PROSECUZIONE = 5   # quante barre aspetto prima di dire "non continua"
MAX_BARRE_CONFERMA = 8       # quante barre aspetto l'inversione (BOS/CHoCH)
TOLL_PIP = 0.5               # penetrazione minima oltre il livello, in pip


def calcola(stato: Contesto) -> list[dict]:
    """Ultimi falsi breakout non continuati con inversione confermata."""
    coda, _ = stato.coda(FINESTRA_BARRE)
    tol = TOLL_PIP * stato.pip
    n = len(coda)
    if n < FINESTRA_LIVELLO + MAX_BARRE_CONFERMA:
        return []
    out: list[dict] = []
    for i in range(FINESTRA_LIVELLO, n - 1):
        c = coda[i]
        storia = coda[max(0, i - FINESTRA_LIVELLO):i]
        if not storia:
            continue
        livello_alto = max(float(x["h"]) for x in storia)
        livello_basso = min(float(x["l"]) for x in storia)
        for segno, livello, direzione in ((1, livello_alto, -1), (-1, livello_basso, 1)):
            rotto = (float(c["h"]) > livello + tol) if segno > 0 else (float(c["l"]) < livello - tol)
            if not rotto:
                continue
            # il corpo non deve aver continuato: chiusura ancora dentro il livello
            if segno > 0 and float(c["c"]) >= livello:
                continue
            if segno < 0 and float(c["c"]) <= livello:
                continue
            # nessuna prosecuzione nelle barre dopo
            prosegue = False
            for j in range(i + 1, min(i + 1 + MAX_BARRE_SENZA_PROSECUZIONE, n)):
                if segno > 0 and float(coda[j]["c"]) > livello:
                    prosegue = True
                    break
                if segno < 0 and float(coda[j]["c"]) < livello:
                    prosegue = True
                    break
            if prosegue:
                continue
            inversione = _inversione(stato, coda, i, direzione, MAX_BARRE_CONFERMA)
            if inversione is None:
                continue
            out.append(oggetto(
                NOME, stato.timeframe, iso(int(c["t"])),
                livello, float(c["c"]),
                (f"Turtle Soup {'ribassista' if direzione == -1 else 'rialzista'}: falso breakout "
                 f"{'sopra' if segno > 0 else 'sotto'} {livello:.5f} senza prosecuzione, "
                 f"{inversione['nome']} a {inversione['livello']:.5f} nella direzione opposta"),
                "alta", FONTE_POST,
                direzione=direzione, livello_rotto=livello,
                wick=(float(c["h"]) if segno > 0 else float(c["l"])),
                chiusura=float(c["c"]),
                conferma=inversione["nome"], conferma_utc=inversione["barra_utc"],
            ))
            break  # un solo falso breakout per candela
    return limita(out, MAX_OGGETTI)


def _inversione(stato, coda: list[dict], i: int, direzione: int,
                quante: int) -> Optional[dict]:
    """Primo BOS/CHoCH nella direzione data, entro `quante` barre dalla candela i.

    Stessa regola di prima (il primo per istante, fra bos e choch, con istante
    nell'intervallo), ma sui candidati già ordinati: due chiamate a iso() per barra
    invece di due per oggetto, e la ricerca con bisect al posto del giro completo.
    """
    t_min = int(coda[i]["t"])
    t_max = int(coda[min(i + quante, len(coda) - 1)]["t"])
    dopo = iso(t_min)
    fino_a = iso(t_max)
    cache = _candidati_inversione(stato, direzione)
    scelto: Optional[tuple[str, float, str]] = None
    for nome in ("bos", "choch"):
        utcs, lista = cache[nome]
        j = bisect_right(utcs, dopo)          # primo con istante > quello della candela
        if j >= len(lista):
            continue
        cand = (lista[j][0], lista[j][1], nome)
        if cand[0] > fino_a:
            continue
        if scelto is None or cand[0] < scelto[0]:
            scelto = cand
    if scelto is None:
        return None
    return {"nome": scelto[2], "barra_utc": scelto[0], "livello": scelto[1]}