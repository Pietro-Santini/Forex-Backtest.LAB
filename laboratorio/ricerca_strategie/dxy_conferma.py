"""DXY come CONFERMA delle aperture — mai come blocco.

Sola lettura: l'unica sorgente e' una GET su ``http://127.0.0.1:8001/history``
(il feed demo del progetto). Nessun POST, nessun ordine, nessuna scrittura su
disco, nessun identificativo di modello o chiave API.

Perche' esiste (misurato il 4 dicembre 2026 sul conto MetaQuotes-Demo):
  - su questo terminale NON esiste un indice dollaro visibile. ``USDX`` e'
    l'ETF "SGI Enhanced Core ETF" (prezzo ~25), NON il Dollar Index: e' un
    falso amico. ``UUP`` (Invesco DB USD Index Bullish Fund) e ``USDU``
    (WisdomTree Bloomberg U.S. Dollar Bullish Fund) sono veri proxy DXY ma
    hanno l'ultima candela H1 ferma da ore, quindi nessun tick live;
  - il numero +0,156 circolante e' stato RIPRODOTTO esattamente: viene da 49
    "ritorni H1" costruiti su 50 timestamp comuni, ma QUEI timestamp sono
    distanti anche piu' di un'ora (i ETF non quotano di notte). Con solo passi
    H1 veri la stessa coppia USDX/XAUUSD da' circa +0,05, e i veri proxy DXY
    danno segno NEGATIVO. Quindi: il segno va misurato, non assunto, e un salto
    di piu' ore NON e' un ritorno H1.

Regola operativa: la correlazione mobile e' una CONFERMA. Se il dato manca, e'
fermo, il campione e' corto o il segno e' instabile, l'esito e' "non disponibile"
e ``blocca`` e' SEMPRE False: nessuna apertura viene impedita da questo modulo.
"""
from __future__ import annotations

import json
import math
import re
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable

FEED = "http://127.0.0.1:8001"
TIMEFRAME = "H1"
PASSO_H1 = 3600
CONTEGGIO_CANDELE = 200

# Soglie dichiarate: ogni numero qui sotto e' un'ASSUNZIONE esplicita, non un
# valore verita'. Chi le cambia deve cambiarle qui e nei test che le misurano.
CAMPIONE_MINIMO = 30        # sotto 30 ritorni la componente NON si applica
FINESTRA_DEFAULT = 60       # ritorni H1 considerati (finestra mobile)
SOGLIA_SEGNO = 0.10         # |correlazione| minima per ritenere il segno
SOGLIA_FORZA = 0.0015       # mossa H1 del DXY sotto lo 0,15% = "neutro"
MAX_ETA_SECONDI = 3 * PASSO_H1   # oltre 3 ore sull'ultima barra: dato fermo
COPERTURA_MINIMA_PROXY = 0.80    # peso minimo dei majors presenti
MIN_GAMBE_PROXY = 4

# Pesi ICE del Dollar Index, dichiarati come ASSUNZIONE: non sono una verita'
# di mercato e cambiano nel tempo. Il segno e' quello del DOLLARO: EURUSD su
# vuol dire dollaro debole (-1), USDJPY su vuol dire dollaro forte (+1).
PESI_PROXY: dict[str, float] = {
    "EURUSD": 0.576, "USDJPY": 0.136, "GBPUSD": 0.119,
    "USDCHF": 0.091, "AUDUSD": 0.062, "USDCAD": 0.042,
}
SEGNO_PROXY: dict[str, int] = {
    "EURUSD": -1, "GBPUSD": -1, "AUDUSD": -1,
    "USDJPY": 1, "USDCHF": 1, "USDCAD": 1,
}
# I pesi dichiarati sommano 1,026 (arrotondamento delle quote ICE): non sono
# una verita'. La copertura e' sempre riferita a QUESTO totale, e i pesi usati
# vengono rinormalizzati a 1 prima del calcolo.
PESI_TOTALE = sum(PESI_PROXY.values())

Feed = Callable[[str], dict]


def feed_demo(path: str) -> dict:
    """Una sola GET, in sola lettura, sul feed del progetto."""
    with urllib.request.urlopen(FEED + path, timeout=15) as risposta:
        return json.loads(risposta.read().decode("utf-8", errors="replace"))


@dataclass
class FonteDXY:
    """Sorgente usata per la misura. ``ritorni`` sono (timestamp, ritorno_H1)."""
    simbolo: str | None
    tipo: str                      # "indice" | "etf" | "proxy"
    ritorni: list[tuple[int, float]]
    fresco: bool
    eta_secondi: int
    dettaglio: str
    copertura: float = 1.0
    pesi: dict[str, float] = field(default_factory=dict)


@dataclass
class Calibrazione:
    """Esito della correlazione mobile, per asset e per sessione."""
    asset: str
    sessione: str
    finestra: int
    n: int
    valore: float | None
    segno: str                     # "positivo" | "negativo" | "indefinito"
    stabile: bool
    applicabile: bool
    motivo: str


# ─── lettura e preparazione delle serie ──────────────────────────────────

def carica_serie(feed: Feed, simbolo: str, count: int = CONTEGGIO_CANDELE) -> dict[int, float]:
    """Una GET /history. Ritorna {timestamp_utc: close}; vuoto se manca il dato."""
    try:
        path = "/history?symbol=%s&timeframe=%s&count=%d" % (
            urllib.parse.quote(str(simbolo)), TIMEFRAME, count)
        dato = feed(path)
    except Exception:
        return {}
    if not isinstance(dato, dict) or not dato.get("ok"):
        return {}
    out: dict[int, float] = {}
    for candela in dato.get("candles") or []:
        try:
            prezzo = float(candela["close"])
            if prezzo > 0:
                out[int(candela["time"])] = prezzo
        except (KeyError, TypeError, ValueError):
            continue
    return out


def ritorni_contigui(serie: dict[int, float], ultimi: int | None = None) -> list[tuple[int, float]]:
    """Solo passi di esattamente un'ora: un buco NON diventa un ritorno H1."""
    ts = sorted(serie)
    out: list[tuple[int, float]] = []
    for prima, dopo in zip(ts, ts[1:]):
        if dopo - prima == PASSO_H1 and serie[prima] > 0:
            out.append((dopo, serie[dopo] / serie[prima] - 1.0))
    return out[-ultimi:] if ultimi else out


def _pearson(x: list[float], y: list[float]) -> float:
    n = len(x)
    if n < 2 or n != len(y):
        return 0.0
    mx = sum(x) / n
    my = sum(y) / n
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    den = math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    return num / den if den > 0 else 0.0


def sessione_utc(t: int) -> str:
    """Classificazione ASSUNTA (UTC): Asia 00-07, Londra 07-12, NY 12-20.

    Il progetto ha piu' definizioni di sessione tra loro divergenti: chi ha
    una classificazione gia' usata dal decisore la passi a ``calibra`` con
    ``classifica_sessione``. Questa e' solo il ripiego dichiarato.
    """
    ora = datetime.fromtimestamp(t, tz=timezone.utc).hour
    if 0 <= ora < 7:
        return "asia"
    if 7 <= ora < 12:
        return "londra"
    if 12 <= ora < 20:
        return "newyork"
    return "fine"


# ─── rilevamento del simbolo ─────────────────────────────────────────────

def elenca_simboli(feed: Feed) -> list[dict]:
    """Poche GET /symbols in sola lettura, deduplicate per nome."""
    trovati: dict[str, dict] = {}
    for q in ("dxy", "usdx", "uup", "usdu", "dollar index"):
        try:
            dato = feed("/symbols?q=%s&limit=50" % urllib.parse.quote(q))
        except Exception:
            continue
        for simbolo in (dato or {}).get("simboli") or []:
            nome = simbolo.get("nome")
            if nome:
                trovati[nome] = simbolo
    return list(trovati.values())


def _punteggio(simbolo: dict) -> int:
    """3 = indice vero, 2 = ETF che segue l'indice, 0 = rifiuta.

    Il nome da solo NON basta: su MetaQuotes-Demo ``USDX`` e' un ETF qualunque.
    Si guarda descrizione e percorso, non solo il ticker.
    """
    nome = (simbolo.get("nome") or "").upper()
    testo = ((simbolo.get("descrizione") or "") + " " +
             (simbolo.get("percorso") or "")).lower()
    if "dollar index" in testo or "us dollar index" in testo or "\\index" in testo:
        return 3
    if "dollar bullish" in testo or ("usd" in testo and "index" in testo and "bullish" in testo):
        return 2
    if nome in ("DXY", "USDX", "DX-Y.NYB") and "index" in testo:
        return 3
    return 0


def ritorni_proxy(feed: Feed, ora: int | None = None, count: int = CONTEGGIO_CANDELE,
                  diagnostico: list[str] | None = None) -> tuple[list[tuple[int, float]], FonteDXY | None]:
    """Paniere pesato dei majors. I pesi sono un'ASSUNZIONE dichiarata.

    Restano solo le gambe con tick fresco e campione sufficiente; i pesi
    vengono rinormalizzati e la copertura residua e' dichiarata nella fonte.
    Sotto 4 gambe o 80% di copertura NON si restituisce niente.
    """
    ora = ora if ora is not None else int(time.time())
    serie = {gamba: carica_serie(feed, gamba, count) for gamba in PESI_PROXY}
    usabili: list[str] = []
    for gamba, s in serie.items():
        r = ritorni_contigui(s)
        if len(r) < CAMPIONE_MINIMO:
            if diagnostico is not None:
                diagnostico.append("proxy: %s senza campione sufficiente" % gamba)
            continue
        eta = ora - max(s)
        if not 0 <= eta <= MAX_ETA_SECONDI:
            if diagnostico is not None:
                diagnostico.append("proxy: %s fermo da %d min" % (gamba, eta // 60))
            continue
        usabili.append(gamba)
    copertura = sum(PESI_PROXY[g] for g in usabili) / PESI_TOTALE
    if len(usabili) < MIN_GAMBE_PROXY or copertura < COPERTURA_MINIMA_PROXY:
        if diagnostico is not None:
            diagnostico.append("proxy: solo %d gambe, copertura %.3f" % (len(usabili), copertura))
        return [], None

    pesi = {g: PESI_PROXY[g] / sum(PESI_PROXY[x] for x in usabili) for g in usabili}
    comuni = sorted(set.intersection(*[set(serie[g]) for g in usabili]))
    out: list[tuple[int, float]] = []
    for prima, dopo in zip(comuni, comuni[1:]):
        if dopo - prima != PASSO_H1:
            continue
        r = sum(pesi[g] * SEGNO_PROXY[g] * (serie[g][dopo] / serie[g][prima] - 1.0)
                for g in usabili)
        out.append((dopo, r))
    if len(out) < CAMPIONE_MINIMO:
        return [], None
    dettaglio = ("proxy pesato su %s (copertura %.3f, pesi rinormalizzati)" %
                 (",".join(usabili), copertura))
    return out, FonteDXY(None, "proxy", out, True, 0, dettaglio, copertura, pesi)


def rileva_fonte_dxy(feed: Feed, ora: int | None = None, count: int = CONTEGGIO_CANDELE,
                     diagnostico: list[str] | None = None) -> FonteDXY | None:
    """Cerca il DXY; se non c'e' (o e' fermo) ripiega sul paniere dei majors.

    Ritorna None se non esiste nessuna sorgente usabile: in quel caso chi
    chiama NON deve bloccare nulla.
    """
    ora = ora if ora is not None else int(time.time())
    candidati = sorted(elenca_simboli(feed), key=lambda s: -_punteggio(s))
    for simbolo in candidati:
        punteggio = _punteggio(simbolo)
        if punteggio < 2:
            continue
        nome = simbolo["nome"]
        serie = carica_serie(feed, nome, count)
        r = ritorni_contigui(serie)
        if not r:
            if diagnostico is not None:
                diagnostico.append("%s: nessuna candela H1" % nome)
            continue
        eta = ora - max(serie)
        if not 0 <= eta <= MAX_ETA_SECONDI:
            if diagnostico is not None:
                diagnostico.append("%s: Ultimo dato troppo vecchio, nessun tick live (%d min)" %
                                   (nome, eta // 60))
            continue
        if len(r) < CAMPIONE_MINIMO:
            if diagnostico is not None:
                diagnostico.append("%s: campione %d sotto soglia" % (nome, len(r)))
            continue
        tipo = "indice" if punteggio >= 3 else "etf"
        return FonteDXY(nome, tipo, r, True, eta,
                        "%s descritto come %r" % (nome, simbolo.get("descrizione", "")))
    return ritorni_proxy(feed, ora, count, diagnostico)[1]


# ─── calibrazione e conferma ─────────────────────────────────────────────

def calibra(ritorni_dxy: list[tuple[int, float]], ritorni_asset: list[tuple[int, float]],
            asset: str = "", sessione: str = "tutte", finestra: int = FINESTRA_DEFAULT,
            classifica_sessione: Callable[[int], str] | None = None,
            campione_minimo: int = CAMPIONE_MINIMO,
            soglia_segno: float = SOGLIA_SEGNO) -> Calibrazione:
    """Correlazione mobile sul campione comune, per asset e per sessione.

    Ritorna segno, valore e dimensione del campione. Se il campione e' corto o
    il segno non e' stabile (le due meta' della finestra hanno segno opposto,
    oppure |rho| e' sotto soglia) ``applicabile`` e' False.
    """
    d = dict(ritorni_dxy)
    a = dict(ritorni_asset)
    comuni = sorted(set(d) & set(a))
    if sessione != "tutte":
        classifica = classifica_sessione or sessione_utc
        comuni = [t for t in comuni if classifica(t) == sessione]
    comuni = comuni[-finestra:]
    n = len(comuni)
    base = Calibrazione(asset, sessione, finestra, n, None, "indefinito",
                        False, False, "")
    if n < campione_minimo:
        base.motivo = "campione %d sotto la soglia di %d" % (n, campione_minimo)
        return base
    x = [d[t] for t in comuni]
    y = [a[t] for t in comuni]
    rho = _pearson(x, y)
    meta = n // 2
    rho_1 = _pearson(x[:meta], y[:meta])
    rho_2 = _pearson(x[meta:], y[meta:])
    stabile = (rho_1 > 0 and rho_2 > 0) or (rho_1 < 0 and rho_2 < 0)
    segno = "positivo" if rho > 0 else "negativo" if rho < 0 else "indefinito"
    base.valore = rho
    base.segno = segno
    base.stabile = stabile
    if not stabile:
        base.motivo = "segno non stabile: meta' %+.3f e %+.3f" % (rho_1, rho_2)
    elif abs(rho) < soglia_segno:
        base.motivo = "correlazione %+.3f sotto la soglia %.2f" % (rho, soglia_segno)
    else:
        base.applicabile = True
        base.motivo = "misurato su %d ritorni H1 comuni" % n
    return base


def conferma(segnale: dict, calibrazione: Calibrazione | None,
             ritorni_dxy: list[tuple[int, float]],
             soglia_forza: float = SOGLIA_FORZA) -> dict:
    """Dice se la direzione e' coerente col segno MISURATO. Non blocca MAI.

    Esiti: "favorevole", "sfavorevole", "neutro", "non disponibile".
    Il campo ``blocca`` e' sempre False: questo modulo e' solo un parere.
    """
    esito = {
        "asset": segnale.get("asset", ""),
        "direzione": segnale.get("direzione", ""),
        "sessione": segnale.get("sessione", "tutte"),
        "timeframe": segnale.get("timeframe", TIMEFRAME),
        "blocca": False,
    }
    if calibrazione is None or not calibrazione.applicabile:
        return {**esito, "esito": "non disponibile",
                "motivo": calibrazione.motivo if calibrazione else "nessuna calibrazione"}
    if not ritorni_dxy:
        return {**esito, "esito": "non disponibile", "motivo": "nessun ritorno DXY"}
    ultimo = max(ritorni_dxy)[1]
    if abs(ultimo) < soglia_forza:
        return {**esito, "esito": "neutro", "motivo": "mossa DXY sotto la soglia di forza",
                "forza": ultimo, "segno": calibrazione.segno,
                "valore": calibrazione.valore, "n": calibrazione.n}
    direzione = str(segnale.get("direzione", "")).upper()
    long_ = direzione in ("LONG", "BUY", "ACQUISTA", "COMPRA")
    short_ = direzione in ("SHORT", "SELL", "VENDI")
    if not long_ and not short_:
        return {**esito, "esito": "non disponibile", "motivo": "direzione non riconosciuta"}
    dollaro_su = ultimo > 0
    positiva = calibrazione.segno == "positivo"
    coerente = ((positiva and ((long_ and dollaro_su) or (short_ and not dollaro_su))) or
                (not positiva and ((long_ and not dollaro_su) or (short_ and dollaro_su))))
    return {**esito,
            "esito": "favorevole" if coerente else "sfavorevole",
            "forza": ultimo, "segno": calibrazione.segno,
            "valore": calibrazione.valore, "n": calibrazione.n,
            "motivo": "direzione coerente con la correlazione misurata" if coerente else
                      "direzione contraria alla correlazione misurata"}


def valuta_segnale(segnale: dict, feed: Feed | None = None, ora: int | None = None,
                   diagnostico: list[str] | None = None,
                   classifica_sessione: Callable[[int], str] | None = None) -> dict:
    """Pipeline completa: rileva -> calibra -> conferma. Nessun blocco, sempre."""
    feed = feed or feed_demo
    ora = ora if ora is not None else int(time.time())
    diag = diagnostico if diagnostico is not None else []
    fonte = rileva_fonte_dxy(feed, ora, diagnostico=diag)
    if fonte is None:
        return {
            "asset": segnale.get("asset", ""), "direzione": segnale.get("direzione", ""),
            "sessione": segnale.get("sessione", "tutte"),
            "timeframe": segnale.get("timeframe", TIMEFRAME),
            "esito": "non disponibile", "blocca": False, "fonte": None,
            "motivo": "nessun indice dollaro ne' proxy con dati freschi",
            "diagnostico": diag,
        }
    asset = segnale.get("asset", "")
    r_asset = ritorni_contigui(carica_serie(feed, asset))
    calib = calibra(fonte.ritorni, r_asset, asset,
                    sessione=segnale.get("sessione", "tutte"),
                    classifica_sessione=classifica_sessione)
    out = conferma(segnale, calib, fonte.ritorni)
    out["fonte"] = {
        "simbolo": fonte.simbolo, "tipo": fonte.tipo, "fresco": fonte.fresco,
        "eta_secondi": fonte.eta_secondi, "copertura": fonte.copertura,
        "dettaglio": fonte.dettaglio,
    }
    out["diagnostico"] = diag
    return out


# ─── solo confronto con la misura storica, NON per decidere ──────────────

def misura_confronto_storico(serie_a: dict[int, float], serie_b: dict[int, float],
                             ultimi: int = 49) -> tuple[int, float]:
    """Riproduce il +0,156: 49 ritorni su timestamp comuni, BUCHI INCLUSI.

    VIETATO per le decisioni: un salto di 3 ore fra due barre non e' un
    ritorno H1. Serve solo a confrontare il numero storico con la misura
    corretta di ``misura_contigua``.
    """
    comuni = sorted(set(serie_a) & set(serie_b))[-(ultimi + 1):]
    if len(comuni) < 3:
        return 0, 0.0
    x = [serie_a[b] / serie_a[a] - 1.0 for a, b in zip(comuni, comuni[1:])]
    y = [serie_b[b] / serie_b[a] - 1.0 for a, b in zip(comuni, comuni[1:])]
    return len(x), _pearson(x, y)


def misura_contigua(serie_a: dict[int, float], serie_b: dict[int, float],
                    ultimi: int = 49) -> tuple[int, float]:
    """La misura corretta: solo passi di esattamente un'ora, sugli stessi istanti."""
    a = dict(ritorni_contigui(serie_a))
    b = dict(ritorni_contigui(serie_b))
    comuni = sorted(set(a) & set(b))[-ultimi:]
    if len(comuni) < 2:
        return 0, 0.0
    return len(comuni), _pearson([a[t] for t in comuni], [b[t] for t in comuni])
