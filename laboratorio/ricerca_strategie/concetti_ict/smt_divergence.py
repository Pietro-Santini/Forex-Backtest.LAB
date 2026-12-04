"""SMT Divergence — uno strumento spazza la liquidità, l'altro non ci riesce.

REGOLA IN PAROLE SEMPLICI
Due mercati correlati (due indici, due coppie legate) tendono a fare le stesse
cose. Quando uno dei due spazza un massimo o un minimo precedente e l'altro, nello
stesso momento, NON ci riesce — si ferma prima senza fare il nuovo estremo — quel
disallineamento è la SMT Divergence: la liquidità è stata presa da una parte sola,
ed è un'anticipazione di inversione su entrambi. È una conferma, non un ingresso:
rafforza (o nega) gli altri oggetti dello stesso momento.

PERCHE' QUESTO CONCETTO È DIVERSO DAGLI ALTRI
È l'unico che per definizione guarda DUE strumenti. Il confronto è sulla STRUTTURA
(fare o non fare un nuovo massimo/minimo), non sul prezzo assoluto: EURUSD a 1.10 e
GBPUSD a 1.26 non hanno lo stesso numero, ma possono benissimo fare o non fare il
nuovo massimo nella stessa mezz'ora. La serie dello strumento correlato arriva dallo
stato condiviso (`correlati`), caricata dal motore solo se questo concetto è acceso.

FONTE
cervello/ICT-STUDIO/smt-divergence-a-plus-setup.md ("succede quando un liquidity
sweep appare in due strumenti correlati, ma uno dei due mostra uno sweep fallito");
cervello/ICT-STUDIO/london-open-model-killzone.md (SMT come conferma al passo 5);
sintesi in REGOLE-OPERATIVE.md ("SMT Divergence").

IPOTESI DICHIARATA — LE COPPIE
La mappa degli strumenti correlati non è data da nessuna fonte letta: è una scelta
di lavoro, dichiarata qui sotto, da confermare o correggere sui dati. Se la coppia
è sbagliata la divergenza non significa niente. Oro-argento in particolare sono
correlati di fatto, ma la forza della correlazione non è misurata in questo repo.
"""

from __future__ import annotations

from ._base import Contesto, iso, limita, oggetto

# ─── attivazione e parametri ───
ATTIVO = True
NOME = "smt_divergence"
FAMIGLIA = "conferme"
DESCRIZIONE = "uno strumento fa un nuovo massimo/minimo, il correlato non ci riesce nello stesso momento"
FONTE_POST = ("Studio ICT-STUDIO smt-divergence-a-plus-setup.md; "
              "london-open-model-killzone.md; REGOLE-OPERATIVE.md (SMT Divergence)")
TETTO_MS = 40.0
FINESTRA_BARRE = 200
MAX_OGGETTI = 4
INCREMENTALE = True

# Asset -> strumento correlato (IPOTESI, vedi docstring: nessuna fonte letta la dichiara).
STRUMENTI_CORRELATI: dict[str, str] = {
    "EURUSD": "GBPUSD", "GBPUSD": "EURUSD",
    "US30": "US500", "US500": "US30",
    "XAUUSD": "XAGUSD", "XAGUSD": "XAUUSD",
}
SOLO_TIMEFRAME = "M1"         # la serie del compagno è caricata su M1: è il timeframe del confronto
FINESTRA_LIVELLO = 30         # barre prima della candela per definire il massimo/minimo precedente
MAX_BARRE_FINESTRA = 45       # quanto spazio temporale do al compagno per fare (o non fare) lo sweep
TOLL_PIP = 0.5                # penetrazione minima oltre il livello, in pip


def calcola(stato: Contesto) -> list[dict]:
    """Divergenza fra il nuovo estremo di questo asset e quello del correlato."""
    if SOLO_TIMEFRAME and stato.timeframe != SOLO_TIMEFRAME:
        return []
    if not stato.correlati:
        return []  # nessuno strumento correlato disponibile: non si inventa nulla
    coda, _ = stato.coda(FINESTRA_BARRE)
    tol = TOLL_PIP * stato.pip
    n = len(coda)
    if n < FINESTRA_LIVELLO + MAX_BARRE_FINESTRA:
        return []
    out: list[dict] = []
    partner_nome = sorted(stato.correlati)[0]
    serie = stato.correlati[partner_nome]
    if len(serie) < 10:
        return []
    for i in range(n - MAX_BARRE_FINESTRA, n):
        c = coda[i]
        t = int(c["t"])
        storia = coda[max(0, i - FINESTRA_LIVELLO):i]
        if not storia:
            continue
        livello_basso = min(float(x["l"]) for x in storia)
        livello_alto = max(float(x["h"]) for x in storia)
        compagno_prima = [x for x in serie if int(x["t"]) < t][-FINESTRA_LIVELLO:]
        compagno_dopo = [x for x in serie if t <= int(x["t"]) <= t + MAX_BARRE_FINESTRA * 60]
        if not compagno_prima or not compagno_dopo:
            continue
        c_basso = min(float(x["l"]) for x in compagno_prima)
        c_alto = max(float(x["h"]) for x in compagno_prima)
        # ── questo asset fa un nuovo minimo, il compagno no ──
        if float(c["l"]) < livello_basso - tol and float(c["c"]) > livello_basso:
            if min(float(x["l"]) for x in compagno_dopo) >= c_basso - tol:
                out.append(_oggetto(stato, partner_nome, t, 1, livello_basso,
                                    float(c["l"]), c_basso,
                                    min(float(x["l"]) for x in compagno_dopo)))
                continue
        # ── questo asset fa un nuovo massimo, il compagno no ──
        if float(c["h"]) > livello_alto + tol and float(c["c"]) < livello_alto:
            if max(float(x["h"]) for x in compagno_dopo) <= c_alto + tol:
                out.append(_oggetto(stato, partner_nome, t, -1, livello_alto,
                                    float(c["h"]), c_alto,
                                    max(float(x["h"]) for x in compagno_dopo)))
                continue
    return limita(out, MAX_OGGETTI)


def _oggetto(stato, partner: str, t: int, direzione: int, livello: float,
             wick: float, livello_prima_partner: float,
             estremo_partner: float) -> dict:
    return oggetto(
        NOME, stato.timeframe, iso(t),
        livello, estremo_partner,
        (f"SMT {'rialzista' if direzione == 1 else 'ribassista'}: {stato.asset} buca "
         f"{livello:.5f} (estremo {wick:.5f}), "
         f"{partner} non fa il nuovo estremo (resta a {estremo_partner:.5f}, "
         f"massimo/minimo precedente {livello_prima_partner:.5f})"),
        "media", FONTE_POST,
        direzione=direzione, strumento_correlato=partner,
        livello=livello, wick=wick,
        livello_precedente_correlato=livello_prima_partner,
        estremo_correlato=estremo_partner,
    )