"""Banchi dei concetti ICT a blocchi (cartella concetti_ict/).

Ogni concetto nuovo ha la sua prova sul COMPORTAMENTO: candele finte costruite
ad hoc, esito atteso in numeri. Dove il concento puo' scattare a vuoto (farsi
ingannare da una serie che non c'entra niente) c'e' anche la PROVA DI CONTROLLO,
quella che deve dare zero: senza, un banco verde potrebbe misurare il vuoto.

Nessuna prova usa la rete: le candele sono costruite a mano, il fetch del motore
e' finto. Per i concetti che leggono lo stato condiviso (FVG, OB, BOS, sweep) lo
stato è preparato a mano con oggetti nello STESSO schema di quelli veri.
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import analista_ict as ai  # noqa: E402
from concetti_ict import Contesto, registro  # noqa: E402

PIP = 0.01  # pip di XAUUSD, come dichiarato in analista_ict.PIP_SIZE_MANIFEST


# ─── aiuti per costruire le serie finte ───
def ts(ora_locale_utc: str) -> int:
    """'2025-10-09 07:00' -> secondi Unix UTC (orologio congelato, riproducibile)."""
    return int(datetime.strptime(ora_locale_utc, "%Y-%m-%d %H:%M")
               .replace(tzinfo=timezone.utc).timestamp())


def barre(inizio: int, passo: int, ohlc: list[tuple[float, float, float, float]]) -> list[dict]:
    """Da una lista di (open, high, low, close) costruisce le candele."""
    return [{"t": inizio + i * passo, "o": float(o), "h": float(h), "l": float(l),
             "c": float(c), "v": 100}
            for i, (o, h, l, c) in enumerate(ohlc)]


def stato(candele: list[dict], base: dict | None = None, correlati: dict | None = None,
          asset: str = "XAUUSD", timeframe: str = "M1", pip: float = PIP) -> Contesto:
    """Stato condiviso come lo prepara il motore (swing point inclusi)."""
    return Contesto(
        asset=asset, timeframe=timeframe, candele=candele, pip=pip,
        adesso_ts=int(candele[-1]["t"]) + 60,
        swings=ai.swing_points(candele, ai.FINESTRA_SWING),
        toll_uguali=ai.TOLL_PIP, base=base or {}, correlati=correlati or {},
    )


def nomi(oggetti: list[dict]) -> list[str]:
    return [o["nome"] for o in oggetti]


def solo(oggetti: list[dict], nome: str) -> list[dict]:
    return [o for o in oggetti if o["nome"] == nome]


# ═══════════════════════════════════════════════════════════════════════════
# 1. equal_high_low — i livelli di liquidità (oggetto che il motore non emetteva)
# ═══════════════════════════════════════════════════════════════════════════
def test_equal_high_due_massimi_uguali_formano_un_livello():
    # MISURATO (4 dicembre): il vecchio fixture cominciava con il massimo all'indice 1.
    # Con FINESTRA_SWING=2 servono DUE barre a sinistra E due a destra: il primo massimo
    # non poteva quindi essere uno swing (il banco trovava 0 livelli). Aggiungo due barre
    # in testa, non allento la finestra: il difetto era del dato finto, non del rilevatore.
    c = barre(ts("2025-10-09 09:58"), 60, [
        (99.8, 100.0, 99.4, 99.9),
        (99.9, 100.1, 99.5, 100.0),
        (100, 100.5, 99.5, 100),
        (100, 103.0, 99.0, 102.5),   # massimo di swing (indice 3: 2 a sx, 2 a dx)
        (102.5, 101.0, 99.0, 100.5),
        (100.5, 100.8, 98.0, 100.0),
        (100, 101.0, 99.0, 100.5),
        (100.5, 103.0, 99.2, 102.8),  # secondo massimo allo STESSO prezzo
        (102.8, 101.5, 99.5, 100),
        (100, 100.5, 99.6, 100.2),
    ])
    trovati = solo(registro.carica("equal_high_low").calcola(stato(c)), "equal_high_low")
    assert len(trovati) == 1, f"atteso 1 livello, trovati {len(trovati)}: {trovati}"
    o = trovati[0]
    assert o["tipo"] == "equal_high"
    assert o["conteggio"] == 2
    assert o["livello"] == pytest.approx(103.0)
    assert o["prezzo_a"] == pytest.approx(103.0) and o["prezzo_b"] == pytest.approx(103.0)
    assert o["liquidita"] == "sell_side"
    assert len(o["tempi_swing"]) == 2


def test_equal_high_controllo_massimi_divergenti_non_fanno_livello():
    """Prova di controllo: due massimi a prezzi DIVERSI non sono un equal high.

    Anche qui il vecchio fixture aveva il primo massimo all'indice 1: il controllo
    passava perche' NON esistevano due swing, non perche' i prezzi fossero diversi.
    Con le due barre in testa il controllo misura davvero la differenza di prezzo.
    """
    c = barre(ts("2025-10-09 09:58"), 60, [
        (99.8, 100.0, 99.4, 99.9),
        (99.9, 100.1, 99.5, 100.0),
        (100, 100.5, 99.5, 100),
        (100, 103.0, 99.0, 102.5),
        (102.5, 101.0, 99.0, 100.5),
        (100.5, 100.8, 98.0, 100.0),
        (100, 101.0, 99.0, 100.5),
        (100.5, 106.0, 99.2, 105.0),  # massimo molto piu' alto
        (105.0, 101.5, 99.5, 100),
        (100, 100.5, 99.6, 100.2),
    ])
    trovati = solo(registro.carica("equal_high_low").calcola(stato(c)), "equal_high_low")
    assert trovati == [], f"due massimi distanti 3 dollari non sono un livello: {trovati}"


def test_equal_low_due_minimi_uguali_formano_un_livello():
    c = barre(ts("2025-10-09 10:00"), 60, [
        (100, 100.5, 99.5, 100),
        (100, 103.0, 99.5, 102.5),
        (102.5, 101.0, 97.0, 100.5),   # minimo di swing
        (100.5, 100.8, 98.0, 100.0),
        (100, 101.0, 98.5, 100.5),
        (100.5, 103.0, 97.0, 102.8),   # secondo minimo allo STESSO prezzo
        (102.8, 101.5, 99.5, 100),
        (100, 100.5, 99.6, 100.2),
    ])
    trovati = solo(registro.carica("equal_high_low").calcola(stato(c)), "equal_high_low")
    assert len(trovati) == 1
    assert trovati[0]["tipo"] == "equal_low"
    assert trovati[0]["liquidita"] == "buy_side"
    assert trovati[0]["livello"] == pytest.approx(97.0)


# ═══════════════════════════════════════════════════════════════════════════
# 2. killzone — le finestre orarie ICT
# ═══════════════════════════════════════════════════════════════════════════
def test_killzone_londra_marca_la_finestra_e_il_suo_range():
    inizio = ts("2025-10-09 06:00")
    dentro = [(100.0, 100.4, 99.6, 100.0), (100.0, 101.2, 99.8, 100.9),
              (100.9, 101.0, 99.4, 99.7), (99.7, 100.6, 99.5, 100.2)]
    fuori = [(100.2, 100.5, 99.9, 100.3)] * 2
    c = barre(inizio, 1800, fuori + dentro + fuori)   # 06:00, 06:30 | 07:00-08:30 | 09:00+
    trovati = solo(registro.carica("killzone").calcola(stato(c)), "killzone")
    londra = [o for o in trovati if o["killzone"] == "londra"]
    assert len(londra) == 1, f"attesa 1 killzone londra, trovate {len(londra)}"
    assert londra[0]["alto"] == pytest.approx(101.2)
    assert londra[0]["basso"] == pytest.approx(99.4)
    # MISURATO (4 dicembre): il test pretendeva 4 barre, ma la finestra Londra dichiarata
    # è 07:00-10:00 UTC (killzone.FINESTRE), quindi anche le barre delle 09:00 e 09:30
    # sono dentro: sono 6, non 4. Il commento sul fixture ("09:00+ = fuori") era sbagliato,
    # non il rilevatore. Le ultime due barre hanno high 100.5 / low 99.9, quindi non
    # cambiano né l'alto (101.2) né il basso (99.4): solo il conteggio era atteso male.
    assert londra[0]["barre"] == 6
    # le finestre dei silver bullet newyorkesi non c'entrano con questi orari
    assert "silver_bullet_ny_am" not in nomi(trovati) or all(
        o["killzone"] != "silver_bullet_ny_am" for o in trovati)


def test_killzone_controllo_fuori_dalle_finestre_non_marca_niente():
    inizio = ts("2025-10-09 11:00")   # 11:00-13:00: fuori da tutte le finestre dichiarate
    c = barre(inizio, 1800, [(100, 100.5, 99.5, 100)] * 5)
    trovati = solo(registro.carica("killzone").calcola(stato(c)), "killzone")
    assert trovati == [], f"orario fuori dalle finestre non deve marcarsi: {trovati}"


# ═══════════════════════════════════════════════════════════════════════════
# 3. judas_swing — il primo movimento che tradisce
# ═══════════════════════════════════════════════════════════════════════════
def _judas(con_coferma: bool = True) -> list[dict]:
    # MISURATO (4 dicembre): il vecchio fixture partiva da base = 06:00 con passo 60 su
    # tutta la lista, quindi le barre uscivano alle 06:00, 06:01, 06:02... e NON agli
    # orari dei commenti (07:00, 07:01, 07:02): finiva tutto dentro la finestra dichiarata
    # 05:00-10:00 UTC, "prima" risultava vuoto e il modulo non aveva nessun estremo del
    # giorno già formato da spazzare (trovati = 0). Il difetto era del dato finto.
    # Qui le due barre che formano il minimo stanno PRIMA della finestra (ore 04:xx), la
    # sequenza dello sweep dentro la finestra, agli orari dei commenti.
    prima = barre(ts("2025-10-09 04:00"), 60, [
        (100.0, 100.5, 99.5, 100.0),   # 04:00
        (100.0, 100.4, 99.0, 99.4),    # 04:01: forma il minimo della giornata (99.0)
    ])
    seq = [
        (99.4, 99.6, 99.1, 99.5),      # 07:00: dentro la finestra, nessuno sweep
        (99.5, 99.7, 98.5, 99.6),      # 07:01: spazza sotto 99.0
    ]
    if con_coferma:
        seq.append((99.6, 100.1, 99.55, 100.0))  # 07:02: chiude sopra il corpo → inversione
    else:
        seq.append((99.6, 99.7, 99.4, 99.45))    # 07:02: NON conferma
    return prima + barre(ts("2025-10-09 07:00"), 60, seq)


def test_judas_swing_rialzista_sweep_del_minimo_del_giorno_e_inversione():
    trovati = solo(registro.carica("judas_swing").calcola(stato(_judas())), "judas_swing")
    assert len(trovati) == 1, f"atteso 1 judas, trovati {len(trovati)}: {trovati}"
    o = trovati[0]
    assert o["direzione"] == 1
    assert o["tipo_judas"] == "rialzista"
    assert o["livello_spazzato"] == pytest.approx(99.0)
    assert o["wick_min"] == pytest.approx(98.5)
    assert o["prezzo_b"] == pytest.approx(100.0)   # chiusura di conferma
    assert o["conferma_utc"] == ai.iso(ts("2025-10-09 07:02"))


def test_judas_swing_controllo_senza_inversione_non_e_judas():
    """Prova di controllo: lo sweep senza inversione confermata non è un Judas swing."""
    trovati = solo(registro.carica("judas_swing").calcola(stato(_judas(con_coferma=False))),
                   "judas_swing")
    assert trovati == [], f"uno sweep non invertito non e' un judas: {trovati}"


def test_judas_swing_ribassista_speculare():
    # Stessa cura del fixture rialzista: il massimo della giornata va formato PRIMA
    # della finestra dichiarata (qui alle 03:00), non dentro (il vecchio fixture lo
    # metteva alle 06:00-06:02, dentro 05:00-10:00 UTC, e il judas non poteva nascere).
    c = (barre(ts("2025-10-09 03:00"), 60, [
             (100.0, 101.0, 100.4, 100.8),  # 03:00: massimo della giornata (101.0)
             (100.8, 100.9, 100.4, 100.6),  # 03:01
         ])
         + barre(ts("2025-10-09 07:00"), 60, [
             (100.6, 100.9, 100.4, 100.7),  # 07:00
             (100.7, 101.4, 100.6, 101.1),  # 07:01: spazza sopra 101.0
             (101.1, 100.6, 100.0, 100.1),  # 07:02: chiude sotto il corpo → inversione
         ]))
    trovati = solo(registro.carica("judas_swing").calcola(stato(c)), "judas_swing")
    assert len(trovati) == 1
    assert trovati[0]["direzione"] == -1
    assert trovati[0]["tipo_judas"] == "ribassista"
    assert trovati[0]["livello_spazzato"] == pytest.approx(101.0)
    assert trovati[0]["wick_max"] == pytest.approx(101.4)


# ═══════════════════════════════════════════════════════════════════════════
# 4. amd — Accumulation → Manipulation → Distribution
# ═══════════════════════════════════════════════════════════════════════════
def _amd_serie() -> list[dict]:
    """20 barre di accumulazione (range 99.9-100.9), sweep sopra, displacement sotto.

    MISURATO (4 dicembre): il commento di prima diceva "range 99.9-100.6", ma le barre
    di indice dispari sono (100.3, 100.9, 100.2, 100.5) — il massimo dei loro high è
    100.9, non 100.6 (100.6 è solo l'high delle barre pari). Il range reale delle
    venti barre finte è quindi 99.9-100.9 (ampiezza 1.0), ed è su quel range che il
    modulo cerca lo sweep: la barra di manipolazione (high 101.2) lo buca comunque.
    """
    acc = []
    for i in range(20):
        prezzo = 100.0 + (0.3 if i % 2 else 0.0)
        acc.append((prezzo, prezzo + 0.6, prezzo - 0.1, prezzo + 0.2))
    acc.append((100.2, 101.2, 100.4, 100.9))   # manipolazione: buca il bordo alto
    acc.append((100.9, 101.0, 99.5, 99.6))     # distribuzione: displacement e chiusura sotto
    acc.append((99.6, 100.0, 99.4, 99.8))      # prosecuzione (serve per la finestra)
    return barre(ts("2025-10-09 10:00"), 60, acc)


def test_amd_trova_le_tre_fasi_in_ordine():
    trovati = solo(registro.carica("amd").calcola(stato(_amd_serie())), "amd")
    assert len(trovati) == 1, f"atteso 1 ciclo AMD, trovati {len(trovati)}: {trovati}"
    o = trovati[0]
    assert o["direzione"] == -1                       # sweep sopra → distribuzione al ribasso
    assert o["accumulazione_basso"] == pytest.approx(99.9)
    # 100.9 = massimo dei high delle 20 barre finte (le dispari arrivano a 100.9): era
    # l'aspettativa del test a essere sbagliata, non il rilevatore — corretto qui.
    assert o["accumulazione_alto"] == pytest.approx(100.9)
    assert o["fase_manipolazione_utc"] == ai.iso(ts("2025-10-09 10:20"))
    assert o["fase_distribuzione_utc"] == ai.iso(ts("2025-10-09 10:21"))
    assert o["wick_manipolazione"] == pytest.approx(101.2)
    assert o["range_distribuzione"] == pytest.approx(1.5)


def test_amd_controllo_senza_sweep_del_range_non_c_e_ciclo():
    """Prova di controllo: un range che nessuno spazza non è un ciclo AMD."""
    acc = []
    for i in range(25):
        prezzo = 100.0 + (0.3 if i % 2 else 0.0)
        acc.append((prezzo, prezzo + 0.6, prezzo - 0.1, prezzo + 0.2))
    c = barre(ts("2025-10-09 10:00"), 60, acc)
    trovati = solo(registro.carica("amd").calcola(stato(c)), "amd")
    assert trovati == [], f"nessuno sweep del range, nessun AMD: {trovati}"


# ═══════════════════════════════════════════════════════════════════════════
# 5. crt — sweep del CRT High/Low e richiusura dentro il CORPO
# ═══════════════════════════════════════════════════════════════════════════
def _crt_serie(chiusura: float) -> list[dict]:
    base = ts("2025-10-09 10:00")
    # MISURATO (4 dicembre): nel vecchio fixture la barra dello sweep chiudeva a 101.6,
    # cioè DENTRO il corpo 100.0-102.0: la conferma avveniva alla barra 1 e il parametro
    # `chiusura` non comandava niente (la prova positiva passava con la chiusura sbagliata
    # e il controllo "chiusura 103.5 fuori dal corpo" trovava comunque un oggetto).
    # Ora la barra dello sweep buca il CRT High ma CHIUDE SOPRA il corpo (102.5): quello
    # è solo lo sweep. La richiusura dentro il corpo tocca alla barra dopo, dove il
    # parametro `chiusura` decide davvero (101.0 = dentro → CRT; 103.5 = fuori → niente).
    seq = [
        (100.0, 105.0, 95.0, 102.0),   # candela di riferimento: corpo 100.0-102.0
        (102.0, 106.5, 101.5, 102.5),   # buca il CRT High (105.0) e chiude sopra il corpo
        (102.5, 106.0, 101.0, chiusura),  # la chiusura decide
        # Due barre "neutre" sopra 106: MISURATO, con le vecchie barre costruite da
        # `chiusura` il modulo trovava un SECONDO CRT (la barra della chiusura faceva da
        # riferimento e quella dopo ne spazzava il basso): il fixture deve contenere un
        # solo ciclo, non due. Sopra 106 non spazzano nessun CRT precedente e non
        # richiudono in nessun corpo, quindi il risultato resta comandato da `chiusura`.
        (106.2, 106.5, 106.0, 106.3),
        (106.3, 106.6, 106.1, 106.4),
    ]
    return barre(base, 60, seq)


def test_crt_richiusura_dentro_il_corpo_valida_il_ciclo():
    trovati = solo(registro.carica("crt").calcola(stato(_crt_serie(101.0))), "crt")
    assert len(trovati) == 1, f"atteso 1 CRT, trovati {len(trovati)}: {trovati}"
    o = trovati[0]
    assert o["direzione"] == -1
    assert o["lato_sweep"] == "alto"
    assert o["crt_high"] == pytest.approx(105.0)
    assert o["crt_low"] == pytest.approx(95.0)
    assert o["corpo_basso"] == pytest.approx(100.0)
    assert o["corpo_alto"] == pytest.approx(102.0)
    assert o["chiusura"] == pytest.approx(101.0)


def test_crt_controllo_chiusura_fuori_dal_corpo_non_conta():
    """Prova di controllo: rientrare nel RANGE non basta, serve il CORPO."""
    trovati = solo(registro.carica("crt").calcola(stato(_crt_serie(103.5))), "crt")
    assert trovati == [], f"chiusura a 103.5 e' nel range ma fuori dal corpo: {trovati}"


# ═══════════════════════════════════════════════════════════════════════════
# 6. silver_bullet — sweep + FVG dentro la finestra
# ═══════════════════════════════════════════════════════════════════════════
def _silver_serie(direzione_fvg: int = -1) -> tuple[list[dict], dict]:
    base = ts("2025-10-09 13:00")
    # MISURATO (4 dicembre): il vecchio fixture aveva tre difetti, tutti nel dato finto:
    # (a) 12 barre in tutto, sotto la somma minima che il modulo accetta
    #     (FINESTRA_LIVELLO 50 + 5 = 55), quindi usciva subito senza guardare niente;
    # (b) lo sweep era alle 13:52, fuori da TUTTE le finestre dichiarate (NY AM =
    #     14:00-14:30 UTC): "dentro la finestra" era falso;
    # (c) l'FVG finto era messo a base + 12*60 (13:20), istante che non corrisponde a
    #     NESSUNA candela della serie, e il modulo lo cerca per indice: non lo trova.
    # Qui: 60 barre prima della finestra (13:00-13:59, estremi 100.5 / 99.5), lo sweep
    # alle 14:00 dentro NY AM, e l'FVG di ritorno sull'istante della barra successiva
    # (14:01), trovato per indice come il modulo si aspetta.
    fuori = [(100.0, 100.5, 99.5, 100.2)] * 60       # 13:00-13:59: estremi 100.5 / 99.5
    dentro = [(100.2, 101.0, 100.0, 100.1),          # 14:00: buca 100.5 e richiude sotto
              (100.1, 100.3, 99.9, 100.0)]           # 14:01
    c = barre(base, 60, fuori + dentro)
    t_fvg = base + (len(fuori) + 1) * 60
    base_oggetti = {"fvg": [{
        "nome": "fvg", "timeframe": "M1", "barra_utc": ai.iso(t_fvg),
        "prezzo_a": 100.2, "prezzo_b": 100.9, "motivo": "finto", "confidenza": "alta",
        "fonte_post": "finto", "direzione": direzione_fvg,
        "gap_alto": 100.9, "gap_basso": 100.2,
    }]}
    return c, base_oggetti


def test_silver_bullet_sweep_e_fvg_dentro_la_finestra_ny_am():
    c, base_oggetti = _silver_serie()
    trovati = solo(registro.carica("silver_bullet").calcola(stato(c, base=base_oggetti)),
                   "silver_bullet")
    assert len(trovati) == 1, f"atteso 1 silver bullet, trovati {len(trovati)}: {trovati}"
    o = trovati[0]
    assert o["direzione"] == -1
    assert o["finestra"] == "silver_bullet_ny_am"
    assert o["livello_spazzato"] == pytest.approx(100.5)
    assert o["fvg_basso"] == pytest.approx(100.2)
    assert o["fvg_alto"] == pytest.approx(100.9)


def test_silver_bullet_controllo_fvg_dalla_parte_sbagliata_non_conta():
    """Prova di controllo: l'FVG deve essere nella direzione del ritorno."""
    c, base_oggetti = _silver_serie(direzione_fvg=1)
    trovati = solo(registro.carica("silver_bullet").calcola(stato(c, base=base_oggetti)),
                   "silver_bullet")
    assert trovati == [], f"FVG rialzista dopo uno sweep alto non e' il ritorno: {trovati}"


def test_silver_bullet_controllo_sweep_fuori_finestra_non_conta():
    """Prova di controllo: lo stesso pattern alle 10:00 (fuori finestra) non vale."""
    c, base_oggetti = _silver_serie()
    spostate = [{"t": b["t"] - 4 * 3600, "o": b["o"], "h": b["h"], "l": b["l"],
                 "c": b["c"], "v": b["v"]} for b in c]
    base_oggetti["fvg"][0]["barra_utc"] = ai.iso(int(spostate[-2]["t"]))
    trovati = solo(registro.carica("silver_bullet").calcola(stato(spostate, base=base_oggetti)),
                   "silver_bullet")
    assert trovati == [], f"fuori dalla finestra non si genera niente: {trovati}"


# ═══════════════════════════════════════════════════════════════════════════
# 7. turtle_soup — falso breakout senza prosecuzione
# ═══════════════════════════════════════════════════════════════════════════
def _turtle_serie(con_bos: bool = True) -> tuple[list[dict], dict]:
    base = ts("2025-10-09 10:00")
    seq = [(100.0, 100.5, 99.5, 100.2)] * 34
    seq[33] = (100.2, 100.4, 99.6, 100.3)   # barra "prima"
    seq.append((100.3, 101.0, 100.1, 100.4))  # 35: falso breakout sopra 100.5
    seq += [(100.4, 100.6, 99.8, 100.2)] * 4  # 36-39: non richiude sopra 100.5
    c = barre(base, 60, seq)
    base_oggetti = {}
    if con_bos:
        base_oggetti["bos"] = [{
            "nome": "bos", "timeframe": "M1", "barra_utc": ai.iso(base + 37 * 60),
            "prezzo_a": 99.6, "prezzo_b": 99.4, "motivo": "finto", "confidenza": "alta",
            "fonte_post": "finto", "direzione": -1, "livello_rotto": 99.6,
        }]
    return c, base_oggetti


def test_turtle_soup_falso_breakout_e_inversione():
    c, base_oggetti = _turtle_serie()
    trovati = solo(registro.carica("turtle_soup").calcola(stato(c, base=base_oggetti)),
                   "turtle_soup")
    assert len(trovati) == 1, f"atteso 1 turtle soup, trovati {len(trovati)}: {trovati}"
    o = trovati[0]
    assert o["direzione"] == -1
    assert o["livello_rotto"] == pytest.approx(100.5)
    assert o["wick"] == pytest.approx(101.0)
    assert o["conferma"] == "bos"


def test_turtle_soup_controllo_breakout_proseguito_non_e_turtle():
    """Prova di controllo: se il breakout continua, non è un falso breakout."""
    base = ts("2025-10-09 10:00")
    seq = [(100.0, 100.5, 99.5, 100.2)] * 34
    seq.append((100.2, 101.2, 100.1, 101.1))   # breakout che CHIUDE sopra il livello
    seq += [(101.1, 101.3, 100.9, 101.2)] * 5
    c, base_oggetti = _turtle_serie()
    c2 = barre(base, 60, seq)
    trovati = solo(registro.carica("turtle_soup").calcola(stato(c2, base=base_oggetti)),
                   "turtle_soup")
    assert trovati == [], f"un breakout continuato non e' turtle soup: {trovati}"


def test_turtle_soup_controllo_senza_inversione_non_conta():
    """Prova di controllo: il falso breakout senza BOS/CHoCH non è confermato."""
    c, _ = _turtle_serie(con_bos=False)
    trovati = solo(registro.carica("turtle_soup").calcola(stato(c)), "turtle_soup")
    assert trovati == [], f"senza inversione di struttura non c'e' turtle soup: {trovati}"


# ═══════════════════════════════════════════════════════════════════════════
# 8. breaker_block — Order Block fallito + BOS + retest
# ═══════════════════════════════════════════════════════════════════════════
def _breaker_serie(rotto: bool = True) -> tuple[list[dict], dict]:
    base = ts("2025-10-09 10:00")
    seq = [(101.2, 101.5, 100.4, 100.6)] * 5          # 0-4: prezzo sopra la zona
    seq += [(100.6, 101.0, 100.0, 100.8)] * 5         # 5-9: dentro la zona dell'OB
    if rotto:
        seq.append((100.8, 100.9, 99.4, 99.5))        # 10: chiude SOTTO la zona → fallimento
        seq.append((99.5, 99.7, 99.3, 99.4))          # 11
    else:
        seq.append((100.8, 101.0, 100.4, 100.9))      # 10: resta dentro, nessun fallimento
        seq.append((100.9, 101.1, 100.5, 101.0))      # 11
    seq += [(99.4, 100.8, 99.3, 100.5)] * 8           # 12-19: tocca di nuovo la zona
    c = barre(base, 60, seq)
    base_oggetti = {
        "order_block": [{
            "nome": "order_block", "timeframe": "M1", "barra_utc": ai.iso(base + 5 * 60),
            "prezzo_a": 100.0, "prezzo_b": 101.0, "motivo": "finto", "confidenza": "alta",
            "fonte_post": "finto", "direzione": 1, "zona_da": 100.0, "zona_a": 101.0,
        }],
        "bos": [{
            "nome": "bos", "timeframe": "M1", "barra_utc": ai.iso(base + 11 * 60),
            "prezzo_a": 100.0, "prezzo_b": 99.4, "motivo": "finto", "confidenza": "alta",
            "fonte_post": "finto", "direzione": -1, "livello_rotto": 100.0,
        }],
    }
    return c, base_oggetti


def test_breaker_block_ob_fallito_bos_e_retest():
    c, base_oggetti = _breaker_serie()
    trovati = solo(registro.carica("breaker_block").calcola(stato(c, base=base_oggetti)),
                   "breaker_block")
    assert len(trovati) == 1, f"atteso 1 breaker, trovati {len(trovati)}: {trovati}"
    o = trovati[0]
    assert o["direzione"] == -1              # ruolo invertito rispetto all'OB rialzista
    assert o["zona_da"] == pytest.approx(100.0)
    assert o["zona_a"] == pytest.approx(101.0)
    assert o["rottura_utc"] == ai.iso(ts("2025-10-09 10:10"))
    assert o["retest_utc"] == ai.iso(ts("2025-10-09 10:12"))


def test_breaker_block_controllo_ob_mai_attraversato_non_e_breaker():
    """Prova di controllo: un OB che regge non è fallito, quindi non è un breaker."""
    c, base_oggetti = _breaker_serie(rotto=False)
    trovati = solo(registro.carica("breaker_block").calcola(stato(c, base=base_oggetti)),
                   "breaker_block")
    assert trovati == [], f"OB non attraversato, nessun breaker: {trovati}"


# ═══════════════════════════════════════════════════════════════════════════
# 9. bpr — due FVG opposti sovrapposti
# ═══════════════════════════════════════════════════════════════════════════
def _bpr_serie(sovrapposti: bool = True) -> tuple[list[dict], dict]:
    base = ts("2025-10-09 10:00")
    c = barre(base, 60, [(100.0, 100.6, 99.4, 100.2)] * 40)
    t_a = base + 20 * 60
    t_b = base + 25 * 60
    alto_b = 101.5 if sovrapposti else 103.0
    basso_b = 100.5 if sovrapposti else 102.0
    base_oggetti = {"fvg": [
        {"nome": "fvg", "timeframe": "M1", "barra_utc": ai.iso(t_a), "prezzo_a": 100.0,
         "prezzo_b": 101.0, "motivo": "finto", "confidenza": "alta", "fonte_post": "finto",
         "direzione": 1, "gap_alto": 101.0, "gap_basso": 100.0},
        {"nome": "fvg", "timeframe": "M1", "barra_utc": ai.iso(t_b), "prezzo_a": basso_b,
         "prezzo_b": alto_b, "motivo": "finto", "confidenza": "alta", "fonte_post": "finto",
         "direzione": -1, "gap_alto": alto_b, "gap_basso": basso_b},
    ]}
    return c, base_oggetti


def test_bpr_sovrapposizione_di_due_fvg_opposti():
    c, base_oggetti = _bpr_serie()
    trovati = solo(registro.carica("bpr").calcola(stato(c, base=base_oggetti)), "bpr")
    assert len(trovati) == 1, f"atteso 1 BPR, trovati {len(trovati)}: {trovati}"
    o = trovati[0]
    assert o["prezzo_a"] == pytest.approx(100.5)
    assert o["prezzo_b"] == pytest.approx(101.0)
    assert o["altezza"] == pytest.approx(0.5)
    assert o["ifvg_approssimato"] is False


def test_bpr_controllo_fvg_lontani_in_prezzo_non_si_sovrappongono():
    c, base_oggetti = _bpr_serie(sovrapposti=False)
    trovati = solo(registro.carica("bpr").calcola(stato(c, base=base_oggetti)), "bpr")
    assert trovati == [], f"due FVG su prezzi diversi non fanno un BPR: {trovati}"


# ═══════════════════════════════════════════════════════════════════════════
# 10. unicorn — FVG + Breaker Block nella stessa zona
# ═══════════════════════════════════════════════════════════════════════════
def _unicorn_serie(con_breaker: bool = True) -> tuple[list[dict], dict]:
    base = ts("2025-10-09 10:00")
    c = barre(base, 60, [(100.0, 100.6, 99.4, 100.2)] * 40)
    base_oggetti = {"fvg": [
        {"nome": "fvg", "timeframe": "M1", "barra_utc": ai.iso(base + 25 * 60),
         "prezzo_a": 100.5, "prezzo_b": 101.5, "motivo": "finto", "confidenza": "alta",
         "fonte_post": "finto", "direzione": -1, "gap_alto": 101.5, "gap_basso": 100.5},
    ]}
    if con_breaker:
        base_oggetti["breaker_block"] = [{
            "nome": "breaker_block", "timeframe": "M1", "barra_utc": ai.iso(base + 20 * 60),
            "prezzo_a": 100.0, "prezzo_b": 101.0, "motivo": "finto", "confidenza": "alta",
            "fonte_post": "finto", "direzione": -1, "zona_da": 100.0, "zona_a": 101.0,
        }]
    return c, base_oggetti


def test_unicorn_fvg_e_breaker_sovrapposti():
    c, base_oggetti = _unicorn_serie()
    trovati = solo(registro.carica("unicorn").calcola(stato(c, base=base_oggetti)), "unicorn")
    assert len(trovati) == 1, f"atteso 1 unicorn, trovati {len(trovati)}: {trovati}"
    o = trovati[0]
    assert o["prezzo_a"] == pytest.approx(100.5)
    assert o["prezzo_b"] == pytest.approx(101.0)
    assert o["direzione"] == -1
    assert o["breaker_utc"] == ai.iso(ts("2025-10-09 10:20"))


def test_unicorn_controllo_senza_breaker_non_c_e_confluenza():
    c, base_oggetti = _unicorn_serie(con_breaker=False)
    trovati = solo(registro.carica("unicorn").calcola(stato(c, base=base_oggetti)), "unicorn")
    assert trovati == [], f"senza breaker block non c'e' unicorn: {trovati}"


# ═══════════════════════════════════════════════════════════════════════════
# 11. smt_divergence — uno spazza, l'altro non ci riesce
# ═══════════════════════════════════════════════════════════════════════════
def _smt_serie(compagno_spazza: bool = False) -> tuple[list[dict], list[dict]]:
    # MISURATO (4 dicembre): due difetti nel vecchio fixture.
    # (a) restituiva {c_a: "GBPUSD", c_b: "EURUSD"} — una lista come chiave di dizionario
    #     (le candele sono liste): TypeError prima ancora di chiamare il modulo;
    # (b) la barra del nuovo minimo chiudeva a 99.6, ESATTAMENTE sul livello precedente
    #     (99.6): il modulo pretende la richiusura DENTRO il range (chiusura > livello),
    #     quindi la divergenza non scattava. Chiara a 99.8, sopra il minimo precedente.
    base = ts("2025-10-09 10:00")
    n = 80
    a = [(100.0, 100.4, 99.6, 100.2)] * 60          # 0-59: minimo 99.6, massimo 100.4
    a.append((100.2, 100.5, 99.0, 99.8))            # 60: NUOVO MINIMO (99.0), chiusura dentro
    a += [(99.6, 100.0, 99.4, 99.8)] * 19
    c_a = barre(base, 60, a)
    b = [(50.0, 50.4, 49.6, 50.2)] * 60             # compagno: min 49.6, max 50.4
    if compagno_spazza:
        b.append((50.2, 50.5, 48.9, 49.7))          # anche lui fa il nuovo minimo
        b += [(49.7, 50.0, 49.0, 49.8)] * 19
    else:
        b.append((50.2, 50.4, 49.6, 50.1))          # NON fa il nuovo minimo
        # MISURATO (4 dicembre): erano 49.5, cioè SOTTO il minimo precedente del compagno
        # (49.6): così il compagno spazzava anche lui (e piu' in basso), quindi il modulo
        # non rilevava divergenza — e difatti trovava lo speculare (nuovo massimo) dando
        # direzione -1. Per dire "non fa il nuovo minimo" il compagno deve RESTARE sopra
        # 49.6: il suo minimo nello stesso momento resta 49.6, quello precedente.
        b += [(50.1, 50.3, 49.65, 50.0)] * 19
    c_b = barre(base, 60, b)
    return c_a, c_b


def test_smt_divergence_uno_strumento_spazza_l_altro_no():
    c_a, c_b = _smt_serie()
    st = stato(c_a, correlati={"GBPUSD": c_b})
    trovati = solo(registro.carica("smt_divergence").calcola(st), "smt_divergence")
    assert len(trovati) == 1, f"attesa 1 divergenza, trovate {len(trovati)}: {trovati}"
    o = trovati[0]
    assert o["direzione"] == 1
    assert o["strumento_correlato"] == "GBPUSD"
    assert o["livello"] == pytest.approx(99.6)
    assert o["wick"] == pytest.approx(99.0)
    assert o["livello_precedente_correlato"] == pytest.approx(49.6)
    # 49.6 = minimo del compagno nello stesso minuto: uguale al suo minimo precedente,
    # cioè "non ha fatto il nuovo minimo". Il test diceva 49.5, che è SOTTO quel minimo,
    # cioè il compagno spazzava anche lui (e piu' in basso): era il fixture a essere
    # incoerente con la regola che voleva dimostrare.
    assert o["estremo_correlato"] == pytest.approx(49.6)


def test_smt_divergence_controllo_se_spazzano_entrambi_non_c_e_divergenza():
    c_a, c_b = _smt_serie(compagno_spazza=True)
    st = stato(c_a, correlati={"GBPUSD": c_b})
    trovati = solo(registro.carica("smt_divergence").calcola(st), "smt_divergence")
    assert trovati == [], f"se spazzano entrambi non c'e' divergenza: {trovati}"


def test_smt_divergence_controllo_senza_serie_correlata_non_si_inventa_niente():
    c_a, _ = _smt_serie()
    trovati = solo(registro.carica("smt_divergence").calcola(stato(c_a)), "smt_divergence")
    assert trovati == [], "senza lo strumento correlato il concetto non produce niente"


def test_smt_divergene_gira_solo_sul_timeframe_dichiarato():
    c_a, c_b = _smt_serie()
    st = stato(c_a, correlati={"GBPUSD": c_b}, timeframe="H1")
    trovati = registro.carica("smt_divergence").calcola(st)
    assert trovati == [], "la serie del compagno è su M1: sugli altri TF non si confronta"


# ═══════════════════════════════════════════════════════════════════════════
# 12. dealing_range — range di riferimento e rinnovo
# ═══════════════════════════════════════════════════════════════════════════
def test_dealing_range_corrente_con_equilibrio_e_lato():
    c = barre(ts("2025-10-09 10:00"), 60,
              [(100.0, 102.0, 98.0, 101.0)] * 10 + [(101.0, 101.5, 99.0, 99.5)] * 10)
    trovati = solo(registro.carica("dealing_range").calcola(stato(c)), "dealing_range")
    correnti = [o for o in trovati if o["evento"] == "corrente"]
    assert len(correnti) == 1
    o = correnti[0]
    assert o["old_high"] == pytest.approx(102.0)
    assert o["old_low"] == pytest.approx(98.0)
    assert o["equilibrio"] == pytest.approx(100.0)
    assert o["prezzo_attuale"] == pytest.approx(99.5)
    assert o["lato"] == "discount"


def test_dealing_range_rinnovo_due_sweep_e_displacement():
    base = ts("2025-10-09 10:00")
    c = barre(base, 60, [(100.0, 100.5, 99.5, 100.1)] * 40)
    base_oggetti = {
        "liquidity_sweep": [
            {"nome": "liquidity_sweep", "timeframe": "M1", "barra_utc": ai.iso(base + 10 * 60),
             "prezzo_a": 100.4, "prezzo_b": 100.2, "motivo": "finto", "confidenza": "alta",
             "fonte_post": "finto", "tipo_sweep": "high_sweep", "livello": 100.4},
            {"nome": "liquidity_sweep", "timeframe": "M1", "barra_utc": ai.iso(base + 20 * 60),
             "prezzo_a": 99.6, "prezzo_b": 99.9, "motivo": "finto", "confidenza": "alta",
             "fonte_post": "finto", "tipo_sweep": "low_sweep", "livello": 99.6},
        ],
        "displacement": [
            {"nome": "displacement", "timeframe": "M1", "barra_utc": ai.iso(base + 25 * 60),
             "prezzo_a": 99.9, "prezzo_b": 99.7, "motivo": "finto", "confidenza": "alta",
             "fonte_post": "finto", "direzione": 1},
        ],
    }
    trovati = solo(registro.carica("dealing_range").calcola(stato(c, base=base_oggetti)),
                   "dealing_range")
    rinnovi = [o for o in trovati if o["evento"] == "rinnovo"]
    assert len(rinnovi) == 1, f"atteso 1 rinnovo, trovati {len(rinnovi)}: {trovati}"
    o = rinnovi[0]
    assert o["sweep_precedente_tipo"] == "high_sweep"
    assert o["sweep_tipo"] == "low_sweep"
    assert o["displacement_utc"] == ai.iso(ts("2025-10-09 10:25"))
    assert o["old_high"] == pytest.approx(100.5)
    assert o["old_low"] == pytest.approx(99.5)


def test_dealing_range_controllo_senza_displacement_nessun_rinnovo():
    base = ts("2025-10-09 10:00")
    c = barre(base, 60, [(100.0, 100.5, 99.5, 100.1)] * 40)
    base_oggetti = {
        "liquidity_sweep": [
            {"nome": "liquidity_sweep", "timeframe": "M1", "barra_utc": ai.iso(base + 10 * 60),
             "prezzo_a": 100.4, "prezzo_b": 100.2, "motivo": "f", "confidenza": "alta",
             "fonte_post": "f", "tipo_sweep": "high_sweep", "livello": 100.4},
            {"nome": "liquidity_sweep", "timeframe": "M1", "barra_utc": ai.iso(base + 20 * 60),
             "prezzo_a": 99.6, "prezzo_b": 99.9, "motivo": "f", "confidenza": "alta",
             "fonte_post": "f", "tipo_sweep": "low_sweep", "livello": 99.6},
        ],
    }
    trovati = solo(registro.carica("dealing_range").calcola(stato(c, base=base_oggetti)),
                   "dealing_range")
    assert [o for o in trovati if o["evento"] == "rinnovo"] == [], \
        "senza displacement di conferma il range non si rinnova"