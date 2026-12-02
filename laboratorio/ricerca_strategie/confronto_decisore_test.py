"""Banco di prova — confronto_decisore.py.

Misura il comportamento con file FINTI scritti in una cartella temporanea (tmp_path):
nessuna richiesta di rete, nessuna scrittura fuori da tmp_path.
"""
from __future__ import annotations

import json
import os

import confronto_decisore as confronto


def _scrivi(path, nome, contenuto):
    percorso = os.path.join(str(path), nome)
    with open(percorso, "w", encoding="utf-8") as f:
        if isinstance(contenuto, str):
            f.write(contenuto)
        else:
            json.dump(contenuto, f, ensure_ascii=False)
    return percorso


def _decisione(indicatore="pullback", asset="EURUSD", direzione="buy",
               accettato=True, tempo="2026-12-02T10:00:00Z", chiave="k1", motivo="ACCETTATO"):
    return {
        "indicatore": indicatore, "asset": asset, "direzione": direzione,
        "chiave": chiave, "tempo": tempo, "accettato": accettato, "motivo": motivo,
    }


def _tentativo(nome_formazione="pullback", asset="EURUSD",
               timestamp_opportunita_utc="2026-12-02T10:02:00Z",
               ticket=None, esito="NON INVIATO"):
    return {
        "nome_formazione": nome_formazione, "asset": asset,
        "timestamp_opportunita_utc": timestamp_opportunita_utc,
        "ticket": ticket, "esito": esito,
    }


# --------------------------------------------------------------------------------- prove


def test_nessun_file_produce_report_che_lo_dice_chiaramente(tmp_path):
    risultato = confronto.genera_report(str(tmp_path))
    assert risultato["riepilogo"]["totale_segnali"] == 0
    assert any("Nessun file DECISIONE_FINALE_PY.json" in a for a in risultato["avvisi"])
    assert any("Nessun file REGISTRO_TRADE_LIVE.json" in a for a in risultato["avvisi"])

    percorso_md = os.path.join(str(tmp_path), "CONFRONTO_PYTHON_BROWSER.md")
    assert os.path.isfile(percorso_md)
    with open(percorso_md, "r", encoding="utf-8") as f:
        testo = f.read()
    assert "Nessun dato ancora" in testo
    assert "periodo di osservazione non e' iniziato" in testo or "non e' iniziato" in testo


def test_nessun_file_non_lancia_eccezioni(tmp_path):
    # Chiamare due volte di fila non deve mai alzare un'eccezione, anche a vuoto.
    confronto.genera_report(str(tmp_path))
    confronto.genera_report(str(tmp_path))


def test_browser_e_python_coincidono_entrambi_accettano(tmp_path):
    _scrivi(tmp_path, "DECISIONE_FINALE_PY.json", [_decisione(accettato=True)])
    _scrivi(tmp_path, "REGISTRO_TRADE_LIVE.json", {
        "tentativi": [_tentativo(ticket="12345", esito="INVIATO")]
    })
    risultato = confronto.genera_report(str(tmp_path))
    riga = risultato["righe"][0]
    assert riga["coincide"] is True
    assert riga["categoria"] == "coincide"
    assert risultato["riepilogo"]["coincidono"] == 1
    assert risultato["riepilogo"]["non_coincidono"] == 0


def test_browser_e_python_coincidono_entrambi_scartano(tmp_path):
    _scrivi(tmp_path, "DECISIONE_FINALE_PY.json", [_decisione(accettato=False, motivo="SCARTATO — RR basso")])
    _scrivi(tmp_path, "REGISTRO_TRADE_LIVE.json", {
        "tentativi": [_tentativo(ticket=None, esito="NON INVIATO")]
    })
    risultato = confronto.genera_report(str(tmp_path))
    riga = risultato["righe"][0]
    assert riga["coincide"] is True
    assert riga["categoria"] == "coincide"


def test_divergenza_python_scarta_browser_apre(tmp_path):
    _scrivi(tmp_path, "DECISIONE_FINALE_PY.json", [_decisione(accettato=False, motivo="SCARTATO — scaduto")])
    _scrivi(tmp_path, "REGISTRO_TRADE_LIVE.json", {
        "tentativi": [_tentativo(ticket="999", esito="INVIATO")]
    })
    risultato = confronto.genera_report(str(tmp_path))
    riga = risultato["righe"][0]
    assert riga["coincide"] is False
    assert riga["categoria"] == "python_scarta_browser_apre"
    assert risultato["riepilogo"]["divergenze"]["python_ha_scartato_ma_il_browser_ha_aperto"] == 1
    assert risultato["riepilogo"]["divergenze"]["python_avrebbe_accettato_ma_il_browser_ha_scartato"] == 0


def test_divergenza_python_accetta_browser_scarta(tmp_path):
    _scrivi(tmp_path, "DECISIONE_FINALE_PY.json", [_decisione(accettato=True)])
    _scrivi(tmp_path, "REGISTRO_TRADE_LIVE.json", {
        "tentativi": [_tentativo(ticket=None, esito="NON INVIATO - tetto raggiunto")]
    })
    risultato = confronto.genera_report(str(tmp_path))
    riga = risultato["righe"][0]
    assert riga["coincide"] is False
    assert riga["categoria"] == "python_accetta_browser_scarta"
    assert risultato["riepilogo"]["divergenze"]["python_avrebbe_accettato_ma_il_browser_ha_scartato"] == 1


def test_nessun_tentativo_corrispondente_e_non_verificabile(tmp_path):
    _scrivi(tmp_path, "DECISIONE_FINALE_PY.json", [_decisione(asset="XAUUSD", tempo="2026-12-02T10:00:00Z")])
    _scrivi(tmp_path, "REGISTRO_TRADE_LIVE.json", {
        "tentativi": [_tentativo(asset="EURUSD")]  # asset diverso: nessun collegamento plausibile
    })
    risultato = confronto.genera_report(str(tmp_path))
    riga = risultato["righe"][0]
    assert riga["coincide"] is None
    assert riga["categoria"] == "non_verificabile"
    assert risultato["riepilogo"]["non_verificabili"] == 1


def test_tempo_troppo_distante_e_non_verificabile(tmp_path):
    _scrivi(tmp_path, "DECISIONE_FINALE_PY.json", [_decisione(tempo="2026-12-02T10:00:00Z")])
    _scrivi(tmp_path, "REGISTRO_TRADE_LIVE.json", {
        "tentativi": [_tentativo(timestamp_opportunita_utc="2026-12-02T12:00:00Z")]  # 2 ore dopo
    })
    risultato = confronto.genera_report(str(tmp_path))
    riga = risultato["righe"][0]
    assert riga["categoria"] == "non_verificabile"


def test_tabella_markdown_contiene_le_colonne_richieste(tmp_path):
    _scrivi(tmp_path, "DECISIONE_FINALE_PY.json", [_decisione()])
    _scrivi(tmp_path, "REGISTRO_TRADE_LIVE.json", {"tentativi": [_tentativo(ticket="1", esito="INVIATO")]})
    confronto.genera_report(str(tmp_path))
    with open(os.path.join(str(tmp_path), "CONFRONTO_PYTHON_BROWSER.md"), "r", encoding="utf-8") as f:
        testo = f.read()
    for colonna in ("Data/ora", "Asset", "Indicatore", "Direzione", "Browser",
                     "Python (decisore)", "Coincide", "Motivo quando scartano"):
        assert colonna in testo
    # Legenda per un lettore non programmatore + dichiarazione di sola lettura
    assert "sola lettura" in testo
    assert "Coincide: no" in testo or "coincide: no" in testo.lower()


def test_json_ha_gli_stessi_numeri_del_riepilogo_del_markdown(tmp_path):
    _scrivi(tmp_path, "DECISIONE_FINALE_PY.json", [
        _decisione(chiave="k1", accettato=True),
        _decisione(chiave="k2", accettato=False, asset="XAUUSD", tempo="2026-12-02T11:00:00Z"),
    ])
    _scrivi(tmp_path, "REGISTRO_TRADE_LIVE.json", {"tentativi": [
        _tentativo(ticket="1", esito="INVIATO"),
        _tentativo(asset="XAUUSD", timestamp_opportunita_utc="2026-12-02T11:01:00Z", ticket=None, esito="NON INVIATO"),
    ]})
    risultato = confronto.genera_report(str(tmp_path))
    with open(os.path.join(str(tmp_path), "CONFRONTO_PYTHON_BROWSER.json"), "r", encoding="utf-8") as f:
        da_file = json.load(f)
    assert da_file["riepilogo"] == risultato["riepilogo"]
    with open(os.path.join(str(tmp_path), "CONFRONTO_PYTHON_BROWSER.md"), "r", encoding="utf-8") as f:
        md = f.read()
    assert f"Segnali totali confrontati: {risultato['riepilogo']['totale_segnali']}" in md
    assert f"Coincidono (stesso verdetto): {risultato['riepilogo']['coincidono']}" in md


def test_scrittura_atomica_nessun_file_tmp_residuo(tmp_path):
    _scrivi(tmp_path, "DECISIONE_FINALE_PY.json", [_decisione()])
    _scrivi(tmp_path, "REGISTRO_TRADE_LIVE.json", {"tentativi": [_tentativo(ticket="1", esito="INVIATO")]})
    confronto.genera_report(str(tmp_path))
    nomi = os.listdir(str(tmp_path))
    assert not any(nome.endswith(".tmp") for nome in nomi)
    assert "CONFRONTO_PYTHON_BROWSER.md" in nomi
    assert "CONFRONTO_PYTHON_BROWSER.json" in nomi


def test_json_decisione_corrotto_non_crasha_e_lo_dichiara(tmp_path):
    _scrivi(tmp_path, "DECISIONE_FINALE_PY.json", "{questo non e' json valido")
    risultato = confronto.genera_report(str(tmp_path))
    assert risultato["riepilogo"]["totale_segnali"] == 0
    assert any("corrotto" in a.lower() for a in risultato["avvisi"])


def test_json_registro_corrotto_non_crasha_e_lo_dichiara(tmp_path):
    _scrivi(tmp_path, "DECISIONE_FINALE_PY.json", [_decisione()])
    _scrivi(tmp_path, "REGISTRO_TRADE_LIVE.json", "[]")  # non e' un oggetto con 'tentativi'
    risultato = confronto.genera_report(str(tmp_path))
    assert any("corrotto" in a.lower() for a in risultato["avvisi"])
    # Senza tentativi leggibili, il segnale non e' verificabile (non crasha).
    assert risultato["righe"][0]["categoria"] == "non_verificabile"


def test_decisione_senza_campi_minimi_non_verificabile_senza_crash(tmp_path):
    decisione_incompleta = {"indicatore": None, "asset": None, "tempo": None, "accettato": True}
    _scrivi(tmp_path, "DECISIONE_FINALE_PY.json", [decisione_incompleta])
    _scrivi(tmp_path, "REGISTRO_TRADE_LIVE.json", {"tentativi": [_tentativo()]})
    risultato = confronto.genera_report(str(tmp_path))
    assert risultato["righe"][0]["categoria"] == "non_verificabile"
