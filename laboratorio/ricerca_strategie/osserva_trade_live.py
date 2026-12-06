#!/usr/bin/env python3
"""Osservatore LIVE demo per singolo ticket — sola lettura del ponte, nessun ordine.

**Questo script e' pensato per essere richiamato ogni minuto da un'automazione
separata** (non creata qui): a ogni corsa confronta i ticket visti con
``risultati/osserva_trade_stato.json`` e scrive una riga per ogni ticket novo
aperto e per ogni ticket appena chiuso. L'automazione va decisa e avviata dal
proprietario; questo file non imposta timer e non si autoavvia.

GET di sola lettura su :8000 (health, account, positions, account_history).
Nessun POST, nessun ordine, nessuna chiusura di posizione, nessuna scrittura
sulle fonti lette (apertura_live_trade.*, REGISTRO_TRADE_LIVE.json, app.html,
ponte, installer, memoria del progetto). Scrive SOLO:

    risultati/osserva_trade_stato.json
    risultati/osserva_trade_eventi.json
    risultati/osserva_trade_eventi.md

Conto DEMO fail-closed: se saldo, trade_mode, server o health non dichiarano
inequivocabilmente demo, non scrive niente ed esce con codice 2.

Uso:
    python laboratorio/ricerca_strategie/osserva_trade_live.py
    python laboratorio/ricerca_strategie/osserva_trade_live.py --selftest

Dichiarazioni sui limiti misurati:
- ``/account_history`` non contiene il percorso intrabar. Lo SL/TP "toccato"
  e' quindi una conclusione *verosimile* dalla sola coincidenza del prezzo di
  chiusura, mai una prova: quando il prezzo e' intermedio si scrive "no
  (chiusura intermedia: percorso intrabar non disponibile)".
- La strategia e' attribuita solo se una voce del file di apertura o del
  registro dichiara esplicitamente quello stesso ticket. Una strategia attiva
  "globale" NON basta: si scrive "non attribuita" invece di indovinare.
- I prezzi e gli orari sono usati cosi' come arrivano da MT5; le distanze sono
  espresse in ``point`` del broker, non in pip dedotti da una convenzione.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import tempfile
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

try:
    from normalizza_record_apprendimento import normalizza_motivo_chiusura
except Exception:  # fallback isolato: non blocca l'osservatore
    def normalizza_motivo_chiusura(valore):
        return None

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except (AttributeError, OSError):
    pass

BASE = Path(__file__).resolve().parent
RISULTATI = BASE / "risultati"

STATO = "osserva_trade_stato.json"
EVENTI_JSON = "osserva_trade_eventi.json"
EVENTI_MD = "osserva_trade_eventi.md"
BASELINE = "apertura_live_trade.json"
REGISTRO = "REGISTRO_TRADE_LIVE.json"

SCHEMA_STATO = "osserva-trade-stato-1"
SCHEMA_EVENTO = "osserva-trade-evento-1"
NON_DISP = "dato non disponibile"
NON_ATTRIBUITA = "non attribuita"

URL_BASE = "http://127.0.0.1:8000"
PERCORSI = {
    "health": "/health",
    "account": "/account",
    "positions": "/positions",
    "account_history": "/account_history",
}

# Numeri usati solo per etichettare, mai per inventare un dato mancante.
TOLLERANZA_SLTP_FRAZIONE = 0.005   # 0,5% della distanza entry-stop
TOLLERANZA_SLTP_MIN_POINT = 0.5    # almeno mezzo point del broker


class BloccoDemo(Exception):
    """Conto non demo o dato mancante: ferma tutto prima di scrivere."""


# ---------------------------------------------------------------------------
# utilita' numeriche e di orario: il dato assente resta assente
# ---------------------------------------------------------------------------

def numero(valore):
    """Numero finito, oppure None. Non converte mai None/bool/vuoto in zero."""
    if valore is None or isinstance(valore, bool):
        return None
    if isinstance(valore, (int, float)):
        v = float(valore)
        return v if math.isfinite(v) else None
    s = str(valore).strip().replace("\u00a0", " ").replace("\u2212", "-")
    if s.lower() in ("", "-", "n/d", "nd", "none", "null", "nan", NON_DISP):
        return None
    negativo = s.startswith("-")
    s = s.lstrip("+-()")
    s = s.replace("EUR", "").replace("\u20ac", "").replace("%", "").strip()
    s = "".join(s.split()) if s.count(" ") and s.replace(" ", "").isdigit() else s
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".") if len(s.split(",")[-1]) <= 2 else s.replace(",", "")
    s = "".join(s.split())
    if not s.replace(".", "", 1).isdigit() or s.count(".") > 1:
        return None
    v = float(s)
    return -v if negativo else v


def testo(valore):
    if not isinstance(valore, str):
        return NON_DISP
    s = valore.strip()
    return s if s and s.lower() not in ("null", "none", "n/d", "nd", NON_DISP) else NON_DISP


def n_o_nd(valore, decimali=5):
    v = numero(valore)
    return NON_DISP if v is None else f"{v:.{decimali}f}".rstrip("0").rstrip(".") or "0"


def eur(valore):
    v = numero(valore)
    return NON_DISP if v is None else f"{v:,.2f}".replace(",", " ").replace(".", ",")


def iso_utc(valore):
    """Epoch secondi -> ISO UTC con Z. Stringa ISO -> restituita. Altro -> NON_DISP."""
    if isinstance(valore, str):
        s = valore.strip()
        if not s:
            return NON_DISP
        try:
            return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc).strftime(
                "%Y-%m-%dT%H:%M:%SZ")
        except ValueError:
            return NON_DISP
    v = numero(valore)
    if v is None:
        return NON_DISP
    try:
        return datetime.fromtimestamp(v, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except (OverflowError, OSError, ValueError):
        return NON_DISP


def epoch_utc(valore):
    if isinstance(valore, str):
        try:
            return datetime.fromisoformat(valore.replace("Z", "+00:00")).timestamp()
        except ValueError:
            return None
    v = numero(valore)
    if v is None:
        return None
    return v


def adesso_utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def chiave_ticket(valore):
    if valore is None or isinstance(valore, bool) or str(valore).strip() == "":
        return None
    return str(valore).strip()


# ---------------------------------------------------------------------------
# solo GET: whitelist di percorsi, nessun POST possibile da questa funzione
# ---------------------------------------------------------------------------

def get_json(fetch, nome):
    if nome not in PERCORSI:
        raise BloccoDemo(f"percorso non autorizzato: {nome}")
    url = URL_BASE + PERCORSI[nome]
    dati = fetch(url)
    if not isinstance(dati, (dict, list)):
        raise BloccoDemo(f"GET {nome}: risposta non JSON")
    return dati


def fetch_reale(url):
    if not url.startswith(URL_BASE + "/") or url.split(URL_BASE)[-1] not in PERCORSI.values():
        raise BloccoDemo(f"URL non autorizzato: {url}")
    richiesta = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(richiesta, timeout=10) as risposta:
        if risposta.status != 200:
            raise BloccoDemo(f"GET {url}: HTTP {risposta.status}")
        return json.loads(risposta.read().decode("utf-8", errors="replace"))


def verifica_demo(dati):
    """Fail-closed: demo solo se TUTTI i segnali disponibili dicono demo."""
    motivi = []
    health = dati.get("health")
    if not isinstance(health, dict) or not health:
        motivi.append("/health non leggibile")
    else:
        if str(health.get("status", "")).lower() != "ok":
            motivi.append("/health status non ok")
        account_health = health.get("mt5_account")
        server_health = account_health.get("server") if isinstance(account_health, dict) else None
        if server_health is not None and "demo" not in str(server_health).lower():
            motivi.append("/health mt5_account.server non demo")

    account = dati.get("account")
    if not isinstance(account, dict) or not account:
        motivi.append("/account non leggibile")
    else:
        if account.get("reale") is not False:
            motivi.append("/account reale non e' false")
        if str(account.get("trade_mode", "")).strip().lower() not in ("0", "demo"):
            motivi.append("/account trade_mode non e' 0/demo")
        server = str(account.get("server", ""))
        if "demo" not in server.lower():
            motivi.append("/account server non demo")

    if not isinstance(dati.get("positions"), list):
        motivi.append("/positions non leggibile")
    history = dati.get("account_history")
    if not isinstance(history, dict) or not isinstance(history.get("closed"), list):
        motivi.append("/account_history.closed non leggibile")
    return (not motivi), motivi


# ---------------------------------------------------------------------------
# attribuzione: solo ticket dichiarati esplicitamente nelle due fonti
# ---------------------------------------------------------------------------

def carica_json_sorgente(percorso):
    try:
        with open(percorso, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return None


def mappa_attribuzione(cartella):
    mappa = {}
    apertura = carica_json_sorgente(cartella / BASELINE)
    if isinstance(apertura, dict):
        corsa = apertura.get("corsa") or {}
        globale = testo(corsa.get("strategia")) if isinstance(corsa, dict) else NON_DISP
        voci = apertura.get("aperture")
        if isinstance(voci, list):
            for voce in voci:
                if not isinstance(voce, dict):
                    continue
                ticket = chiave_ticket(voce.get("ticket"))
                if ticket is None:
                    continue
                nome = testo(voce.get("nome_formazione") or voce.get("strategia"))
                mappa.setdefault(ticket, nome if nome != NON_DISP else globale)
    registro = carica_json_sorgente(cartella / REGISTRO)
    if isinstance(registro, dict):
        # supporta entrambi gli schemi reali: "tentativi" e "aperture"
        for chiave_lista in ("tentativi", "aperture"):
            voci = registro.get(chiave_lista)
            if not isinstance(voci, list):
                continue
            for voce in voci:
                if not isinstance(voce, dict):
                    continue
                ticket = chiave_ticket(voce.get("ticket"))
                if ticket is None:
                    continue
                nome = testo(voce.get("nome_formazione") or voce.get("strategia"))
                if nome == NON_DISP:
                    nome = NON_ATTRIBUITA
                # non sovrascrivere un'attribuzione già specifica con una generica
                if ticket not in mappa or mappa.get(ticket) in (NON_ATTRIBUITA, NON_DISP):
                    mappa[ticket] = nome
    return mappa


def strategia_per(ticket, mappa):
    return mappa.get(chiave_ticket(ticket), NON_ATTRIBUITA)


# ---------------------------------------------------------------------------
# stato e bootstrap
# ---------------------------------------------------------------------------

def carica_stato(percorso):
    if not percorso.is_file():
        return None
    try:
        with open(percorso, "r", encoding="utf-8") as handle:
            dato = json.load(handle)
        if isinstance(dato, dict) and dato.get("schema") == SCHEMA_STATO:
            dato.setdefault("visti", [])
            dato.setdefault("chiusi_visti", [])
            dato.setdefault("aperti_visti", {})
            dato.setdefault("eventi", [])
            return dato
    except (OSError, ValueError):
        pass
    return None


def stato_iniziale(cartella, history, positions, ora=None):
    """Prima corsa: usa l'ultimo snapshot live come baseline, dichiarandolo."""
    ora = ora or adesso_utc()
    baseline = carica_json_sorgente(cartella / BASELINE)
    cutoff = None
    visti = set()
    semi = {}
    fonte = "nessuno: seme dai ticket correnti e da tutta la cronologia"
    if isinstance(baseline, dict):
        corsa = baseline.get("corsa") if isinstance(baseline.get("corsa"), dict) else {}
        verifica = corsa.get("verifica_demo")
        if not isinstance(verifica, dict):
            verifica = baseline.get("verifica_demo")
        if not isinstance(verifica, dict):
            verifica = {}
        for candidato in (verifica.get("verificato_utc"), corsa.get("eseguita_utc"),
                          baseline.get("creato_utc")):
            t = epoch_utc(candidato)
            if t is not None:
                cutoff = t
                break
        pos_base = verifica.get("positions")
        semi = {}
        if isinstance(pos_base, list):
            for pos in pos_base:
                if isinstance(pos, dict):
                    ticket = chiave_ticket(pos.get("ticket"))
                    if ticket:
                        visti.add(ticket)
                        semi[ticket] = snapshot_apertura(pos)
        if cutoff is not None:
            fonte = f"{BASELINE} (verificato {iso_utc(cutoff)})"
    if cutoff is None:
        cutoff = epoch_utc(ora)
    if fonte.startswith("nessuno"):
        for pos in positions:
            if isinstance(pos, dict):
                ticket = chiave_ticket(pos.get("ticket"))
                if ticket:
                    visti.add(ticket)

    chiusi = set()
    for deal in history:
        if not isinstance(deal, dict):
            continue
        ticket = chiave_ticket(deal.get("positionId", deal.get("ticket")))
        if ticket is None:
            continue
        fine = epoch_utc(deal.get("timeClose"))
        if fine is not None and fine <= cutoff:
            chiusi.add(ticket)
            visti.add(ticket)
    return {
        "schema": SCHEMA_STATO,
        "creato_utc": ora,
        "aggiornato_utc": ora,
        "fonte_baseline": fonte,
        "cutoff_baseline_utc": iso_utc(cutoff),
        "visti": sorted(visti),
        "chiusi_visti": sorted(chiusi),
        "aperti_visti": semi,
        "eventi": [],
        "conteggi": {"aperture_nuove": 0, "chiusure_nuove": 0, "eventi_totali": 0},
        "ordini_inviati_da_questo_script": 0,
    }


def snapshot_apertura(pos):
    """Solo campi stabili: servono per calcolare RR e SL/TP alla chiusura."""
    return {
        "ticket": chiave_ticket(pos.get("ticket")),
        "symbol": testo(pos.get("symbol")),
        "side": testo(pos.get("side")).upper(),
        "volume": numero(pos.get("volume")),
        "price_open": numero(pos.get("price_open")),
        "sl": numero(pos.get("sl")),
        "tp": numero(pos.get("tp")),
        "point": numero(pos.get("point")),
        "time": numero(pos.get("time")),
    }


def rileva_nuovi(stato, positions, history):
    """Restituisce (nuove aperture, nuove chiusure) senza toccare lo stato."""
    gia_visti = set(stato.get("visti") or [])
    gia_chiusi = set(stato.get("chiusi_visti") or [])
    aperture = []
    for pos in positions:
        if not isinstance(pos, dict):
            continue
        ticket = chiave_ticket(pos.get("ticket"))
        if ticket and ticket not in gia_visti:
            aperture.append(pos)
    chiusure = []
    for deal in history:
        if not isinstance(deal, dict):
            continue
        ticket = chiave_ticket(deal.get("positionId", deal.get("ticket")))
        if ticket and ticket not in gia_chiusi:
            chiusure.append(deal)
    return aperture, chiusure


# ---------------------------------------------------------------------------
# calcoli sugli eventi (solo numeri presenti nelle fonti)
# ---------------------------------------------------------------------------

def distanza_point(entry, livello, point):
    e, l, p = numero(entry), numero(livello), numero(point)
    if e is None or l is None or p is None or p <= 0:
        return None
    return abs(e - l) / p


def rr_nominale(entry, sl, tp, direzione):
    e, s, t = numero(entry), numero(sl), numero(tp)
    rischio = abs(e - s) if e is not None and s is not None else None
    if rischio is None or rischio <= 0 or e is None or t is None:
        return None
    segno = 1 if direzione == "BUY" else -1 if direzione == "SELL" else None
    if segno is None:
        return None
    return abs(t - e) / rischio


def rr_realizzato(entry, sl, close, direzione):
    e, s, c = numero(entry), numero(sl), numero(close)
    rischio = abs(e - s) if e is not None and s is not None else None
    if rischio is None or rischio <= 0 or e is None or c is None:
        return None
    segno = 1 if direzione == "BUY" else -1 if direzione == "SELL" else None
    if segno is None:
        return None
    return ((c - e) * segno) / rischio


def esito_tocco(snap, close):
    """Coincidenza del prezzo di chiusura con SL/TP: verosimile, no, NON_DISP."""
    entry, point = numero(snap.get("price_open")), numero(snap.get("point"))
    sl, tp, c = numero(snap.get("sl")), numero(snap.get("tp")), numero(close)
    if sl is None and tp is None:
        return NON_DISP, NON_DISP, "stop e target non presenti nello snapshot dell'apertura"
    if c is None:
        return NON_DISP, NON_DISP, "prezzo di chiusura non disponibile"
    distanza = distanza_point(entry, sl, point) if sl is not None else None
    toll = max(TOLLERANZA_SLTP_MIN_POINT,
               distanza * TOLLERANZA_SLTP_FRAZIONE if distanza is not None else 0)
    esiti = {}
    for nome, livello in (("sl", sl), ("tp", tp)):
        if livello is None or entry is None or point is None or point <= 0:
            esiti[nome] = NON_DISP
        elif abs(c - livello) / point <= toll:
            esiti[nome] = "verosimile (chiusura sul livello)"
        else:
            esiti[nome] = "no (chiusura intermedia: percorso intrabar non disponibile)"
    nota = (f"toll {toll:.2f} point (0,5% della distanza entry-stop, "
            f"minimo {TOLLERANZA_SLTP_MIN_POINT:g} point); "
            "il ponte non fornisce il percorso della candela")
    return esiti["sl"], esiti["tp"], nota


def evento_apertura(pos, mappa, ora):
    ticket = chiave_ticket(pos.get("ticket")) or NON_DISP
    direzione = testo(pos.get("side")).upper()
    entry = numero(pos.get("price_open"))
    sl, tp = numero(pos.get("sl")), numero(pos.get("tp"))
    point, corrente = numero(pos.get("point")), numero(pos.get("price_current"))
    rr = rr_nominale(entry, sl, tp, direzione)
    d_sl = distanza_point(entry, sl, point)
    d_tp = distanza_point(entry, tp, point)
    righe = [
        f"Ticket {ticket}, {testo(pos.get('symbol'))}, {direzione}, {n_o_nd(pos.get('volume'), 4)} lotti.",
        f"Entry {n_o_nd(entry)} / SL {n_o_nd(sl)} / TP {n_o_nd(tp)}, prezzo corrente {n_o_nd(corrente)}.",
        f"Distanze misurate: stop {n_o_nd(d_sl, 2)} point, target {n_o_nd(d_tp, 2)} point; "
        f"RR nominale {n_o_nd(rr, 3)}.",
        f"P/L non realizzato {eur(pos.get('profit'))}; apertura {iso_utc(pos.get('time'))}.",
        "Analisi da fare: verificare perche' questo ticket e' stato aperto e se stop/target "
        "coincidono con la configurazione della strategia; l'esito non e' disponibile all'apertura.",
    ]
    return {
        "schema": SCHEMA_EVENTO,
        "id_evento": "AP-" + ticket,
        "tipo": "apertura_nuova",
        "ticket": ticket,
        "asset": testo(pos.get("symbol")),
        "direzione": direzione if direzione != NON_DISP else NON_DISP,
        "lotti": numero(pos.get("volume")),
        "entry": entry, "sl": sl, "tp": tp,
        "prezzo_corrente": corrente,
        "prezzo_chiusura": NON_DISP,
        "pl_eur": numero(pos.get("profit")),
        "pl_tipo": "non_realizzato",
        "apertura_utc": iso_utc(pos.get("time")),
        "chiusura_utc": NON_DISP,
        "strategia": strategia_per(ticket, mappa),
        "confidenza": NON_DISP,
        "sessione": NON_DISP,
        "orario_apertura_utc": iso_utc(pos.get("time")),
        "candela_apertura": NON_DISP,
        "motivo_apertura": NON_DISP,
        "motivo_chiusura": NON_DISP,
        "analisi_da_fare": True,
        "rr_nominale": rr, "rr_realizzato": NON_DISP,
        "durata_secondi": NON_DISP,
        "distanza_stop_point": d_sl, "distanza_target_point": d_tp,
        "sl_toccato": NON_DISP, "tp_toccato": NON_DISP, "nota_tocco": NON_DISP,
        "riquadro_analisi": " | ".join(righe),
        "rilevato_utc": ora,
    }


def riquadro_chiusura(evento):
    ticket = evento["ticket"]
    direzione = evento["direzione"]
    entry, close = evento["entry"], evento["prezzo_chiusura"]
    rr, rr_n = evento["rr_realizzato"], evento["rr_nominale"]
    pnl, lordo = evento["pl_eur"], evento["pl_lordo_eur"]
    durata = evento["durata_secondi"]
    esito = "bene" if (numero(pnl) or 0) > 0 else "male" if (numero(pnl) or 0) < 0 else "in pareggio"
    righe = [
        f"Perche' e' andata {esito} — ticket {ticket}, {evento['asset']} {direzione}: "
        f"da entry {n_o_nd(entry)} a chiusura {n_o_nd(close)}, "
        f"P/L netto {eur(pnl)} (lordo {eur(lordo)}, swap {eur(evento['swap_eur'])}, "
        f"commissione {eur(evento['commissione_eur'])}) su {n_o_nd(evento['lotti'], 4)} lotti.",
        f"Numeri misurati: RR nominale {n_o_nd(rr_n, 3)}, RR realizzato {n_o_nd(rr, 3)}, "
        f"durata {int(durata) if isinstance(durata, (int, float)) else durata} secondi "
        f"({evento['apertura_utc']} -> {evento['chiusura_utc']}).",
        f"SL {n_o_nd(evento['sl'])} / TP {n_o_nd(evento['tp'])}: SL {evento['sl_toccato']}; "
        f"TP {evento['tp_toccato']}. {evento['nota_tocco']}",
    ]
    correzione = NON_DISP
    if rr is None or pnl is None or entry is None or close is None:
        correzione = "dato non disponibile: senza RR, P/L o prezzi misurati non si deduce alcuna correzione."
    elif numero(pnl) > 0 and rr >= 1:
        correzione = (f"Nessuna correzione numerica: RR realizzato {rr:.2f} (>= 1) e P/L {eur(pnl)}; "
                      f"mantenere distanza stop {n_o_nd(evento['distanza_stop_point'], 2)} point "
                      f"e target {n_o_nd(evento['distanza_target_point'], 2)} point per questo ticket.")
    elif numero(pnl) > 0:
        correzione = (f"Utile {eur(pnl)} ma RR realizzato solo {rr:.2f}: il prezzo ha percorso "
                      f"{abs(rr):.2f} volte il rischio iniziale; rivedere la gestione per portare "
                      f"il realizzato verso l'RR nominale {n_o_nd(rr_n, 2)}.")
    elif rr <= -1:
        correzione = (f"Il prezzo e' andato {abs(rr):.2f} volte il rischio iniziale in direzione "
                      f"avversa ({n_o_nd(evento['distanza_stop_point'], 2)} point di stop): "
                      f"verificare il filtro d'ingresso di questa strategia, non cambiare il solo stop.")
    else:
        correzione = (f"Perdita {eur(pnl)} con RR realizzato {rr:.2f} e stop a "
                      f"{n_o_nd(evento['distanza_stop_point'], 2)} point: "
                      f"la chiusura e' avvenuta prima del target "
                      f"({n_o_nd(evento['distanza_target_point'], 2)} point); "
                      f"verificare perche' il movimento si e' fermato a {n_o_nd(close)}.")
    righe.append("Cosa correggere — " + correzione)
    return "\n".join(righe)


def evento_chiusura(deal, snap, mappa, ora):
    ticket = chiave_ticket(deal.get("positionId", deal.get("ticket"))) or NON_DISP
    snap = snap if isinstance(snap, dict) else {}
    direzione = testo(snap.get("side") or deal.get("side")).upper()
    if direzione == NON_DISP:
        direzione = NON_DISP
    entry = numero(snap.get("price_open"))
    if entry is None:
        entry = numero(deal.get("priceOpen"))
    close = numero(deal.get("priceClose"))
    entry_deal = numero(deal.get("priceOpen"))
    if entry is None and entry_deal is not None:
        entry = entry_deal
    sl, tp = numero(snap.get("sl")), numero(snap.get("tp"))
    point = numero(snap.get("point"))
    lotti = numero(snap.get("volume"))
    if lotti is None:
        lotti = numero(deal.get("volume"))
    profit, swap = numero(deal.get("profit")), numero(deal.get("swap"))
    commissione, fee = numero(deal.get("commission")), numero(deal.get("fee"))
    netto = None
    if profit is not None:
        netto = profit + (swap or 0) + (commissione or 0) + (fee or 0)
    aperto, chiuso = numero(deal.get("timeOpen")), numero(deal.get("timeClose"))
    durata = None
    if aperto is not None and chiuso is not None and chiuso >= aperto:
        durata = chiuso - aperto
    sl_t, tp_t, nota = esito_tocco(
        {"price_open": entry, "sl": sl, "tp": tp, "point": point}, close)
    motivo_grezzo = testo(deal.get("reason")) if deal.get("reason") is not None else NON_DISP
    motivo_norm = normalizza_motivo_chiusura(motivo_grezzo)
    # rafforza con evidenza di prezzo quando il reason broker è ambiguo
    if motivo_norm in (None, "altro"):
        if tp_t == "verosimile (chiusura sul livello)":
            motivo_norm = "TP"
        elif sl_t == "verosimile (chiusura sul livello)":
            motivo_norm = "SL"
    evento = {
        "schema": SCHEMA_EVENTO,
        "id_evento": "CH-" + ticket,
        "tipo": "chiusura_nuova",
        "ticket": ticket,
        "asset": testo(snap.get("symbol") or deal.get("symbol")),
        "direzione": direzione if direzione != NON_DISP else NON_DISP,
        "lotti": lotti,
        "entry": entry, "sl": sl, "tp": tp,
        "prezzo_corrente": close, "prezzo_chiusura": close,
        "pl_eur": netto, "pl_tipo": "realizzato_netto",
        "pl_lordo_eur": profit, "swap_eur": swap,
        "commissione_eur": (commissione or 0) + (fee or 0) if (commissione is not None or fee is not None) else None,
        "apertura_utc": iso_utc(aperto if aperto is not None else snap.get("time")),
        "chiusura_utc": iso_utc(chiuso),
        "strategia": strategia_per(ticket, mappa),
        "confidenza": NON_DISP,
        "sessione": NON_DISP,
        "orario_apertura_utc": iso_utc(aperto if aperto is not None else snap.get("time")),
        "candela_apertura": NON_DISP,
        "motivo_apertura": NON_DISP,
        "motivo_chiusura": motivo_grezzo,
        "motivo_chiusura_normalizzato": motivo_norm or NON_DISP,
        "analisi_da_fare": True,
        "rr_nominale": rr_nominale(entry, sl, tp, direzione),
        "rr_realizzato": rr_realizzato(entry, sl, close, direzione),
        "r_multiple": rr_realizzato(entry, sl, close, direzione),
        "durata_secondi": durata if durata is not None else NON_DISP,
        "distanza_stop_point": distanza_point(entry, sl, point),
        "distanza_target_point": distanza_point(entry, tp, point),
        "sl_toccato": sl_t, "tp_toccato": tp_t, "nota_tocco": nota,
        "fonte_sl_tp": "snapshot apertura" if (sl is not None or tp is not None) else NON_DISP,
        "riquadro_analisi": "",
        "rilevato_utc": ora,
    }
    evento["riquadro_analisi"] = riquadro_chiusura(evento)
    return evento


# ---------------------------------------------------------------------------
# output: tre file, riscritti dallo stato, mai dalle fonti
# ---------------------------------------------------------------------------

def scrivi_json(percorso, dati):
    with open(percorso, "w", encoding="utf-8", newline="\n") as handle:
        json.dump(dati, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def rendering_md(eventi, rapporto):
    righe = [
        "# Eventi LIVE demo — osservatore per singolo ticket",
        "",
        "Generato da `osserva_trade_live.py`. **Pensato per essere richiamato ogni minuto "
        "da un'automazione separata** (il proprietario decide se e quando attivarla). "
        "Sola lettura del ponte: **zero POST, zero ordini, zero chiusure**.",
        "",
        f"- Ultimo aggiornamento: "
        f"{rapporto.get('aggiornato_utc', rapporto.get('eseguito_utc', NON_DISP))}; "
        f"conto demo: {rapporto.get('demo', NON_DISP)}.",
        f"- Aperture viste: {rapporto.get('aperture_viste', 0)}; "
        f"nuove aperture: {rapporto.get('nuove_aperture', 0)}; "
        f"nuove chiusure: {rapporto.get('nuove_chiusure', 0)}; "
        f"eventi in archivio: {len(eventi)}.",
        f"- Baseline prima corsa: {rapporto.get('baseline', NON_DISP)}.",
        "- Strategia attribuita solo con ticket dichiarato nelle fonti; altrimenti «non attribuita». "
        "SL/TP toccato e' una conclusione verosimile dal prezzo di chiusura, non una prova intrabar.",
        "",
        "| ID | Tipo | Ticket | Asset | Dir. | Lotti | Entry | SL | TP | Prezzo | P/L EUR | Apertura UTC | Chiusura UTC | Strategia |",
        "|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---|---|---|",
    ]
    for ev in eventi:
        prezzo = ev.get("prezzo_chiusura") if ev.get("tipo") == "chiusura_nuova" else ev.get("prezzo_corrente")
        righe.append(
            "| {id} | {tipo} | {ticket} | {asset} | {dir} | {lotti} | {entry} | {sl} | {tp} | "
            "{prezzo} | {pl} | {ap} | {ch} | {strat} |".format(
                id=ev["id_evento"], tipo=ev["tipo"], ticket=ev["ticket"], asset=ev["asset"],
                dir=ev["direzione"], lotti=n_o_nd(ev["lotti"], 4), entry=n_o_nd(ev["entry"]),
                sl=n_o_nd(ev["sl"]), tp=n_o_nd(ev["tp"]), prezzo=n_o_nd(prezzo),
                pl=eur(ev["pl_eur"]), ap=ev["apertura_utc"], ch=ev["chiusura_utc"],
                strat=ev["strategia"]))
    righe.extend(["", "## Riquadri di analisi", ""])
    if not eventi:
        righe.append("Nessun evento: nessun ticket nuovo o appena chiuso.")
    for ev in eventi:
        righe.extend([
            f"### {ev['id_evento']} — {ev['asset']} — {ev['strategia']} — analisi_da_fare=true",
            "",
            str(ev["riquadro_analisi"]),
            "",
        ])
    righe.append("")
    return "\n".join(righe)


def esegui(fetch=fetch_reale, cartella=RISULTATI, ora=None):
    ora = ora or adesso_utc()
    rapporto = {"eseguito_utc": ora}
    cartella.mkdir(parents=True, exist_ok=True)
    percorso_stato = cartella / STATO

    try:
        dati = {nome: get_json(fetch, nome) for nome in PERCORSI}
    except (BloccoDemo, OSError, ValueError, TypeError) as exc:
        rapporto.update({"demo": False, "bloccato": True, "motivo": f"GET fallito: {exc}",
                         "eventi_scritti": 0})
        return rapporto

    demo_ok, motivi = verifica_demo(dati)
    if not demo_ok:
        rapporto.update({"demo": False, "bloccato": True,
                         "motivo": "; ".join(motivi), "eventi_scritti": 0})
        return rapporto

    positions = dati["positions"]
    history = dati["account_history"]["closed"]
    rapporto["demo"] = True
    rapporto["aperture_viste"] = len([p for p in positions if isinstance(p, dict)])

    stato = carica_stato(percorso_stato)
    if stato is None:
        stato = stato_iniziale(cartella, history, positions, ora)
        rapporto["baseline"] = stato["fonte_baseline"]
    else:
        rapporto["baseline"] = stato.get("fonte_baseline", NON_DISP)

    rapporto["aggiornato_utc"] = stato.get("aggiornato_utc", ora)
    mappa = mappa_attribuzione(cartella)
    nuove_aperture, nuove_chiusure = rileva_nuovi(stato, positions, history)
    rapporto["nuove_aperture"] = len(nuove_aperture)
    rapporto["nuove_chiusure"] = len(nuove_chiusure)

    nuovi_eventi = []
    for pos in nuove_aperture:
        evento = evento_apertura(pos, mappa, ora)
        nuovi_eventi.append(evento)
        ticket = chiave_ticket(pos.get("ticket"))
        stato["aperti_visti"][ticket] = snapshot_apertura(pos)
        if ticket not in stato["visti"]:
            stato["visti"].append(ticket)
    for deal in nuove_chiusure:
        ticket = chiave_ticket(deal.get("positionId", deal.get("ticket")))
        snapshot = stato.get("aperti_visti", {}).get(ticket, {})
        nuovi_eventi.append(evento_chiusura(deal, snapshot, mappa, ora))
        if ticket not in stato["chiusi_visti"]:
            stato["chiusi_visti"].append(ticket)
        if ticket not in stato["visti"]:
            stato["visti"].append(ticket)
        stato.setdefault("aperti_visti", {}).pop(ticket, None)

    # Aggiorna solo i campi stabili degli snapshot: prezzo corrente e P/L non
    # entrano nello stato, cosi' due corse senza novita' sono identiche.
    for pos in positions:
        if not isinstance(pos, dict):
            continue
        ticket = chiave_ticket(pos.get("ticket"))
        if ticket is None:
            continue
        snap = snapshot_apertura(pos)
        attuale = stato.setdefault("aperti_visti", {}).get(ticket)
        if attuale is None or attuale != snap:
            stato["aperti_visti"][ticket] = snap

    if nuovi_eventi:
        stato["eventi"].extend(nuovi_eventi)
        stato["aggiornato_utc"] = ora
        stato["conteggi"] = {
            "aperture_nuove": sum(1 for e in stato["eventi"] if e["tipo"] == "apertura_nuova"),
            "chiusure_nuove": sum(1 for e in stato["eventi"] if e["tipo"] == "chiusura_nuova"),
            "eventi_totali": len(stato["eventi"]),
        }
    stato["visti"] = sorted(set(stato["visti"]))
    stato["chiusi_visti"] = sorted(set(stato["chiusi_visti"]))

    scrivi_json(percorso_stato, stato)
    scrivi_json(cartella / EVENTI_JSON, stato["eventi"])
    with open(cartella / EVENTI_MD, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(rendering_md(stato["eventi"], rapporto))
    rapporto["eventi_scritti"] = len(nuovi_eventi)
    rapporto["eventi_totali"] = len(stato["eventi"])
    rapporto["bloccato"] = False
    rapporto["ordini_inviati"] = 0
    return rapporto


# ---------------------------------------------------------------------------
# selftest: 18 casi, senza rete e senza toccare le fonti reali
# ---------------------------------------------------------------------------

def selftest():
    casi = []

    def caso(nome, funzione):
        funzione()
        casi.append(nome)
        print("ok - " + nome)

    def demo_finta(reale=False, trade_mode=0, server="MetaQuotes-Demo", status="ok"):
        return {
            "health": {"status": status, "mt5_account": {"server": server}},
            "account": {"reale": reale, "trade_mode": trade_mode, "server": server},
            "positions": [], "account_history": {"closed": []},
        }

    def fetch_finto(script):
        """Ogni URL riceve solo il suo payload, come il ponte reale."""
        def fetch(url):
            nome = url.rsplit("/", 1)[-1]
            return json.loads(json.dumps(script[nome]))
        return fetch

    def pos_finta(ticket, symbol="XAUUSD", side="SELL", apertura=1796000000,
                  entry=3700.0, sl=3710.0, tp=3680.0, profit=1.5):
        return {"ticket": ticket, "symbol": symbol, "side": side, "volume": 0.1,
                "price_open": entry, "sl": sl, "tp": tp, "price_current": 3698.0,
                "profit": profit, "swap": 0.0, "commission": 0.0,
                "time": apertura, "point": 0.01}

    def deal_finto(ticket, entry=3700.0, close=3680.0, apertura=1796000000,
                   chiusura=1796000600, profit=20.0, swap=-0.4, commissione=0.15):
        return {"positionId": ticket, "symbol": "XAUUSD", "side": "SELL", "volume": 0.1,
                "priceOpen": entry, "priceClose": close, "timeOpen": apertura,
                "timeClose": chiusura, "profit": profit, "swap": swap,
                "commission": commissione, "fee": 0.0}

    def c1():
        ok, m = verifica_demo(demo_finta())
        assert ok and not m
    caso("1. conto demo dichiarato -> passa", c1)

    def c2():
        ok, m = verifica_demo(demo_finta(reale=True))
        assert not ok and any("reale" in x for x in m)
    caso("2. reale=true -> blocco fail-closed", c2)

    def c3():
        ok, m = verifica_demo(demo_finta(trade_mode=1))
        assert not ok and any("trade_mode" in x for x in m)
    caso("3. trade_mode=1 -> blocco", c3)

    def c4():
        dati = demo_finta()
        del dati["account"]["reale"]
        ok, m = verifica_demo(dati)
        assert not ok and any("reale" in x for x in m)
    caso("4. campo demo mancante -> blocco (non si assume)", c4)

    def c5():
        dati = demo_finta()
        dati["account"] = None
        ok, m = verifica_demo(dati)
        assert not ok and any("account" in x for x in m)
    caso("5. account non leggibile -> blocco", c5)

    def c6():
        assert numero(None) is None and numero(True) is None
        assert numero("dato non disponibile") is None
        assert numero("1 234,56") == 1234.56 and numero("-1,25") == -1.25
        assert numero(0) == 0.0
    caso("6. numeri: mancante resta mancante, zero resta zero", c6)

    def c7():
        snap = {"price_open": 3700.0, "sl": 3710.0, "tp": 3680.0, "point": 0.01}
        sl, tp, nota = esito_tocco(snap, 3680.0)
        assert sl.startswith("no") and tp == "verosimile (chiusura sul livello)"
        assert "toll" in nota
    caso("7. SL/TP: solo coincidenza del prezzo, dichiarata verosimile", c7)

    def c8():
        snap = {"price_open": 3700.0, "sl": None, "tp": None, "point": 0.01}
        sl, tp, _ = esito_tocco(snap, 3680.0)
        assert sl == NON_DISP and tp == NON_DISP
    caso("8. SL/TP assenti -> dato non disponibile", c8)

    def c9():
        assert abs(rr_nominale(3700.0, 3710.0, 3680.0, "SELL") - 2.0) < 1e-9
        assert abs(rr_realizzato(3700.0, 3710.0, 3680.0, "SELL") - 2.0) < 1e-9
        assert rr_realizzato(3700.0, 3710.0, None, "SELL") is None
        assert rr_realizzato(3700.0, 3700.0, 3680.0, "SELL") is None
    caso("9. RR nominale e realizzato dalla distanza stop", c9)

    def c10():
        snap = {"side": "SELL", "symbol": "XAUUSD", "volume": 0.1,
                "price_open": 3700.0, "sl": 3710.0, "tp": 3680.0, "point": 0.01,
                "time": 1796000000}
        ev = evento_chiusura(deal_finto(123), snap, {str(123): "pb5A"}, "2026-11-30T06:00:00Z")
        assert ev["pl_eur"] == 19.75 and ev["durata_secondi"] == 600
        assert abs(ev["rr_realizzato"] - 2.0) < 1e-9
        assert ev["strategia"] == "pb5A" and ev["analisi_da_fare"] is True
        assert "Cosa correggere" in ev["riquadro_analisi"]
    caso("10. chiusura: P/L netto, durata, RR e riquadro con numeri", c10)

    def c11():
        ev = evento_chiusura(deal_finto(124), {}, {}, "2026-11-30T06:00:00Z")
        assert ev["sl"] is None and ev["tp"] is None
        assert ev["strategia"] == NON_ATTRIBUITA
        assert "dato non disponibile" in ev["riquadro_analisi"]
    caso("11. snapshot assente -> SL/TP e strategia non inventati", c11)

    def c12():
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            scrivi_json(d / BASELINE, {
                "verifica_demo": {"verificato_utc": "2026-11-30T00:00:00Z", "positions": []}})
            script = demo_finta()
            script["positions"] = [pos_finta(900), pos_finta(901)]
            script["account_history"]["closed"] = [deal_finto(800)]
            fake = fetch_finto(script)
            a = esegui(fake, d, "2026-11-30T06:00:00Z")
            b = esegui(fake, d, "2026-11-30T06:00:01Z")
            assert a["nuove_aperture"] == 2 and a["nuove_chiusure"] == 1
            assert a["eventi_scritti"] == 3
            assert b["nuove_aperture"] == 0 and b["nuove_chiusure"] == 0
            assert b["eventi_scritti"] == 0
            primo_stato = (d / STATO).read_bytes()
            primo_eventi = (d / EVENTI_JSON).read_bytes()
            primo_md = (d / EVENTI_MD).read_bytes()
            esegui(fake, d, "2026-11-30T06:00:02Z")
            # idempotenza byte per byte: nessuna novita', nessun file cambiato
            assert (d / STATO).read_bytes() == primo_stato
            assert (d / EVENTI_JSON).read_bytes() == primo_eventi
            assert (d / EVENTI_MD).read_bytes() == primo_md
    caso("12. prima corsa 3 eventi, seconda 0: nessun duplicato", c12)

    def c13():
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            bloccato = demo_finta(reale=True)
            fake = fetch_finto(bloccato)
            esegui(fake, d)
            assert not (d / STATO).exists()
            assert not (d / EVENTI_JSON).exists()
            assert not (d / EVENTI_MD).exists()
    caso("13. conto reale: nessun file scritto", c13)

    def c14():
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            script = demo_finta()
            fake = fetch_finto(script)
            r = esegui(fake, d)
            assert r["demo"] and r["eventi_scritti"] == 0 and r["ordini_inviati"] == 0
    caso("14. nessun ticket: zero eventi, zero ordini", c14)

    def c15():
        m = mappa_attribuzione(BASE / "risultati")
        assert isinstance(m, dict)
        assert strategia_per("999999999", m) == NON_ATTRIBUITA
        assert strategia_per(None, m) == NON_ATTRIBUITA
    caso("15. attribuzione: ticket mai dichiarato -> non attribuita", c15)

    def c16():
        assert iso_utc(1796000000) == "2026-11-30T00:53:20Z"
        assert iso_utc("2026-11-30T06:00:00+01:00") == "2026-11-30T05:00:00Z"
        assert iso_utc(None) == NON_DISP
    caso("16. orari UTC espliciti, nessun fuso dedotto", c16)

    def c17():
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            baseline = {"corsa": {"eseguita_utc": "2026-11-30T05:30:26Z"},
                        "verifica_demo": {"verificato_utc": "2026-11-30T05:30:26Z",
                                          "positions": [pos_finta(111, apertura=1795990000)]}}
            scrivi_json(d / BASELINE, baseline)
            script = demo_finta()
            script["positions"] = [pos_finta(111, apertura=1795990000),
                                   pos_finta(222, apertura=1796020000)]
            script["account_history"]["closed"] = [
                deal_finto(111, apertura=1795990000, chiusura=1796021000),
                deal_finto(333, apertura=1795800000, chiusura=1795800100)]
            fake = fetch_finto(script)
            r = esegui(fake, d, "2026-11-30T06:00:00Z")
            assert r["nuove_aperture"] == 1 and r["nuove_chiusure"] == 1
            assert BASELINE in r["baseline"]
    caso("17. bootstrap dal snapshot: solo cio' che e' dopo il cutoff", c17)

    def c18():
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            scrivi_json(d / BASELINE, {
                "verifica_demo": {"verificato_utc": "2026-11-30T00:00:00Z", "positions": []}})
            script = demo_finta()
            script["positions"] = [pos_finta(1)]
            fake = fetch_finto(script)
            esegui(fake, d)
            testo_md = (d / EVENTI_MD).read_text(encoding="utf-8")
            assert "ogni minuto" in testo_md and "zero POST" in testo_md
            assert "analisi_da_fare=true" in testo_md
            assert "osserva_trade_live.py" in Path(__file__).read_text(encoding="utf-8")
    caso("18. dichiarazione automazione separata e zero POST nell'output", c18)

    def c19():
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            # Il baseline reale mette verify_demo DENTRO 'corsa': non cercarlo in cima.
            scrivi_json(d / BASELINE, {
                "corsa": {"eseguita_utc": "2026-11-30T05:30:26Z",
                          "verifica_demo": {"verificato_utc": "2026-11-30T05:30:26Z",
                                            "positions": [pos_finta(111)]}}})
            script = demo_finta()
            script["positions"] = [pos_finta(111), pos_finta(222)]
            script["account_history"]["closed"] = [deal_finto(111, apertura=1796000000,
                                                               chiusura=1796021000)]
            r = esegui(fetch_finto(script), d, "2026-11-30T06:00:00Z")
            assert r["nuove_aperture"] == 1 and r["nuove_chiusure"] == 1
            eventi = json.loads((d / EVENTI_JSON).read_text(encoding="utf-8"))
            chiusura = next(e for e in eventi if e["tipo"] == "chiusura_nuova")
            # SL/TP del baseline: secondo la chiusura, RR realizzato misurabile
            assert chiusura["sl"] == 3710.0 and chiusura["tp"] == 3680.0
            assert chiusura["rr_realizzato"] is not None
    caso("19. baseline annidato: ticket noto non duplicato e SL/TP riutilizzati", c19)

    print(f"\nSelftest: {len(casi)} casi, 0 falliti.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--selftest", action="store_true",
                        help="esegue i casi di prova senza rete e senza scrivere le fonti")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    rapporto = esegui()
    if rapporto.get("bloccato"):
        print("BLOCCO DEMO: " + rapporto.get("motivo", NON_DISP))
        print("Nessun file scritto. Ordini inviati: 0.")
        return 2
    print(f"Corsa {rapporto['eseguito_utc']}: conto demo verificato; "
          f"aperture viste {rapporto['aperture_viste']}, "
          f"nuove aperture {rapporto['nuove_aperture']}, "
          f"nuove chiusure {rapporto['nuove_chiusure']}, "
          f"eventi scritti {rapporto['eventi_scritti']} "
          f"(archivio {rapporto['eventi_totali']}).")
    print(f"Scritti: {RISULTATI / STATO}, {RISULTATI / EVENTI_JSON}, {RISULTATI / EVENTI_MD}")
    print("GET di sola lettura: 4. POST/ordini/chiusure: 0.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
