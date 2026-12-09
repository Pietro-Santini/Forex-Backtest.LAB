# -*- coding: utf-8 -*-
"""Fixture FISSA per i test di strumenti/squadra.py.

Perche' esiste (misurato il 9 dicembre 2026): `test_squadra.py` copiava la BOARD.json VERA come
stato di partenza, quindi il suo esito dipendeva dallo stato reale della board. Con P0-1
davvero `in_corso` i test che devono poterlo prendere fallivano, e ogni volta che lo stato della
board cambiava il collaudo si rompeva senza che il codice avesse un difetto.

Regola: il banco non legge mai la board vera. Qui c'e' una board MINIMA, sintetica, pensata per i
casi che i test misurano:

- P0-1  da_fare  (prendibile, poi bloccabile/chiudibile)
- P0-2  da_fare  con dipendenza da P0-1 (dipendenza non soddisfatta -> blocco, poi sblocco)
- P0-3  fatto    con dipendenza da P0-1 (esiste per i messaggi che lo citano)
- P0-7  in_corso per opencode (per opencode il "prossimo" deve saltarlo)
"""

TASK_FINTO = {
    "id": "",
    "fase": "P0",
    "titolo": "",
    "sforzo": "M",
    "giorni": 2.0,
    "owner": "claude",
    "stato": "da_fare",
    "dipendenze": [],
    "porta": "",
    "file": "fixture",
    "note": "task finto del banco: non e' un lavoro vero",
    "creato_utc": "2026-12-09T00:00:00Z",
    "iniziato_utc": None,
    "chiuso_utc": None,
    "misura_prima": None,
    "misura_dopo": None,
    "esito": None,
    "test": None,
    "blocco": None,
    "verificato_da": None,
    "verificato_utc": None,
}


def task(id_task, titolo, **variazioni):
    t = dict(TASK_FINTO)
    t["id"] = id_task
    t["titolo"] = titolo
    for k, v in variazioni.items():
        t[k] = v
    return t


def board():
    return {
        "versione": 1,
        "aggiornato_utc": "2026-12-09T00:00:00Z",
        "note": "Board SINTETICA del banco di prova: nessun task vero, nessuno stato reale.",
        "legenda_stato": ["da_fare", "in_corso", "fatto", "bloccato"],
        "legenda_sforzo": {"S": "<= 1 giorno persona", "M": "2-3 giorni persona", "L": "4+ giorni persona"},
        "task": [
            task("P0-1", "Task finto prendibile (misura il prendi/chiudi)", owner="opencode"),
            task("P0-2", "Task finto con dipendenza da P0-1", dipendenze=["P0-1"]),
            task("P0-3", "Task finto gia' fatto (usato dai messaggi)", stato="fatto", chiuso_utc="2026-12-08T00:00:00Z"),
            task("P0-7", "Task finto in corso da opencode (il prossimo deve saltarlo)",
                 owner="opencode", stato="in_corso", iniziato_utc="2026-12-09T00:00:00Z"),
        ],
    }