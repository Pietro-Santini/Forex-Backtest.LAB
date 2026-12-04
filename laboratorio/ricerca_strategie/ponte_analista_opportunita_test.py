"""Banco del ponte fra l'analista ICT multi-timeframe e le opportunita' live.

Richiesta del proprietario (1 dicembre 2026, obiettivo primario H24, registro
R37/R42/R49): «nelle opportunita' live deve risultare tutto questo oltre a
quello che fa gia'» e «modificare e perfezionare anche il file
OPPORTUNITA_LIVE.json». Questo e' il fronte 3 di 3: la libreria che trasforma
gli oggetti dell'analista (nome, timeframe, barra_utc, prezzo_a, prezzo_b,
motivo, confidenza, fonte_post) in voci nel formato che il generatore
``monitor_live_opportunita.py`` scrive in ``risultati/OPPORTUNITA_LIVE.json``.

Qui si misura il COMPORTAMENTO della funzione pura
``ponte_analista_opportunita.opportunita_da_analisi``, senza rete e senza
scrivere file:
  - oggetti ICT con livelli solidi -> voce scritta con tutti i campi del
    formato esistente (entry/sl/tp/livelli/rr/checklist/...);
  - livelli sotto le soglie minime dichiarate (MIN_PIP=25 pip dell'asset e
    MIN_RR=1,2) -> la voce NON nasce, e il motivo dello scarto lo dice;
  - multi-timeframe -> una voce per timeframe distinto, col timeframe corretto;
  - dato mancante -> «dato non disponibile», mai un prezzo inventato;
  - zero POST, zero ordini, zero connessioni, zero file scritti.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import socket
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))
import monitor_live_opportunita as mon  # noqa: E402
import ponte_analista_opportunita as ponte  # noqa: E402

# ------------------------------------------------------------------- utility'

ASSENTE = object()  # per togliere una chiave dall'oggetto base, non per inventarla


def _oggetto(**variazioni):
    """Un oggetto dell'analista ICT, coi campi dichiarati dal contratto.

    Zona rialzista sull'oro: 1990 (bordo alto) - 1950 (bordo basso) = 40 pip,
    target a 80 pip dall'entrata: RR nominale circa 2.
    """
    base = {
        "nome": "order_block",
        "timeframe": "M15",
        "barra_utc": "2026-12-01T10:15:00Z",
        "prezzo_a": 1990.0,
        "prezzo_b": 1950.0,
        "motivo": "order block rialzista sulla sweep del minimo asiatico",
        "confidenza": 0.82,
        "fonte_post": "post ICT 2026-11-28 (order block)",
        "direzione": "long",
        "target": 2070.0,
    }
    for chiave, valore in variazioni.items():
        if valore is ASSENTE:
            base.pop(chiave, None)
        else:
            base[chiave] = valore
    return base


def _impronta(percorso) -> tuple:
    """Impronta di un file (o la sua assenza): per provare che non e' toccato."""
    percorso = Path(percorso)
    try:
        st = percorso.stat()
    except OSError:
        return ("assente",)
    return ("presente", st.st_size, st.st_mtime_ns)


def _minimo_pip(asset: str) -> float:
    return ponte.MIN_PIP * ponte.PIP_SIZE[asset]


# ------------------------------------------------------------- voce e formato

def test_oggetto_con_livelli_solidi_produce_la_voce_nel_formato_del_monitor():
    voci = ponte.opportunita_da_analisi([_oggetto()], "XAUUSD")
    assert len(voci) == 1, "una zona solida deve produrre una voce: " + str(voci)
    v = voci[0]

    # L'ordine dei campi e' quello del generatore, piu' i tre campi nuovi in coda.
    assert list(v.keys()) == [
        "timestamp_utc", "barra_utc", "asset", "timeframe", "sessione",
        "nome_formazione", "direzione", "in_formazione", "livelli",
        "entry", "sl", "tp", "rr", "rischio_euro_ipotetico", "lotti_ipotetici",
        "valore_unita_euro", "pip_size", "checklist", "stato", "motivo",
        "confidenza", "provenienza", "didascalia_grafico",
        "fonte_post", "motivo_analista", "confidenza_analista",
    ]

    # I campi presi tali e quali dall'analista.
    assert v["asset"] == "XAUUSD"
    assert v["timeframe"] == "M15"
    assert v["barra_utc"] == "2026-12-01T10:15:00Z"
    assert v["nome_formazione"] == "order_block"
    assert v["direzione"] == 1
    assert v["motivo_analista"] == "order block rialzista sulla sweep del minimo asiatico"
    assert v["fonte_post"] == "post ICT 2026-11-28 (order block)"
    assert v["confidenza_analista"] == {"punteggio": 82, "etichetta": "alta"}

    # La sessione viene dalle fasce UTC del progetto (stessa funzione del monitor).
    # Punto 13 (4 dic 2026): formato canonico con minuti e DST-aware.
    assert v["sessione"] == "Londra (08:00-17:00 UTC)"
    assert v["sessione"] == mon.sessione_utc(
        int(dt.datetime(2026, 12, 1, 10, 15, tzinfo=dt.timezone.utc).timestamp()))

    # I prezzi: entrata sul bordo della zona dell'analista, stop sotto il bordo
    # lontano col buffer dichiarato di 3 pip, target solo se l'analista lo da'.
    assert v["entry"] == 1990.0
    assert v["sl"] == 1949.97            # 1950 - 3 pip (BUFFER_PIP dichiarato)
    assert v["tp"] == 2070.0
    assert v["rr"] == 2.0                # 80 pip di target su 40,03 di stop
    assert v["livelli"]["zona_prezzo_a"] == 1990.0
    assert v["livelli"]["zona_prezzo_b"] == 1950.0

    # Il modello economico ipotetico e' quello del monitor (25 EUR, 1,00 = 100 EUR).
    assert v["pip_size"] == ponte.PIP_SIZE["XAUUSD"] == 0.01
    assert v["rischio_euro_ipotetico"] == mon.RISCHIO_EURO_IPOTETICO == 25.0
    assert v["valore_unita_euro"] == 100.0
    assert v["lotti_ipotetici"] == pytest.approx(
        round(mon.RISCHIO_EURO_IPOTETICO / (abs(1990.0 - 1949.97) * 100.0), 6))

    # Checklist col lessico del monitor (22 controlli), stato e confidenza
    # ricalcolati dalle funzioni del generatore: la voce non inventa un lessico.
    assert list(v["checklist"]) == list(mon.NOMI_CHECKLIST)
    assert v["checklist"]["passo_08"]["esito"] == "ok"
    assert v["checklist"]["passo_09"]["nota"].startswith("RR=2.00")
    assert v["stato"] == "osservata"
    assert v["motivo"].startswith("presenti controlli da confermare")
    assert v["confidenza"] == mon.stato_finale(v["checklist"], v["rr"])[2]

    # Nessun dato grezzo dichiarato: chi non l'ha misurato lascia il null onesto.
    assert v["provenienza"]["url"] is None
    assert v["provenienza"]["candele_m1_valide"] is None
    assert v["provenienza"]["dettaglio"] == v["motivo_analista"]

    # La didascalia finisce con la dichiarazione di nessun ordine.
    assert v["didascalia_grafico"].endswith("nessun ordine inviato.")
    assert re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$", v["timestamp_utc"])
    json.dumps(v)  # la voce deve essere serializzabile cosi' com'e'


# ------------------------------------------------------------------- soglie

def test_stop_troppo_vicino_all_entrata_non_produce_voce_e_dice_il_motivo():
    # Zona di 20 pip + buffer di 3 = stop a 23 pip dall'entrata: sotto il minimo.
    oggetto = _oggetto(prezzo_b=1989.80)
    voci = ponte.opportunita_da_analisi([oggetto], "XAUUSD")
    assert voci == [], "con lo stop a due passi dall'entrata la voce non nasce"
    scarti = ponte.scarti_con_motivo([oggetto], "XAUUSD")
    assert len(scarti) == 1
    atteso = f"stop a {1990.0 - 1989.77:.6g} dall'entrata, minimo {_minimo_pip('XAUUSD'):.6g}"
    assert atteso in scarti[0]["motivo"], scarti[0]["motivo"]


def test_rr_sotto_la_soglia_non_produce_voce_e_dice_il_motivo():
    # Stop a 40,03 dall'entrata, target a 0,45: RR nominale 0,01, sotto 1,2.
    oggetto = _oggetto(target=1990.45)
    voci = ponte.opportunita_da_analisi([oggetto], "XAUUSD")
    assert voci == []
    scarti = ponte.scarti_con_motivo([oggetto], "XAUUSD")
    assert len(scarti) == 1
    assert "RR nominale" in scarti[0]["motivo"], scarti[0]["motivo"]
    assert "1.2" in scarti[0]["motivo"], scarti[0]["motivo"]


def test_target_troppo_vicino_non_produce_voce_e_dice_il_motivo():
    # Target a 20 pip dall'entrata: sotto il minimo di 25 pip.
    oggetto = _oggetto(target=1990.20)
    voci = ponte.opportunita_da_analisi([oggetto], "XAUUSD")
    assert voci == []
    scarti = ponte.scarti_con_motivo([oggetto], "XAUUSD")
    assert len(scarti) == 1
    atteso = (f"target a {1990.20 - 1990.0:.6g} dall'entrata, "
              f"minimo {_minimo_pip('XAUUSD'):.6g}")
    assert atteso in scarti[0]["motivo"], scarti[0]["motivo"]


def test_le_soglie_sono_quelle_del_generatore_non_una_copia_che_puo_divergere():
    assert ponte.MIN_PIP == mon.MIN_PIP == 25
    assert ponte.MIN_RR == mon.MIN_RR == 1.2
    assert ponte.PIP_SIZE == mon.PIP_SIZE
    assert ponte.VALORE_UNITA_EURO == mon.VALORE_UNITA_EURO


# ------------------------------------------------------------ multi-timeframe

def test_multi_timeframe_una_voce_per_timeframe_distinto():
    oggetti = [
        _oggetto(nome="liquidity_sweep", timeframe="M5",
                 barra_utc="2026-12-01T10:05:00Z",
                 prezzo_a=2005.0, prezzo_b=1992.0, direzione="short",
                 target=1962.0),
        _oggetto(nome="liquidity_sweep", timeframe="M15",
                 barra_utc="2026-12-01T10:15:00Z",
                 prezzo_a=2005.0, prezzo_b=1992.0, direzione="short",
                 target=1962.0),
        _oggetto(nome="liquidity_sweep", timeframe="H1",
                 barra_utc="2026-12-01T10:00:00Z",
                 prezzo_a=2005.0, prezzo_b=1992.0, direzione="short",
                 target=1962.0),
    ]
    voci = ponte.opportunita_da_analisi(oggetti, "XAUUSD")
    assert len(voci) == 3, "tre timeframe distinti, tre voci: " + str(len(voci))
    assert {v["timeframe"] for v in voci} == {"M5", "M15", "H1"}
    per_tf = {v["timeframe"]: v for v in voci}
    assert per_tf["M5"]["barra_utc"] == "2026-12-01T10:05:00Z"
    assert per_tf["M15"]["barra_utc"] == "2026-12-01T10:15:00Z"
    assert per_tf["H1"]["barra_utc"] == "2026-12-01T10:00:00Z"
    # Short: entrata sul bordo basso della zona, stop sopra il bordo alto.
    for v in voci:
        assert v["direzione"] == -1
        assert v["entry"] == 1992.0
        assert v["sl"] == 2005.03
        assert v["tp"] == 1962.0
        assert v["nome_formazione"] == "liquidity_sweep"


def test_stesso_timeframe_e_stessa_formazione_una_voce_sola():
    doppio = [_oggetto(), _oggetto()]
    voci = ponte.opportunita_da_analisi(doppio, "XAUUSD")
    assert len(voci) == 1, "stessa chiave del monitor (asset/timeframe/barra/formazione)"
    assert ponte.scarti_con_motivo(doppio, "XAUUSD") == []


# ------------------------------------------------------- dato mancante: zero invenzioni

@pytest.mark.parametrize("variazioni", [
    {"prezzo_a": ASSENTE, "prezzo_b": ASSENTE, "entry": ASSENTE, "stop": ASSENTE},
    {"prezzo_a": None, "prezzo_b": 1950.0},   # Number(null) non e' un prezzo
    {"prezzo_a": 0, "prezzo_b": 1950.0},      # zero non e' un prezzo
])
def test_prezzi_mancanti_non_inventa_nullae_dice_dato_non_disponibile(variazioni):
    oggetto = _oggetto(**variazioni)
    assert ponte.opportunita_da_analisi([oggetto], "XAUUSD") == []
    scarti = ponte.scarti_con_motivo([oggetto], "XAUUSD")
    assert len(scarti) == 1
    assert "dato non disponibile" in scarti[0]["motivo"], scarti[0]["motivo"]


def test_target_mancante_non_inventa_un_obiettivo():
    # Regola R56 del progetto: senza un target dichiarato la porta non inventa
    # un obiettivo. Dal ponte vale identico.
    oggetto = _oggetto(target=ASSENTE)
    assert ponte.opportunita_da_analisi([oggetto], "XAUUSD") == []
    scarti = ponte.scarti_con_motivo([oggetto], "XAUUSD")
    assert len(scarti) == 1
    assert "dato non disponibile" in scarti[0]["motivo"]
    assert "target" in scarti[0]["motivo"]


def test_direzione_mancante_in_modalita_zona_non_produce_voce():
    # Due prezzi da soli non dicono long o short: la direzione la dichiara
    # l'analista, altrimenti la voce non nasce.
    oggetto = _oggetto(direzione=ASSENTE)
    assert ponte.opportunita_da_analisi([oggetto], "XAUUSD") == []
    scarti = ponte.scarti_con_motivo([oggetto], "XAUUSD")
    assert len(scarti) == 1
    assert "direzione" in scarti[0]["motivo"], scarti[0]["motivo"]


def test_direzione_incoerente_con_i_prezzi_viene_rifiutata():
    # Stop ed entry dicono long, la direzione dichiarata dice short.
    oggetto = _oggetto(entry=1990.0, stop=1949.97, target=2070.0, direzione="short")
    assert ponte.opportunita_da_analisi([oggetto], "XAUUSD") == []
    scarti = ponte.scarti_con_motivo([oggetto], "XAUUSD")
    assert len(scarti) == 1
    assert "incoerente" in scarti[0]["motivo"], scarti[0]["motivo"]


def test_confidenza_mancante_non_produce_voce():
    oggetto = _oggetto(confidenza=ASSENTE)
    assert ponte.opportunita_da_analisi([oggetto], "XAUUSD") == []
    scarti = ponte.scarti_con_motivo([oggetto], "XAUUSD")
    assert "confidenza" in scarti[0]["motivo"], scarti[0]["motivo"]


def test_motivo_mancante_non_produce_voce():
    oggetto = _oggetto(motivo=ASSENTE)
    assert ponte.opportunita_da_analisi([oggetto], "XAUUSD") == []
    scarti = ponte.scarti_con_motivo([oggetto], "XAUUSD")
    assert "motivo" in scarti[0]["motivo"], scarti[0]["motivo"]


@pytest.mark.parametrize("variazioni", [
    {"barra_utc": ASSENTE},
    {"barra_utc": None},
    {"barra_utc": ""},
    {"barra_utc": "non-una-data"},
])
def test_barra_utc_mancante_o_invalida_non_produce_voce(variazioni):
    oggetto = _oggetto(**variazioni)
    assert ponte.opportunita_da_analisi([oggetto], "XAUUSD") == []
    scarti = ponte.scarti_con_motivo([oggetto], "XAUUSD")
    assert len(scarti) == 1
    assert "dato non disponibile" in scarti[0]["motivo"], scarti[0]["motivo"]


def test_barra_utc_accetta_anche_epoca_unix():
    voci = ponte.opportunita_da_analisi([_oggetto(barra_utc=1_800_000_000)], "XAUUSD")
    assert len(voci) == 1
    assert voci[0]["barra_utc"] == mon.iso(1_800_000_000)


def test_asset_fuori_dal_set_del_monitor_non_produce_voce():
    # Senza pip_size e valore unita' dichiarati non si inventa una soglia.
    oggetto = _oggetto()
    assert ponte.opportunita_da_analisi([oggetto], "BTCUSD") == []
    scarti = ponte.scarti_con_motivo([oggetto], "BTCUSD")
    assert len(scarti) == 1
    assert "pip_size" in scarti[0]["motivo"], scarti[0]["motivo"]


def test_asset_normalizzato_e_asset_incoerente():
    # "xauusd", " XAU/USD " e "XAUUSD" sono lo stesso asset del monitor.
    for denominazione in ("xauusd", " XAU/USD ", "xau_USD"):
        voci = ponte.opportunita_da_analisi([_oggetto()], denominazione)
        assert len(voci) == 1, denominazione
        assert voci[0]["asset"] == "XAUUSD"
    # L'asset dichiarato dall'oggetto conta solo se la chiamata non lo impone.
    voci = ponte.opportunita_da_analisi([_oggetto(asset="XAUUSD")], None)
    assert len(voci) == 1 and voci[0]["asset"] == "XAUUSD"
    # Se l'oggetto dice un altro asset, il dato e' incoerente: non si sceglie
    # a caso quale dei due vincerebbe.
    scarti = ponte.scarti_con_motivo([_oggetto(asset="EURUSD")], "XAUUSD")
    assert len(scarti) == 1
    assert "incoerente" in scarti[0]["motivo"], scarti[0]["motivo"]


# ------------------------------------------------------- prezzi e livelli verbatim

def test_livelli_espliciti_vengono_copiati_senza_arrotondamenti():
    # L'analista puo' dichiarare entry/sl/tp per esteso: il ponte li copia.
    # Su GBPUSD (pip 0,0001) lo stop sta a 56,7 pip dall'entrata: sopra il minimo.
    oggetto = _oggetto(nome="fvg_ifvg", timeframe="H1",
                       barra_utc="2026-12-01T12:00:00Z",
                       prezzo_a=ASSENTE, prezzo_b=ASSENTE, direzione=ASSENTE,
                       entry=2.345671, stop=2.340001, target=2.367011)
    voci = ponte.opportunita_da_analisi([oggetto], "GBPUSD")
    assert len(voci) == 1
    v = voci[0]
    assert v["entry"] == 2.345671
    assert v["sl"] == 2.340001
    assert v["tp"] == 2.367011
    assert v["direzione"] == 1  # dedotta dai prezzi: stop sotto, target sopra
    assert v["rr"] == round(0.02134 / 0.00567, 2)
    assert v["nome_formazione"] == "fvg_ifvg"


def test_livelli_dell_analista_passano_verbatim():
    oggetto = _oggetto(livelli={"poc": 1970.5, "vah": 1995.0})
    voci = ponte.opportunita_da_analisi([oggetto], "XAUUSD")
    assert len(voci) == 1
    livelli = voci[0]["livelli"]
    assert livelli["poc"] == 1970.5
    assert livelli["vah"] == 1995.0
    assert livelli["zona_prezzo_a"] == 1990.0
    assert livelli["zona_prezzo_b"] == 1950.0


def test_in_formazione_dichiarato_arriva_nella_checklist():
    in_live = ponte.opportunita_da_analisi([_oggetto(in_formazione=True)], "XAUUSD")[0]
    assert in_live["in_formazione"] is True
    assert in_live["checklist"]["passo_02"]["esito"] == "attenzione"
    assert "prezzo provvisorio" in in_live["checklist"]["passo_02"]["nota"]
    chiusa = ponte.opportunita_da_analisi([_oggetto(in_formazione=False)], "XAUUSD")[0]
    assert chiusa["in_formazione"] is False
    assert chiusa["checklist"]["passo_02"]["nota"] == "barra chiusa"
    # Non dichiarato: lettura conservativa (barra chiusa), detto nella nota.
    muto = ponte.opportunita_da_analisi([_oggetto(in_formazione=ASSENTE)], "XAUUSD")[0]
    assert muto["in_formazione"] is False
    assert "non dichiarato" in muto["checklist"]["passo_02"]["nota"]


# --------------------------------------------------------------- confidenza analista

@pytest.mark.parametrize("valore,atteso", [
    (0.82, (82, "alta")),
    (0.55, (55, "media")),
    (0.30, (30, "bassa")),
    (82, (82, "alta")),
    ("alta", (80, "alta")),
    ("media", (55, "media")),
    ("bassa", (30, "bassa")),
    ({"punteggio": 40, "etichetta": "bassa"}, (40, "bassa")),
])
def test_confidenza_analista_normalizzata(valore, atteso):
    voci = ponte.opportunita_da_analisi([_oggetto(confidenza=valore)], "XAUUSD")
    assert len(voci) == 1, valore
    assert voci[0]["confidenza_analista"] == {"punteggio": atteso[0],
                                              "etichetta": atteso[1]}


# ------------------------------------------------------------- zero ordini, zero I/O

def test_il_ponte_non_apre_connessioni(monkeypatch):
    def vietata(*args, **kwargs):
        raise AssertionError("il ponte non deve aprire connessioni di rete")

    monkeypatch.setattr(socket, "socket", vietata)
    monkeypatch.setattr(socket, "create_connection", vietata)
    oggetti = [
        _oggetto(),
        _oggetto(nome="choch_mss", timeframe="H1", barra_utc="2026-12-01T11:00:00Z"),
        _oggetto(target=ASSENTE),  # anche gli scarti passano dallo stesso giro
    ]
    voci = ponte.opportunita_da_analisi(oggetti, "XAUUSD")
    assert len(voci) == 2
    ponte.scarti_con_motivo(oggetti, "XAUUSD")
    for v in voci:
        assert "nessun ordine inviato" in v["didascalia_grafico"]


def test_il_ponte_non_scrive_su_nessun_file():
    cartella = Path(mon.RISULTATI)
    prima_file = _impronta(mon.P_JSON)
    elenco_prima = sorted(os.listdir(cartella)) if cartella.is_dir() else None
    ponte.opportunita_da_analisi([_oggetto(), _oggetto(target=1990.45)], "XAUUSD")
    assert _impronta(mon.P_JSON) == prima_file, "OPPORTUNITA_LIVE.json non va toccato dal ponte"
    if elenco_prima is None:
        assert not cartella.exists(), "il ponte non deve creare la cartella dei risultati"
    else:
        assert sorted(os.listdir(cartella)) == elenco_prima, "il ponte non crea file nei risultati"


# --------------------------------------------------------------- ingressi degeneri

def test_lista_vuota_o_elementi_non_oggetto():
    assert ponte.opportunita_da_analisi([], "XAUUSD") == []
    assert ponte.opportunita_da_analisi(None, "XAUUSD") == []
    assert ponte.opportunita_da_analisi([42, "testo"], "XAUUSD") == []
    scarti = ponte.scarti_con_motivo([42, "testo"], "XAUUSD")
    assert len(scarti) == 2
    assert all("dato non disponibile" in s["motivo"] for s in scarti)


def test_lista_mista_solo_le_voci_buone_con_indice():
    oggetti = [
        _oggetto(),                                  # 0: buona
        _oggetto(prezzo_b=1989.80),                  # 1: stop a 23 pip
        _oggetto(nome="choch_mss", target=ASSENTE),  # 2: target mancante
    ]
    voci = ponte.opportunita_da_analisi(oggetti, "XAUUSD")
    assert len(voci) == 1
    assert voci[0]["nome_formazione"] == "order_block"
    scarti = ponte.scarti_con_motivo(oggetti, "XAUUSD")
    assert [s["indice"] for s in scarti] == [1, 2]
    assert "stop a" in scarti[0]["motivo"]
    assert "dato non disponibile" in scarti[1]["motivo"]