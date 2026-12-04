"""Banchi per i due difetti misurati il 2 dicembre 2026 su analista_ict.py:

1) H1/H4/D1 erano dichiarati (TF_MAP/TF_ORDER/MIN_BARS) ma mai calcolati davvero: con
   2000 candele M1 (~33h) aggregate, H1/H4/D1 davano troppe poche barre (33/8/1) e
   finivano scartati dal filtro "len(candele) < 50". Qui si misura che, con storia nativa
   per questi TF, H1/H4/D1 producono davvero oggetti/confluenze, senza rompere M1/M5/M15/M30.
2) ANALISI_ICT_LIVE.json pesava 40 MB perche' conteneva gli oggetti di tutti gli asset:
   qui si misura che un_ciclo_loop() scrive un riassunto piccolo + un file per asset,
   in modo atomico, senza che la somma dei file figli esploda.

Nessuna prova usa la rete vera (fetch finto, parametrico sul timeframe richiesto).
"""
from __future__ import annotations

import json
import sys
import time
from math import sin
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import analista_ict as ai  # noqa: E402
import pytest


@pytest.fixture(autouse=True)
def _isola_magazzino(tmp_path, monkeypatch):
    """Ogni test usa un magazzino temporaneo: nessuna contaminazione tra test né con il disco reale."""
    import magazzino_candele as mc
    monkeypatch.setattr(mc, "MAGAZZINO", mc.MagazzinoCandele(tmp_path / "magazzino"))


def _fetch_zigzag(count_per_tf: dict[str, int] | None = None, offset: int = 0):
    """Fabbrica un fetch finto che, leggendo `timeframe` e `count` dalla querystring,
    genera candele spaziate correttamente per quel TF (M1=60s, H4=14400s, D1=86400s...),
    con un prezzo a zig-zag (stesso schema del selftest del modulo) che garantisce swing
    point rilevabili a prescindere dalla spaziatura temporale reale delle barre."""
    import urllib.parse as up

    def fetch(url):
        qs = up.urlparse(url).query
        params = up.parse_qs(qs)
        tf = params.get("timeframe", ["M1"])[0]
        count = int(params.get("count", ["300"])[0])
        if count_per_tf and tf in count_per_tf:
            count = count_per_tf[tf]
        passo_secondi = ai.TF_MAP[tf] * 60
        adesso = int(time.time())
        # saldamente nel passato: ultima barra chiusa con margine
        base_t = adesso - offset - (count + 2) * passo_secondi
        candele = []
        base = 4000.0
        for i in range(count):
            prezzo = base + sin(i / 5) * 8
            candele.append({
                "time": base_t + i * passo_secondi,
                "open": prezzo - 1, "high": prezzo + 3, "low": prezzo - 3,
                "close": prezzo + sin(i / 5) * 1.5, "volume": 100,
            })
        return {"ok": True, "candles": candele, "utc_offset_seconds_applied": 0}
    return fetch


# ─── Parte A: H1/H4/D1 davvero calcolati ────────────────────────────────

def test_h1_produce_oggetti_con_storia_nativa():
    r = ai.analizza_asset("XAUUSD", fetch=_fetch_zigzag())
    assert "H1" in r["oggetti_per_tf"], "H1 manca del tutto da oggetti_per_tf"
    assert r["oggetti_per_tf"]["H1"] > 0, "H1 e' presente ma senza nessun oggetto ICT"


def test_h4_produce_oggetti_con_storia_nativa():
    r = ai.analizza_asset("XAUUSD", fetch=_fetch_zigzag())
    assert "H4" in r["oggetti_per_tf"]
    assert r["oggetti_per_tf"]["H4"] > 0, "H4 e' presente ma senza nessun oggetto ICT"


def test_d1_produce_oggetti_con_storia_nativa():
    r = ai.analizza_asset("XAUUSD", fetch=_fetch_zigzag())
    assert "D1" in r["oggetti_per_tf"]
    assert r["oggetti_per_tf"]["D1"] > 0, "D1 e' presente ma senza nessun oggetto ICT"


def test_feed_nativo_h1_h4_d1_viene_interrogato_con_il_timeframe_giusto():
    """Il bug reale era che H1/H4/D1 venivano SOLO aggregati da M1 (mai interrogati
    nativamente). Qui si spia il fetch e si verifica che arrivino richieste native con
    timeframe=H1/H4/D1, non solo M1."""
    import urllib.parse as up
    richieste_tf = []
    fetch_base = _fetch_zigzag()

    def spia(url):
        tf = up.parse_qs(up.urlparse(url).query).get("timeframe", ["?"])[0]
        richieste_tf.append(tf)
        return fetch_base(url)

    ai.analizza_asset("XAUUSD", fetch=spia)
    for tf in ("H1", "H4", "D1"):
        assert tf in richieste_tf, (
            f"{tf} non e' mai stato richiesto nativamente al feed (solo aggregato da M1)")


def test_storia_richiesta_e_proporzionata_al_timeframe_non_fissa():
    """Il criterio dichiarato e' max(60, 3 x MIN_BARS[tf]): il pavimento di 60 serve solo
    a restare sopra la soglia "len(candele) < 50" di analizza_asset(); sopra quel pavimento
    la proporzione 3x MIN_BARS resta quella dichiarata (H1/H4 la rispettano gia' da sole)."""
    assert ai.NATIVE_FETCH_COUNT["H1"] == 3 * ai.MIN_BARS["H1"]
    assert ai.NATIVE_FETCH_COUNT["H4"] == 3 * ai.MIN_BARS["H4"]
    assert ai.NATIVE_FETCH_COUNT["D1"] >= 60
    # D1 (candela da 1440 minuti) deve chiedere molte meno barre di H1 (candela da 60 minuti)
    assert ai.NATIVE_FETCH_COUNT["D1"] < ai.NATIVE_FETCH_COUNT["H1"]


def test_m1_m5_m15_m30_restano_calcolati_nessuna_regressione():
    """H1/H4/D1 non devono aver rotto i quattro timeframe che oggi funzionano davvero."""
    r = ai.analizza_asset("XAUUSD", fetch=_fetch_zigzag())
    for tf in ("M1", "M5", "M15", "M30"):
        assert tf in r["oggetti_per_tf"], f"{tf} e' scomparso da oggetti_per_tf"
        assert r["oggetti_per_tf"][tf] > 0, f"{tf} e' presente ma senza nessun oggetto ICT"


def test_tutti_e_sette_i_timeframe_sono_presenti_insieme():
    """TUTTI i timeframe richiesti dal proprietario (1 dicembre 2026): nessuno escluso."""
    r = ai.analizza_asset("XAUUSD", fetch=_fetch_zigzag())
    for tf in ("M1", "M5", "M15", "M30", "H1", "H4", "D1"):
        assert tf in r["oggetti_per_tf"]


def test_feed_nativo_non_disponibile_ripiega_su_aggregazione_senza_eccezione():
    """Se il feed non risponde per un TF nativo (es. non lo supporta), analizza_asset()
    non deve esplodere: deve ripiegare sull'aggregazione da M1 e continuare."""
    fetch_base = _fetch_zigzag()

    def fetch_senza_h1(url):
        if "timeframe=H1" in url:
            raise ValueError("feed non disponibile per H1 (simulato)")
        return fetch_base(url)

    r = ai.analizza_asset("XAUUSD", fetch=fetch_senza_h1)
    # non deve propagare l'eccezione; H1 puo' avere meno oggetti (aggregato da 33h di M1,
    # sotto soglia) ma M5/M15/M30/H4/D1 restano regolari
    assert "H4" in r["oggetti_per_tf"] and r["oggetti_per_tf"]["H4"] > 0


# ─── Parte B: file scomposto per asset ──────────────────────────────────

def test_riassunto_resta_piccolo_anche_con_migliaia_di_oggetti(tmp_path, monkeypatch):
    monkeypatch.setattr(ai, "P_ANALISI_JSON", tmp_path / "ANALISI_ICT_LIVE.json")
    monkeypatch.setattr(ai, "P_ANALISI_LOG", tmp_path / "analista_ict_loop.log")
    monkeypatch.setattr(ai, "DIR_ANALISI_ICT", tmp_path / "analisi_ict")

    def percorso_finto(asset):
        return tmp_path / "analisi_ict" / f"{asset}.json"
    monkeypatch.setattr(ai, "percorso_asset_ict", percorso_finto)

    # count alto apposta per generare molti oggetti nei file figli
    fetch = _fetch_zigzag({"M1": 2000, "H1": 600, "H4": 200, "D1": 50})
    ai.un_ciclo_loop(simboli=["XAUUSD"], fetch=fetch)

    riassunto_bytes = (tmp_path / "ANALISI_ICT_LIVE.json").stat().st_size
    figlio_bytes = (tmp_path / "analisi_ict" / "XAUUSD.json").stat().st_size
    assert figlio_bytes > 2000, "il file figlio dovrebbe contenere parecchi oggetti ICT"
    assert riassunto_bytes < 20_000, (
        f"il riassunto pesa {riassunto_bytes} byte: dovrebbe restare piccolo anche con "
        f"migliaia di oggetti nei file figli (figlio: {figlio_bytes} byte)")


def test_ogni_asset_ha_il_suo_file_separato(tmp_path, monkeypatch):
    monkeypatch.setattr(ai, "P_ANALISI_JSON", tmp_path / "ANALISI_ICT_LIVE.json")
    monkeypatch.setattr(ai, "P_ANALISI_LOG", tmp_path / "analista_ict_loop.log")

    def percorso_finto(asset):
        return tmp_path / "analisi_ict" / f"{asset}.json"
    monkeypatch.setattr(ai, "percorso_asset_ict", percorso_finto)

    fetch = _fetch_zigzag({"M1": 300, "H1": 200, "H4": 130, "D1": 25})
    ai.un_ciclo_loop(simboli=["XAUUSD", "EURUSD"], fetch=fetch)

    for asset in ("XAUUSD", "EURUSD"):
        f = tmp_path / "analisi_ict" / f"{asset}.json"
        assert f.exists(), f"manca il file separato per {asset}"
        dati = json.loads(f.read_text(encoding="utf-8"))
        assert dati["asset"] == asset

    riassunto = json.loads((tmp_path / "ANALISI_ICT_LIVE.json").read_text(encoding="utf-8"))
    assert riassunto["asset"]["XAUUSD"]["file"] == "analisi_ict/XAUUSD.json"
    assert riassunto["asset"]["EURUSD"]["file"] == "analisi_ict/EURUSD.json"


def test_scrittura_atomica_nessun_tmp_residuo(tmp_path, monkeypatch):
    monkeypatch.setattr(ai, "P_ANALISI_JSON", tmp_path / "ANALISI_ICT_LIVE.json")
    monkeypatch.setattr(ai, "P_ANALISI_LOG", tmp_path / "analista_ict_loop.log")

    def percorso_finto(asset):
        return tmp_path / "analisi_ict" / f"{asset}.json"
    monkeypatch.setattr(ai, "percorso_asset_ict", percorso_finto)

    fetch = _fetch_zigzag({"M1": 300, "H1": 200, "H4": 130, "D1": 25})
    ai.un_ciclo_loop(simboli=["XAUUSD"], fetch=fetch)

    residui = list((tmp_path / "analisi_ict").glob(".*.tmp")) + list(tmp_path.glob(".*.tmp"))
    assert residui == [], f"file temporanei rimasti sul disco: {residui}"


def test_riassunto_in_memoria_resta_completo_per_compatibilita(tmp_path, monkeypatch):
    """Il valore di RITORNO di un_ciclo_loop() deve restare come prima (dict completo),
    cosi' chi lo chiama/testa in memoria non si rompe: solo il file su disco cambia forma."""
    monkeypatch.setattr(ai, "P_ANALISI_JSON", tmp_path / "ANALISI_ICT_LIVE.json")
    monkeypatch.setattr(ai, "P_ANALISI_LOG", tmp_path / "analista_ict_loop.log")

    def percorso_finto(asset):
        return tmp_path / "analisi_ict" / f"{asset}.json"
    monkeypatch.setattr(ai, "percorso_asset_ict", percorso_finto)

    fetch = _fetch_zigzag({"M1": 300, "H1": 200, "H4": 130, "D1": 25})
    r = ai.un_ciclo_loop(simboli=["XAUUSD"], fetch=fetch)
    assert r["asset"]["XAUUSD"]["asset"] == "XAUUSD"
    assert "oggetti" in r["asset"]["XAUUSD"], "il ritorno in memoria non deve perdere gli oggetti"


def test_dimensione_totale_dei_file_figli_non_esplode(tmp_path, monkeypatch):
    """La somma dei file per asset deve restare paragonabile a quella di un unico file
    con gli stessi dati (± il riassunto, piccolo): non deve raddoppiare per errore
    (es. scrivendo due volte lo stesso contenuto, o duplicandolo nel riassunto)."""
    monkeypatch.setattr(ai, "P_ANALISI_JSON", tmp_path / "ANALISI_ICT_LIVE.json")
    monkeypatch.setattr(ai, "P_ANALISI_LOG", tmp_path / "analista_ict_loop.log")

    def percorso_finto(asset):
        return tmp_path / "analisi_ict" / f"{asset}.json"
    monkeypatch.setattr(ai, "percorso_asset_ict", percorso_finto)

    fetch = _fetch_zigzag({"M1": 300, "H1": 200, "H4": 130, "D1": 25})
    simboli = ["XAUUSD", "EURUSD"]
    analisi_dirette = {a: ai.analizza_asset(a, fetch=fetch) for a in simboli}
    riferimento_bytes = sum(
        len(json.dumps(a, ensure_ascii=False)) for a in analisi_dirette.values())

    ai.un_ciclo_loop(simboli=simboli, fetch=fetch)
    totale_figli = sum(
        (tmp_path / "analisi_ict" / f"{a}.json").stat().st_size for a in simboli)
    riassunto_bytes = (tmp_path / "ANALISI_ICT_LIVE.json").stat().st_size

    # margine generoso (indentazione JSON, newline finale) ma non deve raddoppiare
    assert totale_figli < riferimento_bytes * 1.5, (
        f"i file figli ({totale_figli} byte) pesano molto piu' dei dati di riferimento "
        f"({riferimento_bytes} byte): sembra scritto due volte")
    assert riassunto_bytes < totale_figli, "il riassunto non deve pesare piu' dei file figli"

# --- Parte C: tolleranza/pip per asset (punto 10, 4 dicembre 2026) ---

def _fetch_eurusd_sweep_piccolo():
    """EURUSD con due swing high quasi uguali (diff 0.00002, entro 0.5 pip EURUSD=0.00005)
    e uno sweep che buca di 0.00002 sopra il livello: rilevabile solo con pip EURUSD
    (margine 0.1*pip=0.00001), NON con il pip XAUUSD hardcoded (0.01, margine 0.001)."""
    import urllib.parse as up

    def fetch(url):
        qs = up.urlparse(url).query
        params = up.parse_qs(qs)
        tf = params.get("timeframe", ["M1"])[0]
        count = int(params.get("count", ["1500"])[0])
        passo = ai.TF_MAP.get(tf, 1) * 60
        adesso = int(time.time())
        base_t = adesso - (count + 5) * passo
        candele = []
        for i in range(count):
            # base piatta EURUSD
            o = 1.08000
            h = 1.08010
            l = 1.07990
            c = 1.08000
            # swing high A a idx 1000 (richiede 2 barre prima/dopo piu basse in high)
            if i == 998:  h = 1.08020
            if i == 999:  h = 1.08020
            if i == 1000: o, h, l, c = 1.08080, 1.08100, 1.08070, 1.08080  # swing high
            if i == 1001: h = 1.08020
            if i == 1002: h = 1.08020
            # swing high B a idx 1010, quasi uguale (diff 0.00002)
            if i == 1008: h = 1.08020
            if i == 1009: h = 1.08020
            if i == 1010: o, h, l, c = 1.08080, 1.08102, 1.08070, 1.08080  # equal high
            if i == 1011: h = 1.08020
            if i == 1012: h = 1.08020
            # sweep: livello medio ~1.08101, wick 1.08103 (>1.08101+0.00001), close 1.08090 (<1.08101)
            if i == 1015: o, h, l, c = 1.08095, 1.08103, 1.08085, 1.08090
            candele.append({
                "time": base_t + i * passo,
                "open": o, "high": h, "low": l, "close": c, "volume": 100,
            })
        return {"ok": True, "candles": candele, "utc_offset_seconds_applied": 0}
    return fetch


def test_eurusd_usa_pip_proprio_non_xauusd(tmp_path, monkeypatch):
    """Comportamento: su EURUSD un equal-high + liquidity sweep di 0.2 pip deve essere rilevato.
    Prima della cura il pip era hardcoded a XAUUSD (0.01), margine 0.001: lo sweep non veniva visto."""
    import magazzino_candele as mc
    monkeypatch.setattr(mc, "MAGAZZINO", mc.MagazzinoCandele(tmp_path / "magazzino"))
    r = ai.analizza_asset("EURUSD", fetch=_fetch_eurusd_sweep_piccolo())
    m1 = r["oggetti"].get("M1", [])
    sweep = [o for o in m1 if o.get("nome") == "liquidity_sweep"]
    assert sweep, (
        "EURUSD: atteso almeno un liquidity_sweep da 0.2 pip (tolleranza/pip EURUSD), "
        f"trovati 0. Oggetti M1: {[o.get('nome') for o in m1[:20]]}")


# --- Parte D: innesto magazzino candele (punto 11, 4 dicembre 2026) ---

def test_carica_serie_usa_magazzino_e_chiede_solo_coda(tmp_path, monkeypatch):
    """Comportamento: la seconda lettura della stessa serie non richiede di nuovo tutta la storia,
    ma solo la coda; il magazzino su disco evita il ricalcolo/richiesta piena."""
    import magazzino_candele as mc
    mag = mc.MagazzinoCandele(tmp_path / "magazzino")
    monkeypatch.setattr(mc, "MAGAZZINO", mag)
    richieste = []

    import urllib.parse as up
    def fetch(url):
        params = up.parse_qs(up.urlparse(url).query)
        richieste.append(int(params.get("count", ["0"])[0]))
        tf = params.get("timeframe", ["M1"])[0]
        count = int(params.get("count", ["300"])[0])
        passo = ai.TF_MAP.get(tf, 1) * 60
        adesso = int(time.time())
        base_t = adesso - (count + 5) * passo
        candele = []
        for i in range(count):
            prezzo = 4000.0 + (i % 10) * 0.1
            candele.append({"time": base_t + i * passo, "open": prezzo, "high": prezzo + 1,
                            "low": prezzo - 1, "close": prezzo + 0.5, "volume": 100})
        return {"ok": True, "candles": candele, "utc_offset_seconds_applied": 0}

    c1 = ai.carica_serie("XAUUSD", "M1", 2000, fetch=fetch)
    assert len(c1) >= 100
    c2 = ai.carica_serie("XAUUSD", "M1", 2000, fetch=fetch)
    assert len(c2) >= len(c1)
    # seconda richiesta: deve chiedere la coda (molto meno di 2000), non di nuovo tutta la storia
    assert len(richieste) >= 2
    assert richieste[-1] < richieste[0], (
        f"la seconda lettura ha chiesto count={richieste[-1]} come la prima {richieste[0]}: "
        "il magazzino non e' stato usato")
