# -*- coding: utf-8 -*-
"""Il server come porta unica: il PC si presenta, il server sa dov'e' e gli gira le richieste.

RICHIESTO dal proprietario (7 ottobre 2026): dal telefono si scrive SOLO il nome del server, non
piu' il nome e la chiave del computer. MT5 pero' gira sul PC, quindi il server deve sapere dov'e'
quel computer: glielo dice il PC stesso.
"""
import importlib
import json
import os
import sys

import pytest
from fastapi.testclient import TestClient

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(os.path.dirname(QUI))
sys.path.insert(0, os.path.join(RADICE, "installer_build", "build"))


@pytest.fixture()
def server(tmp_path, monkeypatch):
    """Il ponte del server, con i suoi dati in una cartella usa e getta."""
    monkeypatch.setenv("FBL_DATI", str(tmp_path))
    monkeypatch.setenv("FBL_ACCESSO_FILE", str(tmp_path / "accesso_remoto.json"))
    (tmp_path / "accesso_remoto.json").write_text(
        json.dumps({"rete": True, "chiave": "chiave-del-server"}), encoding="utf-8")
    sys.path.insert(0, os.path.join(RADICE, "server_oracle"))
    import ponte_server
    importlib.reload(ponte_server)
    return ponte_server, _cliente(ponte_server)


def _cliente(mod):
    """Un cliente che si presenta con la chiave, come fa il telefono.

    Senza chiave il server risponde 403 a tutto, ed e' giusto cosi': le prove devono passare dalla
    stessa porta da cui passa l'app, altrimenti proverebbero una strada che nessuno percorre.
    """
    cli = TestClient(mod.app)
    vero = cli.request

    def con_chiave(metodo, url, **kw):
        # httpx passa params=None ESPLICITO: un setdefault non scatterebbe mai, e la chiave non
        # verrebbe aggiunta. Costato un quarto d'ora di 403 incomprensibili.
        p = kw.get("params") or {}
        kw["params"] = {**p, "chiave": "chiave-del-server"} if isinstance(p, dict) else p
        return vero(metodo, url, **kw)

    cli.request = con_chiave
    return cli


def test_prima_che_qualcuno_si_registri_non_si_inventa_un_pc(server):
    _, cli = server
    r = cli.get("/pc")
    assert r.status_code == 200
    assert r.json()["registrato"] is False
    # E una richiesta per il PC non deve fingere: deve dire che non c'e'.
    assert cli.get("/pc/health").status_code == 503


def test_il_pc_si_presenta_e_da_quel_momento_il_server_sa_dove_sta(server):
    mod, cli = server
    r = cli.post("/pc/registra", json={"host": "casa-pc.tail83d918.ts.net", "chiave": "chiave-del-pc"})
    assert r.status_code == 200, r.text
    d = cli.get("/pc").json()
    assert d["registrato"] is True
    assert d["host"] == "casa-pc.tail83d918.ts.net"
    # La chiave del PC NON esce dal server: al telefono non serve, le richieste le gira il server.
    assert "chiave" not in d
    # E si vede anche nello stato generale, cosi' il telefono sa subito se aspettarsi MT5.
    assert cli.get("/health").json()["pc"]["registrato"] is True


def test_un_nome_che_non_e_tailscale_si_rifiuta(server):
    _, cli = server
    # Un indirizzo IP non va: il collegamento e' in https e il certificato vale per il NOME.
    assert cli.post("/pc/registra", json={"host": "100.1.2.3", "chiave": "k"}).status_code == 400
    assert cli.post("/pc/registra", json={"host": "casa.ts.net", "chiave": ""}).status_code == 400


def test_la_registrazione_sopravvive_al_riavvio_del_server(server, tmp_path):
    mod, cli = server
    cli.post("/pc/registra", json={"host": "casa-pc.tail1.ts.net", "chiave": "k"})
    # Il server riparte (Docker, riavvio automatico): il PC non deve ripresentarsi ogni volta.
    importlib.reload(mod)
    cli2 = _cliente(mod)      # anche dopo il riavvio ci si presenta con la chiave
    assert cli2.get("/pc").json()["host"] == "casa-pc.tail1.ts.net"


def test_se_il_pc_non_risponde_lo_dice_senza_accusare_il_server(server, monkeypatch):
    mod, cli = server
    cli.post("/pc/registra", json={"host": "casa-pc.tail1.ts.net", "chiave": "k"})

    import httpx

    class ClienteCheFallisce:
        def __init__(self, *a, **k): pass
        async def __aenter__(self): return self
        async def __aexit__(self, *a): return False
        async def request(self, *a, **k): raise httpx.ConnectError("spento")

    monkeypatch.setattr(httpx, "AsyncClient", ClienteCheFallisce)
    r = cli.get("/pc/health")
    assert r.status_code == 502
    assert "computer non risponde" in r.json()["detail"]


def test_il_server_gira_la_porta_giusta(server, monkeypatch):
    """Ogni porta del PC ha la sua strada: 8000 ordini, 8001 grafico, 8769 segnali.

    Il grafico sta sulla 8001: finche' il server girava solo la 8000, dal telefono il grafico
    diceva "nessuna risposta" e non c'era modo di accorgersi del perche'.
    """
    mod, cli = server
    cli.post("/pc/registra", json={"host": "casa-pc.tail1.ts.net", "chiave": "k"})

    import httpx
    visti = []

    class ClienteFinto:
        def __init__(self, *a, **k):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

        async def request(self, metodo, url, **kw):
            visti.append(url)
            return httpx.Response(200, json={"ok": True})

    monkeypatch.setattr(httpx, "AsyncClient", ClienteFinto)

    cli.get("/pc/8001/health")
    cli.get("/pc/8769/health")
    cli.get("/pc/health")            # senza porta = ordini, com'era prima
    assert visti == ["https://casa-pc.tail1.ts.net:8001/health",
                     "https://casa-pc.tail1.ts.net:8769/health",
                     "https://casa-pc.tail1.ts.net:8000/health"]


def test_una_get_inoltrata_non_legge_mai_il_corpo_della_richiesta(server, monkeypatch):
    """MISURATO (2 dicembre 2026): dal telefono "Ordini" e "Grafico" restavano senza risposta per
    sempre. Causa trovata: `_inoltra` chiamava SEMPRE `await request.body()`, anche per le GET
    (che non ne hanno mai uno) - con piu' middleware impilati davanti, leggere un corpo che non
    arriva mai puo' restare in attesa all'infinito. Qui si misura che una GET passi content=b""
    all'inoltro verso il PC, senza mai chiamare request.body() (sorvegliato sostituendolo con
    una funzione che fa fallire la prova se viene chiamata)."""
    mod, cli = server
    cli.post("/pc/registra", json={"host": "casa-pc.tail1.ts.net", "chiave": "k"})

    import httpx
    corpi_visti = []

    class ClienteFinto:
        def __init__(self, *a, **k):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *a):
            return False

        async def request(self, metodo, url, **kw):
            corpi_visti.append(kw.get("content"))
            return httpx.Response(200, json={"ok": True})

    monkeypatch.setattr(httpx, "AsyncClient", ClienteFinto)

    async def _non_deve_mai_essere_chiamata(self):
        raise AssertionError("una GET non deve mai leggere il corpo della richiesta")

    from starlette.requests import Request as _Request
    monkeypatch.setattr(_Request, "body", _non_deve_mai_essere_chiamata)

    r = cli.get("/pc/8000/positions")
    assert r.status_code == 200
    assert corpi_visti == [b""]


def test_una_porta_non_prevista_si_rifiuta(server):
    """Il server non deve diventare un passaggio verso una porta qualunque del PC."""
    _, cli = server
    cli.post("/pc/registra", json={"host": "casa-pc.tail1.ts.net", "chiave": "k"})
    assert cli.get("/pc/22/health").status_code == 400
    assert cli.get("/pc/3389/health").status_code == 400


def test_il_canale_dal_vivo_riceve_la_porta_come_numero(server):
    """I prezzi al millisecondo passano da un WebSocket, e la porta deve arrivare NUMERO.

    Scritta senza `:int` nel percorso arriverebbe come testo ("8001"), il confronto con le porte
    previste fallirebbe sempre e il canale verrebbe chiuso subito: il grafico resterebbe fermo
    senza nessun errore visibile.
    """
    mod, _ = server
    rotte = [r for r in mod.app.routes if "/pc/" in getattr(r, "path", "") and "porta" in getattr(r, "path", "")]
    ws = [r for r in rotte if r.__class__.__name__ == "APIWebSocketRoute"]
    assert ws, "manca la rotta WebSocket verso il PC"
    assert "{porta:int}" in ws[0].path, "la porta del canale dal vivo deve essere un numero: " + ws[0].path
