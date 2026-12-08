# -*- coding: utf-8 -*-
"""ESITI_TRADE_CONDIVISI NON DEVE DIRE "ZERO TRADE" QUANDO NON HA MISURATO NIENTE.

MISURATO l'8 dicembre 2026. Il file ESITI_TRADE_CONDIVISI.json e' dichiarato nel suo stesso
campo `scopo` come «letto dal proprietario e dagli altri agenti del progetto per perfezionare i
trade futuri»: e' una fonte di verita' per chi decide.

Quel giorno conteneva:
    "conteggio_trade": 0, "metriche_aggregate": {}, "limiti": [], "trade": []
generato alle 13:12. Nessuna riga spiegava perche'. Chi lo legge conclude «non ci sono
operazioni». La verita' era un'altra: `uscita1_posizioni_chiuse.json` e `uscita2_regole.json`
NON ESISTEVANO, perche' il terminale MT5 era collegato al conto FTMO (1515430247) mentre le
operazioni erano state eseguite sul demo MetaQuotes atteso (10013846026). Non "zero trade":
"non misurato".

Lo script violava la regola scritta nella sua prima riga - «ogni dato mancante e' dichiarato
'dato non disponibile'. Nessun esito inventato» - proprio sul dato piu' importante.

Un'assenza di misura spacciata per misura e' peggio di un errore: un errore si nota.
"""
import importlib.util
import json
import os

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(QUI, "esiti_condivisi.py")


def _carica_con_cartella(cartella):
    """Carica esiti_condivisi.py puntando R a una cartella di prova: il banco non tocca
    mai i risultati veri del progetto."""
    spec = importlib.util.spec_from_file_location("esiti_condivisi_prova", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.R = str(cartella)
    return mod


def _json_scritto(cartella):
    with open(os.path.join(str(cartella), "ESITI_TRADE_CONDIVISI.json"), encoding="utf-8") as f:
        return json.load(f)


def _md_scritto(cartella):
    with open(os.path.join(str(cartella), "ESITI_TRADE_CONDIVISI.md"), encoding="utf-8") as f:
        return f.read()


def test_sorgenti_mancanti_il_file_dichiara_che_non_e_una_misura(tmp_path):
    """IL TEST CHE CHIUDE IL DIFETTO."""
    mod = _carica_con_cartella(tmp_path)
    mod.main()
    out = _json_scritto(tmp_path)

    assert out["conteggio_trade"] == 0
    assert out["utilizzabile"] is False, (
        "con le sorgenti mancanti il file si dichiarava utilizzabile: chi lo legge "
        "prende 'conteggio_trade: 0' per 'nessuna operazione'")
    assert out["limiti"], "nessun limite dichiarato: il file tace sul perche' e' vuoto"
    testo = " ".join(out["limiti"])
    assert "uscita1_posizioni_chiuse.json" in testo, (
        "i limiti non nominano la sorgente che manca, quindi non si puo' rimediare")
    assert "SORGENTE MANCANTE" in testo


def test_l_avviso_sta_in_testa_al_md_non_in_fondo(tmp_path):
    """In fondo, sotto «Limiti dichiarati», si legge dopo aver gia' creduto al numero."""
    mod = _carica_con_cartella(tmp_path)
    mod.main()
    testo = _md_scritto(tmp_path)

    assert "QUESTO FILE NON È UNA MISURA" in testo
    posizione_avviso = testo.index("QUESTO FILE NON È UNA MISURA")
    posizione_limiti = testo.index("## Limiti dichiarati")
    assert posizione_avviso < posizione_limiti, "l'avviso e' finito in fondo: si legge troppo tardi"


def test_sorgente_presente_ma_vuota_e_comunque_dichiarata(tmp_path):
    """Il file c'e' ma senza posizioni: e' lo stesso caso, non va trattato come misura."""
    with open(os.path.join(str(tmp_path), "uscita1_posizioni_chiuse.json"), "w", encoding="utf-8") as f:
        json.dump({"posizioni": [], "limiti": []}, f)
    with open(os.path.join(str(tmp_path), "uscita2_regole.json"), "w", encoding="utf-8") as f:
        json.dump({"trade": []}, f)
    mod = _carica_con_cartella(tmp_path)
    mod.main()
    out = _json_scritto(tmp_path)

    assert out["utilizzabile"] is False
    assert any("SORGENTE VUOTA" in x for x in out["limiti"]), out["limiti"]


def test_con_una_posizione_vera_il_file_torna_utilizzabile(tmp_path):
    """La guardia non deve urlare sempre: con una sorgente buona il file e' una misura."""
    with open(os.path.join(str(tmp_path), "uscita1_posizioni_chiuse.json"), "w", encoding="utf-8") as f:
        json.dump({"posizioni": [{"ticket": 153025584297, "asset": "USDJPY",
                                  "direzione": "BUY", "lotti": 0.13,
                                  "esito": "WIN", "pnl_netto_eur": 12.4}],
                   "limiti": [], "metriche": {"trade_totali": 1}}, f)
    with open(os.path.join(str(tmp_path), "uscita2_regole.json"), "w", encoding="utf-8") as f:
        json.dump({"trade": [{"ticket": 153025584297, "classifica": "buona"}]}, f)
    mod = _carica_con_cartella(tmp_path)
    mod.main()
    out = _json_scritto(tmp_path)

    assert out["conteggio_trade"] == 1
    assert out["utilizzabile"] is True, "con una sorgente buona il file deve dichiararsi misura"
    assert out["limiti"] == []
    assert "QUESTO FILE NON È UNA MISURA" not in _md_scritto(tmp_path)
