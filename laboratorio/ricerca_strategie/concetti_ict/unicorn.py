"""Unicorn — un FVG e un Breaker Block che occupano la stessa zona.

REGOLA IN PAROLE SEMPLICI
Due oggetti che il motore già rileva, lo squilibrio (FVG) e la zona invertita
(Breaker Block), quando si sovrappongono formano una confluenza: la zona è doppia
motivo di reazione. Il modello Unicorn aspetta il ritracciamento del prezzo in
quella zona per considerare l'ingresso. Questo modulo la marca — non entra: marca
la fascia condivisa e i due oggetti che l'hanno prodotta.

L'ordine nel registro conta qui: il breaker_block viene calcolato prima, così
questo modulo lo trova nello stato condiviso (`nuovi`) senza ricalcolarlo.

FONTE
cervello/ICT-STUDIO/quattro-modelli-ict-unicorn-silver-bullet-po3-turtle-soup.md
("combina un FVG e un Breaker Block; quando le due zone si sovrappongono creano
un'area di confluenza; si aspetta il ritracciamento in quella zona");
cervello/ICT-STUDIO/fvg-breaker-block-sell-entry.md; sintesi in REGOLE-OPERATIVE.md
("The ICT Unicorn Model (FVG+Breaker)").
"""

from __future__ import annotations

from ._base import Contesto, intervallo, limita, oggetto

# ─── attivazione e parametri ───
ATTIVO = True
NOME = "unicorn"
FAMIGLIA = "confluenze"
DESCRIZIONE = "fascia dove un FVG e un Breaker Block si sovrappongono (zona di confluenza)"
FONTE_POST = ("Studio ICT-STUDIO quattro-modelli-ict-unicorn-silver-bullet-po3-turtle-soup.md; "
              "fvg-breaker-block-sell-entry.md; REGOLE-OPERATIVE.md (Unicorn)")
TETTO_MS = 30.0
FINESTRA_BARRE = 200
MAX_OGGETTI = 6
INCREMENTALE = True

MAX_FVG = 12                 # quanti FVG metto a confronto (i piu' recenti)
MAX_BREAKER = 6              # quanti Breaker Block
MAX_BARRE_DISTANZA = 30      # quanto possono essere lontani nel tempo
MIN_ALTEZZA_PIP = 0.2        # sotto questa altezza la sovrapposizione è trascurabile


def calcola(stato: Contesto) -> list[dict]:
    """Sovrapposizioni FVG + Breaker Block nella finestra recente."""
    coda, _ = stato.coda(FINESTRA_BARRE)
    if len(coda) < 5:
        return []
    t_min = int(coda[0]["t"])
    fvg = _nella_finestra(stato, "fvg", t_min, MAX_FVG)
    breaker = _nella_finestra(stato, "breaker_block", t_min, MAX_BREAKER)
    if not fvg or not breaker:
        return []
    out: list[dict] = []
    for f in fvg:
        for b in breaker:
            if abs(f["indice"] - b["indice"]) > MAX_BARRE_DISTANZA:
                continue
            basso = max(f["basso"], b["basso"])
            alto = min(f["alto"], b["alto"])
            if alto - basso < MIN_ALTEZZA_PIP * stato.pip:
                continue
            out.append(oggetto(
                NOME, stato.timeframe, f["utc"],
                basso, alto,
                (f"Unicorn: FVG {f['basso']:.5f}-{f['alto']:.5f} e Breaker Block "
                 f"{b['basso']:.5f}-{b['alto']:.5f} (direzione {b['direzione']}) "
                 f"sovrapposti in {basso:.5f}-{alto:.5f}"),
                "alta", FONTE_POST,
                direzione=b["direzione"], fvg_basso=f["basso"], fvg_alto=f["alto"],
                breaker_basso=b["basso"], breaker_alto=b["alto"],
                fvg_utc=f["utc"], breaker_utc=b["utc"], altezza=alto - basso,
            ))
    return limita(out, MAX_OGGETTI)


def _nella_finestra(stato, nome: str, t_min: int, quanti: int) -> list[dict]:
    trovati = []
    for o in stato.oggetti(nome):
        utc = str(o.get("barra_utc") or "")
        indice = stato.indice_da_utc(utc)
        if indice is None or int(stato.candele[indice]["t"]) < t_min:
            continue
        if nome == "breaker_block":
            basso = float(o.get("zona_da", 0.0) or 0.0)
            alto = float(o.get("zona_a", 0.0) or 0.0)
            direzione = int(o.get("direzione", 0) or 0)
        else:
            basso, alto = intervallo(o)
            direzione = int(o.get("direzione", 0) or 0)
        if alto <= basso:
            continue
        trovati.append({"indice": indice, "basso": basso, "alto": alto,
                        "utc": utc, "direzione": direzione})
    trovati.sort(key=lambda x: x["indice"])
    return trovati[-quanti:]