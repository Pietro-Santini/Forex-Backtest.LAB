# -*- coding: utf-8 -*-
"""Quanto costa davvero chiudere una posizione, e dove sta il pareggio VERO.

PERCHE' ESISTE. L'8 dicembre 2026 il proprietario ha chiesto:

  «il break-even nel livello devi valutarlo tu, per ogni asset e' diverso, perche' devi
   calcolare quello che e' lo spread e quindi devi impostarlo a secondo della distanza che
   c'e' tra il livello 0 euro assoluto e il vero prezzo di chiusura che sarebbe al prezzo di
   entrata [...] imposta anche una strategia per non impostare sempre break even a 0 euro, ma
   mettilo anche a un livello magari di guadagno di 10 pip o 20 pip o 30 pip a seconda [...]
   cosi' in modo tale che le operazioni chiuse a break even comunque portano sempre un po' di
   guadagno.»

Fino a quel giorno `decidi_breakeven` portava lo stop al prezzo di apertura piu' `0.1 * pip`, e
con il pip ignoto (regola 19) a zero esatto. Due numeri, misurati quel giorno:

  - **Lo spread e' GIA' dentro il prezzo di apertura.** Non e' un ragionamento: 14 deal veri
    dello storico mostrano `profit` uguale a
    `(prezzo_chiusura - prezzo_apertura) x contratto x volume / cambio` senza alcuno scarto
    fisso, per BUY e per SELL. Si apre all'ask e si chiude al bid, quindi a stop sul prezzo di
    apertura il lordo e' zero. Da coprire resta la **commissione**, non lo spread.
  - **La commissione pesa molto piu' del margine che c'era.** Su XAUUSD, 4,77 EUR per lotto e un
    contratto da 100 oz fanno 0,05185 di prezzo: **5,18 pip**, contro gli 0,1 pip del margine
    vecchio. Insufficiente di cinquantadue volte. Su XAGUSD il pareggio e' 0,06 pip, e li' gli
    0,1 pip bastavano: per questo il livello non puo' essere un numero unico per tutti gli asset,
    come diceva il proprietario.

COSA FA QUESTO MODULO. Due numeri, tenuti separati di proposito:
  1. `distanza_pareggio_netto`: quanto va spostato lo stop oltre l'apertura perche' il P/L NETTO
     sia zero. E' un costo misurato, non una scelta.
  2. `guadagno_dichiarato_pip`: quanto si vuole guadagnare OLTRE il pareggio. E' una scelta, e
     va validata col backtest come ha chiesto il proprietario. Il valore iniziale e' dichiarato
     qui sotto, non nascosto nel codice che lo usa.

Lo spread resta misurato e restituito perche' serve altrove (soglia di rumore, slippage), ma
NON entra nel pareggio: entrarci sarebbe contarlo due volte.
"""
from __future__ import annotations

# ---------------------------------------------------------------- costi misurati per asset
#
# `commissione_eur_per_lotto` viene dallo storico deal vero di questo conto (60 giorni al
# 8 dicembre 2026): XAUUSD -3,48 EUR su 0,73 lotti in 17 deal = 4,77 EUR/lotto; XAGUSD -0,42 EUR
# su 0,15 lotti in 5 deal = 2,80 EUR/lotto. Gli altri asset non avevano NESSUN deal chiuso in
# quella finestra: la loro commissione NON e' misurata, e il valore qui e' un default prudente
# (5,00 EUR/lotto, appena sopra il massimo misurato). La differenza e' dichiarata in `fonte`,
# perche' un numero misurato e un numero prudente non vanno confusi: il secondo va sostituito
# appena ci sono deal, con `ricalcola_commissioni_da_storico()`.
COMMISSIONE_NON_MISURATA_EUR_LOTTO = 5.00

# `valuta_quote` e' la valuta in cui lo strumento QUOTA, e non e' un dettaglio: la commissione e'
# in EUR, la distanza da calcolare e' in prezzo, e il cambio che le lega e' EUR verso QUELLA
# valuta. Su USDJPY la valuta quote e' JPY, non USD: usando EURUSD al suo posto il pareggio
# risulterebbe circa centosessanta volte troppo piccolo - lo stesso errore silenzioso delle
# regole 18 e 19, dove una baseline sbagliata non da' errore, da' un numero che sembra buono.
COSTI = {
    "XAUUSD": {"contratto": 100.0, "valuta_quote": "USD", "commissione_eur_per_lotto": 4.77,
               "fonte": "misurata su 17 deal chiusi (60 giorni al 2026-12-08)"},
    "XAGUSD": {"contratto": 5000.0, "valuta_quote": "USD", "commissione_eur_per_lotto": 2.80,
               "fonte": "misurata su 5 deal chiusi (60 giorni al 2026-12-08)"},
    "EURUSD": {"contratto": 100000.0, "valuta_quote": "USD",
               "commissione_eur_per_lotto": COMMISSIONE_NON_MISURATA_EUR_LOTTO,
               "fonte": "default prudente: nessun deal chiuso da misurare"},
    "GBPUSD": {"contratto": 100000.0, "valuta_quote": "USD",
               "commissione_eur_per_lotto": COMMISSIONE_NON_MISURATA_EUR_LOTTO,
               "fonte": "default prudente: nessun deal chiuso da misurare"},
    "USDJPY": {"contratto": 100000.0, "valuta_quote": "JPY",
               "commissione_eur_per_lotto": COMMISSIONE_NON_MISURATA_EUR_LOTTO,
               "fonte": "default prudente: nessun deal chiuso da misurare"},
}

# ------------------------------------------------------- il guadagno oltre il pareggio: scelta
#
# Il proprietario ha indicato «10 pip o 20 pip o 30 pip a seconda» e ha lasciato a me il valore,
# dicendo che poi lo si valida con analisi e backtest. Il criterio che ho scelto, dichiarato qui
# perche' si possa discutere il criterio e non solo il numero:
#
#   il guadagno e' 10 pip, MA almeno quanto il pareggio netto dell'asset.
#
# Il minimo serve perche' su un asset caro il pareggio da solo puo' superare i 10 pip: in quel
# caso un guadagno di 10 pip sarebbe piu' piccolo del costo che gia' si paga, cioe' una
# protezione piu' debole del rischio che copre. Raddoppiare il costo invece garantisce che anche
# uno slittamento pari all'intero costo lasci la chiusura in positivo.
#
# QUESTO NUMERO NON E' VALIDATO. E' un punto di partenza misurabile, non un risultato: va messo
# alla prova sul backtest, confrontando quanto si guadagna dalle chiusure a break-even con
# quanto si perde per essere stati fermati troppo presto. Finche' quella misura non c'e', nessuno
# deve scrivere da nessuna parte che 10 pip e' il valore giusto.
GUADAGNO_OLTRE_PAREGGIO_PIP = 10.0


def costi_asset(asset: str) -> dict | None:
    """I costi dichiarati di un asset, o None se non e' fra quelli noti (nessuna invenzione)."""
    if not isinstance(asset, str):
        return None
    return COSTI.get(asset.strip().upper())


def distanza_pareggio_netto(asset: str, cambi: float | dict | None = None) -> float | None:
    """Di quanto spostare lo stop oltre l'apertura perche' il P/L NETTO sia zero.

    Copre la COMMISSIONE, non lo spread: lo spread e' gia' dentro il prezzo di apertura (vedi la
    misura in testa al modulo).

    `cambi` lega la commissione (in EUR) alla distanza (in prezzo): serve il cambio EUR verso la
    valuta in cui lo strumento QUOTA. Si passa un dict {"USD": 1.087, "JPY": 174.0}; un singolo
    numero e' accettato solo per compatibilita' e vale come cambio di QUALUNQUE valuta, che e'
    giusto per un conto EUR su strumenti in USD e sbagliato su JPY.

    None se l'asset non e' noto o se manca il cambio della sua valuta: chi chiama deve
    accorgersene, non ricevere un numero piu' piccolo del vero. Un pareggio sottostimato non da'
    errore: muove lo stop troppo vicino e chiude in perdita un trade «a pareggio».
    """
    c = costi_asset(asset)
    if c is None:
        return None
    contratto = c.get("contratto")
    comm = c.get("commissione_eur_per_lotto")
    if not isinstance(contratto, (int, float)) or contratto <= 0:
        return None
    if not isinstance(comm, (int, float)) or comm < 0:
        return None
    valuta = c.get("valuta_quote")
    if isinstance(cambi, dict):
        cambio = cambi.get(valuta)
        if not isinstance(cambio, (int, float)) or cambio <= 0:
            return None
    elif isinstance(cambi, (int, float)) and cambi > 0:
        cambio = float(cambi)
    elif cambi is None and valuta == "EUR":
        cambio = 1.0
    else:
        return None
    return comm * cambio / contratto


def guadagno_oltre_pareggio(asset: str, pip: float | None,
                            cambi: float | dict | None = None,
                            guadagno_pip: float | None = None) -> float | None:
    """La distanza di GUADAGNO oltre il pareggio, in prezzo. Vedi il criterio in testa al modulo.

    Senza pip non si puo' tradurre «10 pip» in prezzo: si ritorna il solo pareggio come guadagno
    (il minimo dichiarato), invece di restituire zero e far credere che un guadagno ci sia.
    """
    pareggio = distanza_pareggio_netto(asset, cambi)
    if pareggio is None:
        return None
    richiesto = GUADAGNO_OLTRE_PAREGGIO_PIP if guadagno_pip is None else float(guadagno_pip)
    if richiesto < 0:
        richiesto = 0.0
    if not isinstance(pip, (int, float)) or pip <= 0:
        return pareggio
    return max(richiesto * pip, pareggio)


def stop_di_pareggio(asset: str, lato: str, prezzo_apertura: float, pip: float | None,
                     cambi: float | dict | None = None,
                     guadagno_pip: float | None = None,
                     con_guadagno: bool = True) -> dict | None:
    """Dove mettere lo stop di break-even, con il conto di come ci si e' arrivati.

    Ritorna un dict con `stop`, `pareggio`, `guadagno` e `motivo` scritto per esteso, perche' un
    numero che muove uno stop su un conto vero deve poter essere riletto e contestato. None se
    l'asset non e' noto o i dati non bastano: nessuno stop inventato.
    """
    if lato not in ("buy", "sell") or not isinstance(prezzo_apertura, (int, float)):
        return None
    pareggio = distanza_pareggio_netto(asset, cambi)
    if pareggio is None:
        return None
    guadagno = 0.0
    if con_guadagno:
        g = guadagno_oltre_pareggio(asset, pip, cambi, guadagno_pip)
        guadagno = g if g is not None else 0.0
    distanza = pareggio + guadagno
    stop = prezzo_apertura + distanza if lato == "buy" else prezzo_apertura - distanza
    c = costi_asset(asset) or {}
    in_pip = (lambda v: f"{v / pip:.2f} pip" if isinstance(pip, (int, float)) and pip > 0
              else "pip non noto")
    return {
        "stop": stop,
        "pareggio": pareggio,
        "guadagno": guadagno,
        "distanza": distanza,
        "motivo": (
            f"break-even netto su {asset}: pareggio {pareggio:.5g} ({in_pip(pareggio)}) a copertura "
            f"della commissione {c.get('commissione_eur_per_lotto')} EUR/lotto su contratto "
            f"{c.get('contratto')} - {c.get('fonte')}; lo spread NON e' sommato perche' e' gia' "
            f"dentro il prezzo di apertura. Guadagno oltre il pareggio {guadagno:.5g} "
            f"({in_pip(guadagno)}), valore DA VALIDARE col backtest. Stop a {stop:.5g}, "
            f"distanza totale {distanza:.5g} dall'apertura {prezzo_apertura:.5g}."
        ),
    }
