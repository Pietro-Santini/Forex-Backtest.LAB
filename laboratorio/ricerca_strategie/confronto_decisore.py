"""Confronto leggibile: decisore Python contro il browser — Forex Backtest LAB.

Richiesta del proprietario (2 dicembre 2026): «E io come me ne accorgo di tutto cio'? Come
vedo se coincidono i giudizi eccetera?... tieni tutto monitorato e per iscritto cosi' da
migliorare e visionare come lavora il tutto».

Questo modulo NON fa nessuna richiesta di rete: legge solo file gia' scritti su disco da
altri processi (`segnali_browser_decisore.py` e `esecutore_demo_live.py`/il ponte) e produce
un report leggibile SENZA dover interpretare JSON a mano:

  - risultati/DECISIONE_FINALE_PY.json   (letto)  — verdetti del decisore Python
  - risultati/REGISTRO_TRADE_LIVE.json   (letto)  — cosa ha fatto davvero il browser
  - risultati/CONFRONTO_PYTHON_BROWSER.md   (scritto) — tabella leggibile + legenda
  - risultati/CONFRONTO_PYTHON_BROWSER.json (scritto) — stessi dati in forma strutturata

IMPORTANTE — questo file e' di SOLA LETTURA sul mondo reale: non apre, non chiude e non
modifica nessuna posizione, non fa nessuna chiamata di rete. Legge e scrive solo file su
disco in `risultati/`.

L'abbinamento fra un segnale candidato del decisore e un tentativo del browser e' per forza
INDIRETTO (i due registri non condividono una chiave comune): si abbina per
asset + indicatore/nome_formazione + tempo vicino (entro una tolleranza). Quando
l'abbinamento non e' affidabile, la riga lo dichiara esplicitamente ("non verificabile")
invece di indovinare un collegamento falso.

Uso:
    python laboratorio/ricerca_strategie/confronto_decisore.py
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

QUI = os.path.dirname(os.path.abspath(__file__))
RISULTATI = os.path.join(QUI, "risultati")

P_DECISIONE_JSON = os.path.join(RISULTATI, "DECISIONE_FINALE_PY.json")
P_REGISTRO_JSON = os.path.join(RISULTATI, "REGISTRO_TRADE_LIVE.json")
P_CONFRONTO_MD = os.path.join(RISULTATI, "CONFRONTO_PYTHON_BROWSER.md")
P_CONFRONTO_JSON = os.path.join(RISULTATI, "CONFRONTO_PYTHON_BROWSER.json")

TOLLERANZA_MINUTI_ABBINAMENTO = 15.0

# Campi, nell'ordine in cui si prova a leggerli, per il tempo di un tentativo del registro
CAMPI_TEMPO_TENTATIVO = (
    "timestamp_opportunita_utc",
    "barra_utc",
    "timestamp_rilevamento_utc",
)


# ------------------------------------------------------------------ lettura file (robusta)


def leggi_json_sicuro(percorso: str) -> tuple[object | None, str | None]:
    """Legge un file JSON. Ritorna (dato, None) se ok, (None, 'manca') se il file non
    esiste, (None, 'corrotto: <dettaglio>') se il contenuto non e' JSON valido. Non
    lancia mai un'eccezione: un file mancante o rotto si DICHIARA, non fa cadere lo
    script."""
    if not os.path.isfile(percorso):
        return None, "manca"
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            return json.load(f), None
    except (OSError, ValueError) as exc:
        return None, f"corrotto: {type(exc).__name__}: {exc}"


def carica_decisioni(risultati_dir: str) -> tuple[list[dict], str | None]:
    percorso = os.path.join(risultati_dir, "DECISIONE_FINALE_PY.json")
    dato, errore = leggi_json_sicuro(percorso)
    if errore:
        return [], errore
    if not isinstance(dato, list):
        return [], "corrotto: il file non contiene una lista di decisioni"
    return [d for d in dato if isinstance(d, dict)], None


def carica_tentativi(risultati_dir: str) -> tuple[list[dict], str | None]:
    percorso = os.path.join(risultati_dir, "REGISTRO_TRADE_LIVE.json")
    dato, errore = leggi_json_sicuro(percorso)
    if errore:
        return [], errore
    if not isinstance(dato, dict):
        return [], "corrotto: il file non contiene un oggetto con 'tentativi'"
    tentativi = dato.get("tentativi")
    if not isinstance(tentativi, list):
        return [], "corrotto: il campo 'tentativi' manca o non e' una lista"
    return [t for t in tentativi if isinstance(t, dict)], None


# ------------------------------------------------------------------------- normalizzazioni


def _testo(valore) -> str:
    return str(valore or "").strip()


def _testo_minuscolo(valore) -> str:
    return _testo(valore).lower()


def _asset_normalizzato(valore) -> str:
    return _testo(valore).upper()


def _tempo_decisione(decisione: dict) -> dt.datetime | None:
    return _parse_iso(decisione.get("tempo"))


def _tempo_tentativo(tentativo: dict) -> dt.datetime | None:
    for campo in CAMPI_TEMPO_TENTATIVO:
        istante = _parse_iso(tentativo.get(campo))
        if istante is not None:
            return istante
    return None


def _parse_iso(valore) -> dt.datetime | None:
    if not isinstance(valore, str) or not valore.strip():
        return None
    testo = valore.strip()
    if testo.endswith("Z"):
        testo = testo[:-1] + "+00:00"
    try:
        istante = dt.datetime.fromisoformat(testo)
    except ValueError:
        return None
    if istante.tzinfo is None:
        istante = istante.replace(tzinfo=dt.timezone.utc)
    return istante


def tentativo_ha_aperto(tentativo: dict) -> bool:
    """Vero se, da quello che il registro dichiara, il browser ha davvero inviato
    l'ordine (ticket presente, o esito che non comincia per "NON ")."""
    if tentativo.get("ticket"):
        return True
    esito = _testo(tentativo.get("esito")).upper()
    if not esito:
        return False
    if esito.startswith("NON "):
        return False
    return esito not in ("", "SCARTATO", "RIFIUTATO", "IGNORATO")


# --------------------------------------------------------------------------- abbinamento


def trova_tentativo_corrispondente(
    decisione: dict, tentativi: list[dict], tolleranza_minuti: float = TOLLERANZA_MINUTI_ABBINAMENTO
) -> tuple[dict | None, bool]:
    """Cerca, fra i tentativi del browser, quello che corrisponde alla decisione.

    Abbinamento INDIRETTO (nessuna chiave comune tra i due registri): stesso asset,
    stesso indicatore/nome_formazione (confronto case-insensitive, anche per
    sottostringa, perche' i due registri possono scrivere il nome in forma diversa) e
    tempo entro `tolleranza_minuti`. Ritorna (tentativo, affidabile): affidabile=False
    quando non si trova nessun candidato plausibile, o quando ne corrispondono piu' di
    uno (ambiguo): in quel caso non si indovina, si dichiara "non verificabile".
    """
    asset = _asset_normalizzato(decisione.get("asset"))
    indicatore = _testo_minuscolo(decisione.get("indicatore"))
    tempo_decisione = _tempo_decisione(decisione)

    if not asset or not indicatore or tempo_decisione is None:
        return None, False

    candidati = []
    for tentativo in tentativi:
        if _asset_normalizzato(tentativo.get("asset")) != asset:
            continue
        nome_formazione = _testo_minuscolo(tentativo.get("nome_formazione"))
        if not nome_formazione:
            continue
        if indicatore not in nome_formazione and nome_formazione not in indicatore:
            continue
        tempo_tentativo = _tempo_tentativo(tentativo)
        if tempo_tentativo is None:
            continue
        differenza_minuti = abs((tempo_decisione - tempo_tentativo).total_seconds()) / 60.0
        if differenza_minuti <= tolleranza_minuti:
            candidati.append((differenza_minuti, tentativo))

    if not candidati:
        return None, False
    if len(candidati) > 1:
        # Piu' di un tentativo plausibile nella stessa finestra: ambiguo, non si indovina.
        candidati.sort(key=lambda coppia: coppia[0])
        migliori = [c for c in candidati if c[0] == candidati[0][0]]
        if len(migliori) > 1:
            return None, False
    return candidati[0][1], True


# --------------------------------------------------------------------------- righe + esito


def costruisci_righe(decisioni: list[dict], tentativi: list[dict]) -> list[dict]:
    righe = []
    for decisione in decisioni:
        python_accetta = decisione.get("accettato") is True
        tentativo, affidabile = trova_tentativo_corrispondente(decisione, tentativi)

        if not affidabile:
            browser_ha_aperto = None
            coincide = None
            categoria = "non_verificabile"
        else:
            browser_ha_aperto = tentativo_ha_aperto(tentativo)
            coincide = python_accetta == browser_ha_aperto
            if coincide:
                categoria = "coincide"
            elif python_accetta and not browser_ha_aperto:
                categoria = "python_accetta_browser_scarta"
            else:
                categoria = "python_scarta_browser_apre"

        righe.append({
            "tempo": decisione.get("tempo"),
            "asset": decisione.get("asset"),
            "indicatore": decisione.get("indicatore"),
            "direzione": decisione.get("direzione"),
            "chiave": decisione.get("chiave"),
            "python_accetterebbe": python_accetta,
            "motivo_python": decisione.get("motivo"),
            "browser_ha_aperto": browser_ha_aperto,
            "ticket_browser": (tentativo or {}).get("ticket"),
            "coincide": coincide,
            "categoria": categoria,
            "abbinamento_affidabile": affidabile,
        })
    return righe


def calcola_riepilogo(righe: list[dict]) -> dict:
    totale = len(righe)
    coincidono = sum(1 for r in righe if r["categoria"] == "coincide")
    non_verificabili = sum(1 for r in righe if r["categoria"] == "non_verificabile")
    python_scarta_browser_apre = sum(1 for r in righe if r["categoria"] == "python_scarta_browser_apre")
    python_accetta_browser_scarta = sum(1 for r in righe if r["categoria"] == "python_accetta_browser_scarta")
    non_coincidono = python_scarta_browser_apre + python_accetta_browser_scarta
    return {
        "totale_segnali": totale,
        "coincidono": coincidono,
        "non_coincidono": non_coincidono,
        "non_verificabili": non_verificabili,
        "divergenze": {
            "python_ha_scartato_ma_il_browser_ha_aperto": python_scarta_browser_apre,
            "python_avrebbe_accettato_ma_il_browser_ha_scartato": python_accetta_browser_scarta,
        },
    }


# --------------------------------------------------------------------------------- scrittura


def _scrivi_atomico(percorso: str, contenuto: str) -> None:
    os.makedirs(os.path.dirname(percorso), exist_ok=True)
    temporaneo = percorso + ".tmp"
    with open(temporaneo, "w", encoding="utf-8") as f:
        f.write(contenuto)
    os.replace(temporaneo, percorso)


LEGENDA_MD = """## Come si legge questa pagina (per chi non programma)

Questo file confronta, per ogni segnale di apertura calcolato dal sito, **due giudizi
indipendenti**: quello del browser (cosa e' successo davvero, ha aperto o no l'ordine) e
quello del secondo controllo scritto in Python (cosa avrebbe fatto lui, da solo, con le
sue regole). Serve per vedere se i due si fidano delle stesse cose o no.

- **Data/ora**: quando e' nato il segnale (ora UTC, come nei registri).
- **Asset**: lo strumento (es. XAUUSD, EURUSD).
- **Indicatore**: quale regola/strategia ha generato il segnale.
- **Direzione**: BUY (acquisto) o SELL (vendita).
- **Browser**: se il programma che gira davvero sul sito ha aperto l'ordine oppure no.
- **Python (decisore)**: se il secondo controllo, rifacendo i suoi calcoli, avrebbe
  accettato lo stesso segnale oppure lo avrebbe scartato (e con quale motivo).
- **Coincide**: **si'** quando i due sono d'accordo (entrambi aprono o entrambi scartano);
  **no** quando sono in disaccordo; **non verificabile** quando questo file non e' riuscito
  a collegare con certezza il segnale del decisore a un tentativo del browser (succede
  perche' i due registri non condividono una chiave comune: il collegamento si fa per
  asset + indicatore + orario vicino, e quando questo non basta il file lo dice invece di
  indovinare).
- **Coincide: no** NON significa che qualcosa sia stato fatto male: significa solo che le
  due regole, oggi, non danno lo stesso verdetto su quel segnale. E' materiale per capire
  come perfezionare le regole, non un allarme da solo.

**IMPORTANTE**: questo file e' **di sola lettura**. Non ha mai aperto, chiuso o modificato
nessun ordine: legge solo registri che altri programmi hanno gia' scritto su disco e mette
a confronto i numeri. Se volete cambiare qualcosa (una regola, una soglia), si cambia altrove,
non qui.
"""


def genera_markdown(righe: list[dict], riepilogo: dict, errori: list[str]) -> str:
    adesso = dt.datetime.now(dt.timezone.utc).isoformat()
    righe_md = [
        "# Confronto decisore Python / browser",
        "",
        f"Corsa generata il {adesso} (UTC).",
        "",
        LEGENDA_MD,
        "",
    ]

    if errori:
        righe_md.append("## Avvisi")
        righe_md.append("")
        for errore in errori:
            righe_md.append(f"- {errore}")
        righe_md.append("")

    if not righe:
        righe_md.append(
            "**Nessun dato ancora**: non ci sono segnali candidati da confrontare. "
            "Il periodo di osservazione non e' iniziato (o non ci sono ancora file nei "
            "registri), non e' un errore."
        )
        righe_md.append("")
        return "\n".join(righe_md) + "\n"

    righe_md.append("## Tabella dei segnali")
    righe_md.append("")
    righe_md.append("| Data/ora | Asset | Indicatore | Direzione | Browser | Python (decisore) | Coincide | Motivo quando scartano |")
    righe_md.append("|---|---|---|---|---|---|---|---|")
    for r in righe:
        if r["abbinamento_affidabile"]:
            browser_testo = "ha aperto" if r["browser_ha_aperto"] else "ha scartato"
        else:
            browser_testo = "non verificabile"
        python_testo = "avrebbe accettato" if r["python_accetterebbe"] else "avrebbe scartato"
        if r["coincide"] is None:
            coincide_testo = "non verificabile"
        else:
            coincide_testo = "si" if r["coincide"] else "no"
        motivo = (r.get("motivo_python") or "").replace("|", "/")
        righe_md.append(
            f"| {r.get('tempo') or ''} | {r.get('asset') or ''} | {r.get('indicatore') or ''} | "
            f"{r.get('direzione') or ''} | {browser_testo} | {python_testo} | {coincide_testo} | {motivo} |"
        )
    righe_md.append("")

    righe_md.append("## Riepilogo numerico")
    righe_md.append("")
    righe_md.append(f"- Segnali totali confrontati: {riepilogo['totale_segnali']}")
    righe_md.append(f"- Coincidono (stesso verdetto): {riepilogo['coincidono']}")
    righe_md.append(f"- NON coincidono: {riepilogo['non_coincidono']}")
    righe_md.append(f"- Non verificabili (collegamento al browser incerto): {riepilogo['non_verificabili']}")
    righe_md.append("")
    righe_md.append("### Divergenze per tipo")
    righe_md.append("")
    righe_md.append(
        "- Python ha scartato ma il browser ha aperto: "
        f"{riepilogo['divergenze']['python_ha_scartato_ma_il_browser_ha_aperto']} casi"
    )
    righe_md.append(
        "- Python avrebbe accettato ma il browser ha scartato: "
        f"{riepilogo['divergenze']['python_avrebbe_accettato_ma_il_browser_ha_scartato']} casi"
    )
    righe_md.append("")
    return "\n".join(righe_md) + "\n"


def genera_report(risultati_dir: str | None = None) -> dict:
    """Legge i registri in `risultati_dir` (default: cartella risultati/ del progetto),
    scrive CONFRONTO_PYTHON_BROWSER.md/.json e ritorna {righe, riepilogo, errori}."""
    risultati_dir = risultati_dir or RISULTATI
    decisioni, errore_decisioni = carica_decisioni(risultati_dir)
    tentativi, errore_tentativi = carica_tentativi(risultati_dir)

    errori = []
    if errore_decisioni == "manca":
        errori.append(
            "Nessun file DECISIONE_FINALE_PY.json: il decisore Python non ha ancora "
            "scritto nessun verdetto (periodo di osservazione non iniziato)."
        )
    elif errore_decisioni:
        errori.append(f"DECISIONE_FINALE_PY.json: {errore_decisioni} — ignorato, trattato come assente.")

    if errore_tentativi == "manca":
        errori.append(
            "Nessun file REGISTRO_TRADE_LIVE.json: non si sa ancora cosa ha fatto il "
            "browser; ogni segnale risultera' 'non verificabile'."
        )
    elif errore_tentativi:
        errori.append(f"REGISTRO_TRADE_LIVE.json: {errore_tentativi} — ignorato, trattato come assente.")

    righe = costruisci_righe(decisioni, tentativi)
    riepilogo = calcola_riepilogo(righe)

    markdown = genera_markdown(righe, riepilogo, errori)
    _scrivi_atomico(os.path.join(risultati_dir, "CONFRONTO_PYTHON_BROWSER.md"), markdown)

    corpo_json = {
        "generato_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "avvisi": errori,
        "righe": righe,
        "riepilogo": riepilogo,
    }
    _scrivi_atomico(
        os.path.join(risultati_dir, "CONFRONTO_PYTHON_BROWSER.json"),
        json.dumps(corpo_json, ensure_ascii=False, indent=2),
    )

    return corpo_json


if __name__ == "__main__":
    risultato = genera_report()
    print(
        f"[confronto_decisore] segnali: {risultato['riepilogo']['totale_segnali']}, "
        f"coincidono: {risultato['riepilogo']['coincidono']}, "
        f"non coincidono: {risultato['riepilogo']['non_coincidono']}, "
        f"non verificabili: {risultato['riepilogo']['non_verificabili']}"
    )
