"""Il ponte registra OGNI segnale candidato dei nove meccanismi di apertura del browser (pull
back, No-Wick e le sette regole del motore), accettato o scartato con il motivo. E' il primo
passo dell'unificazione: Python deve leggere i segnali VERI calcolati dall'app, non riscriverli.

Il proprietario: «non è solo questi due indicatori che dobbiamo controllare ma tutti i restanti
indicatori all'interno dell'applicazione che eseguono ordini nessuno escluso».
"""
import importlib
import os
import sys
import types

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))


class FintoMt5:
    TIMEFRAME_M1 = 1
    TIMEFRAME_M5 = 5
    TIMEFRAME_M15 = 15
    TIMEFRAME_M30 = 30
    TIMEFRAME_H1 = 60

    def account_info(self):
        return None

    def terminal_info(self):
        return types.SimpleNamespace(trade_allowed=True)

    def __getattr__(self, nome):
        if nome.startswith("TIMEFRAME_"):
            return 1
        raise AttributeError(nome)


def modulo_ponte(tmp_path):
    sys.modules["MetaTrader5"] = FintoMt5()
    for nome in list(sys.modules):
        if nome == "bridge":
            del sys.modules[nome]
    mod = importlib.import_module("bridge")
    mod.mt5 = FintoMt5()
    mod.mt5_connected = False
    mod._MT5_CREDENZIALI.update({"login": None, "password": None, "server": None})
    mod._SEGNALI_CANDIDATI_FILE = str(tmp_path / "dati" / "segnali_candidati_browser.json")
    return mod


def _candidato(mod, **extra):
    base = dict(indicatore="pullback", asset="XAUUSD", direzione="BUY",
                entry=2000.0, sl=1995.0, tp=2010.0, lots=0.1, chiave="k1", accettato=True)
    base.update(extra)
    return mod.SegnaleCandidatoRequest(**base)


def test_nessun_file_restituisce_lista_vuota(tmp_path):
    mod = modulo_ponte(tmp_path)
    r = mod.segnali_candidati_leggi()
    assert r["ok"] is True and r["voci"] == []


def test_scrittura_e_rilettura(tmp_path):
    mod = modulo_ponte(tmp_path)
    r = mod.segnali_candidato_scrivi(_candidato(mod))
    assert r["ok"] is True and r["totale"] == 1
    letto = mod.segnali_candidati_leggi()
    assert len(letto["voci"]) == 1
    assert letto["voci"][0]["indicatore"] == "pullback"
    assert letto["voci"][0]["accettato"] is True
    assert letto["voci"][0]["tempo"]  # riempito dal ponte se mancante


def test_tutti_i_nove_meccanismi_sono_accettati_dal_tipo(tmp_path):
    mod = modulo_ponte(tmp_path)
    nomi = ["pullback", "nowick", "sweep", "ifvg_sweep", "ifvg_inv",
            "trendline", "hs", "hs_retest", "triangoli"]
    for nome in nomi:
        r = mod.segnali_candidato_scrivi(_candidato(mod, indicatore=nome, chiave=nome))
        assert r["ok"] is True
    letto = mod.segnali_candidati_leggi()
    assert sorted(v["indicatore"] for v in letto["voci"]) == sorted(nomi)


def test_scarto_con_motivo_si_registra(tmp_path):
    mod = modulo_ponte(tmp_path)
    mod.segnali_candidato_scrivi(_candidato(mod, accettato=False,
                                             motivo="stop troppo vicino (2 pip, minimo 10 pip)"))
    letto = mod.segnali_candidati_leggi()
    assert letto["voci"][0]["accettato"] is False
    assert "stop troppo vicino" in letto["voci"][0]["motivo"]


def test_tetto_mille_voci(tmp_path):
    mod = modulo_ponte(tmp_path)
    mod._SEGNALI_CANDIDATI_TETTO = 5
    for i in range(8):
        mod.segnali_candidato_scrivi(_candidato(mod, chiave="k" + str(i)))
    letto = mod.segnali_candidati_leggi()
    assert len(letto["voci"]) == 5
    assert letto["voci"][-1]["chiave"] == "k7"  # le piu' vecchie si scartano, non le nuove


def test_filtro_dopo_un_tempo(tmp_path):
    mod = modulo_ponte(tmp_path)
    mod.segnali_candidato_scrivi(_candidato(mod, chiave="vecchio", tempo="2026-12-01T00:00:00Z"))
    mod.segnali_candidato_scrivi(_candidato(mod, chiave="nuovo", tempo="2026-12-02T00:00:00Z"))
    letto = mod.segnali_candidati_leggi(dopo="2026-12-01T12:00:00Z")
    assert [v["chiave"] for v in letto["voci"]] == ["nuovo"]


def test_scrittura_atomica_senza_file_temporaneo(tmp_path):
    mod = modulo_ponte(tmp_path)
    mod.segnali_candidato_scrivi(_candidato(mod))
    cartella = tmp_path / "dati"
    assert (cartella / "segnali_candidati_browser.json").exists()
    assert not (cartella / "segnali_candidati_browser.json.tmp").exists()
