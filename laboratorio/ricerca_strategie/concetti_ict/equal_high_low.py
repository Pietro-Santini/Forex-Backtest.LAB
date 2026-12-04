"""Equal highs / equal lows — i livelli di liquidità per eccellenza.

REGOLA IN PAROLE SEMPLICI
Due o piu' massimi (o minimi) di swing che stanno allo stesso prezzo, dentro una
tolleranza piccolissima, formano un livello su cui si accumulano gli ordini di
chi esce in stop o entra in buy-stop: sopra una serie di massimi uguali ci sono i
sell-stop, sotto una serie di minimi uguali i buy-stop. Quando l'ultima fascia
rimasta viene consumata, quello e' il movimento "vero" della giornata. Il prezzo
che buca il livello e poi RICHIUDE dentro non ha rotto niente: ha preso la
liquidità (e' lo sweep, che resta un concetto a sé).

FONTE
cervello/ICT-STUDIO/liquidity-model-stop-losses.md (post @ict, letto 1 dicembre 2026);
cervello/ICT-STUDIO/tipi-liquidita-trendline.md (tre tipi: Old High/Low, Trendline,
Equal); sintesi operativa in cervello/ICT-STUDIO/REGOLE-OPERATIVE.md.

PERCHE' E' UN CONCETTO NUOVO
Il motore calcola gia' gli equal highs/lows (equal_highs_lows) ma li usa SOLO
dentro liquidity_sweep: non produce nessun oggetto "equal_high_low". Misurato: nei
file per asset di risultati/analisi_ict/ i nomi presenti sono liquidity_sweep,
fvg, ifvg, order_block, bos, choch, displacement, premium_discount,
session_high_low, prev_day_high_low — equal_high_low non compare. Questo modulo
lo rende un oggetto visibile.

DIFETTO MISURATO SULLA TOLLERANZA (non curato qui, per non cambiare i concetti
esistenti): analista_ict.py passa TOLL_PIP = 0.5 a equal_highs_lows() come
tolleranza in PREZZO, non in pip. Su XAUUSD significa 50 pip (largo ma tollerabile),
su EURUSD significa 5000 pip: due massimi di swing a 1.1010 e 1.1005 finiscono
nello stesso gruppo. Qui la tolleranza e' dichiarata in pip e moltiplicata per la
dimensione del pip dell'asset (0.5 pip), quindi i gruppi sono corretti per scala.
"""

from __future__ import annotations

from ._base import Contesto, gruppi_equal, iso, limita, oggetto

# ─── attivazione e parametri (in testa al file, come da richiesta) ───
ATTIVO = True                # False = concetto spento senza toccare il motore
NOME = "equal_high_low"
FAMIGLIA = "liquidita"
DESCRIZIONE = "gruppi di swing point dello stesso tipo a prezzo uguale (livello di liquidità)"
FONTE_POST = ("Studio ICT-STUDIO liquidity-model-stop-losses.md; tipi-liquidita-trendline.md; "
              "REGOLE-OPERATIVE.md (sezione Liquidità e sweep)")
TETTO_MS = 25.0              # tetto dichiarato su 2000 barre M1 (misurato: ~0.3 ms)
FINESTRA_BARRE = 300         # guarda solo le ultime 300 barre: il costo non cresce con la storia
MAX_OGGETTI = 12             # quanti livelli al massimo per timeframe
INCREMENTALE = True          # lavora solo sulla coda dichiarata, non su tutta la storia

TOLL_PIP = 0.5               # tolleranza in PIP (0.5 pip), non in unità di prezzo
MIN_SWING_NEL_GRUPPO = 2     # un livello è tale solo con almeno due swing


def calcola(stato: Contesto) -> list[dict]:
    """Gruppi di equal highs/lows fra gli swing point della finestra di lavoro."""
    coda, _ = stato.coda(FINESTRA_BARRE)
    toll = TOLL_PIP * stato.pip
    # gli swing point sono già calcolati dal motore: li filtro sulla stessa coda
    t_min = int(coda[0]["t"]) if coda else 0
    swings = [s for s in stato.swings if int(s["t"]) >= t_min]
    gruppi = gruppi_equal(swings, toll)
    gruppi = [g for g in gruppi if g["conteggio"] >= MIN_SWING_NEL_GRUPPO]
    # i piu' recenti per primi: un livello vecchio non serve a decidere adesso
    gruppi.sort(key=lambda g: -max(int(s["t"]) for s in g["swings"]))
    out: list[dict] = []
    for g in gruppi[:MAX_OGGETTI]:
        prezzi = [float(s["prezzo"]) for s in g["swings"]]
        tempi = [iso(int(s["t"])) for s in g["swings"]]
        tipo = "equal_high" if g["tipo"] == "high" else "equal_low"
        lato = "sell_side" if g["tipo"] == "high" else "buy_side"
        out.append(oggetto(
            NOME, stato.timeframe, tempi[-1],
            min(prezzi), max(prezzi),
            (f"{g['conteggio']} {'massimi' if g['tipo'] == 'high' else 'minimi'} di swing entro "
             f"{toll:.5f} a {g['livello']:.5f} — liquidità {lato}"),
            "media", FONTE_POST,
            tipo=tipo, livello=g["livello"], conteggio=g["conteggio"],
            tolleranza=toll, liquidita=lato, tempi_swing=tempi,
        ))
    return limita(out, MAX_OGGETTI)