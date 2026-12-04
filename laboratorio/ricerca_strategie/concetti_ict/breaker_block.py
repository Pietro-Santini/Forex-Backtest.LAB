"""Breaker Block — un Order Block che ha fallito e ha capovolto il ruolo.

REGOLA IN PAROLE SEMPLICI
Un Order Block è una zona che il prezzo di solito rispetta. Il Breaker Block è
quella stessa zona DOPO che il prezzo l'ha attraversata completamente invece di
reggere: da supporto diventa resistenza (e viceversa). I tre passi, in ordine
temporale tassativo:
1. parte da un Order Block normale (quelli che il motore rileva già);
2. FALLIMENTO — il prezzo lo attraversa tutto (chiusura oltre il bordo lontano),
   non lo tocca e basta; contemporaneo o subito dopo c'è un Break of Structure
   nella direzione del passaggio;
3. RETEST — il prezzo torna su quella stessa zona e da lì riparte nella nuova
   direzione. La zona è ora un Breaker, con ruolo invertito rispetto all'OB.

La sequenza temporale è il cuore: se il retest venisse prima del fallimento non
sarebbe un Breaker, sarebbe un Order Block qualunque.

FONTE
cervello/ICT-STUDIO/breaker-block-definizione-operativa.md (i 3 passi e i 5 criteri
di qualità); cervello/ICT-STUDIO/bearish-crt-cinque-zone-reazione.md (la quinta zona
di reazione); sintesi in REGOLE-OPERATIVE.md ("Breaker Block: fallimento +
capovolgimento di ruolo").
"""

from __future__ import annotations

from typing import Optional

from ._base import Contesto, iso, limita, oggetto

# ─── attivazione e parametri ───
ATTIVO = True
NOME = "breaker_block"
FAMIGLIA = "zone"
DESCRIZIONE = "Order Block attraversato completamente + BOS opposto + ritorno sulla stessa zona"
FONTE_POST = ("Studio ICT-STUDIO breaker-block-definizione-operativa.md; "
              "bearish-crt-cinque-zone-reazione.md; REGOLE-OPERATIVE.md (Breaker Block)")
TETTO_MS = 40.0
FINESTRA_BARRE = 300         # quanta storia scandisco per il fallimento e il retest
MAX_OGGETTI = 6
INCREMENTALE = True

MAX_ORDER_BLOCK = 12         # quanti OB del motore prendo in esame (i piu' recenti)
MAX_BARRE_TRA_EVENTI = 60    # quanti passi possono esserci fra OB, rottura, BOS e retest
MIN_CORPO_ROTTURA_PIP = 0.5  # la chiusura deve superare il bordo di almeno questo, in pip


def calcola(stato: Contesto) -> list[dict]:
    """Breaker block: OB fallito + BOS + retest, nell'ordine."""
    coda, _ = stato.coda(FINESTRA_BARRE)
    tol = MIN_CORPO_ROTTURA_PIP * stato.pip
    n = len(coda)
    if n < 5:
        return []
    out: list[dict] = []
    ob_recenti = _piu_recenti(stato.oggetti("order_block"), MAX_ORDER_BLOCK)
    for ob in ob_recenti:
        dir_ob = int(ob.get("direzione", 0) or 0)
        if dir_ob not in (1, -1):
            continue
        zona_basso = float(ob.get("zona_da", ob.get("prezzo_a", 0.0)) or 0.0)
        zona_alto = float(ob.get("zona_a", ob.get("prezzo_b", 0.0)) or 0.0)
        if zona_alto <= zona_basso:
            continue
        i_ob = stato.indice_da_utc(str(ob.get("barra_utc")))
        if i_ob is None or i_ob >= n - 1:
            continue
        # ── 2. fallimento: chiusura oltre il bordo lontano dell'OB ──
        rottura = _prima_barra_oltre(coda, i_ob + 1, zona_basso, zona_alto, dir_ob, tol)
        if rottura is None:
            continue
        i_rot, segno = rottura
        # il BOS conferma il passaggio, nella direzione del fallimento
        dir_bos = -dir_ob if dir_ob == 1 else 1
        bos = _evento_fra(stato, "bos", dir_bos, i_rot, i_rot + MAX_BARRE_TRA_EVENTI, n)
        if bos is None:
            continue
        i_bos = stato.indice_da_utc(str(bos.get("barra_utc")))
        if i_bos is None:
            continue
        # ── 3. retest della stessa zona, dopo il BOS ──
        retest = _primo_retest(coda, i_bos + 1, zona_basso, zona_alto)
        if retest is None:
            continue
        i_ret = retest
        out.append(oggetto(
            NOME, stato.timeframe, iso(int(coda[i_ret]["t"])),
            zona_basso, zona_alto,
            (f"Breaker {'rialzista' if dir_bos == 1 else 'ribassista'}: Order Block "
             f"{'rialzista' if dir_ob == 1 else 'ribassista'} fallito (chiusura oltre "
             f"{'il minimo' if dir_ob == 1 else 'il massimo'} della zona), BOS a "
             f"{float(bos.get('livello_rotto') or 0):.5f}, ritorno sulla zona a "
             f"{iso(int(coda[i_ret]['t']))}"),
            "alta", FONTE_POST,
            direzione=dir_bos, zona_da=zona_basso, zona_a=zona_alto,
            order_block_utc=str(ob.get("barra_utc")), direzione_ob_originale=dir_ob,
            rottura_utc=iso(int(coda[i_rot]["t"])), bos_utc=str(bos.get("barra_utc")),
            retest_utc=iso(int(coda[i_ret]["t"])),
        ))
    return limita(out, MAX_OGGETTI)


def _piu_recenti(oggetti: list[dict], quanti: int) -> list[dict]:
    ordinati = sorted(oggetti, key=lambda o: str(o.get("barra_utc") or ""))
    return list(reversed(ordinati[-quanti:]))


def _prima_barra_oltre(coda: list[dict], partenza: int, basso: float, alto: float,
                       dir_ob: int, tol: float) -> Optional[tuple[int, int]]:
    """Prima barra che chiude oltre il bordo lontano dell'OB (fallimento)."""
    for i in range(partenza, len(coda)):
        c = coda[i]
        if dir_ob == 1 and float(c["c"]) < basso - tol:
            return i, -1
        if dir_ob == -1 and float(c["c"]) > alto + tol:
            return i, 1
    return None


def _evento_fra(stato, nome: str, direzione: int, da_indice: int, fino_a_indice: int,
                n: int) -> Optional[dict]:
    """Primo oggetto di quel nome e direzione fra due indici assoluti."""
    t_da = int(stato.candele[max(0, da_indice)]["t"]) if da_indice < n else None
    t_a = int(stato.candele[min(fino_a_indice, n - 1)]["t"])
    candidati = []
    for o in stato.oggetti(nome):
        if int(o.get("direzione", 0) or 0) != direzione:
            continue
        utc = str(o.get("barra_utc") or "")
        if t_da is not None and utc <= iso(t_da):
            continue
        if utc > iso(t_a):
            continue
        candidati.append(o)
    if not candidati:
        return None
    return sorted(candidati, key=lambda o: str(o.get("barra_utc") or ""))[0]


def _primo_retest(coda: list[dict], partenza: int, basso: float, alto: int) -> Optional[int]:
    """Prima barra il cui range tocca la zona dell'ex Order Block."""
    for i in range(partenza, len(coda)):
        c = coda[i]
        if float(c["l"]) <= alto and float(c["h"]) >= basso:
            return i
    return None