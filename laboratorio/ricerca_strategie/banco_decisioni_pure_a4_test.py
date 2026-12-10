# -*- coding: utf-8 -*-
"""A4 (passo piccolo): banco unico per funzioni decisionali pure.

Non cabla il live. Dimostra che le stesse funzioni pure rispondono in modo
coerente ai casi base (usabili sia da backtest sia da shadow/live wiring).
"""
import os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

from arbitro_apertura import arbitra_apertura
from ordine_pendente_lifecycle import valuta_pending
from gestione_posizione_a18 import valuta_gestione
from guardia_minimo_dinamico_a15 import valuta_minimo_dinamico


def test_banco_arbitro_coerente():
    ok = {"ok": True}
    assert arbitra_apertura(guardia_stop=ok, guardia_rr=ok, confidenza=ok)["decisione"] == "APRI"
    assert arbitra_apertura(guardia_stop={"ok": False, "motivo": "stop"}, guardia_rr=ok, confidenza=ok)["decisione"] == "NON_APRIRE"


def test_banco_pending_coerente():
    assert valuta_pending(prezzo_corrente=101, direzione='BUY', invalidazione_prezzo=100)['azione'] == 'MANTIENI'
    assert valuta_pending(prezzo_corrente=99, direzione='BUY', invalidazione_prezzo=100)['azione'] == 'CANCELLA'


def test_banco_gestione_coerente():
    assert valuta_gestione(direzione='BUY', prezzo_corrente=100.5, prezzo_apertura=100.0, struttura_valida=False)['azione'] == 'CHIUDI_ANTICIPATA'
    assert valuta_gestione(direzione='BUY', prezzo_corrente=101.0, prezzo_apertura=100.0, stop_corrente=99.5, gain_r=1.0)['azione'] == 'SPOSTA_STOP_PROFIT'


def test_banco_a15_coerente():
    r = valuta_minimo_dinamico(asset='XAUUSD', timeframe='M1', distanza_stop_prezzo=0.3, spread_prezzo=0.2, cambi=1.152, quota_atr=0.10)
    assert r['ok'] is False
