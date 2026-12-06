"""OB Mean Threshold (50%) — livello medio dell'Order Block e esito al retest.

REGOLA IN PAROLE SEMPLICI
Ogni Order Block ha un "mean threshold" al 50% della sua zona (metà tra zona_da
e zona_a). Quando il prezzo torna (retest) sull'OB, quel livello fa da spartiacque:
- RISPETTATO: il prezzo tocca la zona dell'OB ma non attraversa il 50% (regge sopra
  il 50% per un OB rialzista, sotto per un OB ribassista) -> la zona tiene.
- VIOLATO: il prezzo penetra oltre il 50% della zona al retest -> il mean threshold
  è stato rotto e l'OB è debole.
- NESSUNO: dopo l'OB, nella finestra osservata, il prezzo non è più tornato sulla zona.

Questo modulo NON crea Order Block: legge quelli già calcolati dal motore
(stato.oggetti("order_block")) e li annota con il mean threshold e l'esito.

FONTE
Studio ICT: Order Blocks (mean threshold 50% come livello di reazione/invalidazione
al retest della zona OB). Riferimento interno: cervello/ICT-STUDIO (DTP2QO4kk66-order-blocks.md).
"""

from __future__ import annotations

from typing import Optional

from ._base import Contesto, iso, limita, oggetto

# --- attivazione e parametri ---
ATTIVO = True
NOME = "ob_mean_threshold"
FAMIGLIA = "zone"
DESCRIZIONE = "Mean Threshold (50%) dell'OB e verifica rispettato/violato al retest"
FONTE_POST = "Studio ICT-STUDIO DTP2QO4kk66-order-blocks.md (Mean Threshold 50% OB)"
TETTO_MS = 10.0
FINESTRA_BARRE = 300
MAX_OB = 12
MAX_OGGETTI = 12
INCREMENTALE = False


def calcola(stato: Contesto) -> list[dict]:
    """Annota mean threshold 50% e esito retest per gli OB recenti."""
    coda, offset = stato.coda(FINESTRA_BARRE)
    if len(coda) < 3:
        return []
    ob_recenti = _piu_recenti(stato.oggetti("order_block"), MAX_OB)
    out: list[dict] = []
    for ob in ob_recenti:
        dir_ob = int(ob.get("direzione", 0) or 0)
        if dir_ob not in (1, -1):
            continue
        zona_basso = float(ob.get("zona_da", ob.get("prezzo_a", 0.0)) or 0.0)
        zona_alto = float(ob.get("zona_a", ob.get("prezzo_b", 0.0)) or 0.0)
        if zona_alto <= zona_basso:
            continue
        mean_50 = (zona_basso + zona_alto) / 2.0
        i_ob = stato.indice_da_utc(str(ob.get("barra_utc") or ""))
        if i_ob is None:
            # OB fuori dalla storia conosciuta: non posso valutare il retest in modo affidabile
            continue
        # lavora sulla coda: converti indice assoluto -> indice nella coda
        i_coda = i_ob - offset
        partenza = i_coda + 1
        if partenza < 0:
            partenza = 0
        esito, retest_utc, barra_retest = _esito_retest(coda, partenza, zona_basso, zona_alto, mean_50, dir_ob)
        motivo = _motivo(dir_ob, zona_basso, zona_alto, mean_50, esito, retest_utc)
        out.append(oggetto(
            NOME, stato.timeframe, str(ob.get("barra_utc") or ""),
            zona_basso, zona_alto,
            motivo,
            "media" if esito == "nessuno" else "alta",
            FONTE_POST,
            ob_utc=str(ob.get("barra_utc") or ""),
            direzione=dir_ob,
            zona_da=zona_basso,
            zona_a=zona_alto,
            mean_50=mean_50,
            retest_utc=retest_utc,
            esito_retest=esito,
            barra_retest_utc=barra_retest,
        ))
    return limita(out, MAX_OGGETTI)


def _piu_recenti(oggetti: list[dict], quanti: int) -> list[dict]:
    ordinati = sorted(oggetti, key=lambda o: str(o.get("barra_utc") or ""))
    return list(reversed(ordinati[-quanti:]))


def _esito_retest(coda: list[dict], partenza: int, basso: float, alto: float,
                  mean_50: float, dir_ob: int) -> tuple[str, Optional[str], Optional[str]]:
    """Primo retest della zona OB: rispettato se tiene il 50%, violato se lo attraversa."""
    for i in range(max(0, partenza), len(coda)):
        c = coda[i]
        lo = float(c["l"])
        hi = float(c["h"])
        # tocca la zona?
        if lo > alto or hi < basso:
            continue
        t = iso(int(c["t"]))
        if dir_ob == 1:
            # OB rialzista (demand): il retest viene dall'alto; violato se scende sotto il 50%
            if lo < mean_50:
                return "violato", t, t
            return "rispettato", t, t
        else:
            # OB ribassista (supply): il retest viene dal basso; violato se sale sopra il 50%
            if hi > mean_50:
                return "violato", t, t
            return "rispettato", t, t
    return "nessuno", None, None


def _motivo(dir_ob: int, basso: float, alto: float, mean_50: float,
            esito: str, retest_utc: Optional[str]) -> str:
    verso = "rialzista" if dir_ob == 1 else "ribassista"
    base = f"OB {verso} {basso:.5f}-{alto:.5f}, mean threshold 50%={mean_50:.5f}"
    if esito == "rispettato":
        return f"{base}: retest a {retest_utc} RISPETTATO (il prezzo ha tenuto il 50%)"
    if esito == "violato":
        return f"{base}: retest a {retest_utc} VIOLATO (il prezzo ha attraversato il 50%)"
    return f"{base}: nessun retest nella finestra osservata"
