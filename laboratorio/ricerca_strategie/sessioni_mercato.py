"""Fonte di verita' unica per sessioni di trading e orari (punto 13 scaletta).

Scopo
-----
Eliminare le 4 definizioni divergenti e lo scarto di 1 ora Roma/UTC dichiarando
in UN solo posto:
- le regole DST dei fusi rilevanti (tabelle esplicite, non dipendono da tzdata);
- le finestre di trading canoniche, dichiarate in ORA LOCALE di Roma
  (Europe/Rome) e convertite in UTC per un istante dato, cosi' l'ora legale
  (CEST, UTC+2) non produce lo scarto di 1 ora che si aveva con la conversione
  fissa invernale (CET, UTC+1);
- le aperture delle borse per exchange (ora locale di ciascuna borsa) usate dal
  controllo pre-apertura;
- la registrazione dello spread osservato all'apertura di sessione.

Le QUATTRO definizioni misurate (file:riga, prima dell'unificazione)
--------------------------------------------------------------------
1. `controllo_posizioni_live.py:415-422` - `SOGLIE_SESSIONI_UTC_DEFAULT`, ore
   UTC FISSE con offset invernale UTC+1 (sydney 22-07, tokyo 00-09,
   londra 08-17, newyork 13-22): in CEST tutto slitta di 1 ora.
2. `app.html:43396-43398` e `app.html:43522-43529` - il pannello del bot, ore in
   ORA LOCALE di Roma (sydney 01-08, tokyo 02-09, londra 09-16,
   newyork 14:30-00:00) con la nota `dst` che lo dichiara. Valori diversi dai
   profili volumetrici: due scelte diverse, entrambe dichiarate qui.
3. `chiudi_sessione_live.py:323-340` - aperture dei SINGOLI EXCHANGE in ora
   locale della borsa (Sydney 08:00, Tokyo 09:00, Londra 08:00, NY 08:00),
   convertite in UTC per istante con le regole DST di ciascun fuso.
4. `monitor_live_opportunita.py:142-144` - etichette UTC fisse
   ("Londra (08-17 UTC)", "overlap 13-17 UTC", "New York (13-22 UTC)").
Piu' le copie della stessa tavola UTC fissa negli agenti di ricerca
(`agente2_motore.py:47-66`, `agente10_ricerca.py:60-72`,
`agente11_segnali.py:29-40`, `agente22_motore.py:62-76`), ora unite in
`SESSIONI_RICERCA_UTC`.

Convenzioni DIVERSE per scelta (dichiarate qui, non unite perche' non sono la
stessa regola): `FASCE_RICERCA_PROFILI` (profili volumetrici e famiglia
"sessioni", `agente3_profili_lib.py:36-45` e `agente12_ricerca.py:71-80`) e
`SESSIONI_POST_TRADE_UTC` (`ml_post_trade.py:73-79`).

Sorgente canonica delle finestre di trading
-------------------------------------------
`VP_IND_SESSIONS_DEFAULT` in `app.html` (riga ~18069), che dichiara le finestre
in ora italiana (Europe/Rome): Sydney 23:00-08:00, Tokyo 01:00-10:00,
Londra 09:00-18:00, New York 14:00-23:00. La conversione a UTC e' fatta per
istante con le regole DST di Roma, NON con un offset invernale fisso.
"""
from __future__ import annotations

import datetime as dt
import json
import os
from typing import Any

UTC = dt.timezone.utc

# --------------------------------------------------------------------- DST / fusi
# Regole IANA scritte a mano: zoneinfo/tzdata puo' non essere disponibile
# (misurato in chiudi_sessione_live.py). Ogni fuso dichiara offset invernale/estivo
# e gli istanti UTC esatti dei cambi.


def _n_domenica(anno: int, mese: int, n: int) -> dt.date:
    """n-esima domenica (1-based) del mese."""
    primo = dt.date(anno, mese, 1)
    delta = (6 - primo.weekday()) % 7  # lun=0..dom=6
    return primo + dt.timedelta(days=delta + 7 * (n - 1))


def _ultima_domenica(anno: int, mese: int) -> dt.date:
    if mese == 12:
        primo_dopo = dt.date(anno + 1, 1, 1)
    else:
        primo_dopo = dt.date(anno, mese + 1, 1)
    ultimo = primo_dopo - dt.timedelta(days=1)
    delta = (ultimo.weekday() - 6) % 7
    return ultimo - dt.timedelta(days=delta)


def _transizione(giorno: dt.date, ora: int) -> dt.datetime:
    return dt.datetime.combine(giorno, dt.time(ora), UTC)


FUSI: dict[str, dict[str, Any]] = {
    "Europe/Rome": {
        "etichette": ("CET", "CEST"), "invernale": 1, "estivo": 2,
        "inizio": lambda a: _transizione(_ultima_domenica(a, 3), 1),
        "fine": lambda a: _transizione(_ultima_domenica(a, 10), 1),
        "regola": "ultima domenica di marzo 01:00 UTC -> UTC+2; ultima domenica di ottobre 01:00 UTC -> UTC+1",
    },
    "Europe/London": {
        "etichette": ("GMT", "BST"), "invernale": 0, "estivo": 1,
        "inizio": lambda a: _transizione(_ultima_domenica(a, 3), 1),
        "fine": lambda a: _transizione(_ultima_domenica(a, 10), 1),
        "regola": "ultima domenica di marzo 01:00 UTC -> UTC+1; ultima domenica di ottobre 01:00 UTC -> UTC+0",
    },
    "America/New_York": {
        "etichette": ("EST", "EDT"), "invernale": -5, "estivo": -4,
        "inizio": lambda a: _transizione(_n_domenica(a, 3, 2), 7),
        "fine": lambda a: _transizione(_n_domenica(a, 11, 1), 6),
        "regola": "seconda domenica di marzo 07:00 UTC -> UTC-4; prima domenica di novembre 06:00 UTC -> UTC-5",
    },
    "Australia/Sydney": {
        "etichette": ("AEST", "AEDT"), "invernale": 10, "estivo": 11,
        "inizio": lambda a: _transizione(_n_domenica(a, 10, 1), 16),
        "fine": lambda a: _transizione(_n_domenica(a, 4, 1), 16),
        "regola": "prima domenica di ottobre 16:00 UTC -> UTC+11; prima domenica di aprile 16:00 UTC -> UTC+10 (emisfero sud: attraversa Capodanno)",
    },
    "Asia/Tokyo": {
        "etichette": ("JST", "JST"), "invernale": 9, "estivo": 9,
        "inizio": None, "fine": None,
        "regola": "UTC+9 fisso, nessuna ora legale",
    },
}


def offset_utc(fuso: str, istante: dt.datetime) -> int:
    """Offset del fuso in un dato istante UTC, secondo le regole dichiarate."""
    regola = FUSI[fuso]
    if regola["inizio"] is None:
        return regola["invernale"]
    anno = istante.year
    ini = regola["inizio"](anno)
    fin = regola["fine"](anno)
    estate = (ini <= istante < fin) if ini < fin else (istante >= ini or istante < fin)
    return regola["estivo"] if estate else regola["invernale"]


def locale_a_utc(fuso: str, data: dt.date, ora: int, minuto: int) -> dt.datetime | None:
    """Converte un orario locale in UTC; None se cadesse nel salto DST."""
    regola = FUSI[fuso]
    naive = dt.datetime.combine(data, dt.time(ora, minuto))
    for off in sorted({regola["invernale"], regola["estivo"]}):
        candidato = (naive - dt.timedelta(hours=off)).replace(tzinfo=UTC)
        if offset_utc(fuso, candidato) == off:
            return candidato
    return None

# ---------------------------------------------------------- finestre di trading
# Canoniche: ORA LOCALE DI ROMA (Europe/Rome), come in app.html VP_IND_SESSIONS_DEFAULT.
# La conversione in UTC dipende dall'istante (CET/CEST), eliminando lo scarto di 1 ora
# della vecchia conversione fissa con offset invernale UTC+1.
SESSIONI_TRADING_ROMA: dict[str, dict[str, str]] = {
    "sydney":  {"start": "23:00", "end": "08:00", "label": "Sydney"},
    "tokyo":   {"start": "01:00", "end": "10:00", "label": "Tokyo"},
    "londra":  {"start": "09:00", "end": "18:00", "label": "Londra"},
    "newyork": {"start": "14:00", "end": "23:00", "label": "New York"},
}

# Finestre UTC fisse (conversione invernale CET=UTC+1) - SOLO come riferimento
# storico/diagnostico. Non usare per decisioni: in CEST sono sfasate di 1 ora.
SESSIONI_TRADING_UTC_INVERNALE: dict[str, dict[str, str]] = {
    "sydney":  {"start": "22:00", "end": "07:00"},
    "tokyo":   {"start": "00:00", "end": "09:00"},
    "londra":  {"start": "08:00", "end": "17:00"},
    "newyork": {"start": "13:00", "end": "22:00"},
}

# Aperture borse in ora locale della borsa (per chiudi_sessione_live).
SESSIONI_APERTURA: list[dict[str, str]] = [
    {"nome": "Sydney", "fuso": "Australia/Sydney", "ora_locale": "08:00"},
    {"nome": "Tokyo", "fuso": "Asia/Tokyo", "ora_locale": "09:00"},
    {"nome": "Londra", "fuso": "Europe/London", "ora_locale": "08:00"},
    {"nome": "New York", "fuso": "America/New_York", "ora_locale": "08:00"},
]

# Default del PANNELLO del bot, in ora locale di Roma, cosi' come lo scrive
# `app.html:43396-43398` (`fblBotDefault...`) e lo rilegge `app.html:43522-43529`
# (`fblBotLeggiValore('fblBotSessionSydney')...`). NON sono le finestre dei
# profili volumetrici (quelle stanno in SESSIONI_TRADING_ROMA): sono una scelta
# diversa, salvata nelle preferenze del bot, e vanno rispettate quando arrivano.
# `dst` e `finestraMinuti` sono gli stessi campi che il pannello invia.
SESSIONI_PANNELLO_DEFAULT: dict[str, Any] = {
    "sydney": "01:00-08:00",
    "tokyo": "02:00-09:00",
    "londra": "09:00-16:00",
    "newyork": "14:30-00:00",
    "dst": "Ora LOCALE Europa/Rome. Conversione UTC dichiarata: inverno (CET) UTC+1, estate (CEST) UTC+2.",
    "finestraMinuti": 15,
    "notizieHighBlocca": True,
    "notizieHighMinuti": 30,
}

# Marcatori che dicono "questi orari sono in ORA LOCALE di Roma". Misurato sulla
# stringa vera del pannello (`app.html:43526`): dice «Ora LOCALE Europa/Rome...
# (CET) UTC+1, (CEST) UTC+2»: non contiene ne' "Europe/Rome" ne' "Roma" scritti
# con la E maiuscola, quindi un confronto esatto perdeva il caso reale e
# interpretava quelle ore come UTC - cioe' esattamente lo scarto di 1 ora che
# questa modulo deve eliminare. Il confronto è quindi sul testo minuscolo e sui
# marcatori, non su una forma esatta.
_MARCATORI_ROMA: tuple[str, ...] = (
    "roma", "europa/rome", "europe/rome", "cet", "cest", "ora locale",
)


def dichiara_ora_locale_roma(dst: Any) -> bool:
    """True se la nota `dst` del pannello dichiara l'ora locale di Roma."""
    testo = str(dst or "").strip().lower()
    if not testo:
        return False
    return any(m in testo for m in _MARCATORI_ROMA)


def sessioni_pannello_default() -> dict[str, Any]:
    """Copia del default del pannello (app.html:43396), con `finestraMinuti`."""
    return dict(SESSIONI_PANNELLO_DEFAULT)


# -------------------------------------------- finestre UTC delle ricerche
# Conversione INVERNALE (CET = UTC+1) delle stesse finestre canoniche di Roma,
# con i nomi usati dagli agenti di ricerca. Questa tavola era riscritta pari
# pari in quattro posti (misurato: `agente2_motore.py:47-66`,
# `agente10_ricerca.py:60-72`, `agente11_segnali.py:29-40`,
# `agente22_motore.py:62-76`): una regola copiata in quattro formule diverge
# (lezione 17, `cervello/LEZIONI.md`). Ora la dichiarazione sta qui e gli agenti
# la importano. Resta il ripiego invernale: per un uso DST-aware si passa
# l'istante a `finestre_trading_utc()`.
SESSIONI_RICERCA_UTC: dict[str, tuple[int, int]] = {
    "sydney": (22, 7),
    "tokyo": (0, 9),
    "londra": (8, 17),
    "newyork": (13, 22),
    "overlap_londra_ny": (13, 17),
    "asia_00_07": (0, 7),
    "londra_07_12": (7, 12),
    "overlap_12_16": (12, 16),
    "ny_16_21": (16, 21),
    "ponte_13_21": (13, 21),
    "oz_22_09": (22, 9),
    "sydney_apertura": (22, 0),
    "sydney_chiusura": (6, 7),
    "tokyo_apertura": (0, 2),
    "tokyo_chiusura": (8, 9),
    "londra_apertura": (8, 10),
    "londra_chiusura": (16, 17),
    "ny_apertura": (13, 15),
    "ny_chiusura": (21, 22),
}

# Convenzione DIVERSA, dichiarata con la sua fonte perche' resta diversa: le
# fasce dei profili volumetrici e della famiglia "sessioni" di alcuni agenti
# (`agente3_profili_lib.py:36-45`, `agente12_ricerca.py:71-80`) tagliano il
# giorno in asia 0-7 / londra 7-12 / newyork 12-17. Stessi NOMI, confini diversi
# da `SESSIONI_RICERCA_UTC`: chi legge "londra" deve sapere quale tavola sta
# usando. Non e' un errore da correggere, e' una scelta dichiarata.
FASCE_RICERCA_PROFILI: dict[str, Any] = {
    "tutte": None,
    "asia": (0, 7),
    "londra": (7, 12),
    "newyork": (12, 17),
    "londra_ny": (7, 17),
    "ny_after": (12, 24),
}

# Terza convenzione dichiarata, diversa dalle due di sopra: i confini con cui
# `ml_post_trade.py:73-79` stima la sessione di una posizione (per la lettura
# post-trade). Confini diversi per scelta, non per errore: restano qui, in un
# posto solo, con la loro fonte.
SESSIONI_POST_TRADE_UTC: tuple[tuple[int, str], ...] = (
    (23, "Sydney (23-00 UTC)"),
    (0, "Tokyo (00-08 UTC)"),
    (8, "Londra (08-13 UTC)"),
    (13, "New York (13-23 UTC)"),
    (22, "Sydney (22-23 UTC)"),
)


def _hhmm_a_minuti(hhmm: str) -> int | None:
    try:
        h, m = str(hhmm).strip().split(":")
        h, m = int(h), int(m)
        if 0 <= h <= 23 and 0 <= m <= 59:
            return h * 60 + m
    except (ValueError, AttributeError):
        return None
    return None


def _minuti_a_hhmm(minuti: int) -> str:
    minuti = int(minuti) % 1440
    return f"{minuti // 60:02d}:{minuti % 60:02d}"


def roma_locale_a_utc_minuti(hhmm: str, istante: dt.datetime) -> int | None:
    """Converte HH:MM in ora di Roma in minuti UTC, per l'istante dato (DST-aware)."""
    minuti_locali = _hhmm_a_minuti(hhmm)
    if minuti_locali is None or istante.tzinfo is None:
        return None
    off = offset_utc("Europe/Rome", istante)
    return (minuti_locali - off * 60) % 1440


def finestre_trading_utc(istante: dt.datetime) -> dict[str, dict[str, Any]]:
    """Finestre di trading canoniche convertite in UTC per l'istante dato.

    Ritorna per ogni sessione start/end in HH:MM UTC, minuti UTC, e metadati.
    DST-aware: in CEST (estate Roma) le finestre UTC sono 1 ora prima rispetto
    all'inverno CET.
    """
    if istante.tzinfo is None:
        istante = istante.replace(tzinfo=UTC)
    out: dict[str, dict[str, Any]] = {}
    for chiave, s in SESSIONI_TRADING_ROMA.items():
        start_min = roma_locale_a_utc_minuti(s["start"], istante)
        end_min = roma_locale_a_utc_minuti(s["end"], istante)
        if start_min is None or end_min is None:
            continue
        out[chiave] = {
            "chiave": chiave,
            "label": s["label"],
            "roma_start": s["start"],
            "roma_end": s["end"],
            "utc_start": _minuti_a_hhmm(start_min),
            "utc_end": _minuti_a_hhmm(end_min),
            "utc_start_min": start_min,
            "utc_end_min": end_min,
            "offset_roma_ore": offset_utc("Europe/Rome", istante),
        }
    return out


def _in_finestra_utc(minuto_utc: int, start_min: int, end_min: int) -> bool:
    minuto_utc = minuto_utc % 1440
    if start_min == end_min:
        return False
    if start_min < end_min:
        return start_min <= minuto_utc < end_min
    return minuto_utc >= start_min or minuto_utc < end_min


def sessione_trading_utc(ts: int | float | dt.datetime) -> str:
    """Classifica l'istante nella sessione di trading canonica (DST-aware).

    Usa le finestre dichiarate in ora di Roma (VP_IND_SESSIONS_DEFAULT) convertite
    in UTC per l'istante dato. Questo elimina lo scarto di 1 ora che si aveva con
    finestre UTC fisse derivate dall'offset invernale.

    Ritorna un'etichetta stabile con la finestra UTC effettiva dell'istante.
    """
    if isinstance(ts, dt.datetime):
        ist = ts.astimezone(UTC) if ts.tzinfo else ts.replace(tzinfo=UTC)
        ts = int(ist.timestamp())
    else:
        ist = dt.datetime.fromtimestamp(int(ts), tz=UTC)
    f = finestre_trading_utc(ist)
    minuto = ist.hour * 60 + ist.minute
    lo = f.get("londra", {})
    ny = f.get("newyork", {})
    tk = f.get("tokyo", {})
    sy = f.get("sydney", {})
    lo_s, lo_e = lo.get("utc_start_min"), lo.get("utc_end_min")
    ny_s, ny_e = ny.get("utc_start_min"), ny.get("utc_end_min")
    tk_s, tk_e = tk.get("utc_start_min"), tk.get("utc_end_min")
    sy_s, sy_e = sy.get("utc_start_min"), sy.get("utc_end_min")

    def lbl(nome: str, a: int | None, b: int | None) -> str:
        if a is None or b is None:
            return nome
        return f"{nome} ({_minuti_a_hhmm(a)}-{_minuti_a_hhmm(b)} UTC)"

    if None not in (lo_s, lo_e, ny_s, ny_e):
        ov_s, ov_e = ny_s, lo_e
        if _in_finestra_utc(minuto, ov_s, ov_e):
            return f"Londra/New York (overlap {_minuti_a_hhmm(ov_s)}-{_minuti_a_hhmm(ov_e)} UTC)"
    if None not in (lo_s, lo_e) and _in_finestra_utc(minuto, lo_s, ny_s if ny_s is not None else lo_e):
        return lbl("Londra", lo_s, lo_e)
    if None not in (ny_s, ny_e) and _in_finestra_utc(minuto, ny_s, ny_e):
        return lbl("New York", ny_s, ny_e)
    if None not in (tk_s, tk_e) and _in_finestra_utc(minuto, tk_s, tk_e):
        return lbl("Tokyo", tk_s, tk_e)
    if None not in (sy_s, sy_e) and _in_finestra_utc(minuto, sy_s, sy_e):
        return lbl("Sydney", sy_s, sy_e)
    return f"Fuori sessione ({ist.strftime('%H:%M')} UTC)"


sessione_utc = sessione_trading_utc


def fasce_dichiarate(istante: dt.datetime) -> tuple[str, str, str]:
    """Le tre fasce che la checklist del monitor (passo 3) dichiara, con le
    finestre UTC dell'ISTANTE (DST-aware: in estate un'ora prima).

    Serve a non tenere due elenchi: le etichette prodotte da
    `sessione_trading_utc()` e quelle contro cui si controlla l'opportunita'
    devono essere generate dallo stesso posto, altrimenti il controllo "dentro
    la fascia dichiarata" non combacia mai (misurato: con i due punti
    dell'orario l'elenco fisso non corrispondeva a nessuna etichetta).
    """
    if istante.tzinfo is None:
        istante = istante.replace(tzinfo=UTC)
    f = finestre_trading_utc(istante)
    lo = f.get("londra") or {}
    ny = f.get("newyork") or {}
    if not (lo.get("utc_start") and ny.get("utc_start")):
        return tuple()  # type: ignore[return-value]
    return (
        f"Londra ({lo['utc_start']}-{lo['utc_end']} UTC)",
        f"Londra/New York (overlap {ny['utc_start']}-{lo['utc_end']} UTC)",
        f"New York ({ny['utc_start']}-{ny['utc_end']} UTC)",
    )


def vicino_cambio_sessione(
    ora_ts: int,
    sessioni: dict | None = None,
    finestra_minuti: int = 15,
    fuso_sessioni: str | None = None,
) -> tuple[bool, str]:
    """True se adesso cade nei `finestra_minuti` PRIMA di apertura/chiusura sessione.

    DST-aware: le finestre canoniche (Roma locale) sono convertite in UTC per
    l'istante dato, eliminando lo scarto di 1 ora CET/CEST.

    `sessioni` puo' essere:
    - None: usa le finestre canoniche Roma-locali (DST-aware).
    - dict con chiave `dst` che DICHIARA l'ora locale di Roma (o `fuso_sessioni`
      = "Europe/Rome"): valori HH:MM-HH:MM interpretati come ora locale di Roma,
      convertiti in UTC DST-aware. Riconoscimento robusto (testo minuscolo e
      marcatori), misurato sulla stringa reale del pannello in app.html:43526.
    - dict con valori HH:MM-HH:MM senza indicazione Roma: interpretati come UTC
      (compatibilita' con test e chiamanti espliciti UTC).
    """
    if istante_da_ts(ora_ts) is None:
        return False, "timestamp non valido"
    ist = dt.datetime.fromtimestamp(int(ora_ts), tz=UTC)
    adesso_min = ist.hour * 60 + ist.minute

    usa_roma = False
    if sessioni is None:
        usa_roma = True
        sessioni_eff = {}
    else:
        sessioni_eff = sessioni
        if fuso_sessioni == "Europe/Rome" or dichiara_ora_locale_roma(sessioni.get("dst")):
            usa_roma = True

    if usa_roma and not any(isinstance(v, str) and "-" in v and k not in ("dst", "finestraMinuti")
                            for k, v in sessioni_eff.items()):
        finestre = finestre_trading_utc(ist)
        for chiave, f in finestre.items():
            for confine_min, etichetta in ((f["utc_start_min"], "apertura"), (f["utc_end_min"], "chiusura")):
                mancano = (int(confine_min) - adesso_min) % 1440
                if mancano <= int(finestra_minuti):
                    return True, (f"{etichetta} sessione {chiave} tra {mancano} minuti "
                                  f"(UTC, prima del cambio; finestra Roma {f['roma_start']}-{f['roma_end']}, "
                                  f"offset Roma UTC{f['offset_roma_ore']:+d})")
        return False, "nessun cambio sessione entro la finestra prima del cambio"

    for nome, fascia in sessioni_eff.items():
        if nome in ("finestraMinuti", "dst") or not isinstance(fascia, str) or "-" not in fascia:
            continue
        inizio_s, fine_s = fascia.split("-", 1)
        for confine_s, etichetta in ((inizio_s, "apertura"), (fine_s, "chiusura")):
            if usa_roma:
                confine_min = roma_locale_a_utc_minuti(confine_s, ist)
            else:
                confine_min = _hhmm_a_minuti(confine_s)
            if confine_min is None:
                continue
            mancano = (int(confine_min) - adesso_min) % 1440
            if mancano <= int(finestra_minuti):
                fuso_label = "Roma->UTC" if usa_roma else "UTC"
                return True, (f"{etichetta} sessione {nome} tra {mancano} minuti "
                              f"({fuso_label}, prima del cambio)")
    return False, "nessun cambio sessione entro la finestra prima del cambio"


def istante_da_ts(ts: Any) -> dt.datetime | None:
    try:
        return dt.datetime.fromtimestamp(int(ts), tz=UTC)
    except (TypeError, ValueError, OSError, OverflowError):
        return None


def spread_apertura_record(
    sessione: str,
    apertura_utc: str,
    simbolo: str,
    bid: float | None,
    ask: float | None,
    ts_osservazione: str,
    fonte: str = "sconosciuta",
) -> dict[str, Any]:
    """Costruisce un record di spread all'apertura sessione, comportamento dichiarato.

    - Se bid/ask non sono numeri positivi o ask < bid, lo spread e' None e il
      record riporta il motivo; non viene inventato alcun valore.
    - Lo spread e' `ask - bid` nella stessa unita' di prezzo della quotazione.
    """
    motivo = None
    spread = None
    try:
        b = float(bid) if bid is not None else None
        a = float(ask) if ask is not None else None
    except (TypeError, ValueError):
        b, a = None, None
    if b is None or a is None:
        motivo = "bid/ask assenti"
    elif not (b > 0 and a > 0):
        motivo = "bid/ask non positivi"
    elif a < b:
        motivo = "ask < bid"
    else:
        spread = a - b
    return {
        "sessione": sessione,
        "apertura_sessione_utc": apertura_utc,
        "simbolo": simbolo,
        "bid": b,
        "ask": a,
        "spread": spread,
        "ts_osservazione_utc": ts_osservazione,
        "fonte": fonte,
        "motivo_assente": motivo,
    }


def registra_spread_apertura(
    percorso: str,
    record: dict[str, Any],
) -> dict[str, Any]:
    """Aggiunge un record al file JSON di spread apertura sessione (atomico).

    Deduplica per (sessione, apertura_sessione_utc, simbolo): se esiste gia',
    non sovrascrive (lo spread all'apertura e' un'osservazione storica).
    Ritorna {"aggiunto": bool, "motivo": str}.
    """
    os.makedirs(os.path.dirname(percorso) or ".", exist_ok=True)
    dati: list[dict[str, Any]] = []
    if os.path.exists(percorso):
        try:
            with open(percorso, "r", encoding="utf-8") as f:
                caricato = json.load(f)
            if isinstance(caricato, list):
                dati = caricato
        except (OSError, json.JSONDecodeError):
            dati = []
    chiave = (
        str(record.get("sessione")),
        str(record.get("apertura_sessione_utc")),
        str(record.get("simbolo")),
    )
    for r in dati:
        if (str(r.get("sessione")), str(r.get("apertura_sessione_utc")), str(r.get("simbolo"))) == chiave:
            return {"aggiunto": False, "motivo": "duplicato"}
    dati.append(record)
    tmp = percorso + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, indent=2)
    os.replace(tmp, percorso)
    return {"aggiunto": True, "motivo": "registrato"}
