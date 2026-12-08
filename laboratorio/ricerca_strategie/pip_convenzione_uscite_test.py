# -*- coding: utf-8 -*-
"""Banco del pip che la gestione delle uscite non conosceva.

Misurato l'8 dicembre 2026, leggendo il giornale vero di quel giorno
(`risultati/controllo_posizioni_eventi_2026-12-08.json`, 9349 eventi): il manifesto
`dati/MANIFESTO-MULTIASSET.json` NON esisteva su quel PC, quindi `pip_size_dichiarati` era `{}`
e **il pip non era noto per nessun asset**. Non era un dettaglio: e' la radice della gestione
delle uscite che il proprietario ha chiesto di migliorare quello stesso giorno.

  - La soglia di rumore dell'invalidazione diventava 0: lo dicono 421 motivi scritti nel
    giornale, «pip non noto: soglia 0». Ogni minima rottura oltre il livello contava come
    struttura rotta, e il sistema CHIUDEVA invece di accompagnare.
  - `decidi_breakeven` portava lo stop ESATTAMENTE all'apertura, perche' il suo margine e'
    `0.1 * pip` e con pip assente vale 0 - mentre quel margine esiste proprio perche', come dice
    il suo docstring, «altrimenti lo spread da solo potrebbe far risultare una piccola perdita
    netta su un trade a pareggio».
  - `decidi_trailing` e `decidi_stop_profit` ricevevano pip=None.

I numeri di quel giorno stanno in una riga: **421 decisioni di chiusura contro 5 break-even e 6
trailing**.
"""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

import controllo_posizioni_live as cpl
from analista_ict import PIP_SIZE_MANIFEST
from chiudi_sessione_live import carica_convenzioni


def test_il_pip_e_noto_anche_senza_manifesto():
    """Prima era {} per tutti: nessun asset aveva un pip."""
    c = carica_convenzioni()
    pip = c["pip_size_dichiarati"]
    for simbolo in ("XAUUSD", "XAGUSD", "EURUSD", "GBPUSD", "USDJPY"):
        assert pip.get(simbolo), f"{simbolo} senza pip: la gestione uscite resta cieca"
        assert pip[simbolo] > 0


def test_la_fonte_di_ogni_pip_e_dichiarata():
    """Chi legge un motivo del giornale deve sapere se il numero e' misurato o convenzionale."""
    c = carica_convenzioni()
    fonte = c["pip_fonte"]
    for simbolo, valore in c["pip_size_dichiarati"].items():
        assert simbolo in fonte, f"{simbolo} ha un pip senza fonte dichiarata"
        assert fonte[simbolo] in (
            "manifesto", "convenzione dichiarata del progetto (manifesto assente)")


def test_la_convenzione_non_e_una_seconda_tabella():
    """Due tabelle di pip in due file sono due cervelli: si legge quella sola che esiste gia'."""
    pip = carica_convenzioni()["pip_size_dichiarati"]
    for simbolo, valore in PIP_SIZE_MANIFEST.items():
        assert pip.get(simbolo) == valore, f"{simbolo}: il valore non viene da analista_ict"


def candele_con_rottura(livello: float, chiusura: float) -> list[dict]:
    """Venti candele che si fermano a `livello`, piu' una che chiude a `chiusura`."""
    c = [{"t": i * 60, "o": livello - 0.01, "h": livello, "l": livello - 0.10,
          "c": livello - 0.02, "v": 1} for i in range(1, 21)]
    c.append({"t": 21 * 60, "o": livello, "h": chiusura + 0.005, "l": livello - 0.01,
              "c": chiusura, "v": 1})
    return c


def test_senza_pip_la_soglia_di_rumore_era_zero():
    """La prova del difetto, col caso vero di oggi: XAGUSD sell, livello 45.792."""
    pos = {"type": 1, "price_open": 45.90, "sl": 46.0, "tp": 45.5, "symbol": "XAGUSD"}
    v = cpl.valuta_struttura(pos, candele_con_rottura(45.792, 45.815), pip=None,
                             ora_ts=22 * 60 + 1)
    assert v["soglia_rumore"] == 0.0
    assert "pip non noto" in v["motivo"]


def test_con_il_pip_la_soglia_di_rumore_esiste():
    pos = {"type": 1, "price_open": 45.90, "sl": 46.0, "tp": 45.5, "symbol": "XAGUSD"}
    v = cpl.valuta_struttura(pos, candele_con_rottura(45.792, 45.815), pip=0.01,
                             ora_ts=22 * 60 + 1)
    assert v["soglia_rumore"] > 0
    # 2,3 pip di rottura restano una rottura vera: la soglia filtra il rumore, non la struttura.
    assert v["invalidata"] is True


def test_una_rottura_dentro_il_rumore_non_invalida_piu():
    """Il caso che prima chiudeva per niente: rottura piu' piccola della soglia."""
    pos = {"type": 1, "price_open": 45.90, "sl": 46.0, "tp": 45.5, "symbol": "XAGUSD"}
    candele = candele_con_rottura(45.792, 45.7925)  # rottura 0,0005 = meno di 0,1 pip
    senza = cpl.valuta_struttura(pos, candele, pip=None, ora_ts=22 * 60 + 1)
    con = cpl.valuta_struttura(pos, candele, pip=0.01, ora_ts=22 * 60 + 1)
    assert senza["invalidata"] is True, "senza soglia bastava mezzo millesimo per chiudere"
    assert con["invalidata"] is False, "con la soglia il rumore non e' piu' una rottura"


def test_senza_pip_il_break_even_andava_esattamente_sull_apertura():
    """E con lo spread un pareggio diventa una piccola perdita: lo dice decidi_breakeven."""
    pos = {"type": 1, "price_open": 46.00, "sl": 46.10, "tp": 45.50,
           "symbol": "XAGUSD", "price_current": 45.88}
    st = {"invalidata": False, "riferimento": 45.95}
    assert cpl.progresso_r(pos) >= cpl.SOGLIA_R_BREAKEVEN
    a = cpl.decidi_breakeven(pos, st, None)
    assert a is not None
    assert a["nuovo_sl"] == 46.00, "nessun margine: lo stop era sull'apertura esatta"


def test_con_il_pip_il_break_even_ha_un_margine_a_favore():
    pos = {"type": 1, "price_open": 46.00, "sl": 46.10, "tp": 45.50,
           "symbol": "XAGUSD", "price_current": 45.88}
    st = {"invalidata": False, "riferimento": 45.95}
    a = cpl.decidi_breakeven(pos, st, 0.01)
    assert a is not None
    # sell: il margine va SOTTO l'apertura, cioe' a favore.
    assert a["nuovo_sl"] < 46.00
    assert abs((46.00 - a["nuovo_sl"]) - 0.001) < 1e-9


def test_il_margine_del_break_even_e_sempre_a_favore_anche_in_acquisto():
    pos = {"type": 0, "price_open": 3780.0, "sl": 3775.0, "tp": 3800.0,
           "symbol": "XAUUSD", "price_current": 3786.0}
    st = {"invalidata": False, "riferimento": 3778.0}
    a = cpl.decidi_breakeven(pos, st, 0.01)
    assert a is not None
    assert a["nuovo_sl"] > 3780.0, "in acquisto il margine va SOPRA l'apertura"
