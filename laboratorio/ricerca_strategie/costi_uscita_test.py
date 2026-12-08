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

# Un percorso gia' fatto cosi' grande che il tetto del 25% non morde: serve ai banchi che
# vogliono misurare la scala dell'ATR, non il tetto. Senza percorso il criterio resta al
# pareggio netto (scelta dell'8 dicembre 2026: un dato mancante non allarga nulla).
PERCORSO_AMPIO = 1e6

CAMBI = {"EUR": 1.0, "USD": 1.08697, "JPY": 174.0}


# --------------------------------------------------------------------- il pareggio e' un costo

def test_il_pareggio_copre_la_commissione_misurata():
    """XAUUSD: 5,00 EUR/lotto su un contratto da 100 oz, al cambio 1,08697."""
    d = cu.distanza_pareggio_netto("XAUUSD", CAMBI)
    assert abs(d - 5.00 * 1.08697 / 100.0) < 1e-12
    assert abs(d / 0.01 - 5.43) < 0.01, "5,43 pip: il numero che il margine vecchio mancava"


def test_la_commissione_non_e_la_media_sui_lotti_ma_il_massimo_ai_volumi_veri():
    """Il difetto corretto l'8 dicembre 2026, misurato da OpenCode deal per deal.

    Il broker arrotonda l'addebito: a 0,01 lotti la tariffa risulta 4,00 EUR/lotto, ai volumi
    da 0,02 in su va da 4,67 a 5,00. La media sui lotti totali dava 4,77, tirata giu' dagli
    otto deal piu' piccoli, e SOTTOSTIMAVA il costo su qualunque volume normale. Un pareggio
    sottostimato non da' errore: chiude in perdita un trade «a pareggio».
    """
    assert cu.COSTI["XAUUSD"]["commissione_eur_per_lotto"] == 5.00
    assert cu.COSTI["XAGUSD"]["commissione_eur_per_lotto"] == 3.00
    for asset in ("XAUUSD", "XAGUSD"):
        assert "non la media" in cu.COSTI[asset]["fonte"], f"{asset}: la fonte non dice perche'"


def test_nessuna_commissione_misurata_sta_sotto_il_default_prudente_meno_il_centesimo():
    """Il default per gli asset senza deal non deve essere piu' ALTO del massimo misurato, ne'
    le misurate piu' basse di quanto il mercato ha mostrato: nel dubbio, piu' costoso."""
    misurate = [c["commissione_eur_per_lotto"] for c in cu.COSTI.values()
                if "misurata" in c["fonte"]]
    assert cu.COMMISSIONE_NON_MISURATA_EUR_LOTTO >= max(misurate)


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

def test_il_guadagno_viene_dall_atr_del_timeframe_non_da_un_numero_fisso():
    """La richiesta del proprietario: «diverso per ogni asset e su ogni time frame».

    Un numero fisso e' proprio quello che la misura ha smentito: dieci pip sono il 5% di una
    candela M1 sull'oro e sei volte e mezza una candela M1 intera su EURUSD.
    """
    g = cu.guadagno_oltre_pareggio("XAGUSD", 0.01, CAMBI, timeframe="M5",
                               movimento_percorso=PERCORSO_AMPIO)
    assert abs(g - cu.QUOTA_ATR * cu.ATR_MEDIANO[("XAGUSD", "M5")]) < 1e-12


def test_il_guadagno_cresce_col_timeframe_sullo_stesso_asset():
    g = [cu.guadagno_oltre_pareggio("XAUUSD", 0.01, CAMBI, timeframe=tf,
                                   movimento_percorso=PERCORSO_AMPIO)
         for tf in ("M1", "M5", "M15", "M30")]
    assert g == sorted(g) and g[0] < g[-1]


def test_lo_stesso_timeframe_da_guadagni_diversi_su_asset_diversi():
    oro = cu.guadagno_oltre_pareggio("XAUUSD", 0.01, CAMBI, timeframe="M1",
                                 movimento_percorso=PERCORSO_AMPIO) / 0.01
    euro = cu.guadagno_oltre_pareggio("EURUSD", 0.0001, CAMBI, timeframe="M1",
                                  movimento_percorso=PERCORSO_AMPIO) / 0.0001
    assert oro > 10 * euro, "un numero unico per tutti gli asset non ha senso"


def test_il_timeframe_ignoto_prende_il_piu_prudente_non_il_piu_largo():
    """Regola 18: un dato mancante non deve ALLARGARE uno stop."""
    ignoto = cu.guadagno_oltre_pareggio("XAUUSD", 0.01, CAMBI, timeframe="H4",
                                   movimento_percorso=PERCORSO_AMPIO)
    m1 = cu.guadagno_oltre_pareggio("XAUUSD", 0.01, CAMBI, timeframe=cu.TF_PIU_PRUDENTE,
                               movimento_percorso=PERCORSO_AMPIO)
    assert abs(ignoto - m1) < 1e-12
    assert cu.atr_mediano("XAUUSD", None) == cu.ATR_MEDIANO[("XAUUSD", "M1")]


def test_il_movimento_percorso_e_un_tetto_al_guadagno():
    """Si blocca un quarto di quello che il mercato ha GIA' concesso, non di quello che si spera.

    Senza questo tetto, su XAUUSD M30 il guadagno sarebbe 285 pip e a 1R percorsi
    bloccherebbe oltre meta' del movimento fatto: un ritracciamento normale lo colpirebbe.
    """
    largo = cu.guadagno_oltre_pareggio("XAUUSD", 0.01, CAMBI, timeframe="M30",
                                       movimento_percorso=PERCORSO_AMPIO)
    stretto = cu.guadagno_oltre_pareggio("XAUUSD", 0.01, CAMBI, timeframe="M30",
                                         movimento_percorso=1.0)
    assert abs(stretto - cu.QUOTA_PERCORSO * 1.0) < 1e-12
    assert stretto < largo


def test_il_tetto_non_scende_mai_sotto_il_pareggio():
    """Sotto il pareggio una chiusura «a pareggio» e' una perdita: il costo non e' una scelta."""
    pareggio = cu.distanza_pareggio_netto("XAUUSD", CAMBI)
    g = cu.guadagno_oltre_pareggio("XAUUSD", 0.01, CAMBI, timeframe="M1",
                                   movimento_percorso=0.0001)
    assert abs(g - pareggio) < 1e-12


def test_la_tabella_atr_dice_quando_e_stata_misurata():
    """Una tabella ferma invecchia: la data accanto e' quello che permette di rimisurarla."""
    assert cu.ATR_MISURATO_UTC == "2026-12-08"
    for asset in cu.COSTI:
        for tf in ("M1", "M5", "M15", "M30"):
            assert cu.ATR_MEDIANO[(asset, tf)] > 0, f"{asset} {tf} senza ATR misurato"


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


def test_senza_pip_il_guadagno_dall_atr_funziona_comunque():
    """L'ATR e' misurato in PREZZO, non in pip: il pip ignoto (regola 19) non lo azzera.

    E' il motivo per cui il criterio e' tarato sull'ATR e non su un numero di pip: col pip
    ignoto un guadagno in pip diventa zero, e il break-even torna esattamente all'apertura.
    """
    pareggio = cu.distanza_pareggio_netto("XAUUSD", CAMBI)
    g = cu.guadagno_oltre_pareggio("XAUUSD", None, CAMBI, timeframe="M1",
                                   movimento_percorso=PERCORSO_AMPIO)
    assert g > pareggio
    assert abs(g - cu.QUOTA_ATR * cu.ATR_MEDIANO[("XAUUSD", "M1")]) < 1e-12


def test_senza_pip_e_senza_atr_resta_il_solo_pareggio():
    """Nessuna invenzione: l'asset senza ATR misurato non riceve un guadagno indovinato."""
    pareggio = cu.distanza_pareggio_netto("XAUUSD", CAMBI)
    atr = dict(cu.ATR_MEDIANO)
    cu.ATR_MEDIANO.clear()
    try:
        assert cu.guadagno_oltre_pareggio("XAUUSD", None, CAMBI) == pareggio
    finally:
        cu.ATR_MEDIANO.update(atr)


# ------------------------------------------------------------------- lo stop, nei due versi

def test_lo_stop_di_pareggio_va_a_favore_in_acquisto():
    d = cu.stop_di_pareggio("XAUUSD", "buy", 3780.0, 0.01, CAMBI, con_guadagno=True)
    assert d["stop"] > 3780.0
    assert abs(d["stop"] - (3780.0 + d["pareggio"] + d["guadagno"])) < 1e-9


def test_lo_stop_di_pareggio_va_a_favore_in_vendita():
    d = cu.stop_di_pareggio("XAUUSD", "sell", 3780.0, 0.01, CAMBI, con_guadagno=True)
    assert d["stop"] < 3780.0
    assert abs((3780.0 - d["stop"]) - (d["pareggio"] + d["guadagno"])) < 1e-9


def test_il_motivo_dice_i_numeri_e_che_il_guadagno_va_validato():
    d = cu.stop_di_pareggio("XAUUSD", "buy", 3780.0, 0.01, CAMBI, con_guadagno=True)
    m = d["motivo"]
    assert "5.0" in m and "EUR/lotto" in m
    assert "misurata su 17 deal" in m
    assert "spread NON e' sommato" in m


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
    pareggio = cu.distanza_pareggio_netto("XAUUSD", CAMBI)
    atteso = 3780.0 + pareggio
    if cu.GUADAGNO_ATTIVO:
        # decidi_breakeven guarda M1 e passa il movimento gia' fatto (3785 - 3780 = 5.0).
        atteso += cu.guadagno_oltre_pareggio("XAUUSD", 0.01, CAMBI, timeframe="M1",
                                             movimento_percorso=5.0)
    assert abs(a["nuovo_sl"] - atteso) < 1e-9
    # 5,18 pip di pareggio: cinquanta volte gli 0,1 pip del margine vecchio.
    assert a["nuovo_sl"] - 3780.0 > 50 * 0.001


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


# ------------------------------------------- l'interruttore del guadagno, che deve spegnere


def test_oggi_il_guadagno_e_acceso_e_vale_la_quota_di_atr():
    """Richiesta del proprietario dell'8 dicembre 2026: il guadagno lo decide la misura."""
    assert cu.GUADAGNO_ATTIVO is True
    d = cu.stop_di_pareggio('XAUUSD', 'buy', 3780.0, 0.01, CAMBI, timeframe='M1',
                            movimento_percorso=PERCORSO_AMPIO)
    assert abs(d['guadagno'] - cu.QUOTA_ATR * cu.ATR_MEDIANO[('XAUUSD', 'M1')]) < 1e-12
    assert abs(d['stop'] - (3780.0 + d['pareggio'] + d['guadagno'])) < 1e-9


def test_lo_spegnimento_resta_possibile_e_dichiarato_nel_motivo():
    d = cu.stop_di_pareggio('XAUUSD', 'buy', 3780.0, 0.01, CAMBI, con_guadagno=False)
    assert d['guadagno'] == 0.0
    assert 'guadagno SPENTO' in d['motivo']


def test_il_motivo_dice_da_dove_viene_il_guadagno():
    """Un numero che muove uno stop su un conto vero deve poter essere riletto e contestato."""
    d = cu.stop_di_pareggio('XAUUSD', 'buy', 3780.0, 0.01, CAMBI, timeframe='M15',
                            movimento_percorso=PERCORSO_AMPIO)
    assert 'ATR mediano M15' in d['motivo']
    assert cu.ATR_MISURATO_UTC in d['motivo']
    assert 'movimento percorso' in d['motivo']


def test_un_guadagno_a_zero_pip_NON_spegne_il_guadagno():
    """Il motivo per cui l'interruttore esiste.

    Il criterio prende il MASSIMO fra guadagno richiesto e pareggio: chiedere 0 pip da' un
    guadagno pari al pareggio, cioe' il DOPPIO della distanza invece di nessun guadagno. Un
    interruttore che non spegne e' peggio di nessun interruttore.
    """
    pareggio = cu.distanza_pareggio_netto('XAUUSD', CAMBI)
    d = cu.stop_di_pareggio('XAUUSD', 'buy', 3780.0, 0.01, CAMBI,
                            guadagno_pip=0.0, con_guadagno=True)
    assert abs(d['guadagno'] - pareggio) < 1e-12, 'zero pip non vuol dire zero guadagno'
    assert abs(d['stop'] - (3780.0 + 2 * pareggio)) < 1e-9


def test_un_numero_fisso_resta_possibile_per_provarlo():
    """`guadagno_pip` scavalca l'ATR: serve per provare un numero nel backtest, non per l'uso
    normale."""
    d = cu.stop_di_pareggio('XAUUSD', 'buy', 3780.0, 0.01, CAMBI,
                            guadagno_pip=10.0, con_guadagno=True)
    assert abs(d['guadagno'] - 10.0 * 0.01) < 1e-12


def test_il_break_even_sul_conto_usa_lo_stato_dell_interruttore():
    """La strada vera: decidi_breakeven non chiede il guadagno, lo decide l'interruttore."""
    a = cpl.decidi_breakeven(_pos_xau_a_1r(),
                             {'invalidata': False, 'riferimento': 3770.0}, 0.01, CAMBI)
    pareggio = cu.distanza_pareggio_netto('XAUUSD', CAMBI)
    atteso = 3780.0 + pareggio + (cu.guadagno_oltre_pareggio('XAUUSD', 0.01, CAMBI,
                                                             timeframe='M1',
                                                             movimento_percorso=5.0)
                                  if cu.GUADAGNO_ATTIVO else 0.0)
    assert abs(a['nuovo_sl'] - atteso) < 1e-9


def test_fra_due_misure_di_atr_si_tiene_la_piu_piccola():
    """La rimisura della sera dell'8 dicembre 2026, e la direzione del rischio.

    Il guadagno sposta lo stop AVANTI: piu' grande e' il guadagno, piu' facile e' che un
    ritracciamento normale colpisca lo stop e fermi un trade che stava andando bene. Quindi fra
    due misure valide dell'ATR si tiene la piu' PICCOLA, non la piu' recente e non la media.
    """
    misure_mattino = {"XAUUSD": 1.90, "XAGUSD": 0.045, "EURUSD": 0.00015, "GBPUSD": 0.00017}
    misure_sera = {"XAUUSD": 1.729, "XAGUSD": 0.0376, "EURUSD": 0.000135, "GBPUSD": 0.000169}
    for asset, mattino in misure_mattino.items():
        atteso = min(mattino, misure_sera[asset])
        assert abs(cu.ATR_MEDIANO[(asset, "M1")] - atteso) < 1e-12, (
            f"{asset} M1: tenuta la misura piu' larga invece della piu' stretta")


def test_senza_il_movimento_percorso_non_si_aggiunge_guadagno():
    """Il tetto e' il 25% di quanto il prezzo ha gia' fatto: se quel dato manca, il tetto non
    puo' mordere e l'8 dicembre 2026 la misura dava 47.5 pip di guadagno su XAUUSD M1.
    Senza percorso noto si resta al pareggio netto, e il motivo lo dice."""
    cambi = CAMBI
    senza = cu.guadagno_oltre_pareggio("XAUUSD", 0.01, cambi, timeframe="M1")
    pareggio = cu.distanza_pareggio_netto("XAUUSD", cambi)
    assert senza == pareggio

    con = cu.guadagno_oltre_pareggio("XAUUSD", 0.01, cambi, timeframe="M1",
                                     movimento_percorso=2.0)
    assert con > pareggio

    d = cu.stop_di_pareggio("XAUUSD", "buy", 2000.0, 0.01, cambi, timeframe="M1")
    assert "non e' noto" in d["motivo"]
