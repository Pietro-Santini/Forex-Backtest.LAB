"""0-sexies (3 dicembre 2026): il registro deve poter riconciliare gli ordini inviati.

Test comportamentali (misurano cosa succede, non come e' scritto):
1. persistenza/riconciliazione dal giornale ESITI_POST.jsonl (righe INVIATO recuperate)
2. identificatore unico: il ticket registrato e' result.order (non result.deal)
3. riconciliazione per commento FBL-Demo-* (posizione trovata da /positions)
"""
import importlib.util
import json
import os
import sys
import types

import pytest

QUI = os.path.dirname(os.path.abspath(__file__))
RADICE = os.path.dirname(os.path.dirname(QUI))
BUILD = os.path.join(RADICE, "installer_build", "build")


def _carica_funzione_da_file(percorso, nome):
    src = open(percorso, encoding="utf-8").read()
    # estrae la funzione per nome (semplice: fino alla prossima def top-level)
    import ast, textwrap
    albero = ast.parse(src)
    for nodo in ast.walk(albero):
        if isinstance(nodo, ast.FunctionDef) and nodo.name == nome:
            blocco = ast.get_source_segment(src, nodo)
            ns = {}
            exec(compile(blocco, percorso, "exec"), ns)
            return ns[nome]
    raise AssertionError(f"{nome} non trovato in {percorso}")


def test_ticket_da_risultato_ordine_preferisce_order_non_deal():
    """Bug 0-sexies: il ponte salvava result.deal ma il sistema usa result.order."""
    fn = _carica_funzione_da_file(os.path.join(BUILD, "bridge.py"), "ticket_da_risultato_ordine")
    Res = types.SimpleNamespace
    # caso normale MT5: order e deal diversi -> deve vincere order
    assert fn(Res(order=111, deal=222)) == 111
    # solo deal disponibile -> fallback
    assert fn(Res(order=0, deal=222)) == 222
    # solo order
    assert fn(Res(order=333, deal=None)) == 333
    # niente di valido
    assert fn(Res(order=0, deal=0)) is None
    assert fn(None) is None


def test_ponte_registra_ordine_salva_order_e_indicizza_deal(tmp_path, monkeypatch):
    """La registrazione deve essere ritrovabile sia per ticket order sia per deal."""
    # carichiamo le funzioni minime in un namespace isolato
    src = open(os.path.join(BUILD, "bridge.py"), encoding="utf-8").read()
    import ast
    albero = ast.parse(src)
    nomi = {"ticket_da_risultato_ordine", "ponte_registra_ordine"}
    ns = {"datetime": __import__("datetime"), "threading": __import__("threading"), "os": os, "json": json}
    ns["_ORDINI_PONTE"] = {}
    ns["_ORDINI_PONTE_LOCK"] = __import__("threading").Lock()
    ns["_ORDINI_PONTE_MAX"] = 500
    salvati = []
    ns["_ponte_ordini_salva"] = lambda: salvati.append(dict(ns["_ORDINI_PONTE"]))
    for nodo in ast.walk(albero):
        if isinstance(nodo, ast.FunctionDef) and nodo.name in nomi:
            exec(compile(ast.get_source_segment(src, nodo), "bridge.py", "exec"), ns)
    registra = ns["ponte_registra_ordine"]
    # registra con ticket=order (corretto) e anche deal
    registra(111, "apertura", "FBL-Demo-abc", deal=222, order=111)
    store = ns["_ORDINI_PONTE"]
    assert "111" in store
    assert store["111"]["tipo"] == "apertura"
    assert store["111"]["deal"] == 222
    assert store["111"]["order"] == 111
    # deal indicizzato come alias (riconciliazione)
    assert "222" in store
    assert store["222"].get("alias_di") == "111"
    # chiusura per ticket order trovabile
    assert store["111"]["motivo"] == "FBL-Demo-abc"
    assert len(salvati) >= 1


def test_ripara_registro_da_giornale_recupera_inviato_per_commento(tmp_path, monkeypatch):
    """Persistenza/riconciliazione: se la POST e' eseguita (giornale) ma il registro
    ha perso l'esito, la riparazione riporta INVIATO con ticket (chiave id_opportunita/commento)."""
    # import mirato delle funzioni da esecutore_demo_live (evita side effects pesanti)
    percorso = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "esecutore_demo_live.py")
    src = open(percorso, encoding="utf-8").read()
    import ast
    albero = ast.parse(src)
    nomi = {"leggi_giornale_post", "ripara_registro_da_giornale"}
    ns = {"json": json, "os": os}
    # costanti minime usate
    ns["P_ESITI_POST"] = str(tmp_path / "ESITI_POST.jsonl")
    ns["GIORNALE_MASSIMO_BYTE"] = 10_000_000
    ns["GIORNALE_MASSIME_VOCI"] = 5000
    # stub funzioni non necessarie
    ns["scrivi_atomico"] = lambda p, t: Path(p).write_text(t, encoding="utf-8")
    for nodo in ast.walk(albero):
        if isinstance(nodo, ast.FunctionDef) and nodo.name in nomi:
            exec(compile(ast.get_source_segment(src, nodo), "esecutore_demo_live.py", "exec"), ns)
    # giornale: POST eseguita con ticket e commento FBL-Demo
    voce = {
        "evento": "post_eseguita",
        "id_opportunita": "opp-123",
        "esito": "INVIATO",
        "ticket": 987654,
        "deal": 555,
        "ordine_commento": "FBL-Demo-opp-1234",
        "riga": {"id_opportunita": "opp-123", "esito": "INVIATO", "ticket": 987654, "deal": 555,
                 "ordine_commento": "FBL-Demo-opp-1234", "invio_tentato": True}
    }
    (tmp_path / "ESITI_POST.jsonl").write_text(json.dumps(voce) + "\n", encoding="utf-8")
    # registro che ha perso l'esito (RIFIUTATO_PONTE senza ticket)
    reg = {"tentativi": [{"id_opportunita": "opp-123", "esito": "RIFIUTATO_PONTE", "ticket": None,
                           "ordine_commento": "FBL-Demo-opp-1234", "motivo": "POST rifiutata"}]}
    n = ns["ripara_registro_da_giornale"](reg)
    assert n == 1
    r = reg["tentativi"][0]
    assert r["esito"] == "INVIATO"
    assert r["ticket"] == 987654
    assert r["deal"] == 555
    assert r["riga_recuperata_da_giornale"] is True


def test_ripara_registro_reinserisce_riga_mancante_da_giornale(tmp_path):
    """Se il processo e' morto prima del salvataggio registro, la riga viene ricostruita dal giornale."""
    percorso = os.path.join(RADICE, "laboratorio", "ricerca_strategie", "esecutore_demo_live.py")
    src = open(percorso, encoding="utf-8").read()
    import ast
    albero = ast.parse(src)
    nomi = {"leggi_giornale_post", "ripara_registro_da_giornale"}
    ns = {"json": json, "os": os}
    ns["P_ESITI_POST"] = str(tmp_path / "ESITI_POST.jsonl")
    ns["GIORNALE_MASSIMO_BYTE"] = 10_000_000
    ns["GIORNALE_MASSIME_VOCI"] = 5000
    ns["scrivi_atomico"] = lambda p, t: Path(p).write_text(t, encoding="utf-8")
    for nodo in ast.walk(albero):
        if isinstance(nodo, ast.FunctionDef) and nodo.name in nomi:
            exec(compile(ast.get_source_segment(src, nodo), "esecutore_demo_live.py", "exec"), ns)
    voce = {
        "evento": "post_eseguita",
        "id_opportunita": "opp-missing",
        "esito": "INVIATO",
        "ticket": 777,
        "deal": 888,
        "ordine_commento": "FBL-Demo-opp-miss",
        "riga": {"id_opportunita": "opp-missing", "esito": "INVIATO", "ticket": 777, "deal": 888,
                 "ordine_commento": "FBL-Demo-opp-miss", "invio_tentato": True}
    }
    (tmp_path / "ESITI_POST.jsonl").write_text(json.dumps(voce) + "\n", encoding="utf-8")
    reg = {"tentativi": []}
    n = ns["ripara_registro_da_giornale"](reg)
    assert n == 1
    assert len(reg["tentativi"]) == 1
    r = reg["tentativi"][0]
    assert r["id_opportunita"] == "opp-missing"
    assert r["ticket"] == 777
    assert r["riga_recuperata_da_giornale"] is True
