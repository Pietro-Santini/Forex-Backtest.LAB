import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "laboratorio" / "ricerca_strategie"))

import regola_inversione_opposta as r


def test_default_spento_non_chiude_anche_con_perdita():
    # Comportamento prudente: senza flag esplicito non si realizza mai una perdita.
    esito = r.valuta_chiusura_opposta(
        opposta={"ticket": 11, "side": "BUY", "profit": -3.5},
        conto_demo_verificato=True,
        abilitata=r.regola_attiva({}),
        max_perdita_eur=10.0,
    )
    assert esito["azione"] == "NON_CHIUDERE"
    assert esito["ticket"] is None
    assert "disattivata" in esito["motivo"]


def test_flag_attivo_ma_conto_non_verificato_fail_closed():
    esito = r.valuta_chiusura_opposta(
        opposta={"ticket": 11, "profit": -2.0},
        conto_demo_verificato=False,
        abilitata=True,
        max_perdita_eur=10.0,
    )
    assert esito["azione"] == "NON_CHIUDERE"
    assert "fail-closed" in esito["motivo"]


def test_dati_mancanti_fail_closed():
    # Nessuna opposta / ticket mancante / profit ignoto => mai chiudere.
    nessuna = r.valuta_chiusura_opposta(opposta=None, conto_demo_verificato=True, abilitata=True)
    assert nessuna["azione"] == "NON_CHIUDERE"

    no_ticket = r.valuta_chiusura_opposta(opposta={"profit": -1}, conto_demo_verificato=True, abilitata=True)
    assert no_ticket["azione"] == "NON_CHIUDERE"
    assert "ticket" in no_ticket["motivo"]

    no_profit = r.valuta_chiusura_opposta(opposta={"ticket": 7, "profit": None}, conto_demo_verificato=True, abilitata=True)
    assert no_profit["azione"] == "NON_CHIUDERE"
    assert "non noto" in no_profit["motivo"]


def test_non_chiude_se_non_in_perdita():
    pari = r.valuta_chiusura_opposta(opposta={"ticket": 7, "profit": 0.0}, conto_demo_verificato=True, abilitata=True)
    gain = r.valuta_chiusura_opposta(opposta={"ticket": 7, "profit": 4.2}, conto_demo_verificato=True, abilitata=True)
    assert pari["azione"] == "NON_CHIUDERE"
    assert gain["azione"] == "NON_CHIUDERE"
    assert "solo perdite" in gain["motivo"]


def test_chiude_solo_perdita_entro_tetto_quando_abilitata():
    # Caso richiesto: BUY in perdita, arriva segnale opposto -> chiudi opposta (solo se opzione attiva).
    esito = r.valuta_chiusura_opposta(
        opposta={"ticket": 99, "side": "BUY", "profit": -4.5},
        conto_demo_verificato=True,
        abilitata=True,
        max_perdita_eur=10.0,
    )
    assert esito["azione"] == "CHIUDI_OPPOSTA"
    assert esito["ticket"] == 99
    assert esito["perdita_eur"] == 4.5
    assert "entro tetto" in esito["motivo"]


def test_perdita_oltre_tetto_bloccata():
    esito = r.valuta_chiusura_opposta(
        opposta={"ticket": 99, "side": "BUY", "profit": -25.0},
        conto_demo_verificato=True,
        abilitata=True,
        max_perdita_eur=10.0,
    )
    assert esito["azione"] == "NON_CHIUDERE"
    assert esito["ticket"] == 99
    assert esito["perdita_eur"] == 25.0
    assert "supera tetto" in esito["motivo"]
    assert "manuale" in esito["motivo"]


def test_config_da_env_default_prudente_e_max():
    assert r.regola_attiva({}) is False
    assert r.regola_attiva({r.FLAG_ENV: "0"}) is False
    assert r.regola_attiva({r.FLAG_ENV: "1"}) is True
    # max perdita: default sicuro, valori invalidi ripiegano
    assert r.max_perdita_eur({}) == r.MAX_PERDITA_DEFAULT_EUR
    assert r.max_perdita_eur({r.MAX_PERDITA_ENV: "7.5"}) == 7.5
    assert r.max_perdita_eur({r.MAX_PERDITA_ENV: "-1"}) == r.MAX_PERDITA_DEFAULT_EUR
    assert r.max_perdita_eur({r.MAX_PERDITA_ENV: "abc"}) == r.MAX_PERDITA_DEFAULT_EUR
