# -*- coding: utf-8 -*-
"""I BANCHI DEL PONTE NON SCRIVONO SUI DATI VERI.

IL DIFETTO CHE TIENE FERMO, misurato l'8 dicembre 2026: `dati/ordini_ponte.json` - il
giornale con 500 voci su chi apre le posizioni - e' stato trovato ridotto a 692 byte, con i
ticket finti 111, 222, 333, 555, 777, 42 scritti DURANTE un collaudo. Lo sovrascriveva
`test_order_close_batch.py`, che chiama `/order/close/batch` con un MetaTrader5 finto ma su un
file VERO.

Perche' serve un banco e non basta il conftest: un file di dati sovrascritto NON FA RUMORE.
Non rende rosso niente, non stampa un errore, e il danno si scopre mesi dopo per caso, mentre
si cerca una misura che non c'e' piu'. Se un domani il conftest viene spostato, rinominato o
svuotato, questi test diventano rossi subito.
"""
import io
import json
import os
import sys

import pytest

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_la_cartella_dati_e_dirottata(dati_del_ponte_isolati):
    """La fixture del conftest deve essere attiva su OGNI banco di questa cartella."""
    assert os.environ.get("FBL_CARTELLA_DATI"), (
        "FBL_CARTELLA_DATI non impostata: il conftest non sta isolando niente")
    assert os.path.isdir(dati_del_ponte_isolati)
    vera = os.path.join(RADICE, "dati")
    assert os.path.normcase(os.path.abspath(dati_del_ponte_isolati)) != \
        os.path.normcase(os.path.abspath(vera)), "la cartella finta E' quella vera"


def test_il_ponte_calcola_i_percorsi_nella_cartella_dirottata():
    """La misura vera: non che la variabile esista, ma che il ponte la USI."""
    if "bridge" in sys.modules:
        del sys.modules["bridge"]
    sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))
    if "MetaTrader5" not in sys.modules:
        import types
        sys.modules["MetaTrader5"] = types.SimpleNamespace(
            initialize=lambda *a, **k: False, shutdown=lambda: None,
            terminal_info=lambda: None, account_info=lambda: None,
            last_error=lambda: (0, ""))
    if "pywinauto" not in sys.modules:
        import types as _t
        sys.modules["pywinauto"] = _t.ModuleType("pywinauto")
    import bridge
    finta = os.environ["FBL_CARTELLA_DATI"]
    for nome in ("_ORDINI_PONTE_FILE", "_IMPOSTAZIONI_BOT_FILE"):
        percorso = getattr(bridge, nome)
        assert os.path.normcase(os.path.dirname(os.path.abspath(percorso))) == \
            os.path.normcase(os.path.abspath(finta)), (
            f"{nome} punta a {percorso}, fuori dalla cartella temporanea: un banco puo' "
            f"sovrascrivere i dati veri")


def test_chiudere_posizioni_non_tocca_il_giornale_vero():
    """LA PROVA DIRETTA del difetto dell'8 dicembre, nella sua forma originale.

    Si guarda il giornale VERO prima e dopo aver fatto quello che lo aveva distrutto.
    """
    vero = os.path.join(RADICE, "dati", "ordini_ponte.json")
    prima = None
    if os.path.exists(vero):
        with io.open(vero, "rb") as f:
            prima = f.read()

    import importlib
    import types
    sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))
    if "bridge" in sys.modules:
        del sys.modules["bridge"]
    sys.modules["MetaTrader5"] = types.SimpleNamespace(
        initialize=lambda *a, **k: False, shutdown=lambda: None,
        terminal_info=lambda: None, account_info=lambda: None,
        last_error=lambda: (0, ""))
    if "pywinauto" not in sys.modules:
        sys.modules["pywinauto"] = types.ModuleType("pywinauto")
    mod = importlib.import_module("bridge")

    # Si registra una chiusura e si salva, come fa la rotta: e' l'atto che sovrascriveva il
    # file. I nomi veri sono _ponte_ordini_carica / _ponte_ordini_salva su _ORDINI_PONTE.
    mod._ponte_ordini_carica()
    mod._ORDINI_PONTE["999999"] = {"tipo": "chiusura", "motivo": "banco: dati isolati"}
    mod._ponte_ordini_salva()

    dopo = None
    if os.path.exists(vero):
        with io.open(vero, "rb") as f:
            dopo = f.read()
    assert dopo == prima, (
        "il giornale VERO e' cambiato eseguendo un banco: e' esattamente il difetto dell'8 "
        "dicembre 2026, quando 500 voci sono diventate 692 byte di ticket finti")

    # e la scrittura e' finita nella cartella finta, cioe' il banco funziona davvero
    finto = getattr(mod, "_ORDINI_PONTE_FILE")
    assert os.path.exists(finto), "la registrazione non e' avvenuta da nessuna parte"
    with io.open(finto, encoding="utf-8") as f:
        assert "999999" in json.load(f)


def test_il_conftest_esiste_e_dice_perche():
    """Un conftest cancellato per sbaglio spegne l'isolamento in silenzio."""
    p = os.path.join(RADICE, "laboratorio", "ponte", "conftest.py")
    assert os.path.exists(p), "il conftest che isola i dati del ponte non c'e' piu'"
    with io.open(p, encoding="utf-8") as f:
        src = f.read()
    assert "FBL_CARTELLA_DATI" in src
    assert "autouse=True" in src, "la fixture non e' automatica: protegge solo chi la chiede"
