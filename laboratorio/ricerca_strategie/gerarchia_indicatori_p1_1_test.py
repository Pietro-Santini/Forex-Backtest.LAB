import gerarchia_indicatori_p1_1 as g


def test_gerarchia_ha_tre_ruoli_e_origini_separate():
    d = g.costruisci_gerarchia()
    assert d['schema'] == 'gerarchia-indicatori-p1-1'
    assert len(d['primari']) > 5
    assert len(d['conferme']) > 3
    assert len(d['veto']) > 3
    assert 'telegram' in d['origini_segnale_separate']
    assert 'syntra' in d['origini_segnale_separate']
    # origine non deve stare nelle strategie
    for o in d['origini_segnale_separate']:
        assert o not in d['primari']
        assert o not in d['conferme']


def test_ridondanze_dichiarate():
    d = g.costruisci_gerarchia()
    gruppi = {r['gruppo'] for r in d['ridondanze']}
    assert 'sweep' in gruppi
    assert 'fvg' in gruppi
    # membri ridondanti non devono essere contati due volte come conferma primaria a caso
    for r in d['ridondanze']:
        assert len(r['membri']) >= 2
        assert r['nota']
