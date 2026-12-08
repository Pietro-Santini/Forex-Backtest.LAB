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
# 8 dicembre 2026). Il primo calcolo era una MEDIA sui lotti totali, ed era sbagliato in modo
# silenzioso: XAUUSD -3,48 EUR su 0,73 lotti dava 4,77 EUR/lotto, ma guardando deal per deal
# (misura di OpenCode, 8 dicembre 2026) la tariffa per lotto NON e' costante, perche' il broker
# arrotonda l'addebito:
#
#   0,01 lotti -> 4,00 EUR/lotto (8 casi, addebito fisso di 0,04 EUR)
#   >= 0,02 lotti -> da 4,67 a 5,00 EUR/lotto
#
# La media di 4,77 era quindi tirata GIU' dagli otto deal da 0,01 lotti, che sono i piu' piccoli
# e i meno rappresentativi di come si opera davvero. Usarla come pareggio SOTTOSTIMA il costo su
# qualunque volume normale, e un pareggio sottostimato non da' errore: muove lo stop troppo
# vicino e chiude in perdita un trade «a pareggio». Per questo si prende il MASSIMO misurato ai
# volumi veri (5,00 su XAUUSD, 3,00 su XAGUSD) e non la media: nel dubbio, piu' costoso.
# La commissione misurata e' round-turn (apertura + chiusura in un solo record di
# /history_deals), quindi copre l'intero giro, che e' esattamente quello che il pareggio deve
# coprire.
# Gli altri asset non avevano NESSUN deal chiuso in quella finestra: la loro commissione NON e'
# misurata, e il valore qui e' un default prudente (5,00 EUR/lotto, pari al massimo misurato).
# La differenza e' dichiarata in `fonte`, perche' un numero misurato e un numero prudente non
# vanno confusi: il secondo va sostituito appena ci sono deal.
COMMISSIONE_NON_MISURATA_EUR_LOTTO = 5.00

# `valuta_quote` e' la valuta in cui lo strumento QUOTA, e non e' un dettaglio: la commissione e'
# in EUR, la distanza da calcolare e' in prezzo, e il cambio che le lega e' EUR verso QUELLA
# valuta. Su USDJPY la valuta quote e' JPY, non USD: usando EURUSD al suo posto il pareggio
# risulterebbe circa centosessanta volte troppo piccolo - lo stesso errore silenzioso delle
# regole 18 e 19, dove una baseline sbagliata non da' errore, da' un numero che sembra buono.
COSTI = {
    "XAUUSD": {"contratto": 100.0, "valuta_quote": "USD", "commissione_eur_per_lotto": 5.00,
               "fonte": "misurata su 17 deal chiusi (60 giorni al 2026-12-08): massimo ai "
                        "volumi >= 0,02 lotti, non la media 4,77 che l'arrotondamento dei "
                        "lotti da 0,01 tirava giu'"},
    "XAGUSD": {"contratto": 5000.0, "valuta_quote": "USD", "commissione_eur_per_lotto": 3.00,
               "fonte": "misurata su 5 deal chiusi (60 giorni al 2026-12-08): massimo per "
                        "deal, non la media 2,80 soggetta allo stesso arrotondamento"},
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

# ------------------------------------------------------- il guadagno oltre il pareggio: misura
#
# Il proprietario, 8 dicembre 2026, dopo che gli avevo proposto 10 pip fissi:
#
#   «mettimi il guadagno a 10 pip, 20 pip, 30 pip, cioe' quello lo decidi te, deve essere
#    diverso per ogni operazione, ogni asset e su ogni time frame, quindi questo dopo lo regoli
#    te di conseguenza, facendo un'analisi di mercato e lo autocomprendi da solo.»
#
# Aveva ragione, e la misura lo dice senza appello. ATR mediano di UNA candela, misurato sul feed
# su 300 candele per coppia (8 dicembre 2026):
#
#            M1      M5      M15     M30
#   XAUUSD   190     429     828     1143   pip
#   XAGUSD   4,5     9,4     18,2    26,2
#   EURUSD   1,5     2,4     4,9     6,6
#   GBPUSD   1,7     3,1     5,6     7,9
#   USDJPY   1,5     3,1     6,8     9,4
#
# Dieci pip fissi sarebbero stati il 5% di una sola candela M1 sull'oro - cioe' nulla - e SEI
# VOLTE E MEZZA una candela M1 intera su EURUSD, cioe' un livello che il prezzo non raggiunge.
# Un numero unico non e' prudente ne' aggressivo: e' semplicemente senza senso su qualcosa.
#
# IL CRITERIO, in tre pezzi, ognuno con il suo perche':
#
#   guadagno = max( pareggio,  min( QUOTA_ATR x ATR_mediano(asset, tf),
#                                   QUOTA_PERCORSO x movimento_gia_percorso ) )
#
#   1. QUOTA_ATR x ATR: la scala del mercato. Un quarto del movimento tipico di una candela di
#      QUEL timeframe su QUELL'asset: abbastanza da valere qualcosa, abbastanza poco da non
#      trasformare il break-even in un take profit.
#   2. QUOTA_PERCORSO x movimento percorso: il tetto che rende lo stop raggiungibile. Senza di
#      esso, su XAUUSD M30 il guadagno sarebbe 285 pip (2,86 USD) e a 1R percorsi bloccherebbe
#      oltre META' del movimento fatto: un ritracciamento normale lo colpirebbe subito. Si blocca
#      un quarto di quello che il prezzo ha GIA' concesso, non di quello che si spera.
#   3. il pareggio come minimo: non e' una scelta, e' un costo. Sotto il pareggio una chiusura
#      «a pareggio» e' una perdita.
#
# L'ATR e' una tabella MISURATA, non indovinata, e si rimisura: il mercato cambia e una tabella
# ferma invecchia. Finche' non si rimisura, questi sono i numeri dell'8 dicembre 2026 e la data
# e' scritta accanto.
QUOTA_ATR = 0.25
QUOTA_PERCORSO = 0.25
ATR_MISURATO_UTC = "2026-12-08"  # misurata il mattino, M1 rivista la sera (minimo)

# ATR mediano in PREZZO (non in pip), per asset e timeframe. Mediano e non medio di proposito:
# la media di un true range viene tirata su dalle poche candele di notizia, e un guadagno
# tarato su quelle sarebbe troppo largo nelle ore normali.
#
# RIMISURATA la sera dell'8 dicembre 2026 da OpenCode, su mia richiesta, sullo stesso feed e con
# lo stesso metodo. Gli scostamenti dalla misura del mattino: XAUUSD M1 -9%, XAGUSD -16%,
# EURUSD -10%, GBPUSD e USDJPY invariati; XAUUSD M30 +18,5%. Sono scostamenti normali in una
# giornata di mercato, non un errore di nessuna delle due misure.
#
# COSA SE NE FA: si tiene il MINIMO fra le due misure, non la piu' recente e non la media. Il
# motivo e' la direzione del rischio, non la fedelta' al dato. Il guadagno di break-even sposta
# lo stop AVANTI, nel senso del profitto: un guadagno piu' grande rende lo stop piu' facile da
# colpire con un ritracciamento normale, cioe' aumenta il rischio di fermare un trade che stava
# andando bene. Quindi un ATR piu' piccolo e' la scelta prudente, ed e' la stessa regola delle
# basi dei limiti (regola 18) e dei costi (regola 20): nel dubbio, piu' stretto.
# I timeframe oltre M1 restano quelli del mattino: la rimisura completa di M5/M15/M30 non c'e'
# ancora, e dove non c'e' una seconda misura non si cambia niente.
ATR_MEDIANO = {
    ("XAUUSD", "M1"): 1.729,  ("XAUUSD", "M5"): 4.29,
    ("XAUUSD", "M15"): 8.28,  ("XAUUSD", "M30"): 11.43,
    ("XAGUSD", "M1"): 0.0376,  ("XAGUSD", "M5"): 0.094,
    ("XAGUSD", "M15"): 0.182, ("XAGUSD", "M30"): 0.262,
    ("EURUSD", "M1"): 0.000135,  ("EURUSD", "M5"): 0.00024,
    ("EURUSD", "M15"): 0.00049, ("EURUSD", "M30"): 0.00066,
    ("GBPUSD", "M1"): 0.000169,  ("GBPUSD", "M5"): 0.00031,
    ("GBPUSD", "M15"): 0.00056, ("GBPUSD", "M30"): 0.00079,
    ("USDJPY", "M1"): 0.015,  ("USDJPY", "M5"): 0.031,
    ("USDJPY", "M15"): 0.068, ("USDJPY", "M30"): 0.094,
}

# Quando il timeframe di una posizione non si sa, si usa il PIU' PICCOLO fra quelli misurati per
# quell'asset, non il piu' grande: un dato mancante non deve allargare uno stop. E' la stessa
# regola delle basi dei limiti (regola 18): nel dubbio, piu' stretto.
TF_PIU_PRUDENTE = "M1"

GUADAGNO_ATTIVO = True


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


def atr_mediano(asset: str, timeframe: str | None) -> float | None:
    """L'ATR mediano misurato per asset e timeframe, o None se non e' fra quelli misurati.

    Senza timeframe si usa TF_PIU_PRUDENTE: il dato mancante non deve allargare lo stop.
    """
    if not isinstance(asset, str):
        return None
    a = asset.strip().upper()
    tf = (timeframe or TF_PIU_PRUDENTE).strip().upper() if isinstance(timeframe, str) else TF_PIU_PRUDENTE
    valore = ATR_MEDIANO.get((a, tf))
    if valore is None:
        valore = ATR_MEDIANO.get((a, TF_PIU_PRUDENTE))
    return valore


def guadagno_oltre_pareggio(asset: str, pip: float | None,
                            cambi: float | dict | None = None,
                            guadagno_pip: float | None = None,
                            timeframe: str | None = None,
                            movimento_percorso: float | None = None) -> float | None:
    """Quanto guadagno bloccare oltre il pareggio. Vedi il criterio in testa al modulo.

    `movimento_percorso` e' quanto il prezzo ha GIA' fatto a favore, in prezzo: e' il tetto che
    rende lo stop raggiungibile. Senza di esso resta la sola scala di mercato, e lo si dichiara.
    `guadagno_pip`, se passato, scavalca l'ATR: serve per provare un numero, non per l'uso
    normale, perche' un numero fisso e' proprio quello che la misura ha smentito.
    """
    pareggio = distanza_pareggio_netto(asset, cambi)
    if pareggio is None:
        return None

    scelto_a_mano = guadagno_pip is not None
    if scelto_a_mano:
        richiesto = max(0.0, float(guadagno_pip))
        da_mercato = richiesto * pip if isinstance(pip, (int, float)) and pip > 0 else None
    else:
        atr = atr_mediano(asset, timeframe)
        da_mercato = QUOTA_ATR * atr if atr is not None else None

    if da_mercato is None:
        return pareggio

    # Senza il movimento gia' percorso il tetto non puo' mordere: l'8 dicembre 2026 la misura
    # mostrava un guadagno di 47.5 pip su XAUUSD M1 proprio in quel caso. Qui si sceglie la
    # prudenza: niente guadagno oltre il pareggio finche' il percorso non e' noto.
    if not scelto_a_mano and not (isinstance(movimento_percorso, (int, float))
                                  and movimento_percorso > 0):
        return pareggio

    if isinstance(movimento_percorso, (int, float)) and movimento_percorso > 0:
        da_mercato = min(da_mercato, QUOTA_PERCORSO * movimento_percorso)

    return max(da_mercato, pareggio)


def stop_di_pareggio(asset: str, lato: str, prezzo_apertura: float, pip: float | None,
                     cambi: float | dict | None = None,
                     guadagno_pip: float | None = None,
                     con_guadagno: bool | None = None,
                     timeframe: str | None = None,
                     movimento_percorso: float | None = None) -> dict | None:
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
    attivo = GUADAGNO_ATTIVO if con_guadagno is None else bool(con_guadagno)
    percorso_noto = isinstance(movimento_percorso, (int, float)) and movimento_percorso > 0
    if attivo:
        g = guadagno_oltre_pareggio(asset, pip, cambi, guadagno_pip,
                                    timeframe, movimento_percorso)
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
            f"({in_pip(guadagno)}), "
            + ("guadagno SPENTO" if not attivo else
               (f"da {QUOTA_ATR:.0%} dell'ATR mediano {timeframe or TF_PIU_PRUDENTE} misurato il "
                f"{ATR_MISURATO_UTC}, con tetto a {QUOTA_PERCORSO:.0%} del movimento percorso"
                if percorso_noto else
                "nessun guadagno oltre il pareggio: il movimento gia' percorso non e' noto, "
                "quindi il tetto non potrebbe mordere"))
            + f". Stop a {stop:.5g}, "
            f"distanza totale {distanza:.5g} dall'apertura {prezzo_apertura:.5g}."
        ),
    }
