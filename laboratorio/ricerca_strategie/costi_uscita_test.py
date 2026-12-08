# -*- coding: utf-8 -*-
"""Banco del break-even che non chiude piu' a zero euro.

Richiesta del proprietario, 8 dicembre 2026: «per ogni asset e' diverso [...] devi calcolare la
distanza che c'e' tra il livello 0 euro assoluto e il vero prezzo di chiusura che sarebbe al
prezzo di entrata», e sopra quello «un livello magari di guadagno di 10 pip o 20 pip o 30 pip
[...] cosi' le operazioni chiuse a break even comunque portano sempre un po' di guadagno».

I numeri dentro questi banchi sono misurati su questo conto l'8 dicembre 2026, non scelti per
far passare i banchi.
"""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

import controllo_posizioni_live as cpl
import costi_uscita as cu

CAMBI = {"EUR": 1.0, "USD": 1.08697, "JPY": 174.0}


# --------------------------------------------------------------------- il pareggio e' un costo

def test_il_pareggio_copre_la_commissione_misurata():
    """XAUUSD: 4,77 EUR/lotto su un contratto da 100 oz, al cambio 1,08697."""
    d = cu.distanza_pareggio_netto("XAUUSD", CAMBI)
    assert abs(d - 4.77 * 1.08697 / 100.0) < 1e-12
    assert abs(d / 0.01 - 5.18) < 0.01, "5,18 pip: il numero che il margine vecchio mancava"


def test_il_margine_vecchio_era_insufficiente_di_cinquantadue_volte():
    """La prova del difetto, in una riga: 0,1 pip contro 5,18 pip di costo vero."""
    vecchio = 0.1 * 0.01
    vero = cu.distanza_pareggio_netto("XAUUSD", CAMBI)
    assert vero / vecchio > 50


def test_su_argento_il_margine_vecchio_bastava():
    """Per questo il livello non puo' essere un numero unico per tutti: lo diceva il proprietario."""
    d = cu.distanza_pareggio_netto("XAGUSD", CAMBI)
    assert d < 0.1 * 0.01


def test_lo_spread_non_entra_nel_pareggio():
    """Lo spread e' GIA' dentro il prezzo di apertura: sommarlo sarebbe contarlo due volte.

    Su XAUUSD lo spread misurato era 0,47, novanta volte il pareggio: se fosse sommato il numero
    si vedrebbe subito.
    """
    d = cu.distanza_pareggio_netto("XAUUSD", CAMBI)
    assert d < 0.47 / 2


# ---------------------------------------------------------- la valuta di quotazione, non il caso

def test_il_cambio_e_quello_della_valuta_di_quotazione():
    """USDJPY quota in JPY: con EURJPY il pareggio e' 0,87 pip."""
    d = cu.distanza_pareggio_netto("USDJPY", CAMBI)
    assert abs(d / 0.01 - 0.87) < 0.01


def test_il_cambio_sbagliato_sarebbe_centosessanta_volte_piu_piccolo():
    """Perche' la valuta va dichiarata: l'errore non darebbe nessun messaggio."""
    giusto = cu.distanza_pareggio_netto("USDJPY", CAMBI)
    sbagliato = cu.distanza_pareggio_netto("USDJPY", 1.08697)  # come se quotasse in USD
    assert giusto / sbagliato > 150


def test_senza_il_cambio_della_valuta_giusta_non_si_inventa_un_numero():
    """None, non un pareggio sottostimato: uno stop troppo vicino chiude in perdita."""
    assert cu.distanza_pareggio_netto("USDJPY", {"USD": 1.08697}) is None
    assert cu.distanza_pareggio_netto("XAUUSD", {}) is None
    assert cu.distanza_pareggio_netto("XAUUSD", None) is None


def test_asset_non_noto_non_ha_pareggio_inventato():
    assert cu.distanza_pareggio_netto("PIPPO", CAMBI) is None
    assert cu.costi_asset("PIPPO") is None
    assert cu.stop_di_pareggio("PIPPO", "buy", 100.0, 0.1, CAMBI) is None


def test_ogni_commissione_dichiara_se_e_misurata_o_prudente():
    """Un numero misurato e uno prudente non vanno confusi."""
    for asset, c in cu.COSTI.items():
        assert c.get("fonte"), f"{asset} senza fonte"
        assert c.get("valuta_quote"), f"{asset} senza valuta di quotazione"
        assert c["commissione_eur_per_lotto"] > 0
    assert "misurata" in cu.COSTI["XAUUSD"]["fonte"]
    assert "default prudente" in cu.COSTI["EURUSD"]["fonte"]


# ------------------------------------------------------- il guadagno oltre il pareggio e' scelto

def test_il_guadagno_e_almeno_dieci_pip():
    g = cu.guadagno_oltre_pareggio("XAGUSD", 0.01, CAMBI)
    assert abs(g - 10.0 * 0.01) < 1e-12


def test_il_guadagno_non_e_mai_piu_piccolo_del_pareggio():
    """Il criterio dichiarato: una protezione piu' debole del costo che copre non protegge."""
    pareggio = cu.distanza_pareggio_netto("XAUUSD", CAMBI)
    g = cu.guadagno_oltre_pareggio("XAUUSD", 0.01, CAMBI, guadagno_pip=1.0)
    assert g >= pareggio


def test_il_guadagno_si_puo_scegliere_per_asset():
    """Il proprietario ha detto 10, 20 o 30 pip «a seconda»: il numero e' un parametro."""
    g10 = cu.guadagno_oltre_pareggio("XAGUSD", 0.01, CAMBI, guadagno_pip=10.0)
    g30 = cu.guadagno_oltre_pareggio("XAGUSD", 0.01, CAMBI, guadagno_pip=30.0)
    assert abs(g30 - 3 * g10) < 1e-12


def test_un_guadagno_zero_lascia_il_solo_pareggio():
    pareggio = cu.distanza_pareggio_netto("XAGUSD", CAMBI)
    g = cu.guadagno_oltre_pareggio("XAGUSD", 0.01, CAMBI, guadagno_pip=0.0)
    assert abs(g - pareggio) < 1e-12


def test_senza_pip_il_guadagno_non_e_zero_ma_il_pareggio():
    """Non si restituisce zero facendo credere che un guadagno ci sia."""
    pareggio = cu.distanza_pareggio_netto("XAUUSD", CAMBI)
    assert cu.guadagno_oltre_pareggio("XAUUSD", None, CAMBI) == pareggio


# ------------------------------------------------------------------- lo stop, nei due versi

def test_lo_stop_di_pareggio_va_a_favore_in_acquisto():
    d = cu.stop_di_pareggio("XAUUSD", "buy", 3780.0, 0.01, CAMBI)
    assert d["stop"] > 3780.0
    assert abs(d["stop"] - (3780.0 + d["pareggio"] + d["guadagno"])) < 1e-9


def test_lo_stop_di_pareggio_va_a_favore_in_vendita():
    d = cu.stop_di_pareggio("XAUUSD", "sell", 3780.0, 0.01, CAMBI)
    assert d["stop"] < 3780.0
    assert abs((3780.0 - d["stop"]) - (d["pareggio"] + d["guadagno"])) < 1e-9


def test_il_motivo_dice_i_numeri_e_che_il_guadagno_va_validato():
    d = cu.stop_di_pareggio("XAUUSD", "buy", 3780.0, 0.01, CAMBI)
    m = d["motivo"]
    assert "4.77" in m and "EUR/lotto" in m
    assert "misurata su 17 deal" in m
    assert "spread NON e' sommato" in m
    assert "DA VALIDARE" in m


def test_senza_guadagno_lo_stop_e_il_pareggio_esatto():
    d = cu.stop_di_pareggio("XAUUSD", "buy", 3780.0, 0.01, CAMBI, con_guadagno=False)
    assert d["guadagno"] == 0.0
    assert abs(d["stop"] - (3780.0 + d["pareggio"])) < 1e-9


# ------------------------------------------------- l'innesto in decidi_breakeven, dove conta

def _pos_xau_a_1r():
    return {"type": 0, "price_open": 3780.0, "sl": 3775.0, "tp": 3800.0,
            "symbol": "XAUUSD", "price_current": 3785.0}


def test_il_break_even_usa_il_pareggio_netto_sull_asset_noto():
    pos = _pos_xau_a_1r()
    a = cpl.decidi_breakeven(pos, {"invalidata": False, "riferimento": 3770.0}, 0.01, CAMBI)
    assert a is not None
    atteso = 3780.0 + cu.distanza_pareggio_netto("XAUUSD", CAMBI) + cu.guadagno_oltre_pareggio("XAUUSD", 0.01, CAMBI)
    assert abs(a["nuovo_sl"] - atteso) < 1e-9
    assert a["nuovo_sl"] - 3780.0 > 0.15, "meno di 15 pip: il pareggio netto non e' stato usato"


def test_il_break_even_su_asset_senza_costi_resta_come_prima_e_lo_dichiara():
    """Nessun costo inventato dove non e' stato misurato: si torna agli 0,1 pip, scritti."""
    pos = dict(_pos_xau_a_1r(), symbol="PIPPO")
    a = cpl.decidi_breakeven(pos, {"invalidata": False, "riferimento": 3770.0}, 0.01, CAMBI)
    assert a is not None
    assert abs(a["nuovo_sl"] - (3780.0 + 0.001)) < 1e-9
    assert "costi di uscita non dichiarati" in a["motivo"]


def test_il_break_even_senza_cambi_resta_come_prima():
    """Un cambio mancante non deve muovere lo stop con un pareggio sottostimato."""
    pos = _pos_xau_a_1r()
    a = cpl.decidi_breakeven(pos, {"invalidata": False, "riferimento": 3770.0}, 0.01, None)
    assert abs(a["nuovo_sl"] - (3780.0 + 0.001)) < 1e-9
    assert "costi di uscita non dichiarati" in a["motivo"]


def test_le_guardie_del_break_even_restano_quelle():
    """La soglia 1R e la struttura confermata non si toccano: non e' questo il cambio."""
    st_rotta = {"invalidata": True, "riferimento": 3770.0}
    assert cpl.decidi_breakeven(_pos_xau_a_1r(), st_rotta, 0.01, CAMBI) is None
    sotto_1r = dict(_pos_xau_a_1r(), price_current=3782.0)  # 0,4R
    assert cpl.decidi_breakeven(sotto_1r, {"invalidata": False}, 0.01, CAMBI) is None


# ------------------------------------------------------------------------ i cambi dal ponte

def test_i_cambi_scartano_le_coppie_che_non_esistono():
    """USDEUR non esiste: resta fuori, e chi lo chiede riceve None, non un numero."""
    def finto(url):
        if "USDJPY" in url:
            return {"bid": 160.625}
        raise RuntimeError("simbolo sconosciuto")
    cambi = cpl.leggi_cambi(finto, "USD")
    assert cambi["USD"] == 1.0
    assert cambi["JPY"] == 160.625
    assert "EUR" not in cambi


def test_i_cambi_di_un_conto_in_euro():
    def finto(url):
        return {"bid": {"EURUSD": 1.08712, "EURJPY": 174.618,
                        "EURGBP": 0.83583, "EURCHF": 0.92925}[url.split("symbol=")[1]]}
    cambi = cpl.leggi_cambi(finto, "EUR")
    assert cambi == {"EUR": 1.0, "USD": 1.08712, "JPY": 174.618,
                     "GBP": 0.83583, "CHF": 0.92925}


def test_un_cambio_non_valido_non_entra():
    def finto(url):
        return {"bid": 0}
    assert cpl.leggi_cambi(finto, "EUR") == {"EUR": 1.0}
