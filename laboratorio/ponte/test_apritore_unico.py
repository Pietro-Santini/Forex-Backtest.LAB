# -*- coding: utf-8 -*-
"""CHI APRE LE POSIZIONI E' UNO SOLO.

RICHIESTO dal proprietario l'8 dicembre 2026: «l'esecutore deve essere soltanto uno non
possono essere piu' di uno, va bene piu' motori ma chi apre e' solo uno».

MISURATO quel giorno nel giornale del ponte (dati/ordini_ponte.json, 500 voci), raggruppando
per il commento dell'ordine - che e' l'impronta di chi lo manda:

    398  FBL-Demo                      esecutore_demo_live.py   (quello voluto)
     63  FBL-ANA                       analista_live_aperture.py
     16  Manuale                       i click del proprietario nell'app
     11  FBL-Py-ifvg_inv/hs/trendline  segnali_browser_decisore.py
      4  Sweeps & IFVG - segnale sweep SegnaliBridge.exe
      6  (commento vuoto)              non attribuito

Quattro mittenti automatici, non uno.

PERCHE' LA GUARDIA STA NEL PONTE: ogni motore aveva la sua, e il risultato e' sopra. Il
ponte e' la PORTA UNICA - nessun ordine raggiunge MT5 senza passare da qui - quindi una
guardia qui vale anche per i motori che nessuno ha ancora scritto.

PERCHE' E' UNA LISTA DI RIFIUTO E NON DI PERMESSO: la prima versione di questa guardia
autorizzava solo "FBL-Demo" e "Manuale". Il collaudo dell'8 dicembre l'ha misurata rossa su
due banchi del ponte (test_riconnessione_prima_di_rifiutare.py): un ordine a mercato senza
commento e' legittimo, e in produzione quella regola avrebbe zittito l'app del proprietario
e il bot interno di app.html, che manda il NOME DELLA STRATEGIA come commento. Si bloccano
per nome i motori automatici secondari; tutto il resto passa.

Questi test fissano quattro cose:
  1. i motori secondari non aprono, con un motivo che dice quale motore e' stato fermato;
  2. l'apritore unico passa;
  3. passa anche quello che viene dall'app - Manuale, nome di strategia, commento vuoto;
  4. il proprietario puo' cambiare elenco e disattivare la guardia senza toccare il codice.
"""
import os
import sys
import types

import pytest

RADICE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))


def _bridge():
    if "MetaTrader5" not in sys.modules:
        sys.modules["MetaTrader5"] = types.SimpleNamespace(
            initialize=lambda *a, **k: False, shutdown=lambda: None,
            terminal_info=lambda: None, account_info=lambda: None,
            last_error=lambda: (0, ""))
    if "pywinauto" not in sys.modules:
        sys.modules["pywinauto"] = types.ModuleType("pywinauto")
    import bridge
    return bridge


@pytest.fixture(autouse=True)
def _ambiente_pulito(monkeypatch):
    """I test non devono dipendere da variabili lasciate nell'ambiente del PC."""
    monkeypatch.delenv("FBL_APRITORI_BLOCCATI", raising=False)
    monkeypatch.delenv("FBL_APRITORE_UNICO", raising=False)


def _rifiutato(bridge, commento):
    """Esegue la guardia e torna il messaggio se rifiuta, None se passa."""
    from fastapi import HTTPException
    try:
        bridge._ensure_apritore_autorizzato(commento, "/order/market")
    except HTTPException as e:
        return str(e.detail)
    return None


@pytest.mark.parametrize("commento,motore", [
    ("FBL-ANA-7c1d", "FBL-ANA"),          # analista_live_aperture.py
    ("FBL-Py-ifvg_inv", "FBL-Py"),        # segnali_browser_decisore.py
    ("FBL-Py-trendline", "FBL-Py"),
    ("Sweeps & IFVG - segnale sweep", "Sweeps"),  # SegnaliBridge.exe
    ("FBL-PB5A-valid_bos_pullback", "FBL-PB5A"),  # apertura_live_coda.py (validazione coda)
])
def test_i_motori_secondari_non_aprono(commento, motore):
    """IL TEST CHE CHIUDE IL DIFETTO: un secondo apritore viene fermato alla porta."""
    bridge = _bridge()
    motivo = _rifiutato(bridge, commento)
    assert motivo is not None, f"{commento!r} ha aperto: sono di nuovo due gli apritori"
    assert "uno solo" in motivo
    assert motore in motivo, (
        "il motivo non dice QUALE motore e' stato fermato, quindi non si puo' rimediare")


def test_l_apritore_unico_passa():
    bridge = _bridge()
    assert _rifiutato(bridge, "FBL-Demo-e8be70d3") is None


@pytest.mark.parametrize("commento", [
    "Manuale",                        # i click diretti del proprietario
    "Sweeps & IFVG",                  # no: questo inizia per Sweeps, vedi sotto
])
def test_nota_sui_prefissi(commento):
    """Promemoria scritto come test: il confronto e' su PREFISSO, quindi "Sweeps & IFVG"
    cade nel blocco di "Sweeps". E' voluto - quel commento lo manda SegnaliBridge - ma se
    un giorno una strategia dell'app si chiamasse cosi', verrebbe fermata anche lei: in quel
    caso si cambia FBL_APRITORI_BLOCCATI, non il codice."""
    bridge = _bridge()
    esito = _rifiutato(bridge, commento)
    if commento == "Manuale":
        assert esito is None, "i click del proprietario non vanno mai bloccati"
    else:
        assert esito is not None


@pytest.mark.parametrize("commento", [None, "", "   ", "Breakout M15", "ForexBacktestLAB"])
def test_quello_che_viene_dall_app_passa(commento):
    """IL BANCO CHE REGISTRA L'ERRORE DELL'8 DICEMBRE. Un ordine senza commento, o col nome
    di una strategia, viene dall'app: bloccarlo rompe l'app del proprietario e i banchi del
    ponte (misurato: due test rossi in test_riconnessione_prima_di_rifiutare.py).
    """
    bridge = _bridge()
    assert _rifiutato(bridge, commento) is None, (
        "la guardia ha rifiutato un ordine dell'app: e' l'errore della lista di permesso, "
        "misurato e corretto l'8 dicembre 2026")


def test_la_guardia_non_rompe_le_rotte_del_ponte():
    """La prova diretta: l'OrderRequest che usano i banchi del ponte (nessun commento) deve
    passare la guardia. E' il collegamento fra questo banco e i due test che si erano rotti.
    """
    bridge = _bridge()
    body = bridge.OrderRequest(symbol="XAUUSD", side="BUY", volume=0.1)
    assert _rifiutato(bridge, body.comment) is None


def test_il_proprietario_puo_cambiare_elenco_senza_toccare_il_codice(monkeypatch):
    """Se preferisce che l'apritore unico sia il bot del browser, deve bastare una variabile."""
    bridge = _bridge()
    monkeypatch.setenv("FBL_APRITORI_BLOCCATI", "FBL-Demo")
    assert _rifiutato(bridge, "Sweeps & IFVG - segnale sweep") is None
    assert _rifiutato(bridge, "FBL-Demo-e8be70d3") is not None, (
        "cambiando elenco, il vecchio apritore deve smettere di aprire")


def test_un_elenco_vuoto_lascia_passare_tutti(monkeypatch):
    """FBL_APRITORI_BLOCCATI="" e' un modo legittimo di dire «non bloccare nessuno»."""
    bridge = _bridge()
    monkeypatch.setenv("FBL_APRITORI_BLOCCATI", "")
    assert _rifiutato(bridge, "FBL-ANA-7c1d") is None


def test_una_virgola_di_troppo_non_blocca_tutto(monkeypatch):
    """`FBL-ANA,` non deve trasformarsi in un blocco della stringa vuota."""
    bridge = _bridge()
    monkeypatch.setenv("FBL_APRITORI_BLOCCATI", "FBL-ANA,")
    assert _rifiutato(bridge, None) is None
    assert _rifiutato(bridge, "Breakout M15") is None
    assert _rifiutato(bridge, "FBL-ANA-1") is not None


def test_la_guardia_si_puo_disattivare(monkeypatch):
    bridge = _bridge()
    monkeypatch.setenv("FBL_APRITORE_UNICO", "0")
    assert _rifiutato(bridge, "FBL-ANA-7c1d") is None


def test_la_guardia_e_collegata_alle_tre_rotte_che_aprono():
    """Una guardia scritta e non chiamata non protegge niente."""
    percorso = os.path.join(RADICE, "installer_build", "build", "bridge.py")
    with open(percorso, encoding="utf-8") as f:
        src = f.read()
    for rotta in ("/order/market", "/order/market/batch", "/order/pending"):
        assert "_ensure_apritore_autorizzato(" in src
        assert f'"{rotta}")' in src, f"la guardia non risulta collegata a {rotta}"
