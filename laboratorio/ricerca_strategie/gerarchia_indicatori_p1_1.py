from __future__ import annotations

"""P1-1: gerarchia indicatori/formazioni (primari, conferme, veto).

Non attiva nessuna regola: e' classificazione/contratto dati per decisioni future.
Origine segnale (Telegram/Sintra/sale) e' campo separato, MAI strategia.
"""

from datetime import datetime, timezone

SCHEMA = "gerarchia-indicatori-p1-1"


# Primari: possono generare la tesi/setup.
PRIMARI = [
    "sweep_liquidita",      # presa liquidita BSL/SSL + reazione
    "choch_mss",            # cambio struttura / market structure shift
    "bos_pullback",         # break of structure + pullback
    "valid_bos_pullback",   # BOS pullback con filtri validazione
    "order_block",          # OB dopo displacement
    "breaker_block",        # breaker dopo fallimento struttura
    "displacement",          # movimento impulsivo/sbilanciamento
    "fvg",                  # fair value gap (setup/entry zone)
    "ifvg",                 # inversion FVG
    "pullback",             # pullback strutturale
    "trendline_liquidity",  # trendline + liquidity
    "xau_liquidity_sweep",  # sweep XAU (versionata)
    "xau_liquidity_sweep_v2",
    "triangles",
    "hns",                  # HS/Head&Shoulders (pattern)
    "complex_hns",
]

# Conferme: aumentano fiducia, non creano segnale da sole.
CONFERME = [
    "premium_discount",     # buy discount / sell premium
    "equal_highs",          # liquidity pool sopra
    "equal_lows",           # liquidity pool sotto
    "rejection_wick",       # rifiuto (candela) - conferma, non primario da solo
    "no_wick_retest",       # retest senza wick
    "no_wick_retest_levels",
    "volume_profile_poc_vah_val",  # volume profile come contesto
    "sessione_killzone",    # timing/sessione favorevole
    "htf_ltf_allineamento", # bias HTF + trigger LTF
    "rr_minimo",            # RR coerente con schema strategia
]

# Veto: bloccano/abbattono rischio anche con setup presente.
VETO = [
    "news_high_impact",     # news ad alto impatto (filtro)
    "spread_anomalo",
    "mercato_chiuso",
    "distanza_stop_insufficiente",  # P0-2
    "macro_veto_soft",      # P1-5 (default OFF)
    "rr_sotto_soglia",      # P2-4 soft (default OFF)
    "sessione_sfavorable",  # P1-2 candidato (default OFF)
    "limite_posizioni_asset",
    "regime_prop_bloccato",
]

# Ridondanze note (stessa informazione letta due volte): non contare come conferma doppia.
RIDONDANZE = [
    {"gruppo": "sweep", "membri": ["sweep_liquidita", "equal_highs", "equal_lows", "liquidity_sweep"], "nota": "equal_highs/lows sono pool; sweep e' l'evento. Non sommare come 3 conferme indipendenti."},
    {"gruppo": "bos_choch", "membri": ["choch_mss", "bos_pullback", "valid_bos_pullback"], "nota": "stessa famiglia struttura; cambia il filtro/qualita, non il tipo di info."},
    {"gruppo": "fvg", "membri": ["fvg", "ifvg", "fvg_ifvg"], "nota": "stessa famiglia imbalance; IFVG e' stato/inversione del FVG."},
    {"gruppo": "xau_sweep_versioni", "membri": ["xau_liquidity_sweep", "xau_liquidity_sweep_v2"], "nota": "versioni diverse della stessa strategia: non usarle insieme come conferma."},
    {"gruppo": "no_wick", "membri": ["no_wick_retest", "no_wick_retest_levels", "no_wick"], "nota": "varianti stessa idea."},
]

# Origini segnale: separate dalle strategie.
ORIGINI_SEGNALE = ["telegram", "syntra", "manuale", "motore_regole", "screener", "altro"]


def costruisci_gerarchia() -> dict:
    return {
        "schema": SCHEMA,
        "generato_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "principio": "Primario fa tesi; conferma aumenta fiducia; veto blocca/riduce rischio. Ridondanti non contano doppio. Origine segnale != strategia.",
        "primari": PRIMARI,
        "conferme": CONFERME,
        "veto": VETO,
        "ridondanze": RIDONDANZE,
        "origini_segnale_separate": ORIGINI_SEGNALE,
        "nota": "Classificazione P1-1 (non attiva). Da aggiornare quando una strategia nuova viene testata/calibrata (nome versione diversa).",
    }
