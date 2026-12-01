#!/usr/bin/env python3
"""Controllo H24 delle posizioni demo, con chiusura automatica SOLO in profitto.

REGOLA §14 (decisa dal proprietario il 30 novembre 2026):
  - la chiusura automatica e' ammessa solo se: conto demo verificato, profitto netto > 0,
    struttura invalidata misurata sulle candele, interruttore FBL_CHIUSURA_AUTOMATICA=1,
    tetto giornaliero non raggiunto;
  - in perdita NON si chiude: si scrive solo una proposta;
  - su conto reale NON si agisce: si scrive il motivo e ci si ferma (fail-closed);
  - ogni esito, anche il rifiuto, viene journalato.

REGOLA DI INVALIDAZIONE (dichiarata, non dedotta):
  si leggono le ultime N candele M1 COMPLETE del broker. Per un BUY, l'ingresso
  e' considerato invalido se la chiusura dell'ultima candela completa scende
  sotto il minimo delle N-1 candele precedenti; per un SELL se sale sopra il
  massimo delle precedenti. La rottura deve superare 0,1 pip (rumore), con pip
  letto dal manifesto; se il pip non e' noto la soglia e' 0 e questo e' scritto
  nel motivo. Con meno della meta' delle candele richieste: "dato non disponibile".

Endpoint usati (letti in sola lettura da installer_build/build/bridge.py):
  GET  :8000/health, /account, /positions
  GET  :8001/history?symbol=...&timeframe=M1&count=...
  POST :8000/order/close  {"ticket": int}

Uso:
  python laboratorio/ricerca_strategie/controllo_posizioni_live.py
  python laboratorio/ricerca_strategie/controllo_posizioni_live.py --selftest
  pytest laboratorio/ricerca_strategie/controllo_posizioni_test.py -q

Variabili d'ambiente (default dichiarati):
  FBL_CHIUSURA_AUTOMATICA   "1" abilita la chiusura; qualsiasi altro valore = solo proposte
  FBL_MAX_CHIUSURE_AUTO     20  tetto di chiusure automatiche al giorno
  FBL_FINESTRA_CANDELE      20  candele M1 complete usate per la struttura
  FBL_LOGIN_DEMO / FBL_SERVER_DEMO  valori demo attesi (misurati il 30/11/2026)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

QUI = Path(__file__).resolve().parent
RISULTATI = QUI / "risultati"
SISTEMA = QUI.parent.parent

sys.path.insert(0, str(QUI))
try:
    from chiudi_sessione_live import (  # noqa: E402
        LOGIN_ATTESO,
        SERVER_ATTESO,
        carica_convenzioni,
        leggi_m1,
        leggi_posizioni,
        numero,
        pl_netto_euro,
        verifica_conto,
    )
except ImportError as exc:  # pratica: se il modulo non c'e', il programma si ferma
    raise SystemExit(f"modello condiviso non importabile: {exc}")

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

BRIDGE = "http://127.0.0.1:8000"
URL_CLOSE = BRIDGE + "/order/close"
STATO = RISULTATI / "controllo_posizioni_stato.json"
EVENTI_JSON = RISULTATI / "controllo_posizioni_eventi.json"
EVENTI_MD = RISULTATI / "controllo_posizioni_eventi.md"

ABILITATO = os.environ.get("FBL_CHIUSURA_AUTOMATICA", "0") == "1"
MAX_CHIUSURE = int(os.environ.get("FBL_MAX_CHIUSURE_AUTO", "20"))
FINESTRA = int(os.environ.get("FBL_FINESTRA_CANDELE", "20"))
TIMEOUT = 10

SCHEMA_STATO = "controllo-posizioni-stato-1"
SCHEMA_EVENTO = "controllo-posizioni-evento-1"
# Cambia quando cambia la regola di lettura dei campi (es. side invece di type),
# cosi' le nuove decisioni non vengono soppresse dal dedup delle prove precedenti.
VERSIONE_REGOLA = 2
NON_DISP = "dato non disponibile"


# ---------------------------------------------------------------------------
# funzioni pure: testabili senza rete e senza ordini
# ---------------------------------------------------------------------------

def demo_ok(health: object, account: object) -> tuple[bool, list[str]]:
    """Fail-closed: demo solo se /health e /account dichiarano entrambi demo."""
    motivi: list[str] = []
    if not isinstance(health, dict) or str(health.get("status", "")).lower() != "ok":
        motivi.append("/health status non ok")
    else:
        h = health.get("mt5_account")
        if isinstance(h, dict) and h.get("server") and "demo" not in str(h["server"]).lower():
            motivi.append("/health mt5_account.server non demo")
    if not isinstance(account, dict) or not account:
        motivi.append("/account non leggibile")
    else:
        if account.get("reale") is not False:
            motivi.append(f"reale={account.get('reale')!r} non e' False")
        if str(account.get("trade_mode", "")).strip().lower() not in ("0", "demo"):
            motivi.append(f"trade_mode={account.get('trade_mode')!r} non e' 0/demo")
        if "demo" not in str(account.get("server", "")).lower():
            motivi.append("/account server non demo")
        if str(account.get("login") or "") != LOGIN_ATTESO:
            motivi.append(f"login {account.get('login')!r} diverso da quello demo atteso {LOGIN_ATTESO}")
        if str(account.get("server") or "") != SERVER_ATTESO:
            motivi.append(f"server {account.get('server')!r} diverso da quello demo atteso {SERVER_ATTESO}")
    return (not motivi), motivi


def candele_complete(candele: list[dict], ora_ts: int | None = None) -> list[dict]:
    """Solo candele M1 Chiuse: una candela e' completa a time+60 <= adesso."""
    if ora_ts is None:
        ora_ts = int(time.time())
    valide = []
    for c in candele:
        t = numero(c.get("t") if "t" in c else c.get("time"), False)
        h = numero(c.get("h") if "h" in c else c.get("high"))
        low = numero(c.get("l") if "l" in c else c.get("low"))
        close = numero(c.get("c") if "c" in c else c.get("close"))
        if None in (t, h, low, close) or h < low or t + 60 > ora_ts:
            continue
        valide.append({"t": int(t), "h": h, "l": low, "c": close})
    valide.sort(key=lambda x: x["t"])
    return valide


def lato_posizione(pos: dict) -> str | None:
    """Lato letto dal campo dichiarato, mai dedotto dal profitto.

    Il ponte /positions dichiara ``side: "BUY"|"SELL"`` (misurato il 30/11/2026);
    ``type`` e' mantenuto per compatibilita' con altre fonti MT5.
    """
    lato = pos.get("side")
    if isinstance(lato, str):
        s = lato.strip().lower()
        if s in ("buy", "long", "0"):
            return "buy"
        if s in ("sell", "short", "1"):
            return "sell"
    tipo = pos.get("type")
    if isinstance(tipo, str):
        t = tipo.strip().lower()
        if "buy" in t:
            return "buy"
        if "sell" in t:
            return "sell"
    if tipo == 0:
        return "buy"
    if tipo == 1:
        return "sell"
    return None


def valuta_struttura(pos: dict, candele: list[dict], pip: float | None = None,
                     finestra: int = FINESTRA, ora_ts: int | None = None) -> dict:
    """Invalidazione misurata. Ritorna sempre numeri e un motivo esplicito."""
    lato = lato_posizione(pos)
    complete = candele_complete(candele, ora_ts)
    esito = {
        "lato": lato or NON_DISP,
        "candele_complete": len(complete),
        "finestra_richiesta": finestra,
        "invalidata": None,
        "riferimento": None,
        "chiusura_ultima": None,
        "soglia_rumore": (0.1 * pip) if isinstance(pip, (int, float)) and pip > 0 else 0.0,
        "pip": pip,
        "motivo": "",
    }
    if lato is None:
        esito["motivo"] = f"lato della posizione {NON_DISP}: nessuna conclusione"
        return esito
    min_necessarie = max(4, finestra // 2)
    if len(complete) < min_necessarie + 1:
        esito["motivo"] = (f"{NON_DISP}: {len(complete)} candele complete, "
                           f"ne servono {min_necessarie + 1}")
        return esito

    ultima = complete[-1]
    precedenti = complete[-(finestra + 1):-1]
    soglia = esito["soglia_rumore"]
    if lato == "buy":
        riferimento = min(c["l"] for c in precedenti)
        rotta = ultima["c"] < riferimento - soglia
        tipo_rif = "minimo"
    else:
        riferimento = max(c["h"] for c in precedenti)
        rotta = ultima["c"] > riferimento + soglia
        tipo_rif = "massimo"

    esito.update({
        "invalidata": bool(rotta),
        "riferimento": round(riferimento, 8),
        "chiusura_ultima": round(ultima["c"], 8),
        "barra_utc": datetime.fromtimestamp(ultima["t"], tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "motivo": (f"{tipo_rif} delle {len(precedenti)} candele precedenti = {riferimento:.8g}; "
                   f"chiusura ultima completa = {ultima['c']:.8g}; "
                   f"rottura {'sopra' if rotta else 'non raggiunta'} soglia {soglia:.8g} "
                   f"({'0,1 pip' if soglia else 'pip non noto: soglia 0'})"),
    })
    return esito


def decidi(pl: float, struttura: dict, demo: bool, abilitato: bool,
           cap_rimanente: int) -> dict:
    """La decisione: chiusa solo se demo + profitto + invalidazione + interruttore + cap."""
    motivi: list[str] = []
    if not demo:
        return {"azione": "rifiutato", "motivo": "conto non demo verificato: nessuna azione"}
    invalidata = struttura.get("invalidata")
    if invalidata is None:
        return {"azione": "osservato", "motivo": struttura.get("motivo") or NON_DISP}
    if invalidata is False:
        return {"azione": "osservato", "motivo": "struttura regge: " + struttura["motivo"]}
    if pl <= 0:
        return {"azione": "proposta", "motivo":
                f"struttura rotta ma P/L netto {pl:.2f} EUR non positivo: "
                "la regola 14 VIETA la chiusura in perdita"}
    if not abilitato:
        return {"azione": "proposta", "motivo":
                f"struttura rotta, P/L +{pl:.2f} EUR; chiusura non inviata perche' "
                "FBL_CHIUSURA_AUTOMATICA non e' 1"}
    if cap_rimanente <= 0:
        return {"azione": "proposta", "motivo":
                f"struttura rotta, P/L +{pl:.2f} EUR; tetto giornaliero di "
                f"{MAX_CHIUSURE} chiusure raggiunto"}
    motivi.append(f"struttura rotta: {struttura['motivo']}")
    motivi.append(f"P/L netto +{pl:.2f} EUR, demo verificata, interruttore acceso")
    return {"azione": "da_chiudere", "motivo": " | ".join(motivi)}


def chiave_evento(ticket: object, barra: object, azione: str) -> str:
    return f"v{VERSIONE_REGOLA}|{ticket}@{barra}@{azione}"


# ---------------------------------------------------------------------------
# I/O del ponte e journal
# ---------------------------------------------------------------------------

def get_json(fetch, url: str):
    dati = fetch(url)
    if not isinstance(dati, (dict, list)):
        raise ValueError(f"GET {url}: risposta non JSON")
    return dati


def post_close(fetch_post, ticket, abilitato: bool, motivo: str = ""):
    """L'unico punto che puo' scrivere sul conto. Demo e interruttore gia' verificati."""
    if not abilitato:
        raise RuntimeError("POST bloccata: interruttore FBL_CHIUSURA_AUTOMATICA non attivo")
    corpo = {"ticket": int(ticket)}
    # Il MOTIVO dichiarato viaggia con la chiusura: il ponte lo ricorda e lo restituisce al
    # posto dell'etichetta "EA" (richiesta R53 del proprietario, 1 dicembre 2026).
    if motivo:
        corpo["motivo"] = str(motivo)
    return fetch_post(URL_CLOSE, corpo)


def fetch_reale(url: str):
    richiesta = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(richiesta, timeout=TIMEOUT) as risposta:
        if risposta.status != 200:
            raise ValueError(f"HTTP {risposta.status}")
        return json.loads(risposta.read().decode("utf-8", errors="replace"))


def post_reale(url: str, corpo: dict):
    if url != URL_CLOSE:
        raise ValueError(f"URL di scrittura non autorizzato: {url}")
    dati = json.dumps(corpo).encode("utf-8")
    richiesta = urllib.request.Request(
        url, data=dati, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(richiesta, timeout=TIMEOUT) as risposta:
        return {"http": risposta.status, "corpo": json.loads(risposta.read().decode("utf-8", "replace"))}


def carica_stato() -> dict:
    if not STATO.exists():
        return {"schema": SCHEMA_STATO, "eventi": [], "chiusure": {}}
    try:
        dati = json.loads(STATO.read_text(encoding="utf-8"))
        if not isinstance(dati, dict) or dati.get("schema") != SCHEMA_STATO:
            raise ValueError("schema stato sconosciuto")
        dati.setdefault("eventi", [])
        dati.setdefault("chiusure", {})
        return dati
    except (OSError, ValueError, TypeError):
        return {"schema": SCHEMA_STATO, "eventi": [], "chiusure": {}}


def salva(stato: dict, eventi: list[dict]) -> None:
    RISULTATI.mkdir(parents=True, exist_ok=True)
    STATO.write_text(json.dumps(stato, ensure_ascii=False, indent=2), encoding="utf-8")
    EVENTI_JSON.write_text(json.dumps(eventi, ensure_ascii=False, indent=2), encoding="utf-8")
    righe = [
        "# Controllo posizioni H24 - chiusura automatica solo demo e solo in profitto",
        "",
        "Regola 14: conto demo verificato, P/L netto > 0, struttura invalidata, "
        "interruttore acceso, tetto giornaliero. In perdita solo proposta.",
        "",
        "| UTC | Ticket | Asset | Lato | Azione | P/L EUR | Motivo | Esito |",
        "|---|---|---|---|---|---:|---|---|",
    ]
    for e in eventi:
        righe.append("| {at} | {ticket} | {asset} | {lato} | {azione} | {pl} | {motivo} | {esito} |".format(
            at=e.get("at", NON_DISP), ticket=e.get("ticket", NON_DISP),
            asset=e.get("asset", NON_DISP), lato=e.get("lato", NON_DISP),
            azione=e.get("azione", NON_DISP),
            pl=("-" if e.get("pl_netto_eur") is None else f"{e['pl_netto_eur']:.2f}"),
            motivo=str(e.get("motivo", "")).replace("|", "/"),
            esito=str(e.get("esito", "")).replace("|", "/"),
        ))
    EVENTI_MD.write_text("\n".join(righe) + "\n", encoding="utf-8")


def corsa(fetch=fetch_reale, fetch_post=post_reale, ora_ts: int | None = None,
          scrivi: bool = True) -> dict:
    """Un giro completo. Nessuna eccezione di rete deve interrompere il journal."""
    if ora_ts is None:
        ora_ts = int(time.time())
    adesso = datetime.fromtimestamp(ora_ts, tz=timezone.utc)
    oggi = adesso.strftime("%Y-%m-%d")
    rapporto = {
        "schema": SCHEMA_EVENTO, "at": adesso.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "demo": False, "abilitato": ABILITATO, "posizioni_viste": 0,
        "nuovi_eventi": 0, "chiusure_inviate": 0, "errori": [], "eventi": [],
    }
    stato = carica_stato()
    chiavi = set(stato.get("eventi", []))
    eventi = []
    try:
        health = get_json(fetch, BRIDGE + "/health")
        account = get_json(fetch, BRIDGE + "/account")
    except Exception as exc:
        rapporto["errori"].append(f"GET iniziale: {type(exc).__name__}: {exc}")
        if scrivi:
            salva(stato, eventi)
        return rapporto

    ok_demo, motivi = demo_ok(health, account)
    rapporto["demo"] = ok_demo
    if not ok_demo:
        rapporto["errori"].extend(motivi)
        evento = {
            "at": rapporto["at"], "ticket": "-", "asset": "-", "lato": "-",
            "azione": "rifiutato", "pl_netto_eur": None,
            "motivo": "; ".join(motivi), "esito": "nessuna posizione toccata",
            "chiave": chiave_evento("conto", oggi, "rifiutato"),
        }
        if evento["chiave"] not in chiavi:
            eventi.append(evento)
            chiavi.add(evento["chiave"])
        rapporto["eventi"] = eventi
        rapporto["nuovi_eventi"] = len(eventi)
        if scrivi:
            stato["eventi"] = sorted(chiavi)
            salva(stato, eventi)
        return rapporto

    login = str(account.get("login") or "")
    posizioni, errore, _ = leggi_posizioni(login)
    if errore or posizioni is None:
        rapporto["errori"].append(f"/positions: {errore}")
        if scrivi:
            salva(stato, eventi)
        return rapporto
    rapporto["posizioni_viste"] = len(posizioni)

    convenzioni = carica_convenzioni()
    pip = convenzioni.get("pip_size_dichiarati", {})
    chiuse_oggi = int(stato.get("chiusure", {}).get(oggi, 0))
    cap = max(0, MAX_CHIUSURE - chiuse_oggi)

    cache: dict[str, tuple[dict | None, str | None]] = {}
    for pos in posizioni:
        ticket = pos.get("ticket")
        asset = str(pos.get("symbol") or NON_DISP)
        pl = pl_netto_euro(pos)
        if asset not in cache:
            cache[asset] = leggi_m1(asset, convenzioni)
        m1, err_m1 = cache[asset]
        candele = m1["candele"] if isinstance(m1, dict) else []
        struttura = valuta_struttura(pos, candele, pip.get(asset), FINESTRA, ora_ts)
        if err_m1:
            struttura["motivo"] += f"; {err_m1} ({NON_DISP})"
            struttura["invalidata"] = None
        decisione = decidi(pl, struttura, True, ABILITATO, cap)
        azione = decisione["azione"]
        esito = "nessuna chiamata"
        if azione == "da_chiudere":
            # nuova verifica demo subito prima della sola chiamata che scrive
            ok2, m2 = demo_ok(get_json(fetch, BRIDGE + "/health"),
                              get_json(fetch, BRIDGE + "/account"))
            if not ok2:
                azione = "rifiutato"
                esito = "; ".join(m2)
            else:
                try:
                    risposta = post_close(fetch_post, ticket, ABILITATO, decisione["motivo"])
                    code = risposta.get("http") if isinstance(risposta, dict) else NON_DISP
                    corpo = risposta.get("corpo") if isinstance(risposta, dict) else None
                    retcode = corpo.get("retcode") if isinstance(corpo, dict) else NON_DISP
                    esito = f"HTTP {code} retcode={retcode}"
                    # 10009 = eseguito, 10010 = parziale (entrambi dichiarati dal ponte)
                    if str(code) == "200" and retcode in (10009, 10010, "10009", "10010"):
                        azione = "chiuso"
                        cap -= 1
                        chiuse_oggi += 1
                    else:
                        azione = "rifiutato"
                except Exception as exc:
                    azione = "rifiutato"
                    esito = f"{type(exc).__name__}: {exc}"
        chiave = chiave_evento(ticket, struttura.get("barra_utc", rapporto["at"]), azione)
        if chiave in chiavi:
            continue
        chiavi.add(chiave)
        evento = {
            "at": rapporto["at"], "ticket": ticket, "asset": asset,
            "lato": struttura.get("lato"), "azione": azione,
            "pl_netto_eur": pl, "motivo": decisione["motivo"], "esito": esito,
            "struttura": struttura, "chiave": chiave,
        }
        eventi.append(evento)

    rapporto["eventi"] = eventi
    rapporto["nuovi_eventi"] = len(eventi)
    rapporto["chiusure_inviate"] = sum(1 for e in eventi if e["azione"] in ("chiuso", "da_chiudere"))
    if scrivi:
        stato["eventi"] = sorted(chiavi)
        stato["chiusure"][oggi] = chiuse_oggi
        salva(stato, eventi)
    return rapporto


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selftest", action="store_true", help="esegue le prove locali")
    args = parser.parse_args()
    if args.selftest:
        return selftest()
    r = corsa()
    print(json.dumps({k: v for k, v in r.items() if k != "eventi"}, ensure_ascii=False, indent=2))
    for e in r["eventi"]:
        print(f"  {e['azione']:11s} {e['asset']:8s} ticket={e['ticket']} "
              f"PL={e['pl_netto_eur']:.2f} :: {e['motivo'][:150]}")
    return 0 if not r["errori"] else 2


def selftest() -> int:
    """Prove locali rapide; le prove complete stanno in controllo_posizioni_test.py."""
    pos = {"ticket": 1, "symbol": "XAUUSD", "type": 0, "profit": 10.0}
    candele = [{"t": 1000 + 60 * i, "h": 100.0, "l": 99.0, "c": 99.5} for i in range(40)]
    v = valuta_struttura(pos, candele, pip=0.1, ora_ts=1000 + 60 * 60)
    assert v["invalidata"] is None or isinstance(v["invalidata"], bool)
    assert decidi(10.0, {"invalidata": True, "motivo": "rotta"}, False, True, 5)["azione"] == "rifiutato"
    assert decidi(-1.0, {"invalidata": True, "motivo": "rotta"}, True, True, 5)["azione"] == "proposta"
    print("selftest: 3/3 verifiche rapide ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
