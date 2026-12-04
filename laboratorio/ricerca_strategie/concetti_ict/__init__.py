"""Concetti ICT a blocchi — pacchetto dinamico per analista_ict.py.

Un file per concetto, tutti con la STESSA interfaccia:

    calcola(stato: Contesto) -> list[dict]

Lo `stato` e' unico per (asset, timeframe): candele, swing point, tolleranza del
motore, oggetti gia' calcolati dai concetti esistenti (`base`) e oggetti prodotti
dai moduli precedenti nello stesso ciclo (`nuovi`). Un concetto puo' quindi usare
il lavoro degli altri senza ricalcolarlo.

Il registro (`registro.py`) e' l'unico punto che elenca i moduli: aggiungere un
concetto vuol dire un file nuovo piu' una riga in `MODULI`, senza toccare il
motore. I parametri, il flag di attivazione, il tetto di costo e la finestra di
lavoro di ogni concetto sono dichiarati in testa al suo file.

Regole di questo pacchetto (dal progetto):
- nessun accesso alla rete, nessuna scrittura su disco: funzioni pure sulle candele;
- italiano senza accenti nei commenti (la console di Windows e' cp1252);
- ogni concetto dichiara quante barre guarda (`FINESTRA_BARRE`), cosi' il costo non
  cresce con la lunghezza della storia;
- ogni oggetto prodotto usa lo STESSO schema dei rilevatori storici
  (nome/timeframe/barra_utc/prezzo_a/prezzo_b/motivo/confidenza/fonte_post).
"""

from . import _base  # noqa: F401
from ._base import Contesto, oggetto  # noqa: F401