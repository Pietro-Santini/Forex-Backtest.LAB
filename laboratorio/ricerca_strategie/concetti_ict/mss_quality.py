"""Qualita' MSS (Market Structure Shift) per BOS/CHoCH.

REGOLA IN PAROLE SEMPLICI
Non tutti i BOS/CHoCH sono uguali. Un MSS "valido" ha conferme:
1) c'e' stato uno sweep di liquidita' poco prima (presa liquidita' -> poi shift);
2) la rottura avviene con chiusura del corpo oltre lo swing (non solo stoppino);
3) c'e' displacement o FVG associato (energia/spostamento vero);
4) avviene vicino a un livello HTF noto (PDH/PDL, session high/low, equal H/L).

Questo modulo NON ricalcola BOS/CHoCH: legge quelli esistenti e li classifica
con score 0-4 e label valido/debole.

FONTE
ICT: MSS dopo sweep + displacement; conferma con chiusura corpo (non wick).
Riferimenti interni: liquidity-model-stop-losses.md, REGOLE-OPERATIVE.md.
"""

from __future__ import annotations

from ._base import Contesto, iso, limita, oggetto

# --- attivazione e parametri ---
ATTIVO = True
NOME = "mss_quality"
FAMIGLIA = "struttura"
DESCRIZIONE = "Classifica BOS/CHoCH come MSS valido/debole con score 0-4"
FONTE_POST = "Studio ICT-STUDIO MSS: sweep+displacement+close oltre swing+livello HTF"
TETTO_MS = 20.0
FINESTRA_SWEEP_BARRE = 60
MAX_BARRE_ASSOCIAZIONE = 5
MAX_OGGETTI = 15
VALIDO_MIN_SCORE = 3
TOLL_LIVELLO_PIP = 2.0
INCREMENTALE = True


def calcola(stato: Contesto) -> list[dict]:
    """Valuta qualita' di BOS e CHoCH recenti."""
    eventi = []
    for nome in ("bos", "choch"):
        for o in stato.oggetti(nome):
            e = dict(o)
            e["_tipo_evento"] = nome
            eventi.append(e)
    if not eventi:
        return []
    # ordina e tieni i piu' recenti
    eventi.sort(key=lambda o: str(o.get("barra_utc") or ""))
    eventi = eventi[-MAX_OGGETTI:]

    livelli = _livelli_htf(stato)
    out: list[dict] = []
    for ev in eventi:
        i_ev = stato.indice_da_utc(str(ev.get("barra_utc") or ""))
        direzione = int(ev.get("direzione", 0) or 0)
        livello_rotto = _f(ev.get("livello_rotto"))
        ts_ev = str(ev.get("barra_utc") or "")

        c1 = _ha_sweep_precedente(stato, i_ev, direzione)
        c2 = _chiusura_corpo_oltre(stato, i_ev, direzione, livello_rotto)
        c3 = _ha_displacement_o_fvg(stato, i_ev, direzione)
        c4 = _vicino_livello_htf(livello_rotto, livelli, stato.pip)

        criteri = {
            "sweep_precedente": c1,
            "close_oltre_swing": c2,
            "displacement_o_fvg": c3,
            "livello_htf_vicino": c4,
        }
        score = sum(1 for v in criteri.values() if v)
        valido = score >= VALIDO_MIN_SCORE
        nome_out = "mss_valido" if valido else "mss_debole"
        motivo = _motivo(ev.get("_tipo_evento", "bos"), direzione, score, criteri, valido, ts_ev)
        out.append(oggetto(
            NOME, stato.timeframe, ts_ev,
            ev.get("prezzo_a"), ev.get("prezzo_b"),
            motivo,
            "alta" if valido else "media",
            FONTE_POST,
            bos_utc=ts_ev,
            bos_tipo=str(ev.get("_tipo_evento") or "bos"),
            direzione=direzione,
            livello_rotto=livello_rotto,
            criteri=criteri,
            score_0_4=score,
            valido=valido,
            label=nome_out,
        ))
    return limita(out, MAX_OGGETTI)


def _f(v):
    try:
        return float(v) if v is not None else None
    except (TypeError, ValueError):
        return None


def _ha_sweep_precedente(stato: Contesto, i_ev: int | None, direzione: int) -> bool:
    if i_ev is None:
        # fallback su tempo: non possiamo misurare finestre barre, usa solo presenza? no, meglio False
        return False
    for sw in stato.oggetti("liquidity_sweep"):
        i_sw = stato.indice_da_utc(str(sw.get("barra_utc") or ""))
        if i_sw is None:
            continue
        delta = i_ev - i_sw
        if delta < 0 or delta > FINESTRA_SWEEP_BARRE:
            continue
        # sweep opposto alla direzione del break e' coerente (sweep low prima di BOS up, ecc.)
        tipo = str(sw.get("tipo_sweep") or "")
        if direzione == 1 and tipo == "low_sweep":
            return True
        if direzione == -1 and tipo == "high_sweep":
            return True
        # se direzione sconosciuta, accetta qualunque sweep precedente
        if direzione == 0:
            return True
    return False


def _chiusura_corpo_oltre(stato: Contesto, i_ev: int | None, direzione: int, livello_rotto: float | None) -> bool:
    # criterio ricavabile: BOS/CHoCH del motore e' definito come chiusura oltre lo swing.
    # Se troviamo la candela la verifichiamo; se no, ci fidiamo della definizione BOS/CHoCH.
    if livello_rotto is None or direzione not in (1, -1):
        return False
    if i_ev is None or i_ev < 0 or i_ev >= len(stato.candele):
        # oggetto BOS/CHoCH del motore implica chiusura oltre swing
        return True
    cl = float(stato.candele[i_ev]["c"])
    if direzione == 1:
        return cl > livello_rotto
    return cl < livello_rotto


def _ha_displacement_o_fvg(stato: Contesto, i_ev: int | None, direzione: int) -> bool:
    if i_ev is None:
        return False
    for nome in ("displacement", "fvg"):
        for o in stato.oggetti(nome):
            i_o = stato.indice_da_utc(str(o.get("barra_utc") or ""))
            if i_o is None:
                continue
            if abs(i_ev - i_o) > MAX_BARRE_ASSOCIAZIONE:
                continue
            dir_o = int(o.get("direzione", 0) or 0)
            if direzione == 0 or dir_o == 0 or dir_o == direzione:
                return True
    return False


def _vicino_livello_htf(livello_rotto: float | None, livelli: list[float], pip: float) -> bool:
    if livello_rotto is None or not livelli:
        return False
    tol = TOLL_LIVELLO_PIP * float(pip)
    for L in livelli:
        if abs(float(L) - livello_rotto) <= tol:
            return True
    return False


def _livelli_htf(stato: Contesto) -> list[float]:
    out: list[float] = []
    for o in stato.oggetti("prev_day_high_low"):
        for k in ("high", "low", "prezzo_b", "prezzo_a"):
            v = _f(o.get(k))
            if v is not None:
                out.append(v)
    for o in stato.oggetti("session_high_low"):
        for k in ("high", "low", "prezzo_b", "prezzo_a"):
            v = _f(o.get(k))
            if v is not None:
                out.append(v)
    for o in stato.oggetti("equal_high_low"):
        v = _f(o.get("livello"))
        if v is not None:
            out.append(v)
    # dedup semplice
    uniq = []
    for v in out:
        if not any(abs(v - u) < 1e-9 for u in uniq):
            uniq.append(v)
    return uniq


def _motivo(tipo_evento: str, direzione: int, score: int, criteri: dict, valido: bool, ts_ev: str) -> str:
    verso = "long" if direzione == 1 else "short" if direzione == -1 else "n/d"
    label = "MSS VALIDO" if valido else "MSS debole"
    attivi = [k for k, v in criteri.items() if v]
    mancanti = [k for k, v in criteri.items() if not v]
    return (f"{label} ({tipo_evento} {verso}, {ts_ev}): score {score}/4. "
            f"Criteri ok: {','.join(attivi) if attivi else 'nessuno'}. "
            f"Mancanti: {','.join(mancanti) if mancanti else 'nessuno'}.")
