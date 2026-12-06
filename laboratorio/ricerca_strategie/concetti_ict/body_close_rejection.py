"""Body close vs wick rejection sui livelli chiave (fakeout / body break).

REGOLA IN PAROLE SEMPLICI
Quando il prezzo tocca un livello chiave (PDH/PDL, massimi/minimi di sessione,
equal highs/lows), puo' succedere due cose:
- REJECTION / FAKEOUT: lo stoppino buca il livello ma il corpo richiude dentro
  (il mercato ha "preso" la liquidita' oltre il livello e l'ha rifiutato).
- BODY BREAK: il corpo chiude oltre il livello (rottura vera, non solo stoppino).

Il modulo marca le candele che fanno uno di questi due esiti sui livelli noti.
Non decide la direzione del trade: segnala il comportamento del prezzo sul livello.

FONTE
ICT: liquidity sweep / stop hunt (lo sweep e' il wick oltre il livello con
richiusura dentro); conferma di rottura solo con chiusura corpo oltre il livello.
Riferimenti interni: liquidity-model-stop-losses.md, tipi-liquidita-trendline.md.
"""

from __future__ import annotations

from ._base import Contesto, iso, limita, oggetto

# --- attivazione e parametri ---
ATTIVO = True
NOME = "body_close_rejection"
FAMIGLIA = "zone"
DESCRIZIONE = "Rifiuto (wick oltre, corpo dentro) vs body break sui livelli chiave"
FONTE_POST = "Studio ICT-STUDIO liquidity-model-stop-losses.md (sweep/rejection vs body break)"
TETTO_MS = 15.0
FINESTRA_BARRE = 120
MAX_OGGETTI = 10
TOLL_PIP = 0.5
INCREMENTALE = True


def calcola(stato: Contesto) -> list[dict]:
    """Marca candele di rejection/fakeout o body_break sui livelli PDH/PDL, session, equal."""
    coda, _ = stato.coda(FINESTRA_BARRE)
    if len(coda) < 2:
        return []
    tol = TOLL_PIP * float(stato.pip)
    livelli = _livelli(stato)
    if not livelli:
        return []
    out: list[dict] = []
    for c in coda:
        hi = float(c["h"])
        lo = float(c["l"])
        cl = float(c["c"])
        ts = iso(int(c["t"]))
        for liv in livelli:
            L = float(liv["prezzo"])
            tipo = liv["tipo"]
            if tipo in ("pdh", "session_high", "equal_high"):
                if hi <= L + tol:
                    continue
                wick_oltre = hi - L
                body_break = cl > L + tol
                esito = "body_break" if body_break else "rejection_fakeout"
                close_dentro = not body_break
            else:  # pdl / session_low / equal_low
                if lo >= L - tol:
                    continue
                wick_oltre = L - lo
                body_break = cl < L - tol
                esito = "body_break" if body_break else "rejection_fakeout"
                close_dentro = not body_break
            out.append(oggetto(
                NOME, stato.timeframe, ts,
                L, cl,
                _motivo(tipo, L, esito, wick_oltre, cl),
                "alta" if esito == "rejection_fakeout" else "media",
                FONTE_POST,
                livello_tipo=tipo,
                livello_prezzo=L,
                livello_fonte=liv.get("fonte", ""),
                esito=esito,
                wick_oltre=round(float(wick_oltre), 6),
                close_dentro=bool(close_dentro),
                close=cl,
            ))
    # piu' recenti, poi limita
    out.sort(key=lambda o: str(o.get("barra_utc") or ""))
    return limita(out, MAX_OGGETTI)


def _livelli(stato: Contesto) -> list[dict]:
    livelli: list[dict] = []
    # PDH/PDL (prende il piu' recente)
    for o in _recenti(stato.oggetti("prev_day_high_low"), 1):
        hi = o.get("high", o.get("prezzo_b"))
        lo = o.get("low", o.get("prezzo_a"))
        fonte = str(o.get("giorno") or o.get("barra_utc") or "")
        if hi is not None:
            livelli.append({"tipo": "pdh", "prezzo": float(hi), "fonte": fonte})
        if lo is not None:
            livelli.append({"tipo": "pdl", "prezzo": float(lo), "fonte": fonte})
    # session high/low
    for o in _recenti(stato.oggetti("session_high_low"), 1):
        hi = o.get("high", o.get("prezzo_b"))
        lo = o.get("low", o.get("prezzo_a"))
        fonte = str(o.get("barra_utc") or "")
        if hi is not None:
            livelli.append({"tipo": "session_high", "prezzo": float(hi), "fonte": fonte})
        if lo is not None:
            livelli.append({"tipo": "session_low", "prezzo": float(lo), "fonte": fonte})
    # equal highs/lows (piu' recenti, limitati per non esplodere)
    for o in _recenti(stato.oggetti("equal_high_low"), 6):
        tipo = str(o.get("tipo") or "")
        prezzo = o.get("livello", o.get("prezzo_a"))
        if prezzo is None:
            continue
        if tipo == "equal_high":
            livelli.append({"tipo": "equal_high", "prezzo": float(prezzo), "fonte": str(o.get("barra_utc") or "")})
        elif tipo == "equal_low":
            livelli.append({"tipo": "equal_low", "prezzo": float(prezzo), "fonte": str(o.get("barra_utc") or "")})
    # cap livelli per sicurezza (evita costo quadratico e rumore)
    return livelli[:12]


def _recenti(oggetti: list[dict], quanti: int) -> list[dict]:
    ordinati = sorted(oggetti, key=lambda o: str(o.get("barra_utc") or ""))
    return list(reversed(ordinati[-quanti:]))


def _motivo(tipo: str, livello: float, esito: str, wick_oltre: float, close: float) -> str:
    nome = tipo.upper().replace("_", " ")
    if esito == "rejection_fakeout":
        return (f"{nome} {livello:.5f}: stoppino oltre di {wick_oltre:.5f} ma corpo richiude dentro "
                f"(close {close:.5f}) -> rejection/fakeout")
    return (f"{nome} {livello:.5f}: corpo chiude oltre il livello (close {close:.5f}, "
            f"wick oltre {wick_oltre:.5f}) -> body break")
