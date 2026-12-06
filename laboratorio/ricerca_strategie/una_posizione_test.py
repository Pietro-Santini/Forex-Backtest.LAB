"""Regola §12 — una sola posizione aperta per (strategia, asset), salvo scaletta TP.

Prove comportamentali dell'esecutore demo: nessun ordine viene inviato, nessun
processo viene riavviato, nessun file fuori da ``risultati/`` viene toccato.
La maggior parte delle prove usa funzioni pure (``valuta``, ``prepara_regola_unica``):
il conto finto e le posizioni finte non generano alcuna POST.
"""
from __future__ import annotations

import importlib
import json
import os
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
if str(QUI) not in sys.path:
    sys.path.insert(0, str(QUI))

mod = importlib.import_module("esecutore_demo_live")
loop = importlib.import_module("esecutore_demo_loop")

BARRA = "2026-11-30T01:45:00Z"
ALTRA_BARRA = "2026-11-30T02:00:00Z"


def opp(**campi) -> dict:
    """Opportunita' XAUUSD valida, con dati minimi della regola §12."""
    base = {
        "timestamp_utc": "2026-11-30T01:52:41Z",
        "barra_utc": BARRA,
        "asset": "XAUUSD",
        "timeframe": "M15",
        "sessione": "London (07-16 UTC)",
        "nome_formazione": "choch_mss",
        "direzione": 1,
        "in_formazione": True,
        "livelli": {},
        "entry": 3690.0,
        "sl": 3680.0,
        "tp": 3710.0,
        "rr": 2.0,
        "pip_size": 0.01,
        "valore_unita_euro": 100.0,
        "checklist": {"passo_01": {"esito": "ok", "nota": "prova"}},
    }
    base.update(campi)
    return base


def eur(**campi) -> dict:
    # distanza stop 0.183% (> pavimento 0.10% guardia Cap.4) e rr=2.0
    base = opp(asset="EURUSD", entry=1.0900, sl=1.0880, tp=1.0940,
               pip_size=0.0001, valore_unita_euro=92000.0, rr=2.0)
    base.update(campi)
    return base


def prezzi() -> dict:
    return {
        "XAUUSD": {"prezzo": 3690.0, "timestamp_utc": BARRA, "fonte": "prova"},
        "EURUSD": {"prezzo": 1.09, "timestamp_utc": BARRA, "fonte": "prova"},
    }


def reg_riga(ticket: int, segnale: dict | None = None, targets=None) -> dict:
    """Nota di apertura del registro: ticket + strategia + famiglia del segnale."""
    segnale = segnale or opp()
    riga = {
        "ticket": ticket,
        "id_opportunita": f"fbl{ticket:08d}",
        "ordine_commento": f"FBL-Demo-fbl{ticket:06d}",
        "asset": segnale.get("asset"),
        "nome_formazione": segnale.get("nome_formazione"),
        "barra_utc": segnale.get("barra_utc"),
        "direzione": segnale.get("direzione"),
        "direzione_testo": "LONG" if segnale.get("direzione") == 1 else "SHORT",
        "esito": "INVIATO",
        "esito_finale": "APERTO",
    }
    if targets is not None:
        riga["scaletta_tp_targets"] = list(targets)
    return riga


def registro(*righe: dict) -> dict:
    return {"schema": "prova", "tentativi": list(righe)}


def posizione(ticket: int, asset: str = "XAUUSD", commento: str | None = None) -> dict:
    return {
        "ticket": ticket,
        "symbol": asset,
        "comment": commento if commento is not None else f"FBL-Demo-fbl{ticket:06d}",
        "bid": 3689.9 if asset == "XAUUSD" else 1.0899,
        "ask": 3690.1 if asset == "XAUUSD" else 1.0901,
    }


def valuta_segnale(segnale: dict, posizioni=None, reg=None, visti=None) -> dict:
    """Chiama ``valuta`` con parametri sicuri e DRY-RUN (nessuna POST)."""
    return mod.valuta(segnale, prezzi(), {}, 10, 0, 10000.0, {},
                      posizioni, reg, visti)


# --------------------------------------------------------------------------- prove


def test_una_posizione_aperta_blocca_secondo_segnale():
    """Una posizione aperta per choch_mss|XAUUSD vieta la seconda sullo stesso segnale."""
    reg = registro(reg_riga(111))
    riga = valuta_segnale(opp(), [posizione(111)], reg)
    atteso = "NON INVIATO — già una posizione aperta per choch_mss|XAUUSD (asset=XAUUSD); multiple solo con scaletta TP dichiarata"
    assert riga["esito"] == "NON INVIATO"
    assert riga["motivo"] == atteso
    assert riga["strategia"] == "choch_mss|XAUUSD"
    assert riga["posizioni_aperte_strategia"] == 1
    assert riga["invio_tentato"] is False


def test_scaletta_tp_dichiarata_consente_due_posizioni():
    """Con TP1/TP2 dichiarati sullo stesso segnale la seconda posizione e' ammessa."""
    reg = registro(reg_riga(111, targets=[3710.0, 3720.0]))
    segnale = opp(tps=[3720.0, 3730.0])
    riga = valuta_segnale(segnale, [posizione(111)], reg)
    assert riga["esito"] in ("DRY-RUN", "INVIATO")
    assert riga["campo_scaletta_tp_usato"] == "tps"
    assert riga["scaletta_tp_targets"] == [3720.0, 3730.0]
    assert riga["posizioni_aperte_strategia"] == 1
    assert "già una posizione aperta" not in riga["motivo"]


def test_stesso_segnale_ricalcolato_bloccato():
    """Il ricalcolo dello stesso segnale (barra/direzione/strategia) non apre di nuovo."""
    vecchio = opp()
    reg = registro(reg_riga(222, vecchio))
    visti = mod.indici_segnale_gia_processati(reg)
    assert mod.id_segnale(vecchio) in visti
    ricalcolato = opp(timestamp_utc="2026-11-30T01:59:00Z", lotti_ipotetici=0.5)
    riga = valuta_segnale(ricalcolato, [], reg, visti)
    assert riga["esito"] == "NON INVIATO"
    assert "segnale ricalcolato" in riga["motivo"]
    assert riga["id_segnale"] == mod.id_segnale(vecchio)


def test_stesso_segnale_duplicato_nel_file_rimosso(tmp_path, monkeypatch):
    """In carica_opportunita il dedup usa la chiave §12, non l'indice relativo."""
    percorso = tmp_path / "OPPORTUNITA_LIVE.json"
    percorso.write_text(json.dumps([
        opp(indice_barra=1),
        opp(indice_barra=987, timestamp_utc="2026-11-30T02:00:00Z"),
    ]), encoding="utf-8")
    monkeypatch.setattr(mod, "P_OPPORTUNITA", str(percorso))
    uniche, duplicate, errore = mod.carica_opportunita()
    assert errore is None
    assert len(uniche) == 1
    assert duplicate == 1


def test_asset_diverso_eammesso():
    """La posizione XAUUSD non blocca lo stesso indicatore su EURUSD."""
    reg = registro(reg_riga(333, opp()))
    riga = valuta_segnale(eur(), [posizione(333)], reg)
    assert riga["esito"] in ("DRY-RUN", "INVIATO")
    assert riga["strategia"] == "choch_mss|EURUSD"


def test_dati_mancanti_bloccati_con_motivo():
    """Senza tempo assoluto, direzione, nome o asset: blocco con motivo esplicito."""
    casi = [
        opp(barra_utc=None, indice_barra=14),
        opp(nome_formazione=None, regola=None),
        opp(asset=""),
    ]
    for segnale in casi:
        riga = valuta_segnale(segnale, [], registro())
        assert riga["esito"] == "NON INVIATO", segnale
        assert "dati mancanti per la regola" in riga["motivo"], riga["motivo"]


def test_conto_reale_blocca_linvio(monkeypatch):
    """Con trade_mode=1 e reale=True nessun ordine viene inviato."""
    def falso_get(url):
        if "/health" in url:
            return {"status": "ok"}, {}, None
        if "/account" in url:
            return {"login": "10013846026", "server": "MetaQuotes-Demo",
                    "trade_mode": 1, "reale": True, "equity": 10000, "currency": "EUR"}, {}, None
        return None, {}, "url non prevista"

    monkeypatch.setattr(mod, "get_json", falso_get)
    verifica = mod.verifica_conto()
    assert verifica["ok"] is False
    assert any("trade_mode" in m for m in verifica["motivi"])
    assert any("reale" in m for m in verifica["motivi"])

    chiamate = []

    def falso_post(url, corpo):
        chiamate.append((url, corpo))
        raise AssertionError("POST non autorizzata")

    monkeypatch.setattr(mod, "MODALITA", "LIVE")
    monkeypatch.setattr(mod, "post_json", falso_post)
    riga = valuta_segnale(opp(), [], registro())
    esito = mod.riga_finale(riga)
    assert esito["esito"] == "SCARTATO"
    assert "verifica DEMO" in esito["motivo"]
    assert chiamate == []


def test_nessun_post_non_autorizzato_in_dry_run(monkeypatch):
    """In DRY-RUN post_json rifiuta e riga_finale non tenta alcun invio."""
    monkeypatch.setattr(mod, "MODALITA", "DRY-RUN")
    with pytest.raises(RuntimeError, match="DRY-RUN"):
        mod.post_json(f"{mod.BRIDGE}/order/market", {"symbol": "XAUUSD"})

    def falso_post(url, corpo):
        raise AssertionError("POST chiamata in DRY-RUN")

    monkeypatch.setattr(mod, "post_json", falso_post)
    riga = valuta_segnale(opp(), [], registro())
    esito = mod.riga_finale(riga)
    assert esito["esito"] == "DRY-RUN"
    assert "nessun POST" in esito["motivo"]
    assert esito["invio_tentato"] is False


def test_dedup_per_ticket():
    """Lo stesso ticket letto due volte in /positions conta come una posizione sola."""
    reg = registro(reg_riga(444))
    doppio = [posizione(444), posizione(444)]
    assert mod.posizioni_uniche(doppio, reg) == [doppio[0]]
    assert mod.conta_posizioni_per_strategia(doppio, reg) == {"choch_mss|XAUUSD": 1}
    due = [posizione(444), posizione(445)]
    reg2 = registro(reg_riga(444), reg_riga(445))
    assert mod.conta_posizioni_per_strategia(due, reg2) == {"choch_mss|XAUUSD": 2}


def test_chiave_tempo_assoluto_non_indice_relativo():
    """La chiave cambia con tempo assoluto, direzione o strategia; non con l'indice."""
    a = opp(indice_barra=1)
    b = opp(indice_barra=987, timestamp_utc="2026-11-30T01:59:00Z")
    assert mod.tempo_assoluto_candela(a) == BARRA
    assert mod.id_segnale(a) == mod.id_segnale(b)
    assert mod.chiave_strategia(a) == "choch_mss|XAUUSD"
    assert mod.id_segnale(opp(barra_utc=ALTRA_BARRA)) != mod.id_segnale(a)
    assert mod.id_segnale(opp(direzione=-1, entry=3690.0, sl=3700.0, tp=3670.0)) != mod.id_segnale(a)
    assert mod.id_segnale(opp(nome_formazione="equal_highs")) != mod.id_segnale(a)
    # un indice relativo da solo NON e' un tempo assoluto
    assert mod.tempo_assoluto_candela({"indice_barra": 12, "barra_relativa": 12}) is None


def test_coesistenza_con_tetto_per_asset():
    """Il tetto per asset resta prioritario e convive con la regola 12 (default 10, configurabile)."""
    # Tetto per asset raggiunto (10): blocca per tetto asset.
    tickets = list(range(500, 510))
    reg = registro(*[reg_riga(tk) for tk in tickets])
    pos = [posizione(tk) for tk in tickets]
    assert mod.conta_posizioni_per_asset(pos) == {"XAUUSD": 10}
    riga = mod.valuta(opp(), prezzi(), {}, 10, 0, 10000.0, {"XAUUSD": 10}, pos, reg, None)
    assert riga["esito"] == "NON INVIATO"
    assert mod.motivo_tetto_asset("XAUUSD", 10) in riga["motivo"]
    # Sotto il tetto per asset ma con la stessa strategia aperta: decide la regola 12.
    pos4 = pos[:4]
    reg4 = registro(*[reg["tentativi"][i] for i in range(4)])
    riga4 = mod.valuta(opp(), prezzi(), {}, 10, 0, 10000.0, {"XAUUSD": 4}, pos4, reg4, None)
    assert "posizione aperta per choch_mss|XAUUSD" in riga4["motivo"]


def test_scaletta_con_un_solo_target_non_basta():
    """Un `tps` con un solo target non autorizza la seconda posizione."""
    reg = registro(reg_riga(111))
    riga = valuta_segnale(opp(tps=[3710.0]), [posizione(111)], reg)
    assert riga["esito"] == "NON INVIATO"
    assert "già una posizione aperta" in riga["motivo"]
    assert riga["campo_scaletta_tp_usato"] == "tps"
    assert riga["scaletta_tp_targets"] == [3710.0]


def test_tp_singolo_non_e_scaletta():
    """Il campo `tp` (target unico) non deve mai essere scambiato per una scaletta."""
    targets, campo = mod.scaletta_tp(opp(tp=3710.0))
    assert targets == [] and campo is None
    reg = registro(reg_riga(111))
    riga = valuta_segnale(opp(), [posizione(111)], reg)
    assert riga["esito"] == "NON INVIATO"


def test_altri_campi_scaletta_dichiarati():
    """`scaletta` e i campi separati tp1/tp2 sono ammessi e il campo usato e' dichiarato."""
    reg = registro(reg_riga(111, targets=[3710.0, 3720.0]))
    a = valuta_segnale(opp(scaletta="TP1 3710; TP2 3720"), [posizione(111)], reg)
    assert a["esito"] in ("DRY-RUN", "INVIATO")
    assert a["campo_scaletta_tp_usato"] == "scaletta"
    b = valuta_segnale(opp(tp1=3710.0, tp2=3720.0, tp=3720.0), [posizione(111)], reg)
    assert b["esito"] in ("DRY-RUN", "INVIATO")
    assert b["campo_scaletta_tp_usato"] == "tp1,tp2,..."


def test_scaletta_deve_appartenere_allo_stesso_segnale():
    """Con scaletta ma posizione aperta su un'altra candela: blocco, non multiple libere."""
    reg = registro(reg_riga(111, opp(barra_utc=ALTRA_BARRA), targets=[3710.0, 3720.0]))
    riga = valuta_segnale(opp(tps=[3710.0, 3720.0]), [posizione(111)], reg)
    assert riga["esito"] == "NON INVIATO"
    assert "non appartengono allo stesso segnale" in riga["motivo"]


class _Esci(BaseException):
    """BaseException: il loop cattura `Exception` e altrimenti non si fermerebbe."""


class _RispostaPonte:
    """Finto GET /impostazioni-bot: bytes e context manager, nessuna rete."""

    def __init__(self, dati):
        self._corpo = json.dumps({"ok": True, "dati": dati}).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def read(self):
        return self._corpo


class _AmbientePulito:
    """Solo `environ`: nessuna variabile FBL dell'ambiente del PC entra nel figlio."""

    environ = {"PATH": ""}


def _giro_loop(monkeypatch, tmp_path, risposta=None):
    """Un giro solo di loop.main(): endpoint finto, figlio finto, nessun file o rete veri.

    `risposta` e' il `dati` di GET /impostazioni-bot, oppure None se il ponte e' spento.
    Ritorna l'ambiente che main() passerebbe al processo figlio.
    """
    catturato = {}

    def falso_urlopen(url, timeout=None):
        assert str(url).endswith("/impostazioni-bot"), (
            "il loop deve chiedere solo /impostazioni-bot: " + str(url))
        if risposta is None:
            raise OSError("ponte spento (finto)")
        return _RispostaPonte(risposta)

    def falso_run(comando, **kwargs):
        catturato.update(kwargs["env"])
        raise _Esci

    monkeypatch.setattr(loop.urllib.request, "urlopen", falso_urlopen)
    monkeypatch.setattr(loop.subprocess, "run", falso_run)
    monkeypatch.setattr(loop.time, "sleep", lambda _: None)
    monkeypatch.setattr(loop, "LOG", str(tmp_path / "loop.log"))
    monkeypatch.setattr(loop, "os", _AmbientePulito)
    with pytest.raises(_Esci):
        loop.main()
    return catturato


def test_loop_forza_variabile_e_non_rimette_riprezzatura(monkeypatch, tmp_path):
    """Ponte muto: restano i valori PREDEFINITI del loop.

    MISURATO il 3 dicembre 2026: senza endpoint finto main() leggeva il ponte VERO
    del PC e il risultato cambiava con le impostazioni salvate dal proprietario.
    """
    catturato = _giro_loop(monkeypatch, tmp_path, risposta=None)
    assert catturato.get("FBL_UNA_POSIZIONE_PER_STRATEGIA") == "1"
    assert "FBL_RIPREZZA" not in catturato
    # le altre variabili del loop non sono cambiate
    assert catturato.get("FBL_ORDINI_DEMO") == "1"
    assert catturato.get("FBL_MAX_POSIZIONI_APERTE") == "100"
    assert catturato.get("FBL_MAX_ORDINI_GIORNO") == "500"


def test_loop_tetto_zero_salvato_arriva_al_processo_figlio(monkeypatch, tmp_path):
    """Tetto 0 salvato nel pannello = nessun tetto: al figlio va 0, non il default 500."""
    catturato = _giro_loop(
        monkeypatch, tmp_path,
        risposta={"master": True, "generale": {"tettoGiornaliero": 0}},
    )
    assert catturato.get("FBL_MAX_ORDINI_GIORNO") == "0"
    assert catturato.get("FBL_UNA_POSIZIONE_PER_STRATEGIA") == "1"
    assert "FBL_RIPREZZA" not in catturato


def test_loop_tetto_giornaliero_salvato_non_e_riscritto(monkeypatch, tmp_path):
    """Un tetto salvato qualunque passa tale e quale: nessun 0 o 500 scritto a mano."""
    catturato = _giro_loop(
        monkeypatch, tmp_path,
        risposta={"master": True, "generale": {"tettoGiornaliero": 7}},
    )
    assert catturato.get("FBL_MAX_ORDINI_GIORNO") == "7"


def test_main_dry_run_zero_post(tmp_path, monkeypatch):
    """Una corsa completa in DRY-RUN: nessuna POST, nessun ticket, file solo in risultati/."""
    def falso_get(url):
        if "/health" in url:
            return {"status": "ok", "mt5_account": {"login": "10013846026", "server": "MetaQuotes-Demo"}}, {}, None
        if "/account" in url:
            return {"login": "10013846026", "server": "MetaQuotes-Demo", "trade_mode": 0,
                    "reale": False, "equity": 10000.0, "balance": 10000.0, "currency": "EUR"}, {}, None
        if "/positions" in url:
            return [], {}, None
        if "/history_deals" in url:
            return [], {}, None
        if "/history" in url:
            return {"ok": True, "digits": 2, "utc_offset_seconds_applied": 7200,
                    "candles": [{"time": 1764474300, "close": 3690.0}]}, {}, None
        return None, {}, "url non prevista"

    monkeypatch.setattr(mod, "get_json", falso_get)
    monkeypatch.setattr(mod, "MODALITA", "DRY-RUN")
    monkeypatch.setattr(mod, "RIPREZZA", False)
    monkeypatch.setattr(mod, "POST_CHIAMATE", 0)
    monkeypatch.setattr(mod, "P_OPPORTUNITA", str(tmp_path / "OPPORTUNITA_LIVE.json"))
    monkeypatch.setattr(mod, "P_VALID_MD", str(tmp_path / "VALIDAZIONI_LIVE_SALE.md"))
    monkeypatch.setattr(mod, "P_VALID_JSON", str(tmp_path / "VALIDAZIONI_LIVE_SALE.json"))
    # isolation completa (lezione 19): i file nuovi del registro - giornale ESITI_POST e
    # rifiuti ponte - vanno messi nella cartella temporanea. Altrimenti la riparazione dal
    # giornale legge il file VIVO del proprietario e marca INVIATO un ordine DRY-RUN.
    for nome in ("P_REG_JSON", "P_REG_MD", "P_REG_CSV", "P_REPORT",
                 "P_ESITI_POST", "P_RIFIUTI_JSON", "P_RIFIUTI_MD"):
        monkeypatch.setattr(mod, nome, str(tmp_path / f"{nome}.out"))
    (tmp_path / "OPPORTUNITA_LIVE.json").write_text(json.dumps([opp()]), encoding="utf-8")

    assert mod.main() == 0
    assert mod.POST_CHIAMATE == 0
    registro_scritto = json.loads((tmp_path / "P_REG_JSON.out").read_text(encoding="utf-8"))
    assert registro_scritto["tentativi"]
    assert all(not t.get("invio_tentato") and not t.get("ticket")
               for t in registro_scritto["tentativi"])
    assert all(t.get("strategia") == "choch_mss|XAUUSD" for t in registro_scritto["tentativi"])


def test_eccedenze_preesistenti_restano_fuori_regola_senza_chiuderle(monkeypatch):
    """Le 10 posizioni GBPUSD pre-esistenti non vengono chiuse: solo nuovi rifiuti (tetto default 10)."""
    monkeypatch.setattr(mod, "POST_CHIAMATE", 0)
    pos = [posizione(900 + i, "GBPUSD") for i in range(10)]
    assert mod.conta_posizioni_per_asset(pos)["GBPUSD"] == 10
    riga = mod.valuta(opp(asset="GBPUSD", entry=1.30, sl=1.29, tp=1.32),
                      {"GBPUSD": {"prezzo": 1.30, "timestamp_utc": BARRA, "fonte": "prova"}},
                      {}, 10, 0, 10000.0, {"GBPUSD": 10}, pos, None, None)
    assert riga["esito"] == "NON INVIATO"
    assert mod.motivo_tetto_asset("GBPUSD", 10) in riga["motivo"]
    assert mod.POST_CHIAMATE == 0  # nessuna chiusura, nessun invio
