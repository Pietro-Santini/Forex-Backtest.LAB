# -*- coding: utf-8 -*-
"""LA COPPIA DI VERSIONI DEL REPOSITORY DEVE ESSERE SERVIBILE DAL PONTE.

MISURATO L'8 DICEMBRE 2026, difetto segnalato dal proprietario: «le impostazioni del bot,
in particolare quelle delle posizioni automatiche, non vengono salvate».

Non era il salvataggio. Era che l'app in esecuzione NON ERA QUELLA CORRETTA.

Catena misurata, nell'ordine:
  1. `const FBL_VERSIONE` in app.html era ferma a 2.2.185, mentre CACHE_NAME in sw.js era
     a 2.2.205. Divergenti dal commit 4b21a1e (4 dicembre 2026), che nel messaggio
     dichiarava «Versione app 2.2.187» ma non tocco' FBL_VERSIONE.
  2. bridge.py, in `percorso_app()`, ha una regola scritta il 9 novembre 2026: se le due
     versioni NON combaciano serve la copia CONGELATA dentro l'eseguibile e scarta tutta
     la cartella app_aggiornata/. La regola e' giusta (evita un app.html nuovo con un
     sw.js vecchio); il repository la violava.
  3. Misura sul PC del proprietario: GET http://127.0.0.1:8000/health rispondeva
     {"versione": "2.2.202", "da": "copia installata"} mentre
     app_aggiornata/sw.js diceva 2.2.204. Il ponte stava davvero servendo il vecchio.
  4. Conseguenza: ogni correzione ad app.html dal 4 dicembre non e' mai arrivata all'app
     aperta dall'icona. Comprese le due cure al salvataggio delle impostazioni del bot
     (2 e 7 dicembre) e i profili di rischio LIBERO/PROP (P0-3).
  5. Prova finale: GET /impostazioni-bot dava salvato_at 2026-12-02T20:07:23.000Z e le
     chiavi ['analisi','generale','indicatori','master','ml','sessioni'] - senza `conto`,
     `profilo_rischio` e `chiusuraAutomatica`, che solo il codice nuovo scrive. Esattamente
     la copia che il 2.2.202 sa produrre.

PERCHE' IL COLLAUDO NON L'HA VISTO: il passo `versione_app_html` di laboratorio/collauda.sh
esisteva dal 13 novembre 2026, ma la sostituzione di sed non era `\1`, era il BYTE DI
CONTROLLO 0x01. SW e APP valevano entrambi quel byte, erano sempre uguali, e il passo era
VERDE A VUOTO. Vedi laboratorio/risultati/ultimo.md del commit 7b25e29.

Questo banco non guarda due stringhe: chiede al PONTE, con le sue funzioni, se la coppia
del repository e' servibile. Se un domani la regola di `percorso_app()` cambia, questo test
cambia con lei invece di restare a misurare una cosa che non conta piu'.
"""
import os
import sys
import types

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


def _versioni_del_repository():
    bridge = _bridge()
    v_app = bridge._versione_da_app_html_file(os.path.join(RADICE, "app.html"))
    with open(os.path.join(RADICE, "sw.js"), encoding="utf-8") as f:
        v_sw = bridge._versione_da_sw(f.read())
    return v_app, v_sw


def test_le_due_versioni_si_leggono():
    """Prima di confrontarle bisogna saperle leggere: se una delle due torna None il
    confronto di `percorso_app()` viene SALTATO e la coppia passa senza controllo."""
    v_app, v_sw = _versioni_del_repository()
    assert v_app is not None, "FBL_VERSIONE non si legge da app.html"
    assert v_sw is not None, "CACHE_NAME non si legge da sw.js"


def test_la_coppia_del_repository_non_fa_scartare_la_copia_aggiornata():
    """IL TEST CHE CHIUDE IL DIFETTO. Con versioni divergenti il ponte serve il congelato
    e l'app non si aggiorna mai: nessuna correzione ad app.html raggiunge il proprietario."""
    v_app, v_sw = _versioni_del_repository()
    assert v_app == v_sw, (
        "app.html dice FBL_VERSIONE=%s e sw.js dice %s: con versioni diverse "
        "bridge.percorso_app() scarta app_aggiornata/ e serve la copia congelata "
        "dentro l'eseguibile. L'app NON si aggiorna piu'." % (
            ".".join(map(str, v_app)), ".".join(map(str, v_sw))))


def test_la_regola_del_ponte_e_ancora_quella_che_stiamo_proteggendo():
    """Se qualcuno togliesse il confronto da `percorso_app()`, i due test sopra
    continuerebbero a passare mentre proteggono una regola che non esiste piu'."""
    percorso = os.path.join(RADICE, "installer_build", "build", "bridge.py")
    with open(percorso, encoding="utf-8") as f:
        src = f.read()
    assert "_versione_da_app_html_file" in src, (
        "bridge.py non legge piu' FBL_VERSIONE da app.html: la regola e' cambiata, "
        "questo banco va riscritto sulla regola nuova")
    assert "if v_app is not None and v_sw is not None and v_app != v_sw:" in src, (
        "il confronto fra le due versioni non e' piu' quello misurato: rileggere "
        "percorso_app() in bridge.py e aggiornare questo banco")
