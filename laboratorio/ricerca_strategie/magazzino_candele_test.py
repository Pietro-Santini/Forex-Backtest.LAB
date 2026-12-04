#!/usr/bin/env python3
"""magazzino_candele_test.py — prove COMPORTAMENTALI del magazzino candele.

Ogni prova misura un comportamento (quante barre ci sono, quali prezzi, quali URL),
non il testo del sorgente. Nessuna prova usa la rete: il feed è finto e registra le
URL che gli vengono chieste, così il numero delle barre richieste si misura davvero.

Le prove, nell'ordine:
(a) due giri non duplicano e non perdono barre (il giro ripetuto non cambia niente);
(b) un buco resta buco: nessuna candela inventata per riempirlo;
(c) stessa candela con due orologi / prezzi diversi: sostituita, o rifiutata, mai inventata;
(d) `1`, `'1'`, `'M1'` sono la stessa voce, e M1 e M5 restano separate;
(e) i byte su disco sono meno di un terzo dei byte del JSON equivalente;
(f) con il magazzino pieno si chiede al feed SOLO la coda (conteggio delle URL finte);
(g) più scrittori contemporanei non perdono barre;
(h) l'indice perso si rifa dagli npz: il file dei dati è la verità, non l'indice.

Sui prezzi sintetici: i prezzi dipendono da `t0` con un passo di 0,03731 (primo rispetto
a 0,5), così due serie con t0 diverso NON hanno mai la stessa barra prezzi. Senza questa
accortezza una coda nuova potrebbe "assomigliare" alla storia e attivare a torto il
rifugio dello stesso dato con orologio diverso.
"""

from __future__ import annotations

import json
import sys
import threading
import time
import urllib.parse
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import magazzino_candele as mc  # noqa: E402

PASSO_M1 = 60
PASSO_BASE = 0.03731  # primo rispetto a 0,5: due t0 diversi non danno mai la stessa barra


def _base(t0: int, prezzo: float) -> float:
    """Prezzo di partenza della serie: dipende da t0, deterministico e ripetibile."""
    return prezzo + (t0 % 10007) * PASSO_BASE


def _candele(t0: int, n: int, passo_sec: int = PASSO_M1, passo_prezzo: float = 0.5,
             prezzo: float = 4000.0, volume: float = 100.0) -> list[dict]:
    """`n` barre coerenti (h >= max(o,c), l <= min(o,c)) a partire da `t0`.

    I prezzi non sono arrotondati: il npz li restituisce bit a bit, e un round potrebbe
    far coincidere due barre diverse.
    """
    base = _base(t0, prezzo)
    out = []
    for i in range(n):
        p = base + i * passo_prezzo
        o = p - 0.1
        c = p + 0.05
        out.append({"t": t0 + i * passo_sec, "o": o, "h": max(o, c) + 0.3,
                    "l": min(o, c) - 0.3, "c": c, "v": volume})
    return out


def _shifta(candele: list[dict], delta: int) -> list[dict]:
    """Le stesse barre con l'orologio spostato di `delta` secondi."""
    return [dict(b, t=b["t"] + delta) for b in candele]


def _candele_reali(n: int, seed: int = 7) -> list[dict]:
    """Candele con l'aspetto di quelle vere del feed: prezzi a 2 decimali (XAUUSD ha
    digits=2) e tick_volume variabile. Serve alla misura dei byte su disco."""
    import random

    rnd = random.Random(seed)
    t0 = 1_760_000_000
    prezzo = 3345.0
    out = []
    for i in range(n):
        prezzo = round(prezzo + rnd.uniform(-0.6, 0.6), 2)
        o = prezzo
        c = round(prezzo + rnd.uniform(-0.2, 0.2), 2)
        h = round(max(o, c) + rnd.uniform(0.0, 0.4), 2)
        l = round(min(o, c) - rnd.uniform(0.0, 0.4), 2)
        out.append({"t": t0 + i * PASSO_M1, "o": o, "h": h, "l": l, "c": c,
                    "v": rnd.randint(20, 400)})
    return out


def _servitore_finto(chiamate: list | None = None, orario: list | None = None,
                     t_zero: int = 1_800_000_000):
    """Feed finto in memoria: risponde con `count` barre chiuse. Registra le URL che gli
    vengono chieste (è la misura del quante-storia si chiede) e usa un orario iniettato,
    così la prova non dipende dall'orologio della macchina. I prezzi sono una funzione del
    TEMPO, non del contatore: la stessa barra dà sempre lo stesso prezzo, come fa il feed.
    """
    passo_prezzo = 0.5

    def prezzo_di(t: int) -> float:
        # base alta: la storia puo' essere lunga e sottrarre centinaia di passi
        return round(_base(t_zero, 100_000.0) + (t - t_zero) // PASSO_M1 * passo_prezzo, 2)

    def fetch(url: str) -> dict:
        if chiamate is not None:
            chiamate.append(url)
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        count = int(q["count"][0])
        tf = q["timeframe"][0]
        passo = mc.TF_MINUTI[mc.tf_canonico(tf)] * 60
        ora = int(orario[0]) if orario else int(time.time())
        # ultima barra già chiusa rispetto all'orario iniettato
        t_fine = (ora // passo) * passo - passo
        t_inizio = t_fine - (count - 1) * passo
        candele = []
        for i in range(count):
            t = t_inizio + i * passo
            if t + passo > ora:
                break
            p = prezzo_di(t)
            o = round(p - 0.1, 2)
            c = round(p + 0.05, 2)
            candele.append({"t": t, "o": o, "h": round(max(o, c) + 0.3, 2),
                            "l": round(min(o, c) - 0.3, 2), "c": c, "v": 100})
        return {"ok": True, "candles": candele, "utc_offset_seconds_applied": 7200}

    return fetch


def _conteggio_url(url: str) -> int:
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    return int(q["count"][0])


# ─── (a) due giri: niente duplicati, niente perdite ──────────────────────

def test_due_giri_non_duplicano_e_non_perdono_barre(tmp_path):
    m = mc.MagazzinoCandele(tmp_path)
    t0 = 1_800_000_000

    r1 = m.aggiungi("XAUUSD", "M1", _candele(t0, 300), "feed-8001")
    assert r1["esito"] == "prima_scrittura", r1["motivo"]
    assert r1["barre_dopo"] == 300
    dopo1 = m.leggi("XAUUSD", "M1")
    assert len(dopo1) == 300

    # secondo giro: le stesse 300 barre (il feed le rimanda) piu 5 nuove in coda
    giro2 = _candele(t0, 300) + _candele(t0 + 300 * PASSO_M1, 5)
    r2 = m.aggiungi("XAUUSD", "M1", giro2, "feed-8001")
    assert r2["esito"] == "accodato", r2["motivo"]
    assert r2["confermate"] == 300
    assert r2["aggiunte"] == 5
    assert r2["sostituite"] == 0
    assert r2["buchi_riempiti"] == 0

    dopo2 = m.leggi("XAUUSD", "M1")
    assert len(dopo2) == 305
    assert dopo2[:300] == dopo1, "le barre gia consolidate devono restare identiche"
    tempi = [b["t"] for b in dopo2]
    assert tempi == sorted(set(tempi)), "niente duplicati e niente fuori ordine"

    # terzo giro: rimando tutto identico, non deve cambiare niente (e non scrive)
    r3 = m.aggiungi("XAUUSD", "M1", giro2, "feed-8001")
    assert r3["esito"] == "nulla_da_accofamento", r3["motivo"]
    assert r3["aggiunte"] == 0 and r3["sostituite"] == 0
    assert len(m.leggi("XAUUSD", "M1")) == 305
    voce = m.info("XAUUSD", "M1")
    assert voce["barre"] == 305
    assert voce["scritture_totali"] == 2, "il giro a vuoto non deve contare come scrittura"


# ─── (b) il buco resta buco ──────────────────────────────────────────────

def test_buco_non_viene_riempito(tmp_path):
    m = mc.MagazzinoCandele(tmp_path)
    t0 = 1_800_000_000
    # 50 barre, poi 10 minuti di buco vero, poi altre 50 barre
    storia = _candele(t0, 50) + _candele(t0 + 60 * PASSO_M1, 50)
    r = m.aggiungi("XAUUSD", "M1", storia, "feed-8001")
    assert r["barre_dopo"] == 100
    attesi = [b["t"] for b in storia]

    letti = [b["t"] for b in m.leggi("XAUUSD", "M1")]
    assert letti == attesi, "il magazzino deve contenere esattamente le barre date"

    # secondo giro con la coda dopo il buco: il buco resta dov'e'
    coda = _candele(t0 + 110 * PASSO_M1, 20)
    m.aggiungi("XAUUSD", "M1", coda, "feed-8001")
    dopo = [b["t"] for b in m.leggi("XAUUSD", "M1")]
    assert dopo == attesi + [b["t"] for b in coda]
    # nessuna candela inventata dentro il buco (10 minuti = 10 barre M1 mancanti)
    buco = set(range(attesi[49] + PASSO_M1, attesi[50], PASSO_M1))
    assert len(buco) == 10, "la prova perde senso se il buco e' vuoto"
    assert not (buco & set(dopo)), "il buco e' stato riempito con candele non fornite"
    assert len(dopo) == 120


# ─── (c) stessa candela, due orologi / prezzi diversi ─────────────────────

def test_candele_sovrapposte_con_prezzi_diversi_sostituiscono_la_coda(tmp_path):
    m = mc.MagazzinoCandele(tmp_path)
    t0 = 1_800_000_000
    storia = _candele(t0, 40)
    m.aggiungi("XAUUSD", "M1", storia, "feed-8001")
    prima = m.leggi("XAUUSD", "M1")
    limite_atteso = storia[-6]["t"]

    # il feed rimanda la coda (la stessa storia) con le ultime 6 barre corrette, piu 3 nuove
    corrette = _candele(storia[-6]["t"], 6, prezzo=4100.0, passo_prezzo=0.75)
    rimandata = [dict(b) for b in storia]
    for i, c in enumerate(corrette):
        rimandata[-6 + i] = c
    nuove = _candele(t0 + 40 * PASSO_M1, 3)
    r = m.aggiungi("XAUUSD", "M1", rimandata + nuove, "feed-8001")

    assert r["esito"] == "sostituito", r["motivo"]
    assert r["sostituite"] == 6, r
    assert r["aggiunte"] == 3
    assert r["confermate"] == 34, r
    assert r["barre_prima"] == 40 and r["barre_dopo"] == 43

    dopo = m.leggi("XAUUSD", "M1")
    per_t = {b["t"]: b for b in dopo}
    # le barre sostituite hanno i prezzi NUOVI (non una media, non quelli vecchi)
    for c in corrette:
        assert per_t[c["t"]] == c, f"la barra {c['t']} non e' stata sostituita"
    # APPEND-ONLY: tutto cio' che sta prima della prima barra toccata e' intatto
    assert r["prima_barra_modificata_t"] == limite_atteso
    intatte_prima = [b for b in prima if b["t"] < limite_atteso]
    intatte_dopo = [b for b in dopo if b["t"] < limite_atteso]
    assert intatte_dopo == intatte_prima
    assert len(intatte_prima) == 34


def test_sovrapposizione_troppo_breve_viene_rifiutata(tmp_path):
    """Con 1-2 barre sovrapposte e prezzi diversi non si puo' decidere: non si tocca niente."""
    m = mc.MagazzinoCandele(tmp_path)
    t0 = 1_800_000_000
    storia = _candele(t0, 40)
    m.aggiungi("XAUUSD", "M1", storia, "feed-8001")
    prima = m.leggi("XAUUSD", "M1")
    peso_byte = (tmp_path / m.info("XAUUSD", "M1")["file"]).stat().st_size

    # solo 2 barre sovrapposte (le ultime due) con prezzi diversi, piu 3 in coda
    due_diverse = _candele(storia[-2]["t"], 2, prezzo=4150.0, passo_prezzo=0.9)
    coda = _candele(t0 + 40 * PASSO_M1, 3)
    r = m.aggiungi("XAUUSD", "M1", due_diverse + coda, "feed-8001")

    assert r["esito"] == "rifiutato", r["motivo"]
    assert r["sostituite"] == 0 and r["aggiunte"] == 0
    assert "sovrapposizione" in r["motivo"]
    # niente toccato: stesse barre, stessi valori, stesso file
    assert m.leggi("XAUUSD", "M1") == prima
    assert (tmp_path / r["file"]).stat().st_size == peso_byte


def test_stesso_dato_con_orologio_diverso_viene_rifiutato(tmp_path):
    """La stessa storia con le t spostate di una costante NON si accoda: senza questa
    prova il magazzino terrebbe due copie della stessa serie sotto due orari."""
    m = mc.MagazzinoCandele(tmp_path)
    t0 = 1_800_000_000
    storia = _candele(t0, 30)
    m.aggiungi("XAUUSD", "M1", storia, "feed-8001")
    prima = m.leggi("XAUUSD", "M1")

    # orologio AVANTI di un'ora: tutte le t sono oltre l'ultima del magazzino
    r_avanti = m.aggiungi("XAUUSD", "M1", _shifta(storia, 3600), "feed-8001")
    assert r_avanti["esito"] == "rifiutato", r_avanti["motivo"]
    assert r_avanti["doppio_orologio"] == -3600, r_avanti
    assert "orologio" in r_avanti["motivo"]
    assert m.leggi("XAUUSD", "M1") == prima

    # orologio INDIETRO di mezz'ora: tutte le t cadono DENTRO la storia gia' scritta
    r_indietro = m.aggiungi("XAUUSD", "M1", _shifta(storia, -1800), "feed-8001")
    assert r_indietro["esito"] == "rifiutato", r_indietro["motivo"]
    assert r_indietro["doppio_orologio"] == 1800, r_indietro
    assert len(m.leggi("XAUUSD", "M1")) == 30, "nessuna copia della serie accodata"

    # e copie parziali (solo 3 barre rifilate) non ingannano il controllo
    r_parziale = m.aggiungi("XAUUSD", "M1", _shifta(storia[-3:], -7200), "feed-8001")
    assert r_parziale["esito"] == "rifiutato", r_parziale["motivo"]
    assert r_parziale["doppio_orologio"] is not None
    assert len(m.leggi("XAUUSD", "M1")) == 30


def test_volume_diverso_non_invalida_la_candela(tmp_path):
    """La regola di confronto e' su OHLC: il volume non decide. E' il volume a essere
    rilevato male (oggi l'analista lo legge sempre 0), non il prezzo."""
    m = mc.MagazzinoCandele(tmp_path)
    t0 = 1_800_000_000
    storia = _candele(t0, 20, volume=100.0)
    m.aggiungi("XAUUSD", "M1", storia, "feed-8001")

    stessa = [dict(b) for b in storia]
    for b in stessa:
        b["v"] = 999.0
    coda = _candele(t0 + 20 * PASSO_M1, 3, volume=999.0)
    r = m.aggiungi("XAUUSD", "M1", stessa + coda, "feed-8001")

    assert r["esito"] == "accodato", r["motivo"]
    assert r["sostituite"] == 0
    assert r["confermate"] == 20
    assert len(m.leggi("XAUUSD", "M1")) == 23


# ─── (d) il timeframe canonico ────────────────────────────────────────────

def test_timeframe_canonico_una_sola_voce():
    assert mc.tf_canonico(1) == "M1"
    assert mc.tf_canonico("1") == "M1"
    assert mc.tf_canonico("M1") == "M1"
    assert mc.tf_canonico("m1") == "M1"
    assert mc.tf_canonico(1.0) == "M1"
    assert mc.tf_canonico(60) == mc.tf_canonico("H1") == "H1"
    assert mc.tf_canonico(240) == mc.tf_canonico("h4") == "H4"
    assert mc.tf_canonico(1440) == mc.tf_canonico("D1") == "D1"
    assert mc.tf_secondi("M1") == 60 and mc.tf_secondi("D1") == 86400

    for cattivo in (7, "M7", "abc", None, True, 2.5):
        try:
            mc.tf_canonico(cattivo)
        except ValueError:
            continue
        raise AssertionError(f"{cattivo!r} doveva essere rifiutato")


def test_stesse_candele_con_tf_diversi_sono_voci_separate(tmp_path):
    m = mc.MagazzinoCandele(tmp_path)
    t0 = 1_800_000_000
    # la stessa storia scritta con tre notazioni diverse di M1: una voce sola
    m.aggiungi("XAUUSD", 1, _candele(t0, 10), "feed-8001")
    m.aggiungi("XAUUSD", "m1", _candele(t0 + 10 * PASSO_M1, 5), "feed-8001")
    m.aggiungi("XAUUSD", "M1", _candele(t0 + 15 * PASSO_M1, 5), "feed-8001")
    assert m.info("XAUUSD", "1")["barre"] == 20
    assert m.info("XAUUSD", "M1")["barre"] == 20
    assert len(m.leggi("XAUUSD", "m1")) == 20
    # un solo file npz per la voce, non tre
    npz = list(tmp_path.glob("*.npz"))
    assert len(npz) == 1 and "M1" in npz[0].name

    # M5 con la stessa serie: voce separata, barre separate, file separato
    m.aggiungi("XAUUSD", "M5", _candele(t0, 7, passo_sec=300), "feed-8001")
    assert m.info("XAUUSD", "M5")["barre"] == 7
    assert m.info("XAUUSD", "M1")["barre"] == 20
    assert len(m.leggi("XAUUSD", "M5")) == 7
    assert len(sorted(tmp_path.glob("*.npz"))) == 2

    # e lo stesso asset su un altro server non si mescola al primo
    m.aggiungi("XAUUSD", "M1", _candele(t0 + 1000 * PASSO_M1, 5), "altro-server")
    assert m.info("XAUUSD", "M1", "altro-server")["barre"] == 5
    assert m.info("XAUUSD", "M1", "feed-8001")["barre"] == 20


# ─── (e) i byte su disco ──────────────────────────────────────────────────

def test_npz_occupa_meno_di_un_terzo_dei_byte_del_json(tmp_path):
    m = mc.MagazzinoCandele(tmp_path)
    candele = _candele_reali(50_000)
    r = m.aggiungi("XAUUSD", "M1", candele, "feed-8001")
    assert r["barre_dopo"] == 50_000

    byte_npz = (tmp_path / r["file"]).stat().st_size
    json_equivalente = json.dumps(
        [{"t": b["t"], "o": b["o"], "h": b["h"], "l": b["l"], "c": b["c"], "v": int(b["v"])}
         for b in candele], separators=(",", ":"))
    byte_json = len(json_equivalente.encode("utf-8"))
    rapporto = byte_npz / byte_json

    assert rapporto < 1 / 3, (
        f"npz {byte_npz} B ({byte_npz / len(candele):.1f} B/candela) su JSON "
        f"{byte_json} B ({byte_json / len(candele):.1f} B/candela): rapporto "
        f"{rapporto:.4f}, atteso sotto 0,333")

    # e i prezzi tornano indietro identici: float64, non float32
    riletto = m.leggi("XAUUSD", "M1", max_barre=50_000)
    assert len(riletto) == 50_000
    assert riletto == candele, "le barre rilette devono essere identiche a quelle scritte"


# ─── (f) con il magazzino pieno si chiede solo la coda ────────────────────

def test_coda_da_prendere_tetto_e_storia_piena():
    ora = 1_800_000_000.0
    # magazzino inesistente: la storia piena, mai piu' del tetto
    assert mc.coda_da_prendere(None, 60) == mc.STORIA_PIENA_DEFAULT
    assert mc.coda_da_prendere(None, 60, storia_piena=700) == 700
    assert mc.coda_da_prendere(None, 60, storia_piena=99_999) == mc.TETTO_CODA
    # magazzino esistente: la coda, e mai la storia piena
    assert mc.coda_da_prendere(ora - 3600, 60, ora) == 60 + mc.MARGINE_CODA
    assert mc.coda_da_prendere(ora, 60, ora) == mc.MARGINE_CODA
    assert mc.coda_da_prendere(ora + 5000, 60, ora) == mc.MARGINE_CODA
    coda_lunga = mc.coda_da_prendere(ora - 40 * 86400, 60, ora, storia_piena=99_999)
    assert coda_lunga == mc.TETTO_CODA, "il tetto dichiarato deve bloccare la coda lunga"
    assert coda_lunga < 99_999
    # timeframe lungo: un buco di 3 giorni su D1 e' la coda, non la storia
    assert mc.coda_da_prendere(ora - 3 * 86400, 86400, ora) == 3 + mc.MARGINE_CODA


def test_con_magazzino_pieno_si_chiede_solo_la_coda(tmp_path):
    m = mc.MagazzinoCandele(tmp_path)
    chiamate: list[str] = []
    orario = [1_800_000_000]
    fetch = _servitore_finto(chiamate, orario)

    # primo giro: magazzino vuoto → storia piena
    candele1, r1 = m.serie_con_resoconto("EURUSD", "M1", fetch, storia_piena=2000,
                                         adesso=orario[0])
    assert len(chiamate) == 1, "una sola GET per timeframe"
    assert _conteggio_url(chiamate[0]) == 2000
    assert r1["esito"] == "prima_scrittura"
    n1 = len(candele1)
    assert n1 == 2000, n1
    assert "/history?symbol=EURUSD" in chiamate[0] and "&timeframe=M1&" in chiamate[0]

    # secondo giro, 60 secondi dopo: il magazzino c'e' → solo la coda
    voce_prima = m.info("EURUSD", "M1")
    orario[0] += 60
    candele2, r2 = m.serie_con_resoconto("EURUSD", "M1", fetch, storia_piena=2000,
                                         adesso=orario[0])
    assert len(chiamate) == 2, "nessuna GET in piu': il magazzino risponde da solo"
    chieste2 = _conteggio_url(chiamate[1])
    # il conteggio richiesto e' esattamente la coda calcolata sull'ultima barra CHE C'ERA
    assert chieste2 == mc.coda_da_prendere(voce_prima["ultimo_t"], 60, orario[0])
    assert chieste2 == 2 + mc.MARGINE_CODA
    # la coda e' il margine piu' le barre davvero mancanti: 202 su 2000 (il 10%), non la storia
    assert chieste2 <= mc.MARGINE_CODA + 5, chieste2
    assert chieste2 / 2000 < 0.25, f"chieste {chieste2} barre contro 2000 di storia"
    assert r2["esito"] == "accodato", r2["motivo"]
    assert len(candele2) == n1 + 1, "una barra nuova, non una storia nuova"

    # giro a distanza di giorni: la coda resta sotto controllo (tetto)
    orario[0] += 30 * 86400
    m.serie_con_resoconto("EURUSD", "M1", fetch, storia_piena=2000, adesso=orario[0])
    chieste3 = _conteggio_url(chiamate[-1])
    assert chieste3 == mc.TETTO_CODA, chieste3
    assert len(chiamate) == 3
    # con il magazzino perfettamente aggiornato si chiede solo il margine
    voce3 = m.info("EURUSD", "M1")
    orario[0] = voce3["ultimo_t"]  # nessuna barra mancante
    m.serie_con_resoconto("EURUSD", "M1", fetch, storia_piena=2000, adesso=orario[0])
    assert _conteggio_url(chiamate[-1]) == mc.MARGINE_CODA


def test_parse_candele_legge_tick_volume_e_scarta_le_barre_non_chiuse(tmp_path):
    """Il formato del feed e' {time,open,...,tick_volume}: il volume va preso (prima era
    sempre 0) e la barra non ancora chiusa non entra nel magazzino."""
    dati = {"ok": True, "symbol": "XAUUSD", "timeframe": "M1",
            "utc_offset_seconds_applied": 7200, "digits": 2,
            "candles": [
                {"time": 1_800_000_000, "open": 100.0, "high": 101.0, "low": 99.0,
                 "close": 100.5, "tick_volume": 42},
                {"time": 1_800_000_060, "open": 100.5, "high": 101.5, "low": 100.0,
                 "close": 101.0, "tick_volume": 17},
                {"time": 1_800_000_120, "open": 101.0, "high": 102.0, "low": 100.5,
                 "close": 101.5, "tick_volume": 5},
            ]}
    chiuse = mc.parse_candele(dati, "M1", adesso=1_800_000_120)
    assert len(chiuse) == 2, "la terza barra non e' ancora chiusa"
    assert chiuse[0]["t"] == 1_800_000_000
    assert chiuse[0]["v"] == 42.0, "il tick_volume va letto, non perso"
    assert chiuse[0]["o"] == 100.0 and chiuse[0]["c"] == 100.5
    assert len(mc.parse_candele(dati, "M1", adesso=1_800_000_180)) == 3

    # il magazzino accetta anche il formato del feed e ricorda lo scarto
    m = mc.MagazzinoCandele(tmp_path)
    r = m.aggiungi("XAUUSD", "M1", mc.parse_candele(dati, "M1", adesso=1_800_000_180),
                   "feed-8001", scarto_orario=7200)
    assert r["barre_dopo"] == 3 and r["scarto_orario"] == 7200
    assert m.info("XAUUSD", "M1")["scarto_orario"] == 7200
    assert m.info("XAUUSD", "M1")["scarto_cambiato"] is False

    # un giro identico non riscrive niente, quindi non sposta lo scarto
    r_vuoto = m.aggiungi("XAUUSD", "M1", mc.parse_candele(dati, "M1", adesso=1_800_000_180),
                         "feed-8001", scarto_orario=0)
    assert r_vuoto["esito"] == "nulla_da_accofamento"
    assert m.info("XAUUSD", "M1")["scarto_orario"] == 7200

    # ma se arriva una barra nuova con un altro fuso, il cambio viene dichiarato
    barra_nuova = dict(dati["candles"][-1])
    barra_nuova["time"] = barra_nuova["time"] + 60
    m.aggiungi("XAUUSD", "M1", [barra_nuova], "feed-8001", scarto_orario=0)
    voce = m.info("XAUUSD", "M1")
    assert voce["scarto_orario"] == 0
    assert voce["scarto_cambiato"] is True, "il cambio di fuso va dichiarato"
    assert voce["barre"] == 4


# ─── (g) scrittori contemporanei ──────────────────────────────────────────

def test_scritture_contemporanee_non_perdono_barre(tmp_path):
    """Quattro scrittori che accodano code diverse: nessuna coda deve sparire."""
    m = mc.MagazzinoCandele(tmp_path)
    t0 = 1_800_000_000
    m.aggiungi("XAUUSD", "M1", _candele(t0, 200), "feed-8001")
    t_part = t0 + 200 * PASSO_M1
    resoconti: dict[int, tuple] = {}

    def lavora(k: int) -> None:
        candele = _candele(t_part + k * 100 * PASSO_M1, 100, prezzo=3000.0 + k * 1000.0)
        resoconti[k] = (m.aggiungi("XAUUSD", "M1", candele, "feed-8001"), candele)

    thread = [threading.Thread(target=lavora, args=(k,)) for k in range(4)]
    for t in thread:
        t.start()
    for t in thread:
        t.join(timeout=30)
    assert not any(t.is_alive() for t in thread), "un thread e' rimasto inchiodato"

    totale = m.leggi("XAUUSD", "M1")
    assert len(totale) == 600, f"barre attese 600, trovate {len(totale)}"
    tempi = [b["t"] for b in totale]
    assert len(set(tempi)) == 600, "niente t duplicati"
    assert tempi == sorted(tempi)
    per_t = {b["t"]: b for b in totale}
    for k, (r, candele) in resoconti.items():
        assert r["esito"] in ("accodato", "prima_scrittura", "sostituito"), r
        for c in candele:
            assert per_t[c["t"]] == c, f"la barra del thread {k} e' cambiata o e' sparita"


# ─── (h) l'indice perso si rifa dagli npz ────────────────────────────────

def test_indice_perso_si_ricostruisce_dagli_npz(tmp_path):
    m = mc.MagazzinoCandele(tmp_path)
    t0 = 1_800_000_000
    m.aggiungi("XAUUSD", "M1", _candele(t0, 120), "feed-8001")
    m.aggiungi("XAUUSD", "M5", _candele(t0, 60, passo_sec=300), "feed-8001")
    m.aggiungi("EURUSD", "M1", _candele(t0 + 99 * PASSO_M1, 80), "altro-server")

    prima = {"XAUUSD/M1": m.leggi("XAUUSD", "M1"),
             "XAUUSD/M5": m.leggi("XAUUSD", "M5"),
             "EURUSD/M1": m.leggi("EURUSD", "M1", server="altro-server")}
    voce_prima = m.info("XAUUSD", "M1")
    assert voce_prima["barre"] == 120

    (tmp_path / "indice.json").unlink()
    assert not (tmp_path / "indice.json").exists()

    voce = m.info("XAUUSD", "M1")
    assert voce is not None and voce.get("ricostruito") is True
    assert voce["barre"] == voce_prima["barre"]
    assert voce["ultimo_t"] == voce_prima["ultimo_t"]
    assert voce["primo_t"] == voce_prima["primo_t"]
    assert voce["server"] == "feed-8001"
    # e i dati tornano identici, non ricostruiti a caso
    assert m.leggi("XAUUSD", "M1") == prima["XAUUSD/M1"]
    assert m.leggi("XAUUSD", "M5") == prima["XAUUSD/M5"]
    assert m.leggi("EURUSD", "M1", server="altro-server") == prima["EURUSD/M1"]


# ─── robustezza e divieti ─────────────────────────────────────────────────

def test_dati_sporchi_vengono_scartati_e_dichiarati(tmp_path):
    """Mai `Number(None) == 0` che passa isFinite: prezzi e tempi mancanti o non positivi
    non entrano nel magazzino."""
    m = mc.MagazzinoCandele(tmp_path)
    t0 = 1_800_000_000
    buone = _candele(t0, 10)
    sportive = [
        {"t": t0 + 10 * PASSO_M1, "o": None, "h": 1, "l": 1, "c": 1},
        {"t": t0 + 11 * PASSO_M1, "o": 100.0, "h": 90.0, "l": 99.0, "c": 95.0},  # h < l
        {"t": t0 + 12 * PASSO_M1, "o": 0.0, "h": 0.0, "l": 0.0, "c": 0.0},       # prezzi zero
        {"t": None, "o": 1.0, "h": 1.0, "l": 1.0, "c": 1.0},
        {"t": "non-un-numero", "o": 1.0, "h": 1.0, "l": 1.0, "c": 1.0},
        "una stringa",
        # questa invece e' nel formato del feed (time/open/tick_volume) e deve passare
        {"time": t0 + 13 * PASSO_M1, "open": 100.5, "high": 101.5, "low": 100.0,
         "close": 101.0, "tick_volume": 42},
    ]
    r = m.aggiungi("XAUUSD", "M1", buone + sportive, "feed-8001")
    assert r["arrivo_barre"] == len(buone) + len(sportive)
    assert r["arrivo_valide"] == len(buone) + 1
    assert r["qualita"]["scartate"] == len(sportive) - 1
    barre = m.leggi("XAUUSD", "M1")
    assert len(barre) == 11
    assert barre[-1]["v"] == 42.0, "il tick_volume va letto"


def test_le_url_chieste_sono_get_di_storia_e_basta(tmp_path):
    m = mc.MagazzinoCandele(tmp_path)
    chiamate: list[str] = []
    orario = [1_800_000_000]
    m.serie("XAUUSD", "H4", _servitore_finto(chiamate, orario), storia_piena=60,
            adesso=orario[0])
    assert len(chiamate) == 1
    url = chiamate[0]
    assert url.startswith("http"), url
    assert "/history?symbol=XAUUSD" in url
    assert "&timeframe=H4&count=60" in url
    vietate = ["/aggiorna", "/health", "POST", "order", "posizione", "api_key"]
    assert not any(v in url for v in vietate), url

    vietate_nei_nomi = [n for n in dir(mc) if any(
        p in n.lower() for p in ("post_", "_post", "ordine", "order_send", "urlopen"))]
    assert vietate_nei_nomi == [], "il magazzino non deve saper scrivere da nessuna parte"