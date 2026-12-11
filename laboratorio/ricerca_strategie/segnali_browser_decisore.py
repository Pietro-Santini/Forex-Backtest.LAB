"""Decisore Python dei segnali calcolati dal browser — Forex Backtest LAB.

PASSO 2 dell'unificazione delle decisioni di apertura (richiesta R66, 2 dicembre 2026):
"Python rilegga i segnali già calcolati dal browser (pull-back, No-Wick, motore), senza
riscriverli da zero". Il browser (app.html, porta unica `fblAutoInviaOrdineDemo`) esporta
GIA' ogni suo esito — accettato o scartato con il motivo — verso il ponte Python
(`POST /segnali/candidato`, registro letto da `GET /segnali/candidati`). Questo modulo e'
il SECONDO cervello che rilegge quei segnali VERI (non li ricalcola) e applica una propria
validazione finale, indipendente, come doppio controllo prima di considerare un'apertura
degna di fiducia.

REGOLA NON NEGOZIABILE DI QUESTO PASSO: SOLA OSSERVAZIONE. Questo modulo non fa MAI una
POST, non apre e non chiude nessuna posizione. Legge solo:
  - GET /segnali/candidati  (sul ponte, i candidati del browser)
  - GET /positions          (sul ponte, le posizioni vere aperte ora, per la regola §12)
Scrive solo dentro risultati/ (DECISIONE_FINALE_PY.json/.md, SEGNALI_BROWSER_CURSORE.json).
Un'eventuale accensione dell'invio reale da questo modulo e' SOLO una dichiarazione futura
(variabile FBL_ORDINI_DEMO, stesso schema di esecutore_demo_live.py): oggi non esiste nessun
codice in questo file che possa fare una POST, qualunque sia il valore della variabile.

Validazione finale propria (indipendente da quella del browser — non fiducia cieca):
  - Vengono guardate SOLO le voci con accettato=true (il browser ha gia' scartato le altre
    per motivi tecnici: stop troppo vicino, RR basso, tetto raggiunto eccetera; non si rifa
    quel lavoro, ma non ci si fida nemmeno della sua parola: si ricontrolla da zero).
  - RR minimo dichiarato: FBL_RR_MIN_DECISORE (default 1.5), ricalcolato da entry/sl/tp.
  - Eta' massima del segnale: FBL_SCADENZA_MINUTI_DECISORE (default 30 minuti), dal campo
    'tempo' della voce.
  - Regola §12 (cervello/REGOLE.md): una sola posizione aperta per la coppia
    indicatore(strategia) + asset + direzione. Le posizioni vere si leggono da GET /positions
    sul ponte; se il ponte non risponde a QUELLA chiamata la regola non si puo' verificare e
    il segnale viene scartato per prudenza (fail-closed), non accettato per default.

Parametri (variabili d'ambiente):
  FBL_PONTE_URL               http://127.0.0.1:8000   indirizzo del ponte Python
  FBL_RR_MIN_DECISORE         1.5                     reward/risk minimo richiesto dal decisore
  FBL_SCADENZA_MINUTI_DECISORE 30                      eta' massima del segnale, in minuti
  FBL_TIMEOUT_GET_DECISORE    10                      timeout delle GET in secondi
  FBL_ORDINI_DEMO             (non usata qui: nessuna POST esiste in questo file)

Uso:
    python laboratorio/ricerca_strategie/segnali_browser_decisore.py
"""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

try:
    from soglie_minime_asset import soglia_minima_pip as _soglia_minima_pip_asset
except Exception:
    from laboratorio.ricerca_strategie.soglie_minime_asset import soglia_minima_pip as _soglia_minima_pip_asset

try:
    from veto_macro_soft import valuta_veto_macro as _valuta_veto_macro
except Exception:
    from laboratorio.ricerca_strategie.veto_macro_soft import valuta_veto_macro as _valuta_veto_macro

try:
    from filtro_rr_minimo import valuta_rr_minimo as _valuta_rr_minimo
except Exception:
    from laboratorio.ricerca_strategie.filtro_rr_minimo import valuta_rr_minimo as _valuta_rr_minimo

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

# ------------------------------------------------------------------ costanti

QUI = os.path.dirname(os.path.abspath(__file__))
RISULTATI = os.path.join(QUI, "risultati")

P_CURSORE = os.path.join(RISULTATI, "SEGNALI_BROWSER_CURSORE.json")
P_DECISIONE_JSON = os.path.join(RISULTATI, "DECISIONE_FINALE_PY.json")
P_DECISIONE_MD = os.path.join(RISULTATI, "DECISIONE_FINALE_PY.md")

PONTE = os.environ.get("FBL_PONTE_URL", "http://127.0.0.1:8000")
RR_MIN_DECISORE = float(os.environ.get("FBL_RR_MIN_DECISORE", "1.5"))
RR_MIN_A2 = max(1.0, float(os.environ.get("FBL_RR_MIN_A2", "1.2")))
DISTANZA_MIN_PIP_A2 = float(os.environ.get("FBL_DISTANZA_MIN_PIP_A2", "20.0"))
SCADENZA_MINUTI_DECISORE = float(os.environ.get("FBL_SCADENZA_MINUTI_DECISORE", "30"))
TIMEOUT_GET = float(os.environ.get("FBL_TIMEOUT_GET_DECISORE", "10"))

# Punto 12 della lista proprietario: il TETTO per asset (es. "massimo 5 posizioni aperte
# su EURUSD, qualunque strategia") e' un numero DIVERSO dalla regola §12 (una posizione
# per strategia+asset+direzione). §12 confronta indicatore+asset+direzione; il tetto per
# asset conta TUTTE le posizioni aperte sullo stesso asset, qualunque indicatore o
# direzione, e scarta quando il numero e' raggiunto. 0 (default) = nessun tetto: senza
# pannello salvato il comportamento di oggi resta identico (nessuna regressione).
MAX_POSIZIONI_PER_ASSET = int(os.environ.get("FBL_MAX_POSIZIONI_PER_ASSET_PY", "0") or "0")

# Il pannello "Bot automatico" ha un interruttore 'master': se e' spento, NESSUN modulo deve
# inviare ordini reali, qualunque sia il valore di FBL_ORDINI_DEMO_PY. Il loop
# (segnali_browser_decisore_loop.py) legge il pannello e passa FBL_MASTER_BOT_PY="0" quando
# master=false. Variabile assente (pannello mai salvato, o master true) = comportamento di
# oggi invariato.
MASTER_SPENTO = os.environ.get("FBL_MASTER_BOT_PY") == "0"

# ---------------------------------------------------- PASSO 9 — invio reale (SOLO DEMO)
#
# Via libera del proprietario (2 dicembre 2026, in chat): «ti do il via python verifica ed
# esegue ordini». Stesso schema di esecutore_demo_live.py: DEFAULT = DRY-RUN, nessuna POST.
# L'invio reale avviene SOLO con FBL_ORDINI_DEMO_PY=1 ESPLICITO, e SOLO dopo aver riverificato
# (GET /account, con /health come controllo incrociato) che il conto collegato e' DEMO:
# trade_mode==0 e reale is False. Nessuna eccezione, nessuna scorciatoia per il conto vero.
P_ORDINI_INVIATI = os.path.join(RISULTATI, "ORDINI_INVIATI_PY.json")

ORDINI_DEMO_PY = os.environ.get("FBL_ORDINI_DEMO_PY") == "1"
LOGIN_DEMO_ATTESO = str(os.environ.get("FBL_LOGIN_DEMO", "10013846026"))
SERVER_DEMO_ATTESO = os.environ.get("FBL_SERVER_DEMO", "MetaQuotes-Demo")
TIMEOUT_POST_DECISORE = float(os.environ.get("FBL_TIMEOUT_POST_DECISORE", "10"))

# Campi dove puo' comparire il nome dell'indicatore/strategia dentro una posizione
# vera letta da /positions (il ponte non garantisce un campo fisso: si guardano
# tutti quelli plausibili, nell'ordine). Se nessuno e' presente, il confronto della
# regola §12 ricade sul solo asset+direzione (piu' prudente, non meno).
CAMPI_INDICATORE_POSIZIONE = ("indicatore", "comment", "commento", "strategia", "nome_formazione")


# --------------------------------------------------------------------- rete
#
# UNICA funzione che parla col ponte in lettura. Nessuna funzione di POST esiste
# in questo file: non per una variabile spenta, ma perche' il codice non c'e'.


def get_json(url: str) -> tuple[dict | list | None, str | None]:
    """Una sola GET. Ritorna (corpo, errore)."""
    try:
        with urllib.request.urlopen(url, timeout=TIMEOUT_GET) as risposta:
            return json.load(risposta), None
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        return None, f"{type(exc).__name__}: {exc}"


def leggi_candidati(dopo: str | None) -> tuple[list[dict], str | None]:
    """GET /segnali/candidati, con `dopo` per leggere solo le voci nuove."""
    url = f"{PONTE}/segnali/candidati"
    if dopo:
        url += "?" + urllib.parse.urlencode({"dopo": dopo})
    corpo, errore = get_json(url)
    if errore:
        return [], errore
    if not isinstance(corpo, dict) or not corpo.get("ok", True):
        return [], str((corpo or {}).get("errore") or "risposta del ponte non valida")
    voci = corpo.get("voci")
    return (voci if isinstance(voci, list) else []), None


def leggi_posizioni() -> tuple[list[dict] | None, str | None]:
    """GET /positions. None (non []) se il ponte non ha risposto: §12 non verificabile."""
    corpo, errore = get_json(f"{PONTE}/positions")
    if errore:
        return None, errore
    if isinstance(corpo, list):
        return corpo, None
    if isinstance(corpo, dict) and isinstance(corpo.get("data"), list):
        return corpo["data"], None
    return None, "risposta di /positions non e' una lista di posizioni"


# ------------------------------------------------------------------- cursore


def leggi_cursore() -> str | None:
    try:
        with open(P_CURSORE, "r", encoding="utf-8") as f:
            corpo = json.load(f)
        valore = corpo.get("dopo")
        return valore if isinstance(valore, str) and valore else None
    except (OSError, ValueError, AttributeError):
        return None


def scrivi_cursore(dopo: str) -> None:
    os.makedirs(RISULTATI, exist_ok=True)
    temporaneo = P_CURSORE + ".tmp"
    with open(temporaneo, "w", encoding="utf-8") as f:
        json.dump({"dopo": dopo}, f, ensure_ascii=False, indent=2)
    os.replace(temporaneo, P_CURSORE)


# -------------------------------------------------------------- validazione


def _numero(valore) -> float | None:
    if valore is None or isinstance(valore, bool):
        return None
    try:
        n = float(valore)
    except (TypeError, ValueError):
        return None
    if n != n or n in (float("inf"), float("-inf")):
        return None
    return n


def rr_segnale(voce: dict) -> float | None:
    """RR ricalcolato dal decisore stesso da entry/sl/tp — non si fida del campo del browser."""
    entry = _numero(voce.get("entry"))
    sl = _numero(voce.get("sl"))
    tp = _numero(voce.get("tp"))
    if entry is None or sl is None or tp is None:
        return None
    rischio = abs(entry - sl)
    premio = abs(tp - entry)
    if rischio <= 0:
        return None
    return premio / rischio


def eta_minuti(tempo_iso: str | None, adesso: dt.datetime | None = None) -> float | None:
    """Minuti trascorsi da `tempo_iso` (ISO 8601) a `adesso` (default: ora UTC)."""
    if not isinstance(tempo_iso, str) or not tempo_iso.strip():
        return None
    testo = tempo_iso.strip()
    if testo.endswith("Z"):
        testo = testo[:-1] + "+00:00"
    try:
        istante = dt.datetime.fromisoformat(testo)
    except ValueError:
        return None
    if istante.tzinfo is None:
        istante = istante.replace(tzinfo=dt.timezone.utc)
    ora = adesso or dt.datetime.now(dt.timezone.utc)
    return (ora - istante).total_seconds() / 60.0


def direzione_normalizzata(valore) -> str | None:
    """'buy'/'long'/1 -> 'buy'; 'sell'/'short'/-1 -> 'sell'; altrimenti None."""
    if isinstance(valore, (int, float)) and not isinstance(valore, bool):
        if valore > 0:
            return "buy"
        if valore < 0:
            return "sell"
        return None
    if isinstance(valore, str):
        testo = valore.strip().lower()
        if testo in ("buy", "long", "acquisto", "1"):
            return "buy"
        if testo in ("sell", "short", "vendita", "-1"):
            return "sell"
    return None


def _asset_normalizzato(valore) -> str:
    return str(valore or "").strip().upper()


def posizione_lato(pos: dict) -> str | None:
    return direzione_normalizzata(pos.get("side") or pos.get("direzione") or pos.get("type"))


def posizione_indicatore(pos: dict) -> str | None:
    for campo in CAMPI_INDICATORE_POSIZIONE:
        valore = pos.get(campo)
        if isinstance(valore, str) and valore.strip():
            return valore.strip().lower()
    return None


def posizione_gia_aperta(voce: dict, posizioni: list[dict]) -> bool:
    """Regola §12: una posizione aperta per indicatore+asset+direzione.

    Se la posizione vera porta un campo che nomina l'indicatore (comment, strategia,
    nome_formazione...), il confronto e' PRECISO (stesso indicatore). Se nessuna
    posizione sull'asset+direzione porta un'indicazione di indicatore, si ricade,
    per prudenza, sul solo asset+direzione: non si apre comunque un secondo verso
    sullo stesso asset mentre uno e' gia' in piedi, anche senza sapere chi l'ha messo.
    """
    asset = _asset_normalizzato(voce.get("asset"))
    direzione = direzione_normalizzata(voce.get("direzione"))
    indicatore = str(voce.get("indicatore") or "").strip().lower()
    if not asset or not direzione:
        return False
    for pos in posizioni:
        if not isinstance(pos, dict):
            continue
        if _asset_normalizzato(pos.get("symbol") or pos.get("asset")) != asset:
            continue
        if posizione_lato(pos) != direzione:
            continue
        pos_indicatore = posizione_indicatore(pos)
        if pos_indicatore is None:
            return True  # nessuna indicazione: prudenza, stesso asset+direzione basta
        if indicatore and pos_indicatore == indicatore:
            return True
    return False


def conta_posizioni_asset(asset: str, posizioni: list[dict]) -> int:
    """Quante posizioni vere sono aperte su `asset`, qualunque indicatore o direzione.

    E' il numero del TETTO per asset (punto 12 della lista proprietario), diverso dal
    confronto indicatore+direzione della regola §12: qui si conta semplicemente quante
    posizioni esistono sullo stesso simbolo.
    """
    asset = _asset_normalizzato(asset)
    totale = 0
    for pos in posizioni:
        if not isinstance(pos, dict):
            continue
        if _asset_normalizzato(pos.get("symbol") or pos.get("asset")) == asset:
            totale += 1
    return totale


def valuta_voce(voce: dict, posizioni: list[dict] | None, adesso: dt.datetime | None = None,
                 rr_min: float | None = None, scadenza_minuti: float | None = None,
                 tetto_asset: int | None = None) -> dict:
    """Verdetto del decisore Python per UNA voce del registro del browser.

    Restituisce un dizionario con almeno: indicatore, asset, direzione, accettato
    (bool), motivo (str, sempre presente, anche quando accettato), e i valori
    ricalcolati (rr, eta_minuti) usati per decidere.
    """
    rr_min = RR_MIN_DECISORE if rr_min is None else rr_min
    scadenza_minuti = SCADENZA_MINUTI_DECISORE if scadenza_minuti is None else scadenza_minuti
    tetto_asset = MAX_POSIZIONI_PER_ASSET if tetto_asset is None else tetto_asset

    esito = {
        "indicatore": voce.get("indicatore"),
        "asset": voce.get("asset"),
        "direzione": voce.get("direzione"),
        "chiave": voce.get("chiave"),
        "tempo": voce.get("tempo"),
        "entry": voce.get("entry"),
        "sl": voce.get("sl"),
        "tp": voce.get("tp"),
        "lots": voce.get("lots"),
        "rr": None,
        "eta_minuti": None,
        "dist_pip": None,
        "accettato": False,
        "motivo": None,
    }

    if voce.get("accettato") is not True:
        esito["motivo"] = (
            "IGNORATO — il browser ha già scartato questo candidato "
            f"({voce.get('motivo') or 'motivo non dichiarato'}); il decisore non rivaluta "
            "un segnale che l'app ha già respinto"
        )
        return esito

    # A2: pip_size e distanza/RR minimi
    pip_size = _numero(voce.get("pip_size") if "pip_size" in voce else voce.get("pipSize"))
    if pip_size is None:
        pip_size = _numero(voce.get("pip"))
    rr = rr_segnale(voce)
    esito["rr"] = rr
    dist_pip = None
    if pip_size is not None and pip_size > 0:
        entry = _numero(voce.get("entry"))
        sl = _numero(voce.get("sl"))
        if entry is not None and sl is not None:
            dist_pip = abs(entry - sl) / pip_size
    esito["dist_pip"] = dist_pip

    # (A) dati mancanti A2
    if rr is None or dist_pip is None:
        dettagli = []
        if voce.get("entry") is None or voce.get("sl") is None or voce.get("tp") is None:
            dettagli.append("entry/sl/tp mancanti o non validi")
        if rr is None and not (voce.get("entry") is None or voce.get("sl") is None or voce.get("tp") is None):
            dettagli.append("RR non calcolabile (stop su entry?)")
        if pip_size is None or (pip_size is not None and pip_size <= 0):
            dettagli.append("pip_size mancante/non valido")
        elif dist_pip is None:
            dettagli.append("distanza non calcolabile")
        det = "; ".join(dettagli) if dettagli else "dati mancanti"
        esito["motivo"] = f"A2_RIFIUTATO: RR/distanza non calcolabili (dati mancanti) — {det}"
        return esito

    # (B) distanza minima A2 (soglia per classe/asset, P0-2; override globale env se impostato)
    soglia_dist = _soglia_minima_pip_asset(voce.get("asset") or voce.get("symbol"))
    _ov_dist = os.environ.get("FBL_DISTANZA_MIN_PIP_A2")
    if _ov_dist is not None and str(_ov_dist).strip() != "":
        try:
            soglia_dist = float(_ov_dist)
        except ValueError:
            pass
    if dist_pip < soglia_dist:
        esito["motivo"] = (
            f"A2_RIFIUTATO (distanza): dist_pip={dist_pip:.4f}, soglia={soglia_dist:.2f}, "
            f"asset={voce.get('asset')}, comment=A2 iniziale"
        )
        return esito

    # (C) RR minimo A2
    if rr < RR_MIN_A2:
        esito["motivo"] = (
            f"A2_RIFIUTATO (RR): rr={rr:.4f}, soglia={RR_MIN_A2:.2f}, "
            f"asset={voce.get('asset')}, comment=A2 iniziale"
        )
        return esito

    # (D) controllo RR_MIN_DECISORE (1.5) come oggi se rr>=1.2 ma <1.5
    if rr < rr_min:
        esito["motivo"] = f"SCARTATO — RR {rr:.2f} sotto il minimo richiesto {rr_min:.2f} (FBL_RR_MIN_DECISORE)"
        return esito

    # (D2) RR minimo target P2-4 (soft, disattivato di default)
    blocca_rr, motivo_rr = _valuta_rr_minimo(rr=rr)
    if blocca_rr:
        esito["motivo"] = f"SCARTATO � {motivo_rr}"
        return esito

    # Poi età
    eta = eta_minuti(voce.get("tempo"), adesso)
    esito["eta_minuti"] = eta
    if eta is None:
        esito["motivo"] = "SCARTATO — campo 'tempo' mancante o non leggibile: età del segnale non verificabile"
        return esito
    if eta > scadenza_minuti:
        esito["motivo"] = (
            f"SCARTATO — segnale troppo vecchio: {eta:.1f} minuti, oltre il limite di "
            f"{scadenza_minuti:.0f} minuti (FBL_SCADENZA_MINUTI_DECISORE)"
        )
        return esito

    if posizioni is None:
        esito["motivo"] = (
            "SCARTATO — /positions sul ponte non ha risposto: la regola §12 (una posizione "
            "per indicatore+asset+direzione) non è verificabile, e per prudenza il segnale "
            "non viene accettato senza quella verifica"
        )
        return esito
    if posizione_gia_aperta(voce, posizioni):
        esito["motivo"] = (
            f"SCARTATO — regola §12: esiste già una posizione aperta per "
            f"{voce.get('indicatore')}/{voce.get('asset')}/{voce.get('direzione')}"
        )
        return esito

    if tetto_asset and tetto_asset > 0:
        n_asset = conta_posizioni_asset(voce.get("asset"), posizioni)
        if n_asset >= tetto_asset:
            esito["motivo"] = (
                f"SCARTATO — tetto {tetto_asset} posizioni per asset raggiunto "
                f"({n_asset} già aperte su {voce.get('asset')}, qualunque strategia)"
            )
            return esito

    blocca_macro, motivo_macro = _valuta_veto_macro()
    if blocca_macro:
        esito["motivo"] = f"SCARTATO � {motivo_macro}"
        return esito

    esito["accettato"] = True
    esito["motivo"] = (
        f"ACCETTATO — RR {rr:.2f} ≥ {rr_min:.2f}, dist_pip {dist_pip:.2f} ≥ {DISTANZA_MIN_PIP_A2:.2f}, "
        f"età {eta:.1f} min ≤ {scadenza_minuti:.0f} min, "
        "nessuna posizione aperta per questa coppia indicatore/asset/direzione"
    )
    return esito


# --------------------------------------------------------------------- IO


def scrivi_output(decisioni: list[dict]) -> None:
    os.makedirs(RISULTATI, exist_ok=True)

    temporaneo = P_DECISIONE_JSON + ".tmp"
    with open(temporaneo, "w", encoding="utf-8") as f:
        json.dump(decisioni, f, ensure_ascii=False, indent=2)
    os.replace(temporaneo, P_DECISIONE_JSON)

    accettati = sum(1 for d in decisioni if d.get("accettato"))
    righe = [
        "# Decisione finale Python sui segnali del browser",
        "",
        f"Generato il {dt.datetime.now(dt.timezone.utc).isoformat()} — "
        "SOLA OSSERVAZIONE, nessun ordine inviato da questo modulo.",
        "",
        f"Voci valutate: {len(decisioni)} — accettate dal decisore: {accettati}, "
        f"scartate/ignorate: {len(decisioni) - accettati}.",
        "",
    ]
    for d in decisioni:
        righe.append(f"## {d.get('indicatore')} — {d.get('asset')} {d.get('direzione')}")
        righe.append("")
        righe.append(f"- Esito: {'ACCETTATO' if d.get('accettato') else 'scartato/ignorato'}")
        righe.append(f"- Motivo: {d.get('motivo')}")
        if d.get("rr") is not None:
            righe.append(f"- RR ricalcolato: {d['rr']:.2f}")
        if d.get("eta_minuti") is not None:
            righe.append(f"- Età del segnale: {d['eta_minuti']:.1f} minuti")
        righe.append(f"- Tempo del segnale: {d.get('tempo')}")
        righe.append("")

    temporaneo_md = P_DECISIONE_MD + ".tmp"
    with open(temporaneo_md, "w", encoding="utf-8") as f:
        f.write("\n".join(righe) + "\n")
    os.replace(temporaneo_md, P_DECISIONE_MD)


def post_json(url: str, corpo: dict) -> tuple[dict | None, str | None]:
    """UNICA funzione di questo file che fa una POST. Chiamata solo da
    invia_ordine_reale_se_abilitato(), solo con FBL_ORDINI_DEMO_PY=1 e conto demo verificato."""
    dati = json.dumps(corpo).encode("utf-8")
    richiesta = urllib.request.Request(
        url, data=dati, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(richiesta, timeout=TIMEOUT_POST_DECISORE) as risposta:
            return json.load(risposta), None
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        return None, f"{type(exc).__name__}: {exc}"


def verifica_conto_demo() -> tuple[bool, str | None]:
    """Riverifica (GET /account, /health come controllo incrociato) che il conto e' DEMO.

    Fail-closed: qualunque dubbio (rete irraggiungibile, trade_mode!=0, reale non False,
    login/server diversi da quelli demo attesi) blocca l'invio. Stesso controllo di
    verifica_conto() in esecutore_demo_live.py, rifatto qui indipendentemente.
    """
    health, errore_h = get_json(f"{PONTE}/health")
    account, errore_a = get_json(f"{PONTE}/account")
    if errore_a:
        return False, f"/account non leggibile: {errore_a}"
    if not isinstance(account, dict):
        return False, "/account non ha restituito un oggetto"
    if errore_h:
        return False, f"/health non leggibile: {errore_h}"
    if not isinstance(health, dict) or health.get("status") != "ok":
        return False, "health.status non e' 'ok'"

    trade_mode = account.get("trade_mode")
    reale = account.get("reale")
    login = str(account.get("login") or "")
    server = str(account.get("server") or "")
    if trade_mode != 0:
        return False, f"trade_mode={trade_mode!r} non e' 0 (DEMO)"
    if reale is not False:
        return False, f"reale={reale!r} non e' False"
    if login and login != LOGIN_DEMO_ATTESO:
        return False, f"login {login} diverso dal demo atteso {LOGIN_DEMO_ATTESO}"
    if server and server != SERVER_DEMO_ATTESO:
        return False, f"server {server} diverso dal demo atteso {SERVER_DEMO_ATTESO}"
    return True, None


def leggi_ordini_inviati() -> set[str]:
    """Chiavi dei segnali gia' inviati da questo modulo: sopravvive al riavvio del processo."""
    dati = leggi_json_generico(P_ORDINI_INVIATI, None)
    if isinstance(dati, dict) and isinstance(dati.get("chiavi"), list):
        return {str(c) for c in dati["chiavi"]}
    return set()


def leggi_json_generico(percorso: str, ripiego):
    try:
        with open(percorso, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return ripiego


def registra_ordine_inviato(chiave: str) -> None:
    """Aggiunge `chiave` al registro su disco, cosi' non viene mai rinviata due volte."""
    chiavi = leggi_ordini_inviati()
    chiavi.add(chiave)
    os.makedirs(RISULTATI, exist_ok=True)
    temporaneo = P_ORDINI_INVIATI + ".tmp"
    with open(temporaneo, "w", encoding="utf-8") as f:
        json.dump({"chiavi": sorted(chiavi)}, f, ensure_ascii=False, indent=2)
    os.replace(temporaneo, P_ORDINI_INVIATI)


def invia_ordine_reale_se_abilitato(decisione: dict) -> dict | None:
    """Invia l'ordine demo reale al ponte, SOLO se tutte queste condizioni valgono:

      1. FBL_ORDINI_DEMO_PY=1 impostata esplicitamente (default: DRY-RUN, nessuna POST);
      2. la voce e' stata accettata dal decisore (chiamante: solo per accettato=True);
      3. il conto e', ORA, verificato come demo (verifica_conto_demo(), fail-closed);
      4. la chiave del segnale non e' mai stata inviata prima (registro su disco);
      5. il segnale non e' scaduto (stesso limite SCADENZA_MINUTI_DECISORE della decisione).

    Ritorna il dizionario della risposta del ponte se e' partita una POST andata a buon fine,
    altrimenti None (DRY-RUN, conto non demo, chiave gia' inviata, o POST rifiutata).
    """
    if not ORDINI_DEMO_PY:
        return None  # DRY-RUN di default: nessuna POST, qualunque sia il verdetto

    if MASTER_SPENTO:
        return None  # pannello "Bot automatico" con master=false: blocca SEMPRE l'invio
        # reale, anche se FBL_ORDINI_DEMO_PY=1 e' stata impostata esplicitamente altrove

    chiave = decisione.get("chiave")
    if not chiave:
        return None  # senza una chiave stabile non si puo' fare dedup: per prudenza, non si invia

    eta = decisione.get("eta_minuti")
    if eta is not None and eta > SCADENZA_MINUTI_DECISORE:
        return None  # il segnale e' scaduto nel frattempo: non si invia comunque

    chiavi_inviate = leggi_ordini_inviati()
    if str(chiave) in chiavi_inviate:
        return None  # dedup: questa chiave e' gia' stata inviata in una corsa precedente

    conto_demo, motivo_blocco = verifica_conto_demo()
    if not conto_demo:
        print(f"[segnali_browser_decisore] invio bloccato, conto non verificato demo: {motivo_blocco}")
        return None  # fail-closed: qualunque dubbio sul conto, niente POST

    direzione = direzione_normalizzata(decisione.get("direzione"))
    if direzione not in ("buy", "sell"):
        return None

    indicatore = str(decisione.get("indicatore") or "").strip() or "decisore"
    commento = f"FBL-Py-{indicatore}"[:31]
    # CAPITOLO 0A (4 dic 2026): mai fallback muto a 0.01. Se il sizing non è presente/valido,
    # l'ordine NON parte: meglio scartare che aprire con rischio non dichiarato.
    lots_raw = decisione.get("lots")
    try:
        volume = float(lots_raw)
    except (TypeError, ValueError):
        volume = None
    if volume is None or not math.isfinite(volume) or volume <= 0:
        print(f"[segnali_browser_decisore] invio bloccato: lots mancante/non valido ({lots_raw!r}); nessun fallback a 0.01")
        return None
    corpo = {
        "symbol": decisione.get("asset"),
        "side": "BUY" if direzione == "buy" else "SELL",
        "volume": volume,
        "sl": decisione.get("sl"),
        "tp": decisione.get("tp"),
        "comment": commento,
        "senzaConferma": True,
    }
    risposta, errore = post_json(f"{PONTE}/order/market", corpo)
    if errore or not isinstance(risposta, dict):
        print(f"[segnali_browser_decisore] POST /order/market rifiutata: {errore or risposta}")
        return None

    registra_ordine_inviato(str(chiave))
    return risposta


# ------------------------------------------------------------------ corsa


def esegui(dopo: str | None = None) -> list[dict]:
    """Legge i candidati nuovi dal ponte, li valuta, scrive l'esito e avanza il cursore."""
    cursore = dopo if dopo is not None else leggi_cursore()
    candidati, errore_candidati = leggi_candidati(cursore)
    if errore_candidati:
        print(f"[segnali_browser_decisore] impossibile leggere /segnali/candidati: {errore_candidati}")

    posizioni, errore_posizioni = leggi_posizioni()
    if errore_posizioni:
        print(f"[segnali_browser_decisore] impossibile leggere /positions: {errore_posizioni}")

    adesso = dt.datetime.now(dt.timezone.utc)
    decisioni = [valuta_voce(voce, posizioni, adesso) for voce in candidati]

    for decisione in decisioni:
        if decisione.get("accettato"):
            invia_ordine_reale_se_abilitato(decisione)

    scrivi_output(decisioni)

    tempi = [str(v.get("tempo")) for v in candidati if v.get("tempo")]
    if tempi:
        scrivi_cursore(max(tempi))

    return decisioni


if __name__ == "__main__":
    risultato = esegui()
    print(f"[segnali_browser_decisore] voci valutate: {len(risultato)}; "
          f"accettate: {sum(1 for d in risultato if d.get('accettato'))}")
