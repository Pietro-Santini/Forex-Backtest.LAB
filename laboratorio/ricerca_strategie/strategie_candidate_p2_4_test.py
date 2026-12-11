from __future__ import annotations
import sys
from pathlib import Path
QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

import strategie_candidate_p2_4 as sc  # noqa: E402


def test_cinque_candidate_tutte_provvisorie():
    reg = sc.costruisci_registro()
    cand = reg['candidate']
    assert len(cand) >= 10
    assert all(c['stato'] == 'provvisoria' for c in cand)
    assert all(c['rr_minimo_target'] == 2.0 for c in cand)


def test_ogni_candidata_ha_campi_obbligatori():
    reg = sc.costruisci_registro()
    required = {'id','strategia','asset','stato','tesi','contesto','invalidazione','indicatori','limiti','campione_attuale_n','campione_minimo_raccolta','rr_minimo_target','nota_campione'}
    for c in reg['candidate']:
        missing = required - set(c.keys())
        assert not missing, (c['id'], missing)
        assert c['campione_attuale_n'] < c['campione_minimo_raccolta']


def test_registro_dichiara_limite_globale():
    reg = sc.costruisci_registro()
    assert reg['stato_registro'] == 'provvisorio'
    assert reg['rr_minimo_target'] == 2.0
    assert 'ipotesi' in reg['avvertenza'].lower()
    assert len(reg.get('estensione_tutti_asset_tf', [])) > 0
