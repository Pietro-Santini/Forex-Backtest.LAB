# -*- coding: utf-8 -*-
"""Risoluzione nome strategia - REGOLA UNICA (MSG-0104/0106/0108).

Due fatti distinti (mai mescolati):
- nome: nome della strategia (vuoto '' se non determinabile). MAI inventato.
- origine: provenienza apertura (manuale, bot, sala_segnali, ponte, '').

Precedenza chiavi nome (prima stringa valida vince):
  strategy, strategiaNome, strategia, nomeStrategia, nomeRegola,
  nome_formazione, regola, bosNome, nomeFormazione
Poi stesso ordine dentro segnale/meta/signal (ricorsivo, profondita max 3).

Valori RIFIUTATI come nome strategia (tipi ordine/esecuzione, case-insensitive):
  market, limit, stop, stop_limit, instant, pending, buy, sell

'Manuale'/'manual' (case-insensitive) nei campi nome/nomeFormazione/formazione:
  NON e' un nome strategia -> trattato come origine='manuale' (fatto diverso),
  e il nome resta '' (mancante) a meno di altra chiave strategia valida.

Se valore 'strategia' e' un dict (caso ML_POST_TRADE): si legge dentro
  nome_formazione/tecnica/name/nomeStrategia/strategy (stesso rifiuto valori).

Nessun nome trovato => nome ''. Nessuna invenzione.
"""
from __future__ import annotations

from typing import Any

# ORDINE DELLE CHIAVI: quello storico dell'app, INTATTO. MISURATO il 9 dicembre 2026:
# avevo fatto togliere 'nome' e 'formazione' perche' generiche, e il banco
# laboratorio/app/journal_strategia_segnale.test.mjs e' diventato rosso. Il motivo: in un
# segnale del canale ombra il nome LEGGIBILE della strategia ("ICT Liquidity Sweep + MSS")
# sta proprio in 'nome', mentre 'regola' porta la chiave tecnica ('liquidity_sweep_mss'):
# togliendo 'nome' si perdeva il nome vero e si mostrava la chiave. Non erano le chiavi da
# toccare: erano i VALORI da rifiutare (VALORI_TIPO_ORDINE). Con quel filtro un 'nome' che
# vale "market" cade da solo e si scende alla chiave dopo. Non rimetterle in ordine diverso
# senza prima far girare quel banco.
STRATEGIA_CAMPI: list[str] = [
    "strategy",
    "strategiaNome",
    "strategia",
    "nomeStrategia",
    "nomeRegola",
    "nome",
    "nome_formazione",
    "regola",
    "formazione",
    "nomeFormazione",
    "bosNome",
]

# valori che non sono nomi strategia ma tipi ordine/esecuzione
VALORI_TIPO_ORDINE = {
    "market", "market_execution", "limit", "stop", "stop_limit", "stop limit", "stoplimit",
    "instant", "pending", "buy", "sell", "buy_limit", "sell_limit",
    "buy_stop", "sell_stop", "ordine", "order",
}

# PAROLE CONTENITORE: non sono nomi di strategia da nessuna chiave. Servono perche' le chiavi
# generiche 'nome' e 'formazione' restano nella lista (portano il nome leggibile nei segnali del
# canale ombra), quindi la difesa non puo' stare nell'ordine delle chiavi: sta nei valori.
VALORI_GENERICI = {
    "setup", "segnale", "signal", "trade", "operazione", "posizione", "position", "strategia", "strategy", "regola", "rule", "formazione", "formation", "nome", "name",
}

# valori che indicano origine manuale (non nome strategia)
VALORI_ORIGINE_MANUALE = {"manuale", "manual", "manually", "manual trade", "manual_trade"}

_ND_VALORI = {
    "dato non disponibile", "n/a", "na", "none", "null",
    "non disponibile", "unknown", "non attribuita", "non_attribuita",
    "-", "--", "---",
}

ORIGINE_CAMPI = ("origine", "origin", "source", "fonte_apertura", "fonte")


def _norm(s: Any) -> str:
    return str(s or "").strip()


def _low(s: Any) -> str:
    return _norm(s).lower()


def _e_nd_o_tipo(s: str) -> bool:
    lo = s.lower()
    return lo in _ND_VALORI or lo in VALORI_TIPO_ORDINE or lo in VALORI_GENERICI


def _e_manuale(s: str) -> bool:
    return s.lower() in VALORI_ORIGINE_MANUALE


def _testo_strategia(v: Any) -> str:
    """Ritorna stringa nome strategia valida, oppure '' se assente/rifiutata/manuale."""
    if v is None or isinstance(v, (dict, list)):
        return ""
    s = _norm(v)
    if not s:
        return ""
    if _e_nd_o_tipo(s) or _e_manuale(s):
        return ""
    return s


def _da_dict_strategia(v: dict) -> str:
    for k in ("nome_formazione", "tecnica", "name", "nomeStrategia", "strategy", "strategiaNome"):
        s = _testo_strategia(v.get(k))
        if s:
            return s
    return ""


def _origine_da_valore(v: Any) -> str:
    s = _norm(v)
    if not s:
        return ""
    lo = s.lower()
    if lo in VALORI_ORIGINE_MANUALE:
        return "manuale"
    if lo in ("bot", "ea", "robot", "algo", "algoritmo"):
        return "bot"
    if lo in ("sala_segnali", "sala segnali", "signal_room", "sala", "segnali"):
        return "sala_segnali"
    if lo in ("ponte", "bridge", "copy", "copytrade"):
        return "ponte"
    if lo in ("demo", "demo_sale"):
        return "bot"
    return ""


def rileva_origine(fonte: Any, profondita: int = 0) -> str:
    """Determina origine senza inventare. '' se non determinabile."""
    if not isinstance(fonte, dict) or profondita > 3:
        return ""
    # campi origine espliciti
    for k in ORIGINE_CAMPI:
        o = _origine_da_valore(fonte.get(k))
        if o:
            return o
    # marker manuale finito nei campi nome (il difetto da correggere: era nel posto sbagliato)
    for k in ("nome", "nomeFormazione", "formazione"):
        v = fonte.get(k)
        if isinstance(v, (dict, list)) or v is None:
            continue
        if _e_manuale(_norm(v)):
            return "manuale"
    # segnali strutturali
    if fonte.get("tgAMano") is True:
        # aperta a mano DOPO un segnale sala: origine resta sala_segnali come fatto principale?
        # ma il campo indica azione manuale; se c'e tgSala/tgGruppo la sala e' l'origine del segnale
        if fonte.get("tgSala") or fonte.get("tgGruppo") or fonte.get("tgSegnaleId"):
            return "sala_segnali"
        return "manuale"
    if fonte.get("tgSala") or fonte.get("tgGruppo") or fonte.get("tgSegnaleId"):
        return "sala_segnali"
    if fonte.get("mt5Magic") is not None or fonte.get("magic") is not None:
        # magic != 0 tipicamente bot/EA; ma senza valore certo non forziamo
        try:
            m = int(float(fonte.get("mt5Magic") if fonte.get("mt5Magic") is not None else fonte.get("magic")))
            if m != 0:
                return "bot"
        except Exception:
            pass
    for k in ("segnale", "meta", "signal"):
        vv = fonte.get(k)
        if isinstance(vv, dict):
            o = rileva_origine(vv, profondita + 1)
            if o:
                return o
    return ""


def risolvi_nome_strategia(fonte: Any, profondita: int = 0) -> str:
    """Nome strategia o '' se non determinabile. Mai inventato."""
    if not isinstance(fonte, dict) or profondita > 3:
        return ""
    for k in STRATEGIA_CAMPI:
        v = fonte.get(k)
        if isinstance(v, dict):
            if k == "strategia":
                s = _da_dict_strategia(v)
                if s:
                    return s
            continue
        s = _testo_strategia(v)
        if s:
            return s
    for k in ("segnale", "meta", "signal"):
        vv = fonte.get(k)
        if isinstance(vv, dict):
            s = risolvi_nome_strategia(vv, profondita + 1)
            if s:
                return s
    return ""


def risolvi_strategia_info(fonte: Any) -> dict:
    """Ritorna {'nome': str, 'origine': str, 'motivo_mancante': str}."""
    nome = risolvi_nome_strategia(fonte, 0)
    origine = rileva_origine(fonte, 0)
    motivo = ""
    if not nome:
        if origine == "manuale":
            motivo = "origine manuale, nessun nome formazione registrato"
        elif origine:
            motivo = f"origine {origine}, nessun nome formazione registrato"
        else:
            motivo = "nessun campo strategia riconosciuto nei dati"
    return {"nome": nome, "origine": origine, "motivo_mancante": motivo}


def etichetta_strategia(fonte: Any) -> str:
    """Etichetta per visualizzazione/export (non inventa nomi)."""
    info = risolvi_strategia_info(fonte)
    if info["nome"]:
        return info["nome"]
    if info["origine"] == "manuale":
        return "Manuale (apertura a mano)"
    if info["origine"]:
        return f"non determinabile ({info['origine']})"
    return "non determinabile (fonte non registrata)"


def formato_origine(origine: str) -> str:
    o = _low(origine)
    if o == "manuale":
        return "manuale"
    if o in ("bot", "sala_segnali", "ponte"):
        return o
    return ""
