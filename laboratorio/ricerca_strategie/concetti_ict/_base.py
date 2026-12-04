"""Base comune ai moduli-concetto ICT: stato condiviso e aiuti di schema.

Perche' esiste questo file: ogni concetto deve poter essere aggiunto senza toccare
il motore, quindi ha bisogno di un oggetto in ingresso unico (le candele per
asset+timeframe piu' lo stato condiviso) e di un fabbricatore di oggetti in
uscita che garantisca lo STESSO schema usato dai rilevatori storici di
analista_ict.py (campi nome/timeframe/barra_utc/prezzo_a/prezzo_b/motivo/
confidenza/fonte_post). Se lo schema si scrive in un posto solo, un concetto nuovo
non puo' inventarne uno diverso per sbaglio.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from statistics import median
from typing import Any, Optional

# Chiave riservata: se un modulo la mette nei suoi extra, il registro la sposta
# fra i metadati (non fra i parametri del concetto).
CHIAVI_METADATO = frozenset({
    "ATTIVO", "NOME", "FAMIGLIA", "DESCRIZIONE", "FONTE_POST", "TETTO_MS",
    "FINESTRA_BARRE", "MAX_OGGETTI", "INCREMENTALE", "SOLO_TIMEFRAME",
    "calcola", "__doc__",
})


def iso(ts: int) -> str:
    """Istante in UTC, stesso formato dei rilevatori storici."""
    from datetime import datetime, timezone
    return datetime.fromtimestamp(int(ts), tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def secondi_da_stringa(ora: str) -> int:
    """'05:00' -> secondi da mezzanotte UTC."""
    parti = str(ora).split(":")
    return int(parti[0]) * 3600 + int(parti[1]) * 60


def secondi_del_giorno(ts: int) -> int:
    return int(ts) % 86400


def finestra_giorno(ts_giorno: int, da: str, a: str) -> tuple[int, int]:
    """Estremi (inizio, fine) della finestra oraria del giorno che contiene ts_giorno.

    Gestisce l'avvolgimento (finestra che scavalca la mezzanotte, es. 23:30-00:30).
    """
    inizio_gg = int(ts_giorno) - (int(ts_giorno) % 86400)
    i = inizio_gg + secondi_da_stringa(da)
    f = inizio_gg + secondi_da_stringa(a)
    if f <= i:
        f += 86400
    return i, f


def giorno_utc(ts: int) -> int:
    return int(ts) - (int(ts) % 86400)


def oggetto(nome: str, timeframe: str, barra_utc: str, prezzo_a: Any, prezzo_b: Any,
            motivo: str, confidenza: str, fonte_post: str, **extra: Any) -> dict:
    """Fabbrica un oggetto ICT nello STESSO schema dei rilevatori storici.

    L'ordine delle chiavi e' quello gia' usato (nome, timeframe, barra_utc,
    prezzo_a, prezzo_b, motivo, confidenza, fonte_post) piu' gli extra propri
    del concetto: chi legge oggi i file per asset non si rompe.
    """
    o: dict[str, Any] = {
        "nome": nome,
        "timeframe": timeframe,
        "barra_utc": barra_utc,
        "prezzo_a": prezzo_a,
        "prezzo_b": prezzo_b,
        "motivo": motivo,
        "confidenza": confidenza,
        "fonte_post": fonte_post,
    }
    o.update(extra)
    return o


def intervallo(o: dict) -> tuple[float, float]:
    """(basso, alto) di un oggetto a zona (FVG, OB, breaker...)."""
    if "gap_basso" in o and "gap_alto" in o:
        return float(o["gap_basso"]), float(o["gap_alto"])
    a, b = o.get("prezzo_a"), o.get("prezzo_b")
    if a is None or b is None:
        return 0.0, 0.0
    return (float(a), float(b)) if float(a) <= float(b) else (float(b), float(a))


def gruppi_equal(swings: list[dict], toll: float) -> list[dict]:
    """Gruppi di swing point dello stesso tipo a prezzo uguale entro `toll`.

    Stesso algoritmo di analista_ict.equal_highs_lows(), ma la tolleranza qui e'
    dichiarata in UNITÀ DI PREZZO dal chiamante (il modulo la calcola in pip:
    TOLL_PIP x pip dell'asset). Restare su un solo algoritmo evita che due
    rilevatori diano risposte diverse sugli stessi swing.
    """
    alti = [s for s in swings if s["tipo"] == "high"]
    bassi = [s for s in swings if s["tipo"] == "low"]
    out: list[dict] = []
    for arr, tipo in [(alti, "high"), (bassi, "low")]:
        usati: set[int] = set()
        for i, s in enumerate(arr):
            if i in usati:
                continue
            gruppo = [s]
            for j, o in enumerate(arr[i + 1:], i + 1):
                if abs(float(o["prezzo"]) - float(s["prezzo"])) <= toll:
                    gruppo.append(o)
                    usati.add(j)
            if len(gruppo) >= 2:
                out.append({
                    "tipo": tipo,
                    "livello": sum(float(x["prezzo"]) for x in gruppo) / len(gruppo),
                    "conteggio": len(gruppo),
                    "swings": gruppo,
                })
    return out


def limita(oggetti: list[dict], massimo: int) -> list[dict]:
    """Tiene i `massimo` oggetti piu' recenti (per barra_utc).

    È il freno dichiarato contro l'esplosione dell'output: un concetto non puo'
    riempire il file per asset di centinaia di oggetti uguali.
    """
    if massimo is None or len(oggetti) <= massimo:
        return oggetti
    return sorted(oggetti, key=lambda o: str(o.get("barra_utc") or ""))[-massimo:]


def range_mediano(candele: list[dict], quante: int = 20) -> float:
    """Mediana dell'ampiezza (high-low) delle ultime `quante` candele.

    È la stessa idea di displacement_detector(): serve a dire "questa candela e'
    grande rispetto alle sue vicine".
    """
    recenti = candele[-quante:] if quante > 0 else candele
    valori = [float(c["h"]) - float(c["l"]) for c in recenti]
    return median(valori) if valori else 0.0


@dataclass
class Contesto:
    """Stato condiviso, uno per (asset, timeframe), passato a ogni concetto.

    - candele: barre chiuse di quell'assetto e quel timeframe (t, o, h, l, c, v);
    - swings: gli swing point calcolati dal motore (swing_points());
    - toll_uguali: tolleranza in prezzo che il motore usa per gli equal highs/lows;
    - base: oggetti dei concetti ESISTENTI, raggruppati per nome
      (fvg, ifvg, displacement, order_block, bos, choch, liquidity_sweep...);
    - correlati: serie di altri strumenti (stesso timeframe) per i concetti che
      per definizione confrontano due strumenti (SMT divergence);
    - nuovi: oggetti prodotti dai moduli precedenti nello stesso ciclo;
    - cache: memoria di lavoro del ciclo (es. la mappa tempo -> indice).
    """

    asset: str
    timeframe: str
    candele: list[dict]
    pip: float
    adesso_ts: int
    swings: list[dict] = field(default_factory=list)
    toll_uguali: float = 0.0
    base: dict[str, list[dict]] = field(default_factory=dict)
    correlati: dict[str, list[dict]] = field(default_factory=dict)
    nuovi: dict[str, list[dict]] = field(default_factory=dict)
    cache: dict[str, Any] = field(default_factory=dict)

    # ─── lettura dello stato ───
    def oggetti(self, nome: str) -> list[dict]:
        """Oggetti di un concetto: prima quelli prodotti in questo ciclo, poi quelli base."""
        return self.nuovi.get(nome) or self.base.get(nome) or []

    def n(self) -> int:
        return len(self.candele)

    # ─── lavoro incrementale (a finestra) ───
    def coda(self, quante: int) -> tuple[list[dict], int]:
        """Ultime `quante` candele e l'indice assoluto della prima.

        È il cuore del risparmio: un concetto che dichiara FINESTRA_BARRE=200 non
        guarda mai le altre candele, quindi il suo costo non cresce quando la
        storia si allunga (misurato in misura_costi_concetti.py).
        """
        n = len(self.candele)
        quante = max(1, min(int(quante), n))
        offset = n - quante
        return self.candele[offset:], offset

    def indice_da_tempo(self, t: int) -> Optional[int]:
        """Indice assoluto della candela con tempo `t` (None se non c'e')."""
        mappa = self.cache.get("mappa_t")
        if mappa is None:
            mappa = {int(c["t"]): i for i, c in enumerate(self.candele)}
            self.cache["mappa_t"] = mappa
        return mappa.get(int(t))

    def indice_da_utc(self, barra_utc: str) -> Optional[int]:
        """Indice assoluto della candela con quell'istante ISO (None se non c'e')."""
        mappa = self.cache.get("mappa_utc")
        if mappa is None:
            mappa = {iso(int(c["t"])): i for i, c in enumerate(self.candele)}
            self.cache["mappa_utc"] = mappa
        return mappa.get(barra_utc)