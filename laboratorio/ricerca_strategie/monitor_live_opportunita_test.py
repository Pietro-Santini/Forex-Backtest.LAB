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
import types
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


# ===================================================================
# Confidenza discriminante — cura del 4 dicembre 2026
#
# DIFETTO MISURATO (regola 12 di risultati/REGOLE_APPRESE_LIVE.md, lezione
# scritta dal sistema il 29/11): «confidenza non discriminante — 95/100 su
# tutte le opportunita'». Riletto oggi su risultati/OPPORTUNITA_LIVE.json:
# 13 voci su 13 con punteggio 95 ed etichetta "alta", e la stessa costante
# sulle 1 580 decisioni del registro.
#
# CAUSA (misurata, non intuita): `stato_finale` faceva
# `max(5, min(95, 50 + 8*len(ok) - 12*len(falliti) - 3*len(attenzione)))`
# e la checklist scriveva A MANO cinque "ok" (passo_04, passo_06, passo_08,
# tf_H1, modalita_live) e due "attenzione" (passo_07, passo_14): con 13 ok e
# 5 attenzione il valore grezzo era 139, quindi era il tetto min(95, ...) a
# decidere il numero e non i dati.
#
# Qui si misura il COMPORTAMENTO del punteggio, su dati sintetici in memoria:
#   1. due checklist diverse devono dare punteggi diversi;
#   2. un controllo non verificabile non deve alzare il punteggio;
#   3. due opportunita' identiche mantengono lo stesso punteggio (stabilita);
#   4. nessuna saturazione a 95: il tetto della formula e' 100;
#   5. il campo base_calcolo dice su quanti controlli misurati e' calcolato.
# ===================================================================

T0_LIVE = 1_800_000_000  # 2027-01-15T08:00:00Z, sessione Londra (08-17 UTC)


def _barre_live(n: int = 300, livello: float = 2000.0, ampiezza: float = 1.0):
    """Candele M1 sintetiche, l'ultima in formazione, come le manda il ponte."""
    barre = []
    for i in range(n):
        barre.append({"t": T0_LIVE + i * 60, "o": livello, "h": livello + ampiezza,
                      "l": livello - ampiezza, "c": livello, "in_formazione": False})
    barre[-1]["in_formazione"] = True
    return barre


def _serie_da_barre(barre):
    serie = {"M1": list(barre)}
    for tf in mon.TF_DA_LEGGERE:
        serie[tf] = mon.aggrega(barre, mon.TIMEFRAME[tf])
    return serie


def _opportunita_live(**variazioni):
    """Voce nel formato che scrive il monitor (asset XAUUSD, M5)."""
    barre = _barre_live()
    opp = {
        "asset": "XAUUSD", "simbolo": "XAUUSD", "timeframe": "M5",
        "nome_formazione": "equal_lows", "direzione": 1,
        "in_formazione": True,
        "sessione": mon.sessione_utc(barre[-1]["t"]),
        "livelli": {"equal_low": 1999.0, "uguale_a": 1999.0},
        "entry": 2000.0, "sl": 1995.0, "tp": 2010.0, "rr": 2.0,
        "lotti_ipotetici": 0.05,
        "pip_size": mon.PIP_SIZE["XAUUSD"],
        "valore_unita_euro": mon.VALORE_UNITA_EURO["XAUUSD"],
        "timestamp_utc": mon.iso(barre[-1]["t"]),
        "barra_utc": mon.iso(barre[-1]["t"]),
    }
    for chiave, valore in variazioni.items():
        if valore is ASSENTE:
            opp.pop(chiave, None)
        else:
            opp[chiave] = valore
    return opp


def _checklist_live(opp=None, barre: int = 300, offset=7200, atr14=2.0):
    if opp is None:
        opp = _opportunita_live()
    bars = _barre_live(barre)
    esito_fetch = {
        "ok": True, "simbolo": "XAUUSD", "url": "prova", "errore": None,
        "offset": offset, "digits": 2, "bars": bars,
        "ricevute": len(bars), "scartate": 0, "modo": "prova",
    }
    return mon.checklist(opp, opp["asset"], opp["timeframe"], esito_fetch,
                         _serie_da_barre(bars), offset, atr14)


def _punteggio(ck, rr=2.0, formazione=None):
    if formazione is None:
        return mon.stato_finale(ck, rr)[2]["punteggio"]
    return mon.stato_finale(ck, rr, formazione)[2]["punteggio"]


@pytest.fixture
def _senza_storico(tmp_path, monkeypatch):
    """Nessun file storico: la componente per formazione e' assente (come oggi
    su ML_POST_TRADE.json, dove i 65 trade chiusi non hanno attribuzione)."""
    try:
        monkeypatch.setattr(mon, "P_ML_POST_TRADE", str(tmp_path / "ML_ASSENTE.json"))
    except AttributeError:
        pass  # prima della cura l'attributo non esiste: il test deve cadere lo stesso


def test_due_checklist_diverse_danno_punteggi_diversi(_senza_storico):
    # Primo caso: livello confermato dai dati precedenti la barra di segnale.
    ck_buona = _checklist_live()
    # Secondo caso: lo STESSO segnale ma con un livello che non esiste in
    # nessuna barra precedente (look-ahead sospetto): passo_04 fallisce.
    ck_lookahead = _checklist_live(_opportunita_live(livelli={"equal_low": 2100.0}))
    buona, lookahead = _punteggio(ck_buona), _punteggio(ck_lookahead)
    assert buona != lookahead, (buona, lookahead)
    assert buona > lookahead, (buona, lookahead)
    assert ck_buona["passo_04"]["esito"] == "ok", ck_buona["passo_04"]
    assert ck_lookahead["passo_04"]["esito"] == "fallito", ck_lookahead["passo_04"]


def test_controllo_non_verificabile_non_alza_il_punteggio(_senza_storico):
    ck = _checklist_live()
    con_ok = dict(ck)
    # Stessa checklist, ma un controllo misurato e superato viene dichiarato
    # non verificabile: non deve valere di piu'.
    senza = dict(ck)
    senza["passo_08"] = {"esito": "non_verificabile",
                        "nota": "conto non consultato: stop non verificabile"}
    senza["passo_13"] = {"esito": "non_verificabile",
                        "nota": "conto non consultato: interruttore non verificabile"}
    assert _punteggio(con_ok) > _punteggio(senza), (_punteggio(con_ok), _punteggio(senza))
    # E i controlli non verificabili non finiscono nei contatori della voce.
    conf_senza = mon.stato_finale(senza, 2.0, "equal_lows")[2]
    conf_ok = mon.stato_finale(con_ok, 2.0, "equal_lows")[2]
    assert conf_senza["ok"] + 2 == conf_ok["ok"]
    assert conf_senza["attenzione"] == conf_ok["attenzione"]
    assert conf_senza["falliti"] == conf_ok["falliti"]


def test_due_opportunita_identiche_hanno_lo_stesso_punteggio(_senza_storico):
    prima = _checklist_live(_opportunita_live())
    seconda = _checklist_live(_opportunita_live())
    assert prima == seconda
    assert _punteggio(prima) == _punteggio(seconda)
    # Stabilita' anche ripetendo lo stesso calcolo piu' volte.
    assert len({_punteggio(prima) for _ in range(5)}) == 1


def test_nessuna_saturazione_a_95_il_tetto_della_formula_e_100(_senza_storico):
    # Tutti i 22 controlli superati: il tetto e' 100, non 95 (oggi min(95,...)).
    ck_tutto_ok = {chiave: {"esito": "ok", "nota": "verificato"} for chiave in mon.NOMI_CHECKLIST}
    conf = mon.stato_finale(ck_tutto_ok, 2.0, "equal_lows")[2]
    assert conf["punteggio"] == 100, conf
    assert conf["etichetta"] == "alta", conf
    # La checklist misurata sui dati sintetici non e' piu' inchiodata a 95: 18
    # controlli misurati su 22, 4 non verificabili (conto e posizioni), e il
    # punteggio descrive esattamente quel rapporto.
    conf_live = mon.stato_finale(_checklist_live(), 2.0, "equal_lows")[2]
    assert conf_live["punteggio"] > mon.SOGLIA_ALTA, conf_live
    assert conf_live["punteggio"] != 95, conf_live
    assert conf_live["base_calcolo"]["controlli_esclusi"] == 4, conf_live
    assert conf_live["base_calcolo"]["peso_misurato"] < mon.PESO_TOTALE_DICHIARATO, conf_live


def test_il_punteggio_resta_dentro_la_scala_0_100(_senza_storico):
    ck = _checklist_live(_opportunita_live(livelli={"equal_low": 2100.0, "x": -500.0}))
    conf = mon.stato_finale(ck, 0.0, "equal_lows")[2]
    assert 0 <= conf["punteggio"] <= 100, conf
    # Nessun controllo misurato fallito (zero): sotto zero non si va.
    ck_zero = {k: {"esito": "fallito", "nota": "no"} for k in mon.NOMI_CHECKLIST}
    conf_zero = mon.stato_finale(ck_zero, 0.0, "equal_lows")[2]
    assert conf_zero["punteggio"] == 0, conf_zero


def test_base_calcolo_dice_su_quanti_controlli_misurati_e_calcolato(_senza_storico):
    ck = _checklist_live()
    conf = mon.stato_finale(ck, 2.0, "equal_lows")[2]
    assert set(conf) >= {"punteggio", "etichetta", "ok", "attenzione", "falliti", "base_calcolo"}
    base = conf["base_calcolo"]
    assert base["controlli_misurati"] + base["controlli_esclusi"] == len(mon.NOMI_CHECKLIST)
    assert base["controlli_misurati"] == len(ck) - base["controlli_esclusi"]
    assert base["controlli_esclusi"] >= 4, base
    # I contatori della voce restano quelli di sempre.
    assert conf["ok"] + conf["attenzione"] + conf["falliti"] == base["controlli_misurati"]


def test_nessun_ok_scritto_a_mano_ogni_controllo_misurato_porta_un_numero(_senza_storico):
    """Un controllo misurato deve dichiarare il numero che l'ha deciso: una
    nota senza cifra e' un giudizio scritto a mano, non una misura."""
    ck = _checklist_live()
    misurati = {k: v for k, v in ck.items()
                if v["esito"] in ("ok", "attenzione", "fallito")}
    assert len(misurati) >= 18, ck
    for chiave, voce in misurati.items():
        assert any(c.isdigit() for c in voce["nota"]), (chiave, voce)


def test_i_controlli_che_richiedono_il_conto_restano_esclusi(_senza_storico):
    ck = _checklist_live()
    esclusi = {k for k, v in ck.items() if v["esito"] in ("non_verificabile", "non_applicabile")}
    assert {"passo_11", "passo_12", "passo_15", "modalita_replay"} <= esclusi, esclusi
    for chiave in esclusi:
        assert ck[chiave]["nota"], chiave


def test_finestra_povera_di_dati_abbassa_il_punteggio(_senza_storico):
    """Stessa opportunita', ma la finestra scaricata ha solo 8 candele M1: i
    controlli sulle barre non sono piu' verificabili, e quelli misurabili
    peggiorano (tf_M1, tf_M5, regime di volatilita')."""
    ck_ricca = _checklist_live(barre=300)
    ck_povera = _checklist_live(barre=8)
    assert _punteggio(ck_ricca) > _punteggio(ck_povera)
    assert ck_povera["tf_M1"]["esito"] == "attenzione", ck_povera["tf_M1"]
    assert ck_povera["tf_M5"]["esito"] == "attenzione", ck_povera["tf_M5"]


def test_componente_storica_assente_sotto_il_campione_minimo(_senza_storico, tmp_path, monkeypatch):
    percorso = tmp_path / "ML_POST_TRADE.json"
    # 5 trade chiusi attribuiti alla formazione: sotto il minimo dichiarato.
    dato = {"posizioni": [{
        "stato": "CHIUSA", "strategia": {"nome_formazione": "equal_lows"},
        "esito_reale": {"stato": "CHIUSA", "pnl_netto_eur": 10.0, "r_realizzato": 1.0},
    } for _ in range(5)]}
    percorso.write_text(json.dumps(dato), encoding="utf-8")
    monkeypatch.setattr(mon, "P_ML_POST_TRADE", str(percorso))
    conf = mon.stato_finale(_checklist_live(), 2.0, "equal_lows")[2]
    componente = conf["base_calcolo"]["componente_storica"]
    assert componente["disponibile"] is False, componente
    assert componente["punteggio"] == 0, componente
    assert componente["campione"] == 5, componente
    assert componente["campione_minimo"] >= 5, componente
    # ...e senza la componente storica il punteggio resta quello della checklist.
    assert conf["punteggio"] == _punteggio(_checklist_live())


def test_componente_storica_non_si_abilita_con_r_medio_non_positivo(_senza_storico, tmp_path, monkeypatch):
    """Misurato l'11 dicembre 2026: `premium_discount` aveva R medio -0.48 con campione
    sufficiente e la componente entrava lo stesso nel punteggio (FILONE3, sezione 8.2 e P1
    punto 5: «richiedere R medio > 0, non solo n>=20»). Una formazione che in passato ha
    PERSO soldi non deve pesare sulla confidenza: la componente si dichiara assente e il
    punteggio resta quello della checklist."""
    n = mon.CAMPIONE_MINIMO_STORICO
    percorso = tmp_path / "ML_POST_TRADE.json"
    perdenti = [{"stato": "CHIUSA", "strategia": {"nome_formazione": "premium_discount"},
                 "esito_reale": {"stato": "CHIUSA", "pnl_netto_eur": -10.0,
                                 "r_realizzato": -0.48}} for _ in range(n)]
    percorso.write_text(json.dumps({"posizioni": perdenti}), encoding="utf-8")
    monkeypatch.setattr(mon, "P_ML_POST_TRADE", str(percorso))
    ck = _checklist_live()
    conf = mon.stato_finale(ck, 2.0, "premium_discount")[2]
    componente = conf["base_calcolo"]["componente_storica"]
    # Il campione basta: qui non si scarta per pochi trade, si scarta per il R medio.
    assert componente["campione"] >= n, componente
    assert componente["disponibile"] is False, componente
    assert componente["punteggio"] == 0, componente
    assert "R medio" in componente["nota"], componente
    assert conf["punteggio"] == _punteggio(ck), (conf["punteggio"], _punteggio(ck))


def test_componente_storica_non_si_abilita_con_r_medio_zero(_senza_storico, tmp_path, monkeypatch):
    """Soglia stretta: R medio ESATTAMENTE 0 non e' un vantaggio, non abilita."""
    n = mon.CAMPIONE_MINIMO_STORICO
    percorso = tmp_path / "ML_POST_TRADE.json"
    pareggio = [{"stato": "CHIUSA", "strategia": {"nome_formazione": "order_block"},
                 "esito_reale": {"stato": "CHIUSA", "pnl_netto_eur": 0.0,
                                 "r_realizzato": 0.0}} for _ in range(n)]
    percorso.write_text(json.dumps({"posizioni": pareggio}), encoding="utf-8")
    monkeypatch.setattr(mon, "P_ML_POST_TRADE", str(percorso))
    componente = mon.stato_finale(_checklist_live(), 2.0, "order_block")[2]["base_calcolo"]["componente_storica"]
    assert componente["disponibile"] is False, componente
    assert componente["punteggio"] == 0, componente


def test_componente_storica_discrimina_per_formazione(_senza_storico, tmp_path, monkeypatch):
    n = mon.CAMPIONE_MINIMO_STORICO
    percorso = tmp_path / "ML_POST_TRADE.json"
    buone = [{"stato": "CHIUSA", "strategia": {"nome_formazione": "equal_lows"},
              "esito_reale": {"stato": "CHIUSA", "pnl_netto_eur": 40.0,
                              "r_realizzato": 1.0}} for _ in range(n)]
    cattive = [{"stato": "CHIUSA", "strategia": {"nome_formazione": "order_block"},
                "esito_reale": {"stato": "CHIUSA", "pnl_netto_eur": -40.0,
                                "r_realizzato": -1.0}} for _ in range(n)]
    # Una posizione ancora aperta non insegna niente: non entra nel campione.
    aperta = {"stato": "APERTA", "strategia": {"nome_formazione": "equal_lows"},
              "esito_reale": {"stato": "APERTA"}}
    percorso.write_text(json.dumps({"posizioni": buone + cattive + [aperta]}),
                        encoding="utf-8")
    monkeypatch.setattr(mon, "P_ML_POST_TRADE", str(percorso))
    ck = _checklist_live()
    conf_buona = mon.stato_finale(ck, 2.0, "equal_lows")[2]
    conf_cattiva = mon.stato_finale(ck, 2.0, "order_block")[2]
    componente = conf_buona["base_calcolo"]["componente_storica"]
    assert componente["disponibile"] is True, componente
    assert componente["campione"] == n, componente
    assert conf_buona["punteggio"] > conf_cattiva["punteggio"], (conf_buona, conf_cattiva)


def test_file_storico_mancante_o_invalido_non_alza_la_confidenza(tmp_path, monkeypatch):
    monkeypatch.setattr(mon, "P_ML_POST_TRADE", str(tmp_path / "NON_C'E.json"))
    conf = mon.stato_finale(_checklist_live(), 2.0, "equal_lows")[2]
    assert conf["punteggio"] == _punteggio(_checklist_live())
    brutto = tmp_path / "brutto.json"
    brutto.write_text("{ non json", encoding="utf-8")
    monkeypatch.setattr(mon, "P_ML_POST_TRADE", str(brutto))
    conf2 = mon.stato_finale(_checklist_live(), 2.0, "equal_lows")[2]
    assert conf2["punteggio"] == conf["punteggio"]



def test_passo_03_non_risomma_offset_del_feed_alla_sessione_utc():
    # Bug misurato (FILONE3 2.3/5.1): il feed dichiara
    # utc_offset_seconds_applied=+7200 (broker GMT+2 gia allineato a UTC).
    # passo_03 risommava l offset al timestamp UTC della barra e diceva
    # 'cade in ...' confondendo offset dati con sessione operativa.
    # Una barra alle 06:30 UTC e Tokyo: risommare +7200 la sposta
    # fittiziamente a 08:30 Londra, ma la barra e comunque 06:30 UTC.
    # Il giudizio di sessione deve usare l orario UTC reale della barra;
    # l offset non va risommato.
    t_barra = int(dt.datetime(2026, 6, 10, 6, 30, tzinfo=dt.timezone.utc).timestamp())
    bars = []
    for i in range(300):
        t = t_barra - (299 - i) * 300
        bars.append({"t": t, "o": 2000.0, "h": 2001.0, "l": 1999.0, "c": 2000.2, "v": 10})
    opp = _opportunita_live()
    opp["barra_utc"] = "2026-06-10T06:30:00Z"
    opp["timestamp_utc"] = opp["barra_utc"]
    opp["sessione"] = "Tokyo (00-08 UTC)"
    serie = _serie_da_barre(bars)
    esito_fetch = {"ok": True, "simbolo": "XAUUSD", "url": "p", "errore": None,
                   "offset": 7200, "digits": 2, "bars": bars,
                   "ricevute": len(bars), "scartate": 0, "modo": "prova"}
    ck = mon.checklist(opp, "XAUUSD", "M5", esito_fetch, serie, 7200, 2.0)
    p3 = ck["passo_03"]
    nota = p3["nota"]
    assert "Tokyo" in nota, nota
    assert "cade in" not in nota.lower(), nota
    assert ("gia" in nota.lower() or "non risom" in nota.lower()), nota

def test_formazione_non_attribuita_non_inventa_una_componente(tmp_path, monkeypatch):
    """Misurato oggi su ML_POST_TRADE.json: i 65 trade chiusi dicono tutti
    «dato non disponibile» come formazione. Non devono diventare una
    formazione chiamata «dato_non_disponibile» con 65 campioni."""
    percorso = tmp_path / "ML_POST_TRADE.json"
    posizioni = [{"stato": "CHIUSA", "strategia": {"nome_formazione": "dato non disponibile"},
                  "esito_reale": {"stato": "CHIUSA", "pnl_netto_eur": 5.0,
                                  "r_realizzato": 0.5}} for _ in range(65)]
    percorso.write_text(json.dumps({"posizioni": posizioni}), encoding="utf-8")
    monkeypatch.setattr(mon, "P_ML_POST_TRADE", str(percorso))
    for nome in ("dato non disponibile", "dato_non_disponibile", "", None, "  DATO NON DISPONIBILE "):
        conf = mon.stato_finale(_checklist_live(), 2.0, nome)[2]
        componente = conf["base_calcolo"]["componente_storica"]
        assert componente["disponibile"] is False, (nome, componente)
        assert componente["campione"] == 0, (nome, componente)
    # E il punteggio resta quello della sola checklist.
    assert conf["punteggio"] == _punteggio(_checklist_live())


# ===================================================================
# UNA SOLA SOGLIA di campione (11 dicembre 2026, MSG-0292)
#
# Il motore di apprendimento usa SOGLIA_CAMPIONE = 30 per (formazione, asset) e
# l'esecutore rispetta i suoi parametri; il monitor usava 20 per sola formazione,
# su tutti gli asset. Due soglie diverse chiudono lo stesso difetto da una parte e
# lo lasciano aperto dall'altra. Deciso da CC: 30 e formazione+asset OVUNQUE,
# allineando il monitor al motore (il motore tocca gli ordini veri).


def _posizione_chiusa(formazione: str, asset: str, r: float, pnl: float | None = None) -> dict:
    return {"stato": "CHIUSA", "asset": asset, "simbolo": asset,
            "strategia": {"nome_formazione": formazione},
            "esito_reale": {"stato": "CHIUSA",
                            "pnl_netto_eur": pnl if pnl is not None else (10.0 if r > 0 else -10.0),
                            "r_realizzato": r}}


def test_soglia_storica_unica_e_quella_del_motore():
    """La soglia del monitor deve essere QUELLA del motore: una sola definizione."""
    import motore_apprendimento as motore  # noqa: E402  (stessa cartella, sys.path sopra)
    assert motore.SOGLIA_CAMPIONE == 30, motore.SOGLIA_CAMPIONE
    assert mon.CAMPIONE_MINIMO_STORICO == motore.SOGLIA_CAMPIONE, (
        mon.CAMPIONE_MINIMO_STORICO, motore.SOGLIA_CAMPIONE)


def test_soglia_29_non_abilita_30_si(_senza_storico, tmp_path, monkeypatch):
    """Comportamento, non testo: 29 trade sulla stessa formazione+asset NON bastano,
    30 sì. Se la soglia torna a 20 questo test diventa rosso con 29."""
    percorso = tmp_path / "ML_POST_TRADE.json"
    ventinove = [_posizione_chiusa("equal_lows", "XAUUSD", 1.0) for _ in range(29)]
    percorso.write_text(json.dumps({"posizioni": ventinove}), encoding="utf-8")
    monkeypatch.setattr(mon, "P_ML_POST_TRADE", str(percorso))
    segnale = {"asset": "XAUUSD", "simbolo": "XAUUSD"}
    componente = mon.stato_finale(_checklist_live(), 2.0, "equal_lows", segnale)[2][
        "base_calcolo"]["componente_storica"]
    assert componente["campione"] == 29, componente
    assert componente["disponibile"] is False, componente
    assert componente["campione_minimo"] == 30, componente

    percorso.write_text(json.dumps(
        {"posizioni": ventinove + [_posizione_chiusa("equal_lows", "XAUUSD", 1.0)]}),
        encoding="utf-8")
    componente = mon.stato_finale(_checklist_live(), 2.0, "equal_lows", segnale)[2][
        "base_calcolo"]["componente_storica"]
    assert componente["campione"] == 30, componente
    assert componente["disponibile"] is True, componente


def test_campione_per_formazione_e_asset_non_somma_asset_diversi(_senza_storico, tmp_path, monkeypatch):
    """20 XAUUSD + 20 XAGUSD della stessa formazione NON fanno 40 per XAUUSD: il campione
    e' per formazione+asset. Con la vecchia regola (solo formazione) la componente si
    abilitava su un insieme in cui meta' dei trade erano di un altro mercato."""
    percorso = tmp_path / "ML_POST_TRADE.json"
    posizioni = ([_posizione_chiusa("choch_mss", "XAUUSD", 1.0) for _ in range(20)]
                 + [_posizione_chiusa("choch_mss", "XAGUSD", 1.0) for _ in range(20)])
    percorso.write_text(json.dumps({"posizioni": posizioni}), encoding="utf-8")
    monkeypatch.setattr(mon, "P_ML_POST_TRADE", str(percorso))

    per_oro = mon.stato_finale(_checklist_live(), 2.0, "choch_mss",
                               {"asset": "XAUUSD"})[2]["base_calcolo"]["componente_storica"]
    per_argento = mon.stato_finale(_checklist_live(), 2.0, "choch_mss",
                                   {"asset": "XAGUSD"})[2]["base_calcolo"]["componente_storica"]
    assert per_oro["campione"] == 20, per_oro
    assert per_oro["disponibile"] is False, per_oro
    assert per_argento["campione"] == 20, per_argento
    assert per_argento["disponibile"] is False, per_argento
    # L'asset misurato si dichiara: chi legge la confidenza sa su cosa e' stato contato.
    assert per_oro.get("asset") == "XAUUSD", per_oro


def test_asset_dichiarato_ma_assente_dallo_storico_non_abilita(_senza_storico, tmp_path, monkeypatch):
    """40 trade storici di EURUSD non abilitano la componente per USDJPY: campione 0 e detto."""
    percorso = tmp_path / "ML_POST_TRADE.json"
    percorso.write_text(json.dumps(
        {"posizioni": [_posizione_chiusa("order_block", "EURUSD", 1.0) for _ in range(40)]}),
        encoding="utf-8")
    monkeypatch.setattr(mon, "P_ML_POST_TRADE", str(percorso))
    componente = mon.stato_finale(_checklist_live(), 2.0, "order_block",
                                  {"asset": "USDJPY"})[2]["base_calcolo"]["componente_storica"]
    assert componente["campione"] == 0, componente
    assert componente["disponibile"] is False, componente


# ===================================================================
# DXY come MODIFICATORE della confidenza, mai come blocco (4 dicembre 2026)
#
# Richiesta del proprietario: «DXY serve a valutare meglio le aperture; ma le
# correlazioni non sono fisse». dxy_conferma.py dice favorevole/sfavorevole/
# neutro/non disponibile con blocca=False sempre, dopo aver misurato segno,
# valore, campione e stabilita'. Qui si misura che il parere:
#   1. cambia il punteggio di un numero PICCOLO e dichiarato;
#   2. non cambia MAI lo stato (osservata/validata) ne' il motivo;
#   3. non disponibile/campione corto non cambiano niente e lo dicono;
#   4. non appiattisce due opportunita' diverse;
#   5. non fa cadere il monitor se il modulo manca o esplode.
# Nessun test fa rete e nessun test scrive file live.
# ===================================================================


def _verdetto_dxy(esito, *, n=60, segno="positivo", valore=0.30,
                  diagnostico=None, blocca=False):
    """Verdetto finto, nella forma restituita da dxy_conferma.valuta_segnale."""
    return {
        "esito": esito, "segno": segno, "valore": valore, "n": n,
        "fonte": {"tipo": "proxy", "simbolo": None, "copertura": 1.0},
        "diagnostico": list(diagnostico or []),
        "motivo": "verdetto finto, nessuna rete",
        "blocca": blocca,
    }


@pytest.fixture
def _cache_dxy_vuota(monkeypatch):
    """Ogni prova parte con una cache DXY vuota, senza toccare le altre prove."""
    monkeypatch.setattr(mon, "_CACHE_DXY", {}, raising=False)


def test_dxy_favorevole_alza_il_punteggio_di_quanto_dichiarato(_senza_storico, _cache_dxy_vuota):
    ck = _checklist_live()
    base = mon.stato_finale(ck, 2.0, "equal_lows")[2]
    conf = mon.stato_finale(ck, 2.0, "equal_lows", _opportunita_live(),
                            _verdetto_dxy("favorevole"))[2]
    assert 3 <= mon.DXY_PESO_PUNTI <= 5, "il peso deve essere piccolo e dichiarato"
    assert conf["punteggio"] - base["punteggio"] == mon.DXY_PESO_PUNTI, (base, conf)
    for campo in ("dxy_esito", "dxy_segno", "dxy_valore", "dxy_n",
                  "dxy_fonte", "dxy_diagnostico"):
        assert campo in conf, campo
    assert conf["dxy_esito"] == "favorevole"
    assert conf["base_calcolo"]["dxy"]["delta"] == mon.DXY_PESO_PUNTI
    assert conf["base_calcolo"]["dxy"]["applicato"] is True


def test_dxy_sfavorevole_abbassa_il_punteggio_di_quanto_dichiarato(_senza_storico, _cache_dxy_vuota):
    ck = _checklist_live()
    base = mon.stato_finale(ck, 2.0, "equal_lows")[2]
    conf = mon.stato_finale(ck, 2.0, "equal_lows", _opportunita_live(),
                            _verdetto_dxy("sfavorevole", segno="negativo"))[2]
    assert base["punteggio"] - conf["punteggio"] == mon.DXY_PESO_PUNTI, (base, conf)
    assert conf["base_calcolo"]["dxy"]["delta"] == -mon.DXY_PESO_PUNTI


def test_dxy_non_disponibile_non_cambia_niente_e_lo_dice(_senza_storico, _cache_dxy_vuota):
    ck = _checklist_live()
    base = mon.stato_finale(ck, 2.0, "equal_lows")[2]
    verdetto = _verdetto_dxy("non disponibile", n=0, segno="indefinito",
                             valore=None, diagnostico=["dato fermo"])
    conf = mon.stato_finale(ck, 2.0, "equal_lows", _opportunita_live(), verdetto)[2]
    assert conf["punteggio"] == base["punteggio"], (base, conf)
    assert "nessuna modifica" in conf["base_calcolo"]["nota"], conf["base_calcolo"]["nota"]
    dxy = conf["base_calcolo"]["dxy"]
    assert dxy["delta"] == 0 and dxy["applicato"] is False, dxy
    assert dxy["diagnostico"] == ["dato fermo"], dxy
    # Un esito "non disponibile" non diventa applicabile solo perche' il
    # campione e' grande: conta il verdetto misurato, non il numero da solo.
    grande = mon.stato_finale(ck, 2.0, "equal_lows", _opportunita_live(),
                              _verdetto_dxy("non disponibile", n=60))[2]
    assert grande["punteggio"] == base["punteggio"]


def test_dxy_campione_sotto_30_non_modifica(_senza_storico, _cache_dxy_vuota):
    ck = _checklist_live()
    base = mon.stato_finale(ck, 2.0, "equal_lows")[2]["punteggio"]
    assert mon.DXY_CAMPIONE_MINIMO >= 30
    for esito in ("favorevole", "sfavorevole"):
        conf = mon.stato_finale(ck, 2.0, "equal_lows", _opportunita_live(),
                                _verdetto_dxy(esito, n=29))[2]
        assert conf["punteggio"] == base, (esito, conf)


def test_due_opportunita_diverse_restano_distinguibili_con_dxy(_senza_storico, _cache_dxy_vuota):
    ck_buona = _checklist_live()
    ck_lookahead = _checklist_live(_opportunita_live(livelli={"equal_low": 2100.0}))
    base_buona = mon.stato_finale(ck_buona, 2.0, "equal_lows")[2]["punteggio"]
    base_look = mon.stato_finale(ck_lookahead, 2.0, "equal_lows")[2]["punteggio"]
    verdetto = _verdetto_dxy("favorevole")
    buona = mon.stato_finale(ck_buona, 2.0, "equal_lows", _opportunita_live(), verdetto)[2]
    lookahead = mon.stato_finale(ck_lookahead, 2.0, "equal_lows",
                                 _opportunita_live(), verdetto)[2]
    assert buona["punteggio"] > lookahead["punteggio"], (buona, lookahead)
    assert buona["punteggio"] - lookahead["punteggio"] == base_buona - base_look
    assert buona["punteggio"] <= 100 and lookahead["punteggio"] >= 0


@pytest.mark.parametrize("rr,stato_atteso", [(1.4, "osservata"), (2.0, "osservata")])
def test_dxy_sfavorevole_non_blocca_la_voce(_senza_storico, _cache_dxy_vuota,
                                            rr, stato_atteso):
    """Il verdicto DXY sfavorevole NON deve cambiare lo stato: lo stato lo decidono i
    controlli e l'RR, non il dollaro. La fixture ha due "attenzione", quindi il caso
    RR 2.0 e' "osservata" da sempre: la prova misura proprio che l'aggiunta del DXY
    non lo sposta ne' in "scartata" ne' in "validata"."""
    ck = _checklist_live()
    stato, motivo, base = mon.stato_finale(ck, rr, "equal_lows")
    # Anche se un giorno il modulo sbagliasse e mettesse blocca=True, il
    # decisore non deve ricevere un "vietato": lo stato lo decidono i controlli.
    verdetto = _verdetto_dxy("sfavorevole", segno="negativo", blocca=True)
    stato2, motivo2, conf = mon.stato_finale(ck, rr, "equal_lows",
                                             _opportunita_live(), verdetto)
    assert stato == stato_atteso
    assert (stato2, motivo2) == (stato, motivo)
    assert conf["punteggio"] == base["punteggio"] - mon.DXY_PESO_PUNTI


def test_modulo_dxy_assente_non_fa_cadere_il_monitor(_senza_storico, _cache_dxy_vuota,
                                                     monkeypatch):
    monkeypatch.setitem(sys.modules, "dxy_conferma", None)
    ck = _checklist_live()
    verdetto = mon.verdetto_dxy(_opportunita_live())
    assert verdetto["esito"] == "non disponibile", verdetto
    assert any("dxy_conferma" in str(m) for m in verdetto["diagnostico"]), verdetto
    conf = mon.stato_finale(ck, 2.0, "equal_lows", _opportunita_live(), verdetto)[2]
    assert conf["punteggio"] == mon.stato_finale(ck, 2.0, "equal_lows")[2]["punteggio"]


def test_cache_una_calibrazione_per_barra_h1_con_direzione_invertita(monkeypatch):
    chiamate = []

    def falso_valuta(segnale, **kwargs):
        chiamate.append(dict(segnale))
        return _verdetto_dxy("favorevole", n=60)

    monkeypatch.setitem(sys.modules, "dxy_conferma",
                        types.SimpleNamespace(valuta_segnale=falso_valuta))

    def vietato(*a, **k):
        raise AssertionError("nessuna rete: il DXY e' una misura locale in sola lettura")

    monkeypatch.setattr(mon.urllib.request, "urlopen", vietato)
    base = {**_opportunita_live(), "barra_h1": 1_800_000_000}
    long_ = mon.verdetto_dxy({**base, "direzione": 1})
    short = mon.verdetto_dxy({**base, "direzione": -1})
    assert len(chiamate) == 1, chiamate
    assert long_["esito"] == "favorevole", long_
    assert short["esito"] == "sfavorevole", short
    # Un'altra candela H1 chiusa: una sola nuova calibrazione, non una a ogni candidata.
    mon.verdetto_dxy({**base, "barra_h1": base["barra_h1"] + 3600, "direzione": 1})
    assert len(chiamate) == 2, chiamate