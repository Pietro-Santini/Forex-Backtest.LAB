# -*- coding: utf-8 -*-
"""NESSUN BANCO DEL PONTE SCRIVE SUI DATI VERI.

IL DIFETTO CHE CHIUDE, misurato l'8 dicembre 2026. Cercavo nel giornale degli ordini la prova
di chi apre le posizioni - 500 voci, la misura su cui si basa tutto il lavoro sull'apritore
unico - e l'ho trovato ridotto a 692 byte, con dentro i ticket finti 111, 222, 333, 555, 777,
42 e motivi tipo "cambio sessione". Scritti alle 14:13:39Z, cioe' DURANTE un collaudo.

Causa: in `bridge.py` i percorsi dei file dati puntano alla cartella vera
(`_ORDINI_PONTE_FILE` e gli altri). `test_order_close_batch.py` chiama `/order/close/batch`,
che registra ogni chiusura nel giornale. Il banco usava un MetaTrader5 finto - nessun ordine
vero, nessuna rete - ma scriveva su un file VERO. Quindi ogni collaudo cancellava il giornale,
e nessuno se ne era accorto per mesi: un file di dati sovrascritto non fa rumore e non rende
rosso nessun test.

(Il danno e' stato minore di quanto sembrasse: il ponte INSTALLATO tiene il suo giornale sotto
`AppData/Local/Programs/Forex Backtest LAB/dati/`, e quello era intatto. Ma il difetto non
dipende da quella fortuna.)

PERCHE' QUI E NON NEL SINGOLO TEST. Trentanove banchi in questa cartella importano `bridge`.
Riparare solo quello che ho visto sporcare lascia scoperti gli altri trentotto e tutti quelli
che verranno: e' lo stesso errore che aveva portato quattro motori ad avere ognuno la sua
guardia sugli ordini, invece di una sola nel ponte. Una fixture `autouse` qui vale per tutti,
compresi i banchi che nessuno ha ancora scritto.

COME, e perche' cosi'. Si imposta FBL_CARTELLA_DATI su una cartella temporanea. Non si
riscrivono le costanti del modulo, perche' l'ordine non lo permetterebbe: molti banchi
importano `bridge` dentro una fixture propria, DOPO questa, e in quel momento le costanti
sono gia' state ricalcolate. La variabile d'ambiente invece viene letta da
`_cartella_dati_bot()` a ogni import, quindi funziona qualunque sia l'ordine. Per i banchi che
avevano importato `bridge` prima, si riscrivono anche le costanti: cosi' sono coperti i due
casi.
"""
import os
import sys

import pytest

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.path.join(RADICE, "installer_build", "build")
if BUILD not in sys.path:
    sys.path.insert(0, BUILD)

# I file che il ponte SCRIVE. Se in bridge.py ne nasce un altro dentro la cartella dati, e'
# coperto comunque, perche' l'isolamento agisce sulla CARTELLA e non sui singoli nomi.
SCRIVIBILI = (
    "_ORDINI_PONTE_FILE",
    "_IMPOSTAZIONI_BOT_FILE",
    "_CUSTODE_CONFIG_FILE",
    "_SEGNALI_CANDIDATI_FILE",
)


@pytest.fixture(autouse=True)
def dati_del_ponte_isolati(tmp_path, monkeypatch):
    """Nessun banco di questa cartella scrive dove scrive il ponte vero.

    Torna il percorso della cartella finta, per i banchi che vogliono guardarci dentro.
    """
    finta = tmp_path / "dati"
    finta.mkdir(exist_ok=True)
    monkeypatch.setenv("FBL_CARTELLA_DATI", str(finta))

    bridge = sys.modules.get("bridge")
    if bridge is not None:
        for nome in SCRIVIBILI:
            attuale = getattr(bridge, nome, None)
            if isinstance(attuale, str):
                monkeypatch.setattr(
                    bridge, nome,
                    os.path.join(str(finta), os.path.basename(attuale)),
                    raising=False)
    return str(finta)
