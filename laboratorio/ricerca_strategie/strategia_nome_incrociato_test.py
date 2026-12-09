# -*- coding: utf-8 -*-
"""IL BANCO CHE IMPEDISCE AL DIFETTO DI TORNARE (9 dicembre 2026).

SEGNALATO DAL PROPRIETARIO, piu' di una volta: «ci sono tantissime operazioni che viene
applicato il nome della strategia market, cosa che non va bene... sono state piu' di una volta
che ho sollecitato questa cosa ma non e' stata ancora risolta del tutto».

PERCHE' NON SI CHIUDEVA. C'erano DUE implementazioni della stessa regola, che rispondevano
diverso sullo stesso trade: quella dell'app (app.html, FBL_STRATEGIA_CAMPI, prima chiave non
vuota con 'nome' e 'formazione' generiche davanti a 'nome_formazione') e quella Python
(export_posizioni_chiuse_csv.py, 'tecnica' poi dentro 'strategia'). Misurato da OpenCode il
9 dicembre su dieci record identici: DIVERGEVANO SU NOVE. Chi correggeva una lasciava l'altra,
e il difetto ricompariva da dove non si era guardato. Il banco di allora
(export_posizioni_chiuse_csv_test.py, «Punto 53») guardava un lato solo.

COSA TIENE FERMO QUESTO BANCO. Prende gli stessi record e li passa a TUTTE E DUE le
implementazioni - strategia_nome.py e strategia_nome.mjs - e pretende la STESSA coppia
{nome, origine} e la stessa etichetta. Non verifica che la risposta sia bella: verifica che
le due non possano piu' divergere. Senza questo, ogni correzione e' provvisoria.

Non usa la rete. Se Node non c'e', il confronto incrociato si salta (e lo dice), ma i casi
restano verificati sul lato Python.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI))

import strategia_nome as mod  # noqa: E402

# I casi. Ognuno e' un record come lo scrive davvero un pezzo del programma, e accanto la
# risposta giusta. I primi dieci sono quelli su cui le due regole divergevano.
CASI = [
    ("market in chiave generica, formazione vera",
     {"nome": "market", "nome_formazione": "rejection_wick"}, "rejection_wick", ""),
    ("formazione generica 'setup', strategia vera",
     {"formazione": "setup", "strategiaNome": "choch_mss"}, "choch_mss", ""),
    ("strategia solo dentro segnale.meta",
     {"segnale": {"meta": {"nome_formazione": "sweep_liquidita"}}}, "sweep_liquidita", ""),
    ("niente di niente", {}, "", ""),
    ("strategia come dizionario (ML_POST_TRADE)",
     {"strategia": {"nome_formazione": "rejection_wick"}}, "rejection_wick", ""),
    ("nomeRegola", {"nomeRegola": "order_block"}, "order_block", ""),
    ("solo nome='market'", {"nome": "market"}, "", ""),
    ("strategy come stringa", {"strategy": "premium_discount"}, "premium_discount", ""),
    ("nome='Manuale' con formazione vera",
     {"nome": "Manuale", "nome_formazione": "rejection_wick"}, "rejection_wick", "manuale"),
    ("meta.nome_formazione", {"meta": {"nome_formazione": "displacement"}}, "displacement", ""),
    # I casi nati dalle tre correzioni del 9 dicembre.
    ("'market' DENTRO 'strategy': si rifiuta il valore, non solo la chiave",
     {"strategy": "market"}, "", ""),
    ("solo 'Manuale': non e' un nome, e' un'origine",
     {"nome": "Manuale"}, "", "manuale"),
    ("nomeFormazione (camelCase) si accetta: e' specifica",
     {"nomeFormazione": "poc_vah_val"}, "poc_vah_val", ""),
    ("origine dichiarata manuale, formazione vera",
     {"origine": "manuale", "nome_formazione": "equal_highs"}, "equal_highs", "manuale"),
]


def _risposta_python(record):
    info = mod.risolvi_strategia_info(record)
    return {"nome": info.get("nome", ""), "origine": info.get("origine", ""),
            "etichetta": mod.etichetta_strategia(record)}


@pytest.mark.parametrize("titolo,record,nome_atteso,origine_attesa", CASI,
                         ids=[c[0] for c in CASI])
def test_il_lato_python_risponde_come_deciso(titolo, record, nome_atteso, origine_attesa):
    r = _risposta_python(record)
    assert r["nome"] == nome_atteso, f"{titolo}: nome {r['nome']!r} invece di {nome_atteso!r}"
    assert r["origine"] == origine_attesa, (
        f"{titolo}: origine {r['origine']!r} invece di {origine_attesa!r}")


def test_un_nome_non_si_inventa_mai():
    """La regola che protegge la dashboard: senza niente da cui ricavarlo, il nome resta vuoto."""
    for record in ({}, {"nome": "market"}, {"strategy": "pending"}, {"formazione": "setup"}):
        assert mod.risolvi_strategia_info(record).get("nome", "") == "", record


def test_market_non_puo_finire_nella_colonna_strategia():
    """Il difetto del proprietario, tenuto fermo: da NESSUNA chiave 'market' diventa strategia."""
    for chiave in mod.STRATEGIA_CAMPI + ["nome", "formazione"]:
        for valore in ("market", "MARKET", " Market ", "pending", "buy", "sell"):
            nome = mod.risolvi_strategia_info({chiave: valore}).get("nome", "")
            assert nome == "", f"{chiave}={valore!r} e' diventato strategia {nome!r}"


def _node():
    for nome in ("node", "node.exe"):
        strada = shutil.which(nome)
        if strada:
            return strada
    return None


def test_le_due_implementazioni_non_possono_divergere():
    """IL CUORE DEL BANCO: stessi record ai due lati, stessa risposta. Niente rete."""
    node = _node()
    if not node:
        pytest.skip("Node non disponibile: il confronto incrociato si salta")
    script = r"""
import { risolviStrategiaInfo, etichettaStrategia } from './strategia_nome.mjs';
const casi = JSON.parse(process.argv[2]);
console.log(JSON.stringify(casi.map(c => {
  const i = risolviStrategiaInfo(c) || {};
  return { nome: i.nome || '', origine: i.origine || '', etichetta: etichettaStrategia(c) || '' };
})));
"""
    ponte = QUI / "_incrociato_tmp.mjs"
    ponte.write_text(script, encoding="utf-8")
    try:
        esito = subprocess.run(
            [node, str(ponte), json.dumps([c[1] for c in CASI])],
            cwd=str(QUI), capture_output=True, text=True, timeout=60)
        assert esito.returncode == 0, f"Node ha fallito:\n{esito.stderr}"
        da_js = json.loads(esito.stdout.strip().splitlines()[-1])
    finally:
        try:
            os.remove(ponte)
        except OSError:
            pass

    assert len(da_js) == len(CASI)
    diversi = []
    for (titolo, record, _n, _o), js in zip(CASI, da_js):
        py = _risposta_python(record)
        if (py["nome"], py["origine"], py["etichetta"]) != (js["nome"], js["origine"], js["etichetta"]):
            diversi.append(f"  {titolo}\n    python={py}\n    javascript={js}")
    assert not diversi, "Le due implementazioni divergono:\n" + "\n".join(diversi)
