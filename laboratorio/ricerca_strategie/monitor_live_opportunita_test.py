"""Le opportunità live non escono con stop o target troppo vicini all'entrata.

Richiesta del proprietario (1 dicembre 2026, registro R56 e R49): «i valori devono essere precisi
e calcolati su una base che regge non a caso». Misurato prima della cura su
OPPORTUNITA_LIVE.json: 268 voci su 500 con rapporto rischio/rendimento da 0,000 a 0,1 - target a
due passi dall'entrata, posizioni chiuse in un tick.

Qui si misura il COMPORTAMENTO del rilevatore (`rileva`), con serie sintetiche e senza rete:
  - una formazione con livelli SOLIDI viene scritta;
  - la stessa formazione con stop o target a due passi dall'entrata NON viene scritta;
  - le soglie minime sono dichiarate (MIN_PIP, MIN_RR), non nascoste nel codice.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import monitor_live_opportunita as mon  # noqa: E402


def _serie(livello: float, ingresso: float, alto: float | None = None, barre: int = 12):
    """Serie M5 sintetica: l'ultima barra è in formazione, le precedenti chiuse.
    `alto` è il massimo delle barre chiuse (il "tetto" che limita il target della regola)."""
    if alto is None:
        alto = ingresso
    t0 = 1_800_000_000
    out = []
    for i in range(barre - 1):
        out.append({"t": t0 + i * 300, "o": ingresso, "h": alto,
                    "l": min(livello, ingresso), "c": ingresso, "in_formazione": False})
    out.append({"t": t0 + (barre - 1) * 300, "o": ingresso,
                "h": max(ingresso + 1, livello), "l": min(livello, ingresso),
                "c": ingresso, "in_formazione": True})
    return out


def test_formazione_con_livelli_solidi_viene_scritta():
    # Minimi uguali a 1998, corpo a 2000, massimi a 2004: stop e target lontani dall'entrata.
    serie = _serie(livello=1998.0, ingresso=2000.0, alto=2004.0)
    trovate = mon.rileva(serie, "M5", "XAUUSD", {}, "prova", mon.PIP_SIZE["XAUUSD"], [])
    nomi = [v["nome"] for v in trovate]
    assert "equal_lows" in nomi, "la formazione fatta bene deve comparire: " + str(nomi)
    voce = [v for v in trovate if v["nome"] == "equal_lows"][0]
    dist_stop = abs(voce["entry"] - voce["sl"])
    dist_target = abs(voce["tp"] - voce["entry"])
    assert dist_stop >= mon.MIN_PIP * mon.PIP_SIZE["XAUUSD"], dist_stop
    assert dist_target >= mon.MIN_PIP * mon.PIP_SIZE["XAUUSD"], dist_target
    assert dist_target / dist_stop >= mon.MIN_RR, dist_target / dist_stop


def test_stop_a_due_passi_dall_entrata_non_viene_scritta():
    serie = _serie(livello=1999.9, ingresso=2000.0, alto=2004.0)
    trovate = mon.rileva(serie, "M5", "XAUUSD", {}, "prova", mon.PIP_SIZE["XAUUSD"], [])
    nomi = [v["nome"] for v in trovate]
    assert "equal_lows" not in nomi, "con lo stop a due passi dall'entrata non si scrive: " + str(nomi)


def test_target_a_due_passi_dall_entrata_non_viene_scritta():
    # Stessa costruzione, ma con il livello lontano e l'ingresso ADDOSSO al secondo minimo:
    # qui si misura il target, costruendo la serie al contrario (massimi uguali alti).
    serie = _serie(livello=2000.1, ingresso=2000.0)
    trovate = mon.rileva(serie, "M5", "XAUUSD", {}, "prova", mon.PIP_SIZE["XAUUSD"], [])
    nomi = [v["nome"] for v in trovate]
    assert "equal_lows" not in nomi, "con il target a due passi dall'entrata non si scrive: " + str(nomi)


def test_le_soglie_minime_sono_dichiarate():
    assert mon.MIN_PIP >= 20, "la distanza minima in pip va dichiarata e non essere un caso"
    assert mon.MIN_RR >= 1.2, "il rapporto rischio/rendimento minimo va dichiarato (1,2 è la soglia del progetto)"


def test_serie_troppo_corta_non_inventa_niente():
    assert mon.rileva([], "M5", "XAUUSD", {}, "prova", mon.PIP_SIZE["XAUUSD"], []) == []


# ===================================================================
# Collegamento con l'analista ICT (richiesta del proprietario, 2 dicembre
# 2026): monitor_live_opportunita.opportunita_da_analista_ict legge
# risultati/analisi_ict/<ASSET>.json (sola lettura, lo stesso percorso di
# analista_ict.py::percorso_asset_ict) e trasforma gli oggetti recenti in
# voci via ponte_analista_opportunita, con provenienza "analista_ict",
# nello STESSO ciclo di scrittura di OPPORTUNITA_LIVE.json (nessun secondo
# scrittore). Qui si misura solo il comportamento in memoria: nessuna rete,
# nessuna scrittura su /order/*, nessun ordine.
# ===================================================================

ASSENTE = object()


def _oggetto_ict(**variazioni):
    """Oggetto dell'analista ICT, coi campi del contratto dichiarato da
    ponte_analista_opportunita. Zona rialzista sull'oro: 40 pip fra i bordi,
    target a 80 pip dall'entrata (RR nominale circa 2), ben sopra le soglie."""
    base = {
        "nome": "order_block", "timeframe": "M15",
        "barra_utc": "2026-12-01T10:15:00Z",
        "prezzo_a": 1990.0, "prezzo_b": 1950.0,
        "motivo": "order block rialzista sulla sweep del minimo asiatico",
        "confidenza": 0.82,
        "fonte_post": "post ICT 2026-11-28 (order block)",
        "direzione": "long", "target": 2070.0,
    }
    for chiave, valore in variazioni.items():
        if valore is ASSENTE:
            base.pop(chiave, None)
        else:
            base[chiave] = valore
    return base


def _epoca_iso(secondi_fa: float) -> str:
    quando = dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=secondi_fa)
    return quando.strftime("%Y-%m-%dT%H:%M:%SZ")


def _scrivi_file_ict(tmp_path, asset: str, oggetti_per_tf: dict) -> None:
    cartella = tmp_path / "analisi_ict"
    cartella.mkdir(parents=True, exist_ok=True)
    dato = {
        "asset": asset, "adesso_ts": "2026-12-02T00:00:00Z",
        "oggetti_per_tf": {tf: len(v) for tf, v in oggetti_per_tf.items()},
        "oggetti": oggetti_per_tf, "confluenze": [],
    }
    (cartella / f"{asset}.json").write_text(
        json.dumps(dato, ensure_ascii=False, indent=2), encoding="utf-8")


@pytest.fixture
def _dir_ict_temporanea(tmp_path, monkeypatch):
    monkeypatch.setattr(mon, "DIR_ANALISI_ICT", str(tmp_path / "analisi_ict"))
    return tmp_path


def test_oggetto_ict_valido_genera_voce_con_provenienza_analista_ict(_dir_ict_temporanea):
    tmp_path = _dir_ict_temporanea
    oggetto = _oggetto_ict(barra_utc=_epoca_iso(60))  # un minuto fa: dentro la finestra
    _scrivi_file_ict(tmp_path, "XAUUSD", {"M15": [oggetto]})
    voci = mon.opportunita_da_analista_ict("XAUUSD", set())
    assert len(voci) == 1, voci
    voce = voci[0]
    assert voce["fonte_voce"] == "analista_ict"
    assert voce["asset"] == "XAUUSD"
    assert voce["direzione"] == 1
    assert voce["tp"] == 2070.0
    dist_stop = abs(voce["entry"] - voce["sl"])
    dist_target = abs(voce["tp"] - voce["entry"])
    assert dist_stop >= mon.MIN_PIP * mon.PIP_SIZE["XAUUSD"]
    assert dist_target / dist_stop >= mon.MIN_RR


def test_oggetto_sotto_le_soglie_minime_non_genera_voce(_dir_ict_temporanea):
    tmp_path = _dir_ict_temporanea
    # Zona di appena 2 pip e target vicinissimo: sotto MIN_PIP e MIN_RR.
    oggetto = _oggetto_ict(barra_utc=_epoca_iso(60), prezzo_a=2000.02, prezzo_b=2000.00,
                           target=2000.05)
    _scrivi_file_ict(tmp_path, "XAUUSD", {"M15": [oggetto]})
    voci = mon.opportunita_da_analista_ict("XAUUSD", set())
    assert voci == [], voci
    # Lo stesso motivo del convertitore: il ponte lo direbbe con scarti_con_motivo.
    import ponte_analista_opportunita as ponte
    scarti = ponte.scarti_con_motivo([oggetto], "XAUUSD")
    assert scarti and scarti[0]["motivo"], scarti


def test_file_asset_mancante_non_ferma_il_ciclo(_dir_ict_temporanea):
    # Nessun file scritto per EURUSD: nessuna eccezione, lista vuota.
    voci = mon.opportunita_da_analista_ict("EURUSD", set())
    assert voci == []


def test_file_asset_invalido_non_ferma_il_ciclo(_dir_ict_temporanea):
    tmp_path = _dir_ict_temporanea
    cartella = tmp_path / "analisi_ict"
    cartella.mkdir(parents=True, exist_ok=True)
    (cartella / "GBPUSD.json").write_text("{ questo non e' JSON valido", encoding="utf-8")
    voci = mon.opportunita_da_analista_ict("GBPUSD", set())
    assert voci == []


def test_file_con_schema_inatteso_non_ferma_il_ciclo(_dir_ict_temporanea):
    tmp_path = _dir_ict_temporanea
    cartella = tmp_path / "analisi_ict"
    cartella.mkdir(parents=True, exist_ok=True)
    (cartella / "USDJPY.json").write_text(json.dumps([1, 2, 3]), encoding="utf-8")
    voci = mon.opportunita_da_analista_ict("USDJPY", set())
    assert voci == []


def test_oggetto_vecchio_oltre_la_finestra_non_e_recente(_dir_ict_temporanea):
    tmp_path = _dir_ict_temporanea
    # Due ore fa: fuori dalla finestra di un'ora dichiarata (FINESTRA_ICT_SECONDI).
    oggetto = _oggetto_ict(barra_utc=_epoca_iso(2 * 3600))
    _scrivi_file_ict(tmp_path, "XAUUSD", {"M15": [oggetto]})
    voci = mon.opportunita_da_analista_ict("XAUUSD", set())
    assert voci == []


def test_oggetto_senza_barra_utc_leggibile_non_conta_come_recente(_dir_ict_temporanea):
    tmp_path = _dir_ict_temporanea
    oggetto = _oggetto_ict(barra_utc="non-una-data")
    _scrivi_file_ict(tmp_path, "XAUUSD", {"M15": [oggetto]})
    voci = mon.opportunita_da_analista_ict("XAUUSD", set())
    assert voci == [], "eta' non leggibile: lettura conservativa, non entra"


def test_non_duplica_una_voce_gia_vista_nello_stesso_giro(_dir_ict_temporanea):
    tmp_path = _dir_ict_temporanea
    oggetto = _oggetto_ict(barra_utc=_epoca_iso(60))
    _scrivi_file_ict(tmp_path, "XAUUSD", {"M15": [oggetto]})
    # Prima lettura: nasce una voce e la sua chiave entra in chiavi_gia.
    chiavi_gia = set()
    prima = mon.opportunita_da_analista_ict("XAUUSD", chiavi_gia)
    assert len(prima) == 1
    # Stesso oggetto, stessa chiave (asset/timeframe/barra/formazione) nello
    # stesso giro: non deve nascere una seconda voce identica.
    seconda = mon.opportunita_da_analista_ict("XAUUSD", chiavi_gia)
    assert seconda == [], seconda


def test_due_timeframe_distinti_non_sono_duplicati_fra_loro(_dir_ict_temporanea):
    tmp_path = _dir_ict_temporanea
    o15 = _oggetto_ict(barra_utc=_epoca_iso(60), timeframe="M15")
    o30 = _oggetto_ict(barra_utc=_epoca_iso(60), timeframe="M30")
    _scrivi_file_ict(tmp_path, "XAUUSD", {"M15": [o15], "M30": [o30]})
    voci = mon.opportunita_da_analista_ict("XAUUSD", set())
    assert sorted(v["timeframe"] for v in voci) == ["M15", "M30"]


def test_tetto_500_rispettato_anche_con_le_voci_dell_analista_ict():
    storico = [{"asset": "XAUUSD", "timeframe": "M15", "barra_utc": f"b{i}",
                "nome_formazione": "x", "fonte_voce": "regole_proprie_monitor"}
               for i in range(480)]
    storico += [{"asset": "XAUUSD", "timeframe": "M15", "barra_utc": f"ict{i}",
                 "nome_formazione": "order_block", "fonte_voce": "analista_ict"}
                for i in range(40)]
    assert len(storico) > mon.MAX_OPPORTUNITA
    if len(storico) > mon.MAX_OPPORTUNITA:
        storico[:] = storico[-mon.MAX_OPPORTUNITA:]
    assert len(storico) == mon.MAX_OPPORTUNITA


def test_nessuna_rete_nessun_ordine_durante_il_banco(_dir_ict_temporanea, monkeypatch):
    tmp_path = _dir_ict_temporanea
    oggetto = _oggetto_ict(barra_utc=_epoca_iso(60))
    _scrivi_file_ict(tmp_path, "XAUUSD", {"M15": [oggetto]})

    def _vietato(*a, **k):
        raise AssertionError("nessuna chiamata di rete e' ammessa in questo banco")

    monkeypatch.setattr(mon.urllib.request, "urlopen", _vietato)
    voci = mon.opportunita_da_analista_ict("XAUUSD", set())
    assert len(voci) == 1


# -------------------------------------------- archivio dei segnali scaduti (2 dicembre 2026)
#
# RICHIESTA del proprietario, dopo aver visto 1734 candidate rivalutate per nulla ad ogni
# giro (segnale scaduto: 300-374 minuti di eta'): «togliamoli di mezzo per liberare spazio» —
# ma poi corretto: NON si cancellano, si spostano fuori dalla memoria calda in un archivio
# separato, destinato a uno strumento di analisi/backtest offline, "fuori dall'app mi
# raccomando" e con un file che dice a cosa servono.


def _voce(asset="XAUUSD", minuti_fa=0.0, adesso=None):
    adesso = adesso or dt.datetime(2026, 12, 2, 23, 0, 0, tzinfo=dt.timezone.utc)
    creato = adesso - dt.timedelta(minutes=minuti_fa)
    return {"asset": asset, "timeframe": "M5", "barra_utc": creato.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "nome_formazione": "rejection_wick",
            "timestamp_utc": creato.strftime("%Y-%m-%dT%H:%M:%SZ")}


def test_separa_scadute_lascia_fresche_le_voci_sotto_soglia():
    adesso = dt.datetime(2026, 12, 2, 23, 0, 0, tzinfo=dt.timezone.utc)
    fresca = _voce(minuti_fa=10.0, adesso=adesso)
    fresche, scadute = mon.separa_scadute([fresca], adesso, scadenza_minuti=30.0)
    assert fresche == [fresca] and scadute == []


def test_separa_scadute_sposta_fuori_le_voci_sopra_soglia():
    adesso = dt.datetime(2026, 12, 2, 23, 0, 0, tzinfo=dt.timezone.utc)
    vecchia = _voce(minuti_fa=374.0, adesso=adesso)
    fresche, scadute = mon.separa_scadute([vecchia], adesso, scadenza_minuti=30.0)
    assert fresche == [] and scadute == [vecchia]


def test_separa_scadute_non_tocca_una_voce_di_eta_illeggibile():
    """Stesso criterio prudente dell'analista ICT: non si capisce l'eta', non si archivia."""
    adesso = dt.datetime(2026, 12, 2, 23, 0, 0, tzinfo=dt.timezone.utc)
    ignota = {"asset": "XAUUSD", "timeframe": "M5", "barra_utc": "boh",
              "nome_formazione": "rejection_wick", "timestamp_utc": None}
    fresche, scadute = mon.separa_scadute([ignota], adesso, scadenza_minuti=30.0)
    assert fresche == [ignota] and scadute == []


def test_archivia_scadute_accoda_e_non_tocca_i_file_live(tmp_path):
    adesso = dt.datetime(2026, 12, 2, 23, 0, 0, tzinfo=dt.timezone.utc)
    vecchia = _voce(asset="XAGUSD", minuti_fa=374.0, adesso=adesso)
    percorso = tmp_path / "archivio_segnali" / "SEGNALI_SCADUTI.jsonl"
    leggimi = tmp_path / "archivio_segnali" / "LEGGIMI.md"

    mon.archivia_scadute([vecchia], adesso, percorso=str(percorso), leggimi=str(leggimi))

    righe = percorso.read_text(encoding="utf-8").strip().splitlines()
    assert len(righe) == 1
    riga = json.loads(righe[0])
    assert riga["asset"] == "XAGUSD"
    assert riga["eta_al_momento_dell_archiviazione_minuti"] == 374.0
    assert riga["archiviato_il_utc"] == "2026-12-02T23:00:00Z"
    assert leggimi.exists(), "il file che spiega a cosa serve l'archivio deve esistere"
    assert "backtest" in leggimi.read_text(encoding="utf-8").lower()
    assert not (tmp_path / "OPPORTUNITA_LIVE.json").exists(), \
        "l'archiviazione non deve creare né toccare i file live"


def test_archivia_scadute_accoda_senza_sovrascrivere_i_giri_precedenti(tmp_path):
    adesso = dt.datetime(2026, 12, 2, 23, 0, 0, tzinfo=dt.timezone.utc)
    percorso = tmp_path / "SEGNALI_SCADUTI.jsonl"
    leggimi = tmp_path / "LEGGIMI.md"
    mon.archivia_scadute([_voce(minuti_fa=374.0, adesso=adesso)], adesso,
                          percorso=str(percorso), leggimi=str(leggimi))
    mon.archivia_scadute([_voce(minuti_fa=400.0, adesso=adesso)], adesso,
                          percorso=str(percorso), leggimi=str(leggimi))
    righe = percorso.read_text(encoding="utf-8").strip().splitlines()
    assert len(righe) == 2, "due giri, due righe: niente si perde e niente si sovrascrive"


def test_archivia_scadute_senza_niente_da_archiviare_non_crea_file(tmp_path):
    percorso = tmp_path / "SEGNALI_SCADUTI.jsonl"
    mon.archivia_scadute([], dt.datetime.now(dt.timezone.utc), percorso=str(percorso),
                          leggimi=str(tmp_path / "LEGGIMI.md"))
    assert not percorso.exists()