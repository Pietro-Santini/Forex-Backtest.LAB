"""Registro unico dei concetti ICT a blocchi.

Ãˆ l'unico posto che sa quali concetti esistono. Aggiungere un concetto vuol dire:
un file nuovo in questa cartella + una riga in `MODULI`. Il motore
(analista_ict.py) non si tocca: chiama `applica(stato)` e basta.

Cosa fa questo file:
1. carica i moduli elencati in MODULI (dinamicamente, con importlib);
2. legge da ognuno il flag di attivazione, i parametri, il tetto di costo e la
   finestra di lavoro dichiarati in testa al file;
3. rispetta le variabili d'ambiente per spegnere un concetto SENZA toccare il
   codice (un concetto pesante si mette a posto con una variabile, non con una modifica);
4. controlla che nessun file della cartella resti fuori dal registro (un file
   scritto e dimenticato e' un concetto che nessuno usa e nessuno testa);
5. esegue i concetti accesi uno per uno, cronometrando ciascuno e senza che
   l'errore di uno possa fermare gli altri (lezione del progetto: un ciclo che
   deve girare H24 non muore per un accessorio).
"""

from __future__ import annotations

import importlib
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Optional

from ._base import CHIAVI_METADATO, Contesto, iso

CARTELLA = Path(__file__).resolve().parent

# â”€â”€â”€ ordine dei concetti â”€â”€â”€
# L'ordine conta: un concetto puo' leggere nello stato condiviso gli oggetti
# prodotti da quelli che lo precedono (es. unicorn cerca il breaker_block).
# Aggiungere un concetto = una riga qui.
MODULI: tuple[str, ...] = (
    "equal_high_low",   # livelli di liquiditÃ  (equal highs/lows)
    "killzone",         # finestre orarie ICT (Londra, Silver Bullet)
    "dealing_range",    # range di riferimento e sua regola di rinnovo
    "judas_swing",      # primo movimento di sessione che inganna
    "amd",              # Accumulation -> Manipulation -> Distribution
    "crt",              # Candle Range Theory: sweep + richiusura nel corpo
    "silver_bullet",    # sweep + FVG dentro le tre finestre orarie
    "turtle_soup",      # falso breakout senza prosecuzione + inversione
    "breaker_block",    # Order Block fallito che capovolge il ruolo
    "ob_mean_threshold", # Mean Threshold 50% OB e esito retest
    "fvg_fill_levels",   # CE/IOFED/FULL del FVG e primo tocco
    "body_close_rejection", # wick oltre livello ma corpo dentro (rejection) vs body break
    "mss_quality",       # qualita' MSS (BOS/CHoCH) con score 0-4
    "daily_bias_pdh_pdl" , # bias giornaliero operativo da struttura + PDH/PDL + premium/discount
    "bpr",              # Balanced Price Range: FVG opposti sovrapposti
    "unicorn",          # FVG + Breaker Block sovrapposti
    "smt_divergence",   # uno strumento spazza, l'altro non ci riesce
    "filtro_a1_a2_sweep",  # A1 sweep BSL/SSL obbligatorio; A2 blocca BOS senza hunt
)

# â”€â”€â”€ interruttori senza toccare il codice â”€â”€â”€
ENV_OFF = "FBL_CONCETTI_ICT_OFF"      # elenco separato da virgole da spegnere
ENV_SOLO = "FBL_CONCETTI_ICT_SOLO"    # elenco separato da virgole da tenere accesi


def _da_env(nome_var: str) -> Optional[set[str]]:
    valore = (os.environ.get(nome_var) or "").strip()
    if not valore:
        return None
    return {p.strip() for p in valore.split(",") if p.strip()}


def moduli_disponibili() -> list[str]:
    """File .py della cartella che non sono aiuti/base/registro (ordinati)."""
    nomi = []
    for p in sorted(CARTELLA.glob("*.py")):
        if p.name.startswith("_") or p.stem in ("registro",):
            continue
        nomi.append(p.stem)
    return nomi


def moduli_non_registrati() -> list[str]:
    """File presenti nella cartella ma assenti da MODULI: concetti orfani.

    Un file scritto e non registrato e' un concetto che nessuno calcola e nessuno
    misura: il banco concetti_ict_test.py pretende che questo elenco sia vuoto.
    """
    return [n for n in moduli_disponibili() if n not in MODULI]


def moduli_registrati_mancanti() -> list[str]:
    """Righe di MODULI che non corrispondono a nessun file (errore di digitazione)."""
    return [n for n in MODULI if n not in moduli_disponibili()]


_CACHE_MODULI: dict[str, Any] = {}


def carica(nome: str):
    """Importa il modulo del concetto (una volta sola)."""
    if nome in _CACHE_MODULI:
        return _CACHE_MODULI[nome]
    mod = importlib.import_module(f"{__package__}.{nome}")
    _CACHE_MODULI[nome] = mod
    return mod


def _parametri(modulo: Any) -> dict[str, Any]:
    """Costanti in testa al modulo = parametri del concetto, letti dal registro."""
    params: dict[str, Any] = {}
    for chiave in dir(modulo):
        if chiave.startswith("_") or chiave in CHIAVI_METADATO:
            continue
        valore = getattr(modulo, chiave)
        if callable(valore):
            continue
        if chiave.isupper():
            params[chiave] = valore
    return params


def _scheda(nome: str) -> "Scheda":
    modulo = carica(nome)
    return Scheda(
        nome=nome,
        attivo=bool(getattr(modulo, "ATTIVO", True)),
        famiglia=str(getattr(modulo, "FAMIGLIA", "â€”")),
        descrizione=str(getattr(modulo, "DESCRIZIONE", "")),
        fonte_post=str(getattr(modulo, "FONTE_POST", "")),
        tetto_ms=float(getattr(modulo, "TETTO_MS", 0.0) or 0.0),
        finestra_barre=int(getattr(modulo, "FINESTRA_BARRE", 0) or 0),
        max_oggetti=int(getattr(modulo, "MAX_OGGETTI", 0) or 0),
        incrementale=bool(getattr(modulo, "INCREMENTALE", False)),
        solo_timeframe=getattr(modulo, "SOLO_TIMEFRAME", None),
        parametri=_parametri(modulo),
        modulo=modulo,
    )


@dataclass
class Scheda:
    """Come si presenta un concetto al motore e al rapporto sui costi."""

    nome: str
    attivo: bool
    famiglia: str
    descrizione: str
    fonte_post: str
    tetto_ms: float
    finestra_barre: int
    max_oggetti: int
    incrementale: bool
    solo_timeframe: Optional[str]
    parametri: dict[str, Any] = field(default_factory=dict)
    modulo: Any = None


def schede() -> list[Scheda]:
    """Tutte le schede, nell'ordine di MODULI (accese e spente)."""
    return [_scheda(n) for n in MODULI]


def concetti_attivi() -> list[Scheda]:
    """Solo i concetti accesi: flag del modulo + variabili d'ambiente."""
    solo = _da_env(ENV_SOLO)
    off = _da_env(ENV_OFF) or set()
    attive = []
    for scheda in schede():
        if not scheda.attivo:
            continue
        if solo is not None and scheda.nome not in solo:
            continue
        if scheda.nome in off:
            continue
        attive.append(scheda)
    return attive


def nomi_attivi() -> list[str]:
    return [s.nome for s in concetti_attivi()]


def strumenti_correlati() -> dict[str, str]:
    """Mappa asset -> strumento correlato, dichiarata dai moduli che ne hanno bisogno."""
    mappa: dict[str, str] = {}
    for scheda in concetti_attivi():
        coppie = getattr(scheda.modulo, "STRUMENTI_CORRELATI", None) or {}
        for asset, partner in coppie.items():
            mappa.setdefault(str(asset), str(partner))
    return mappa


def serie_correlate(asset: str, timeframe: str, fetch: Callable[[str], Any],
                    cache: Optional[dict] = None,
                    carica_serie: Optional[Callable[..., list]] = None) -> dict[str, list[dict]]:
    """Serie dello strumento correlato, per i concetti che confrontano due mercati.

    Se il concetto che ne ha bisogno e' spento, o l'asset non ha un compagno
    dichiarato, non carica niente (costo zero). La cache evita di richiedere due
    volte la stessa serie nello stesso ciclo: il compagno viene analizzato comunque
    piu' tardi nello stesso giro.
    """
    partner = strumenti_correlati().get(asset)
    if not partner or carica_serie is None:
        return {}
    chiave = (partner, timeframe)
    if cache is not None and chiave in cache:
        return {partner: cache[chiave]}
    candele = carica_serie(partner, timeframe, 2000, fetch=fetch)
    if cache is not None:
        cache[chiave] = candele
    return {partner: candele}


def applica(stato: Contesto) -> tuple[list[dict], dict[str, float], dict[str, str]]:
    """Esegue i concetti accesi su `stato` e ritorna
    (oggetti, millisecondi per concetto, errori per concetto).

    Gli oggetti escono nello STESSO schema dei rilevatori storici e finiscono nel
    flusso normale (confluenze comprese). Un concetto che solleva non ferma gli
    altri: l'errore viene registrato e riportato, il ciclo continua.
    """
    oggetti: list[dict] = []
    costi: dict[str, float] = {}
    errori: dict[str, str] = {}
    for scheda in concetti_attivi():
        if scheda.solo_timeframe and scheda.solo_timeframe != stato.timeframe:
            continue
        t0 = time.perf_counter()
        try:
            trovati = scheda.modulo.calcola(stato) or []
        except Exception as exc:  # un concetto rotto non deve fermare l'analisi
            errori[scheda.nome] = f"{type(exc).__name__}: {exc}"
            trovati = []
        costi[scheda.nome] = round((time.perf_counter() - t0) * 1000.0, 3)
        for o in trovati:
            o.setdefault("timeframe", stato.timeframe)
        stato.nuovi[scheda.nome] = trovati
        oggetti.extend(trovati)
    return oggetti, costi, errori


def voce_log(stato: Contesto, costi: dict[str, float]) -> str:
    """Riga di log col costo del ciclo (usata da analista_ict e dal rapporto)."""
    totale = round(sum(costi.values()), 3)
    return (f"{iso(stato.adesso_ts)} concetti {stato.asset}/{stato.timeframe}: "
            f"{totale} ms totali | " +
            " ".join(f"{k}={v}ms" for k, v in costi.items()))