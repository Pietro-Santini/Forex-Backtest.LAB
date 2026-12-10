# -*- coding: utf-8 -*-
import os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

from gestione_posizione_a18 import valuta_gestione


def test_chiudi_anticipata_su_invalidazione():
    r = valuta_gestione(direzione='BUY', prezzo_corrente=100.5, prezzo_apertura=100.0, struttura_valida=False)
    assert r['azione'] == 'CHIUDI_ANTICIPATA'


def test_sposta_stop_profit_a_1r():
    r = valuta_gestione(direzione='BUY', prezzo_corrente=101.0, prezzo_apertura=100.0, stop_corrente=99.5, gain_r=1.0)
    assert r['azione'] == 'SPOSTA_STOP_PROFIT'


def test_mantieni_se_stop_gia_protetto():
    r = valuta_gestione(direzione='BUY', prezzo_corrente=101.0, prezzo_apertura=100.0, stop_corrente=100.1, gain_r=1.2)
    assert r['azione'] == 'MANTIENI'


def test_attendi_dati():
    r = valuta_gestione(direzione='BUY', prezzo_corrente=None, prezzo_apertura=100.0)
    assert r['azione'] == 'ATTENDI_DATI'
