# -*- coding: utf-8 -*-
import os, sys
QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

from ordine_pendente_lifecycle import valuta_pending


def test_cancella_per_news():
    r = valuta_pending(prezzo_corrente=100.0, direzione='BUY', news_blocca=True)
    assert r['azione'] == 'CANCELLA'
    assert 'news' in r['motivo'].lower()


def test_cancella_per_invalidazione_prezzo_buy():
    r = valuta_pending(prezzo_corrente=99.0, direzione='BUY', invalidazione_prezzo=100.0)
    assert r['azione'] == 'CANCELLA'


def test_mantieni_buy_valido():
    r = valuta_pending(prezzo_corrente=101.0, direzione='BUY', invalidazione_prezzo=100.0)
    assert r['azione'] == 'MANTIENI'


def test_cancella_per_scadenza():
    r = valuta_pending(prezzo_corrente=101.0, direzione='BUY', scadenza_utc='2026-12-10T10:00:00Z', ora_utc_corrente='2026-12-10T10:00:01Z')
    assert r['azione'] == 'CANCELLA'
    assert 'scad' in r['motivo'].lower()


def test_attendi_dati_mancanti():
    r = valuta_pending(prezzo_corrente=None, direzione='BUY')
    assert r['azione'] == 'ATTENDI_DATI'
