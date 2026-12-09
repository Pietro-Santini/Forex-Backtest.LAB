# -*- coding: utf-8 -*-
"""Banco della modalita' conto letta dalle impostazioni del bot.

Scritto l'8 dicembre 2026 dopo aver misurato che il conto FTMO 1515430247 (una
challenge 2-Step vera, dove superare il 5% giornaliero chiude il conto) girava con
``modalita: libero`` e quindi NESSUN limite applicato. La causa non era un difetto
del calcolo: nelle impostazioni del bot mancava del tutto il blocco ``conto``, e
``normalizza_config`` cade sul default «libero». Il silenzio del default era il
difetto. Questi banchi tengono fermo che:

  1. impostazioni senza blocco ``conto`` => modalita' libero (il default dichiarato);
  2. un blocco ``conto`` challenge arriva intatto fino ai limiti attivi;
  3. con quei limiti, una richiesta di apertura oltre il tetto viene RIFIUTATA.
"""
from __future__ import annotations

import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

from esecutore_demo_live import config_conto_da_dati_bot
from regole_challenge import (
    config_conto_da_impostazioni,
    puo_aprire_nuova_posizione,
    valuta_stato_challenge,
)

# Il blocco scritto davvero nelle impostazioni del bot per FTMO 1515430247.
CONTO_FTMO = {
    "modalita": "challenge",
    "tipo_challenge": "two_step",
    "broker": "FTMO",
    "conto": "1515430247",
    "max_daily_drawdown_pct": 5.0,
    "max_total_drawdown_pct": 10.0,
    "total_drawdown_tipo": "iniziale",
    "max_posizioni_aperte": 5,
    "max_margine_pct": 20.0,
    "rischio_per_operazione_pct": 0.5,
    "passa_a_funded_dopo_superata": True,
    "target_fase1_profit_pct": 10.0,
    "target_fase2_profit_pct": 5.0,
}


def test_impostazioni_senza_blocco_conto_sono_libero():
    """Il default e' libero: va detto a voce alta, non scoperto su un conto vero."""
    cfg = config_conto_da_impostazioni({"generale": {"rischioPct": 0.5}})
    assert cfg["modalita"] == "libero"


def test_impostazioni_senza_dati_sono_libero():
    assert config_conto_da_impostazioni(None)["modalita"] == "libero"


def test_blocco_conto_challenge_arriva_ai_limiti():
    cfg = config_conto_da_impostazioni({"conto": CONTO_FTMO})
    assert cfg["modalita"] == "challenge"
    assert cfg["tipo_challenge"] == "two_step"
    assert cfg["max_daily_drawdown_pct"] == 5.0
    assert cfg["max_total_drawdown_pct"] == 10.0
    assert cfg["max_posizioni_aperte"] == 5
    assert cfg["max_margine_pct"] == 20.0
    # two_step: due fasi, entrambe con i limiti FTMO.
    assert [f["nome"] for f in cfg["fasi"]] == ["fase1", "fase2"]
    for fase in cfg["fasi"]:
        assert fase["max_daily_drawdown_pct"] == 5.0
        assert fase["max_total_drawdown_pct"] == 10.0


def test_esecutore_legge_la_modalita_challenge_dalle_impostazioni():
    """La strada vera: impostazioni del ponte -> config usata dall'esecutore."""
    cfg = config_conto_da_dati_bot({"conto": CONTO_FTMO, "generale": {}})
    assert cfg["modalita"] == "challenge"
    assert cfg["max_daily_drawdown_pct"] == 5.0


def test_stato_valutato_sul_conto_vero_resta_in_corso_e_misura_il_dd():
    """Numeri misurati sul conto FTMO l'8 dicembre 2026: equity 9595,64 su 10.000."""
    cfg = config_conto_da_impostazioni({"conto": CONTO_FTMO})
    st = valuta_stato_challenge(cfg, 10000.0, 9595.64, 10000.0, None, None, None)
    assert st["modalita"] == "challenge"
    assert st["stato"] == "in_corso"
    assert st["limite_daily_dd_pct"] == 5.0
    assert st["limite_total_dd_pct"] == 10.0
    # 10.000 -> 9595,64 fa -4,0436%: il numero esatto, non uno a occhio.
    assert abs(st["dd_totale_pct"] - 4.0436) < 0.001


def test_apertura_rifiutata_oltre_il_tetto_di_posizioni():
    """14 posizioni aperte contro un tetto di 5: era lo stato vero del conto."""
    cfg = config_conto_da_impostazioni({"conto": CONTO_FTMO})
    st = valuta_stato_challenge(cfg, 10000.0, 9595.64, 10000.0, None, None, None)
    ok, motivo = puo_aprire_nuova_posizione(cfg, st, 14, 24.2, 0.5)
    assert ok is False
    assert "max posizioni aperte" in motivo


def test_apertura_rifiutata_oltre_il_tetto_di_margine():
    cfg = config_conto_da_impostazioni({"conto": CONTO_FTMO})
    st = valuta_stato_challenge(cfg, 10000.0, 9595.64, 10000.0, None, None, None)
    ok, motivo = puo_aprire_nuova_posizione(cfg, st, 1, 24.2, 0.5)
    assert ok is False
    assert "margine" in motivo


def test_apertura_rifiutata_oltre_il_rischio_per_operazione():
    cfg = config_conto_da_impostazioni({"conto": CONTO_FTMO})
    st = valuta_stato_challenge(cfg, 10000.0, 9595.64, 10000.0, None, None, None)
    ok, motivo = puo_aprire_nuova_posizione(cfg, st, 1, 5.0, 2.0)
    assert ok is False
    assert "rischio operazione" in motivo


def test_apertura_consentita_dentro_tutti_i_limiti():
    """Il banco deve poter dire anche si', altrimenti non misura nulla."""
    cfg = config_conto_da_impostazioni({"conto": CONTO_FTMO})
    st = valuta_stato_challenge(cfg, 10000.0, 9595.64, 10000.0, None, None, None)
    ok, motivo = puo_aprire_nuova_posizione(cfg, st, 2, 8.0, 0.5)
    assert ok is True, motivo


def test_conto_libero_non_applica_nessun_limite():
    """La controprova: senza il blocco conto nessuno di quei rifiuti scatta."""
    cfg = config_conto_da_impostazioni({"generale": {}})
    ok, motivo = puo_aprire_nuova_posizione(cfg, {}, 99, 99.0, 9.0)
    assert ok is True
    assert "libero" in motivo


# --------------------------------------------------------------------------- capitale dichiarato
# Secondo difetto misurato lo stesso giorno, piu' silenzioso del primo. In
# valuta_e_persisti_challenge la baseline nasceva come "equity corrente" alla prima
# inizializzazione. Su una challenge da 10.000 EUR vista per la prima volta quando l'equity era
# gia' 9625, il limite del 10% diventava un floor di 8662 invece di 9000: 338 EUR di perdita in
# piu' permessi, su un conto dove sforare chiude tutto. Il capitale di una challenge e' un dato
# del contratto, non quello che si trova in cassa quando il programma guarda.


def test_capitale_iniziale_dichiarato_viene_conservato():
    cfg = config_conto_da_impostazioni({"conto": dict(CONTO_FTMO, capitale_iniziale=10000.0)})
    assert cfg["capitale_iniziale"] == 10000.0


def test_capitale_iniziale_assente_resta_none():
    cfg = config_conto_da_impostazioni({"conto": CONTO_FTMO})
    assert cfg["capitale_iniziale"] is None


def test_capitale_iniziale_invalido_resta_none():
    for valore in (0, -1, "", "no", None):
        cfg = config_conto_da_impostazioni(
            {"conto": dict(CONTO_FTMO, capitale_iniziale=valore)}
        )
        assert cfg["capitale_iniziale"] is None, valore


def test_il_capitale_dichiarato_vince_sulla_baseline_ereditata(tmp_path):
    """La prova del difetto: stato precedente con baseline 9625, capitale dichiarato 10.000."""
    import esecutore_demo_live as mod

    percorso = str(tmp_path / "STATO_CHALLENGE.json")
    oggi = mod._giorno_chiave_utc_now()
    mod.salva_stato_challenge(
        {"equity_iniziale": 9625.0, "equity_picco": 9625.0,
         "equity_start_giorno": 9625.0, "giorno_chiave": oggi},
        percorso,
    )
    cfg = config_conto_da_impostazioni({"conto": dict(CONTO_FTMO, capitale_iniziale=10000.0)})
    st = mod.valuta_e_persisti_challenge(
        cfg, {"account": {"equity": 9597.78, "balance": 9633.5, "margin": 1463.0}},
        percorso_stato=percorso,
    )
    assert st["equity_iniziale"] == 10000.0, "la baseline ereditata ha vinto sul contratto"
    # 10.000 -> 9597,78 fa -4,0222%: sul 9625 ereditato sarebbe stato -0,28%, cioe' un conto
    # che sembra quasi intatto mentre ha perso il 4%.
    assert abs(st["dd_totale_pct"] - 4.0222) < 0.001


def test_senza_capitale_dichiarato_la_baseline_resta_quella_ereditata(tmp_path):
    """La controprova: il conto libero e chi non dichiara nulla non cambiano comportamento."""
    import esecutore_demo_live as mod

    percorso = str(tmp_path / "STATO_CHALLENGE.json")
    oggi = mod._giorno_chiave_utc_now()
    mod.salva_stato_challenge(
        {"equity_iniziale": 9625.0, "equity_picco": 9625.0,
         "equity_start_giorno": 9625.0, "giorno_chiave": oggi},
        percorso,
    )
    cfg = config_conto_da_impostazioni({"conto": CONTO_FTMO})
    st = mod.valuta_e_persisti_challenge(
        cfg, {"account": {"equity": 9597.78, "balance": 9633.5, "margin": 1463.0}},
        percorso_stato=percorso,
    )
    assert st["equity_iniziale"] == 9625.0


# ------------------------------------------------------------- le basi dei limiti, dopo l'attacco
# I tre casi che OpenCode ha trovato attaccando le correzioni qui sopra, l'8 dicembre 2026. Tutti
# e tre sono lo stesso difetto della regola 18 travestito: una baseline presa da «quello che c'era
# quando ho guardato» invece che dal dato vero, e sempre nel verso che ALLARGA il limite.


def test_base_di_fase_non_cade_sul_capitale_oltre_la_prima_fase():
    """Caso di OpenCode: fase2 senza base di fase, e la fase2 veniva dichiarata SUPERATA.

    Capitale 10.000, fine fase1 reale 11.000, equity 10.500. Il profitto di fase vero e' -4,55%;
    misurato dal capitale risultava +5,0%, cioe' esattamente il target della fase2.
    """
    cfg = config_conto_da_impostazioni({"conto": dict(CONTO_FTMO, capitale_iniziale=10000.0)})
    prev = {"fase_corrente": 1, "equity_iniziale": 10000.0, "equity_picco": 11000.0,
            "equity_start_giorno": 10500.0, "giorno_chiave": "2026-12-08"}
    st = valuta_stato_challenge(cfg, 10000.0, 10500.0, 11000.0, 10500.0, "2026-12-08", prev)
    assert st["stato"] == "in_corso", "la fase2 e' stata promossa da una base sbagliata"
    assert st["profit_pct"] == 0.0
    assert st["equity_base_fase"] == 10500.0
    assert st["base_fase_ricostruita"] is True, "un dato ricostruito va dichiarato, non nascosto"


def test_base_di_fase_vera_resta_quella_vera():
    """La controprova: quando la base di fase c'e', nessuno la tocca."""
    cfg = config_conto_da_impostazioni({"conto": dict(CONTO_FTMO, capitale_iniziale=10000.0)})
    prev = {"fase_corrente": 1, "equity_iniziale": 10000.0, "equity_base_fase": 11000.0,
            "equity_picco": 11000.0, "equity_start_giorno": 10500.0,
            "giorno_chiave": "2026-12-08"}
    st = valuta_stato_challenge(cfg, 10000.0, 10500.0, 11000.0, 10500.0, "2026-12-08", prev)
    assert st["stato"] == "in_corso"
    assert abs(st["profit_pct"] - (-4.5455)) < 0.001
    assert st["base_fase_ricostruita"] is False


def test_base_di_fase_in_fase1_resta_il_capitale():
    """In fase1 la base E' il capitale: la correzione non deve cambiare questo."""
    cfg = config_conto_da_impostazioni({"conto": dict(CONTO_FTMO, capitale_iniziale=10000.0)})
    st = valuta_stato_challenge(cfg, 10000.0, 10500.0, 10500.0, 10500.0, "2026-12-08", None)
    assert st["equity_base_fase"] == 10000.0
    assert st["base_fase_ricostruita"] is False


def test_un_capitale_dichiarato_troppo_piccolo_non_allarga_il_limite(tmp_path):
    """Caso di OpenCode: capitale dichiarato 9000 su un conto da 10.000, equity 9500.

    Misurato dal capitale sbagliato, il drawdown totale risultava 0% invece del 5% vero. Il floor
    e' baseline x (1 - dd%): fra il capitale dichiarato e quello ricordato vince il MAGGIORE, cosi'
    un errore di scrittura rende il limite piu' prudente, non piu' permissivo.
    """
    import esecutore_demo_live as mod

    percorso = str(tmp_path / "STATO_CHALLENGE.json")
    oggi = mod._giorno_chiave_utc_now()
    mod.salva_stato_challenge({"equity_iniziale": 10000.0, "giorno_chiave": oggi}, percorso)
    cfg = config_conto_da_impostazioni({"conto": dict(CONTO_FTMO, capitale_iniziale=9000.0)})
    st = mod.valuta_e_persisti_challenge(
        cfg, {"account": {"equity": 9500.0, "balance": 9500.0, "margin": 0.0}},
        percorso_stato=percorso,
    )
    assert st["equity_iniziale"] == 10000.0, "il capitale troppo piccolo ha allargato il limite"
    assert abs(st["dd_totale_pct"] - 5.0) < 0.001


def test_balance_di_inizio_giornata_alza_la_base_del_giornaliero(tmp_path):
    """Il difetto che era ATTIVO: base 9625 invece del balance di inizio giornata 9962,16."""
    import esecutore_demo_live as mod

    percorso = str(tmp_path / "STATO_CHALLENGE.json")
    oggi = mod._giorno_chiave_utc_now()
    mod.salva_stato_challenge(
        {"equity_iniziale": 10000.0, "equity_start_giorno": 9625.0,
         "giorno_chiave": oggi}, percorso)
    cfg = config_conto_da_impostazioni({"conto": dict(CONTO_FTMO, capitale_iniziale=10000.0)})
    conto = {"account": {"equity": 9673.33, "balance": 9730.5, "margin": 1400.0}}

    senza = mod.valuta_e_persisti_challenge(cfg, conto, percorso_stato=percorso)
    assert senza["equity_start_giorno"] == 9625.0

    mod.salva_stato_challenge(
        {"equity_iniziale": 10000.0, "equity_start_giorno": 9625.0,
         "giorno_chiave": oggi}, percorso)
    con = mod.valuta_e_persisti_challenge(
        cfg, conto, percorso_stato=percorso, balance_inizio_giorno=9962.16)
    assert con["equity_start_giorno"] == 9962.16
    # 2,90% invece di 0,28%: dieci volte, ed e' il numero su cui si gioca il conto.
    assert abs(con["dd_giornaliero_pct"] - 2.899271) < 0.001
    assert con["dd_giornaliero_pct"] > senza["dd_giornaliero_pct"] * 5


def test_un_balance_di_giornata_piu_basso_non_abbassa_la_base(tmp_path):
    """Vale in un verso solo: la base puo' salire, mai scendere."""
    import esecutore_demo_live as mod

    percorso = str(tmp_path / "STATO_CHALLENGE.json")
    oggi = mod._giorno_chiave_utc_now()
    mod.salva_stato_challenge(
        {"equity_iniziale": 10000.0, "equity_start_giorno": 9900.0,
         "giorno_chiave": oggi}, percorso)
    cfg = config_conto_da_impostazioni({"conto": dict(CONTO_FTMO, capitale_iniziale=10000.0)})
    st = mod.valuta_e_persisti_challenge(
        cfg, {"account": {"equity": 9700.0, "balance": 9700.0, "margin": 0.0}},
        percorso_stato=percorso, balance_inizio_giorno=9500.0)
    assert st["equity_start_giorno"] == 9900.0


# ------------------------------------------------------------------- i soldi hanno il segno
# `numero()` e' un convertitore di PREZZI: scarta i negativi, come dichiara. Usato per sommare il
# realizzato di una giornata buttava via ogni perdita: +196,39 EUR invece di -231,66 EUR veri, e
# il balance di inizio giornata risultava piu' basso del reale. Lo stesso difetto, un livello
# sotto.


def test_numero_dei_prezzi_scarta_i_negativi_come_dichiara():
    import esecutore_demo_live as mod

    assert mod.numero(-228.42) is None
    assert mod.numero(0) is None
    assert mod.numero(12.5) == 12.5


def test_numero_con_segno_tiene_le_perdite():
    import esecutore_demo_live as mod

    assert mod._numero_con_segno(-228.42) == -228.42
    assert mod._numero_con_segno("-3.24") == -3.24
    assert mod._numero_con_segno(0) == 0.0
    assert mod._numero_con_segno(None) is None
    assert mod._numero_con_segno("") is None
    assert mod._numero_con_segno(True) is None
    assert mod._numero_con_segno(float("inf")) is None


def test_balance_di_inizio_giornata_somma_le_perdite(monkeypatch):
    """La ricostruzione: balance di adesso meno il realizzato di oggi, perdite comprese."""
    import esecutore_demo_live as mod

    deal = [
        {"profit": -228.42, "commission": -3.24, "swap": 0},
        {"profit": 50.0, "commission": -1.0, "swap": -0.5},
    ]
    monkeypatch.setattr(mod, "get_json", lambda url: (deal, None, None))
    # realizzato = -228.42 -3.24 +50 -1 -0.5 = -183.16
    assert abs(mod.balance_inizio_giornata(9730.5) - (9730.5 + 183.16)) < 0.01


def test_balance_di_inizio_giornata_e_none_se_lo_storico_non_risponde(monkeypatch):
    """Un dato mancante non e' un dato uguale a zero: chi chiama deve saperlo."""
    import esecutore_demo_live as mod

    monkeypatch.setattr(mod, "get_json", lambda url: (None, None, "ponte spento"))
    assert mod.balance_inizio_giornata(9730.5) is None
    monkeypatch.setattr(mod, "get_json", lambda url: ([], None, None))
    assert mod.balance_inizio_giornata(None) is None
