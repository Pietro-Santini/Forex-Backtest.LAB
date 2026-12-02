"""Ponte fra l'analista ICT multi-timeframe e le opportunita' live.

Richiesta del proprietario (1 dicembre 2026, obiettivo primario H24, registro
R37/R42/R49): «nelle opportunita' live deve risultare tutto questo oltre a
quello che fa già» e «modificare e perfezionare anche il file
OPPORTUNITA_LIVE.json». Questo modulo è il fronte 3 di 3: la libreria che
trasforma gli oggetti dell'analista ICT multi-timeframe in voci nel formato che
il generatore ``monitor_live_opportunita.py`` scrive in
``risultati/OPPORTUNITA_LIVE.json``.

COSA FA (e cosa non fa):
  - è una **libreria pura**: nessun ciclo, nessuna rete, nessun file letto o
    scritto, nessun ordine. Le funzioni girano su dati in memoria e restituiscono
    dizionari;
  - trasforma un oggetto dell'analista in **una voce** del formato esistente, o
    in **uno scarto con motivo**: sotto le soglie minime la voce non nasce;
  - rilegge le soglie e le tabelle **dal generatore** (import di
    ``monitor_live_opportunita``): il ponte non può divergere dal file che
    produce ``OPPORTUNITA_LIVE.json``.

CONTRATTO IN INGRESSO (oggetto dell'analista, dizionario):
  ``nome``          nome del concetto ICT come nei post (p.es. ``order_block``);
  ``timeframe``     p.es. ``M15`` (accettati anche minuscoli; H4/D1 compresi);
  ``barra_utc``     ISO-8601 UTC (``2026-12-01T10:15:00Z``) o secondi Unix;
  ``prezzo_a``/``prezzo_b``  i due prezzi dichiarati del concetto (bordi della zona);
  ``motivo``        il ragionamento dell'analista, in italiano;
  ``confidenza``    0..1, 0..100, ``"alta"/"media"/"bassa"``, o
                    ``{"punteggio": .., "etichetta": ..}``;
  ``fonte_post``    riferimento al post della pagina ICT da cui viene il concetto;
  opzionali:
    ``direzione``/``verso``  ``"long"/"short"`` (o ±1);
    ``entry``/``stop``/``target`` (o ``prezzo_ingresso``/``sl``/``tp``) per
      dichiarare i livelli per esteso, senza passar dalla zona;
    ``livelli``       dizionario di livelli con nome, copiato verbatim;
    ``in_formazione`` booleano: la barra è ancora in formazione;
    ``timestamp_utc`` istante dell'osservazione (default: l'istante della corsa);
    ``asset``         usato solo se la chiamata non impone un asset.

REGOLE DI DERIVAZIONE DEI PREZZI (dichiarate, mai un numero inventato):
  - ``entry``: il livello dichiarato, altrimenti il bordo della zona dalla parte
    del mercato (long → il massimo dei due prezzi, short → il minimo);
  - ``sl``: il livello dichiarato, altrimenti il bordo lontano della zona spostato
    di ``BUFFER_PIP`` pip dello stesso ordine del buffer minimo del generatore;
  - ``tp``: **solo** se dichiarato. Nessun obiettivo inventato (regola R56);
  - ``direzione``: dichiarata, oppure dedotta dai prezzi quando entry, stop e
    target sono tutti presenti. Due prezzi di una zona da soli non dicono long o
    short: senza direzione la voce non nasce.

SOGLIE MINIME (dal generatore, non copiate qui): stop e target almeno
``MIN_PIP`` pip dell'asset dall'entrata (``MIN_PIP * pip_size``), rapporto
nominale target/stop almeno ``MIN_RR``. Sotto soglia la voce non nasce e il
motivo dello scarto dice il numero mancante, nello stesso stile di
``motivo_soglia`` usato dal generatore per marcare lo storico.

USO:
    import ponte_analista_opportunita as ponte
    voci = ponte.opportunita_da_analisi(oggetti_analista, "XAUUSD")
    scarti = ponte.scarti_con_motivo(oggetti_analista, "XAUUSD")

Banco di prova: ``ponte_analista_opportunita_test.py``.
"""
from __future__ import annotations

import datetime as dt
import time

import monitor_live_opportunita as mon

# ------------------------------------------------------------- costanti (dal generatore)
# Non sono copie: sono gli stessi oggetti del modulo che genera OPPORTUNITA_LIVE.json,
# così una soglia cambiata là vale subito anche qui.
MIN_PIP = mon.MIN_PIP                    # 25 pip dell'asset fra entrata e stop/target
MIN_RR = mon.MIN_RR                      # 1,2 rapporto nominale target/stop
PIP_SIZE = mon.PIP_SIZE                  # pip per asset (sette asset del monitor)
VALORE_UNITA_EURO = mon.VALORE_UNITA_EURO  # euro per 1,00 di prezzo, per lotto
RISCHIO_EURO_IPOTETICO = mon.RISCHIO_EURO_IPOTETICO  # 25 EUR, mai un ordine reale

# Buffer di struttura applicato allo stop derivato dalla zona: tre pip, il minimo
# che il generatore applica alle sue formazioni (buffer = max(3 pip, 0,2 ATR)).
BUFFER_PIP = 3
NON_DISPONIBILE = "dato non disponibile"

# Nomi dei campi accettati per ogni informazione (il primo che c'è vince).
_ASSET = ("asset", "simbolo")
_NOME = ("nome", "nome_formazione", "formazione", "concetto")
_TIMEFRAME = ("timeframe", "tf", "risoluzione")
_BARRA = ("barra_utc", "barra", "ts", "tempo_unix")
_MOTIVO = ("motivo", "motivazione", "nota")
_CONFIDENZA = ("confidenza", "confidence")
_FONTE = ("fonte_post", "fonte", "post", "sorgente")
_LIVELLI = ("livelli", "livelli_chiave", "zone")
_IN_FORMAZIONE = ("in_formazione", "in_live", "barra_in_formazione")
_ISTANTE = ("timestamp_utc", "timestamp", "istante_utc")
_DIREZIONE = ("direzione", "verso", "lato", "side")
_PREZZO_A = ("prezzo_a", "prezzoA")
_PREZZO_B = ("prezzo_b", "prezzoB")
_ENTRY = ("entry", "prezzo_ingresso", "ingresso")
_STOP = ("sl", "stop", "stop_loss")
_TARGET = ("tp", "target", "take_profit", "obiettivo")

_ETICHETTE_CONFIDENZA = {"alta": 80, "media": 55, "bassa": 30}

_LONG = ("long", "buy", "rialzo", "rialzista", "up", "1", "+1")
_SHORT = ("short", "sell", "ribasso", "ribassista", "down", "-1")


# ---------------------------------------------------------------------- utilita'


def _normalizza_asset(valore):
    """«xauusd», « XAU/USD » e «xau_USD» diventano «XAUUSD», come nel monitor."""
    if valore is None:
        return None
    testo = str(valore).strip().upper()
    for sporco in (" ", "/", "_"):
        testo = testo.replace(sporco, "")
    return testo or None


def _primo_testo(oggetto: dict, alias: tuple) -> str | None:
    for chiave in alias:
        if chiave in oggetto and oggetto[chiave] is not None:
            testo = str(oggetto[chiave]).strip()
            if testo:
                return testo
    return None


def _primo_numero(oggetto: dict, alias: tuple):
    """Un prezzo esterno vale solo se c'è ed è > 0 (mai Number(null) = 0)."""
    for chiave in alias:
        if chiave in oggetto:
            valore = mon.prezzo(oggetto[chiave])
            if valore is not None:
                return valore
    return None


def _leggi_direzione(oggetto: dict):
    for chiave in _DIREZIONE:
        if chiave not in oggetto or oggetto[chiave] is None:
            continue
        valore = oggetto[chiave]
        if isinstance(valore, str):
            testo = valore.strip().lower()
            if testo in _LONG:
                return 1
            if testo in _SHORT:
                return -1
            continue
        if isinstance(valore, bool):
            continue
        try:
            numero = int(float(valore))
        except (TypeError, ValueError):
            continue
        if numero in (1, -1):
            return numero
    return None


def _leggi_booleano(oggetto: dict, alias: tuple):
    """None = non dichiarato (lettura conservativa: barra chiusa)."""
    for chiave in alias:
        if chiave in oggetto:
            valore = oggetto[chiave]
            if isinstance(valore, bool):
                return valore
            if isinstance(valore, int) and valore in (0, 1):
                return bool(valore)
    return None


def _epoca_barra(oggetto: dict):
    """barra_utc ISO-8601 (o secondi Unix) -> secondi Unix. None se illeggibile."""
    for chiave in _BARRA:
        if chiave not in oggetto:
            continue
        valore = oggetto[chiave]
        if isinstance(valore, bool):
            continue
        if isinstance(valore, (int, float)) and valore > 0:
            return int(valore)
        if isinstance(valore, str):
            testo = valore.strip()
            if not testo:
                continue
            try:
                quando = dt.datetime.fromisoformat(testo.replace("Z", "+00:00"))
            except ValueError:
                try:
                    secondi = float(testo)
                except ValueError:
                    continue
                if secondi > 0:
                    return int(secondi)
                continue
            if quando.tzinfo is None:
                # Senza fuso vale la convenzione UTC dichiarata, non l'ora del PC.
                quando = quando.replace(tzinfo=dt.timezone.utc)
            return int(quando.timestamp())
    return None


def _percentuale(valore):
    """0,82 -> 82; 82 -> 82; «alta» -> 80. None se non leggibile."""
    if valore is None or isinstance(valore, bool):
        return None
    if isinstance(valore, str):
        testo = valore.strip().lower()
        if testo in _ETICHETTE_CONFIDENZA:
            return _ETICHETTE_CONFIDENZA[testo]
        try:
            numero = float(testo)
        except ValueError:
            return None
    else:
        try:
            numero = float(valore)
        except (TypeError, ValueError):
            return None
    if numero != numero or numero <= 0 or numero > 100:
        return None
    if numero <= 1.0:  # 0,82 (e 1) stanno per 82% (e 100%): convenzione dichiarata
        numero *= 100.0
    return int(round(min(numero, 100.0)))


def _etichetta_da(punteggio: int) -> dict:
    """Stessi tagli del punteggio del generatore (75/50)."""
    etichetta = "alta" if punteggio >= 75 else ("media" if punteggio >= 50 else "bassa")
    return {"punteggio": punteggio, "etichetta": etichetta}


def _confidenza_analista(oggetto: dict):
    for chiave in _CONFIDENZA:
        if chiave not in oggetto or oggetto[chiave] is None:
            continue
        valore = oggetto[chiave]
        if isinstance(valore, dict):
            grezzo = valore.get("punteggio", valore.get("valore", valore.get("score")))
            punteggio = _percentuale(grezzo)
            if punteggio is None and isinstance(valore.get("etichetta"), str):
                punteggio = _percentuale(valore["etichetta"])
        else:
            punteggio = _percentuale(valore)
        if punteggio is None:
            return None
        return _etichetta_da(punteggio)
    return None


def _istante_utc(oggetto: dict) -> str:
    for chiave in _ISTANTE:
        if chiave in oggetto and oggetto[chiave] is not None:
            valore = oggetto[chiave]
            if isinstance(valore, (int, float)) and not isinstance(valore, bool) and valore > 0:
                return mon.iso(int(valore))
            testo = str(valore).strip()
            if testo:
                return testo
    return mon.iso(int(time.time()))


def _nota_barra(in_formazione) -> tuple[str, str]:
    """Esito e nota del passo_02, con la lettura conservativa dichiarata."""
    if in_formazione is None:
        return "ok", ("barra chiusa (in_formazione non dichiarato dall'analista: "
                      "lettura conservativa)")
    if in_formazione:
        return "attenzione", "barra in formazione (live): prezzo provvisorio"
    return "ok", "barra chiusa"


# ------------------------------------------------------------------- checklist


def _checklist_ponte(opp: dict, in_formazione) -> dict:
    """I 22 controlli del generatore, con esito onesto su ciò che qui si verifica.

    I passi che richiedono le candele o il conto restano «non_verificabile»:
    questo passaggio non ha fatto nessuna GET /history e non ha consultato
    nessun conto. Il lessico e le note sono quelli di
    ``monitor_live_opportunita.checklist``.
    """
    ck: dict[str, dict] = {}

    def metti(chiave: str, esito: str, nota: str) -> None:
        ck[chiave] = {"esito": esito, "nota": nota}

    d = opp["direzione"]
    esito_barra, nota_barra = _nota_barra(in_formazione)
    metti("passo_01", "non_verificabile",
          "nessuna GET /history in questo passaggio: offset e candele restano "
          "verifica del monitor")
    metti("passo_02", esito_barra, nota_barra)
    metti("passo_03", "ok" if "UTC" in opp["sessione"] else "attenzione",
          f"sessione {opp['sessione']}; DST non ricalcolato a mano, orario UTC esplicito")
    metti("passo_04", "non_verificabile",
          "livelli dichiarati dall'analista: l'assenza di look-ahead non e' "
          "verificabile su oggetti gia' elaborati")
    metti("passo_05", "non_verificabile", "ATR14 non calcolato: il ponte non rilegge le candele")
    metti("passo_06", "ok", f"trigger unico {opp['nome_formazione']}, direzione {d:+d}")
    metti("passo_07", "attenzione",
          "costi 1 pip + 1,50 EUR/lotto dichiarati nel modello; nessun fill reale, "
          "nessun ordine inviato")
    metti("passo_08", "ok", f"stop {opp['sl']:.6g} dal lato corretto per direzione {d:+d}")
    rr = opp["rr"]
    metti("passo_09", "ok" if rr >= 1.5 else ("attenzione" if rr >= 1.0 else "fallito"),
          f"RR={rr:.2f}; target {opp['tp']:.6g}")
    metti("passo_10", "ok",
          f"rischio ipotetico {RISCHIO_EURO_IPOTETICO:.0f} EUR; "
          f"lotti {opp['lotti_ipotetici']:.4f}; {opp['valore_unita_euro']:.0f} EUR "
          f"per 1,00 di prezzo")
    metti("passo_11", "non_verificabile",
          "nessun accesso al conto: posizioni ed esposizione non leggibili")
    metti("passo_12", "non_verificabile",
          "equity e limiti 5%/10% non leggibili in sola lettura")
    metti("passo_13", "non_verificabile",
          "nessuna condizione di stop rilevata sugli oggetti dell'analista; conto non consultato")
    metti("passo_14", "attenzione",
          "registrato solo in OPPORTUNITA_LIVE.json; Journal app non accessibile")
    metti("passo_15", "non_verificabile",
          "nessuna posizione reale: BE, trailing e quote non applicabili")
    tf = opp["timeframe"]
    for chiave in ("tf_M1", "tf_M5", "tf_M15", "tf_M30", "tf_H1"):
        sigla = chiave[3:]
        if sigla == tf:
            metti(chiave, "ok", f"{tf} e' il timeframe dichiarato dall'analista")
        else:
            metti(chiave, "non_verificabile", f"{sigla} non analizzato in questo passaggio")
    metti("modalita_replay", "non_applicabile",
          "l'analista osserva la barra corrente; nessun replay in questo passaggio")
    metti("modalita_live", "ok", "voce dall'analista in tempo reale; nessun ordine inviato")
    return ck


# ------------------------------------------------------------- voce o scarto


def _voce_o_scarto(oggetto, asset_richiesto, indice: int):
    """Un oggetto dell'analista -> (voce nel formato del monitor, None) oppure
    (None, motivo dello scarto). Non scrive nulla, non inventa prezzi."""
    if not isinstance(oggetto, dict):
        return None, f"elemento {indice} non e' un oggetto dell'analista ({NON_DISPONIBILE})"

    nome = _primo_testo(oggetto, _NOME)
    if nome is None:
        return None, f"elemento {indice}: nome della formazione mancante ({NON_DISPONIBILE})"

    timeframe = _primo_testo(oggetto, _TIMEFRAME)
    if timeframe is None:
        return None, f"{nome}: timeframe mancante ({NON_DISPONIBILE})"
    timeframe = timeframe.upper()

    epoca = _epoca_barra(oggetto)
    if epoca is None:
        return None, (f"{nome} su {timeframe}: barra_utc mancante o non leggibile "
                      f"({NON_DISPONIBILE})")

    motivo = _primo_testo(oggetto, _MOTIVO)
    if motivo is None:
        return None, f"{nome} su {timeframe}: motivo non dichiarato dall'analista"

    confidenza_analista = _confidenza_analista(oggetto)
    if confidenza_analista is None:
        return None, (f"{nome} su {timeframe}: confidenza non dichiarata o non leggibile "
                      f"(voce non scritta)")

    # Asset: quello richiesto vince; quello dell'oggetto conta solo se la
    # chiamata non lo impone. Due asset diversi sono un dato incoerente, non una
    # scelta da fare a caso.
    asset_oggetto = _normalizza_asset(_primo_testo(oggetto, _ASSET))
    if asset_richiesto is not None:
        asset = _normalizza_asset(asset_richiesto)
        if asset_oggetto is not None and asset_oggetto != asset:
            return None, (f"{nome}: asset {asset_oggetto} dell'oggetto incoerente con "
                          f"l'asset {asset} richiesto (voce non scritta)")
    else:
        asset = asset_oggetto
    if asset is None:
        return None, f"{nome}: asset non dichiarato ne' dalla chiamata ne' dall'oggetto"

    if asset not in PIP_SIZE or asset not in VALORE_UNITA_EURO:
        return None, (f"{nome}: asset {asset} fuori dal set del monitor: pip_size e "
                      f"valore unita' non dichiarati (voce non scritta)")
    pip = mon.pip_di(asset, None)
    valore_unita = VALORE_UNITA_EURO[asset]

    # --- prezzi: dai livelli dichiarati, altrimenti dalla zona con regole note
    prezzo_a = _primo_numero(oggetto, _PREZZO_A)
    prezzo_b = _primo_numero(oggetto, _PREZZO_B)
    entry = _primo_numero(oggetto, _ENTRY)
    stop = _primo_numero(oggetto, _STOP)
    target = _primo_numero(oggetto, _TARGET)
    direzione = _leggi_direzione(oggetto)

    if direzione is None:
        # Con i livelli per esteso la direzione si legge dai prezzi; altrimenti i
        # due prezzi della zona non dicono long o short.
        candidata = None
        if entry is not None and stop is not None:
            if stop < entry:
                candidata = 1
            elif stop > entry:
                candidata = -1
        if candidata is not None and target is not None:
            if not ((candidata == 1 and target > entry)
                    or (candidata == -1 and target < entry)):
                candidata = None
        if candidata is None:
            if entry is not None and stop is not None and target is not None:
                return None, (f"{nome}: stop e target dallo stesso lato dell'entrata, "
                              f"la direzione non e' determinabile dai prezzi (voce non scritta)")
            return None, (f"{nome} su {timeframe}: direzione non dichiarata dall'analista "
                          f"(voce non scritta)")
        direzione = candidata

    if entry is None:
        if prezzo_a is None or prezzo_b is None:
            return None, (f"{nome}: prezzo d'ingresso {NON_DISPONIBILE} "
                          f"(voce non scritta)")
        # Ingresso sul bordo della zona dalla parte del mercato.
        entry = max(prezzo_a, prezzo_b) if direzione == 1 else min(prezzo_a, prezzo_b)

    if stop is None:
        if prezzo_a is None or prezzo_b is None:
            return None, f"{nome}: stop {NON_DISPONIBILE} (voce non scritta)"
        buffer = BUFFER_PIP * pip
        stop = (min(prezzo_a, prezzo_b) - buffer) if direzione == 1 else (max(prezzo_a, prezzo_b) + buffer)

    if target is None:
        return None, (f"{nome}: target {NON_DISPONIBILE} - nessun obiettivo inventato "
                      f"(voce non scritta)")

    # --- coerenza: lo stop dal lato giusto, il target dall'altro
    if direzione == 1 and not stop < entry < target:
        return None, (f"{nome}: direzione dichiarata long incoerente con i prezzi "
                      f"(stop e target non dalla parte giusta, voce non scritta)")
    if direzione == -1 and not target < entry < stop:
        return None, (f"{nome}: direzione dichiarata short incoerente con i prezzi "
                      f"(stop e target non dalla parte giusta, voce non scritta)")

    # --- soglie minime dichiarate: sotto soglia la voce non nasce
    dist_stop = abs(entry - stop)
    dist_target = abs(target - entry)
    if dist_stop <= 0 or dist_target <= 0:
        return None, f"{nome}: stop o target a distanza zero dall'entrata (voce non scritta)"
    minimo = MIN_PIP * pip
    parti = []
    if dist_stop < minimo:
        parti.append(f"stop a {dist_stop:.6g} dall'entrata, minimo {minimo:.6g}")
    if dist_target < minimo:
        parti.append(f"target a {dist_target:.6g} dall'entrata, minimo {minimo:.6g}")
    rr = dist_target / dist_stop
    if rr < MIN_RR:
        parti.append(f"RR nominale {rr:.2f} sotto il minimo {MIN_RR}")
    if parti:
        return None, f"{nome} su {timeframe}: " + "; ".join(parti)

    # --- assemblaggio della voce, nell'ordine dei campi del generatore
    livelli = {}
    for chiave in _LIVELLI:
        valore = oggetto.get(chiave)
        if isinstance(valore, dict):
            for k, v in valore.items():
                livelli[k] = v       # i livelli con nome passano verbatim
            break
    if prezzo_a is not None:
        livelli["zona_prezzo_a"] = prezzo_a
    if prezzo_b is not None:
        livelli["zona_prezzo_b"] = prezzo_b

    lotti = RISCHIO_EURO_IPOTETICO / (dist_stop * valore_unita)
    in_formazione = _leggi_booleano(oggetto, _IN_FORMAZIONE)
    sessione = _primo_testo(oggetto, ("sessione",)) or mon.sessione_utc(epoca)

    base = {
        "nome_formazione": nome, "timeframe": timeframe, "sessione": sessione,
        "direzione": direzione, "entry": round(entry, 6), "sl": round(stop, 6),
        "tp": round(target, 6), "rr": round(rr, 2),
        "lotti_ipotetici": round(lotti, 6), "valore_unita_euro": valore_unita,
    }
    ck = _checklist_ponte(base, in_formazione)
    stato, motivo_stato, confidenza = mon.stato_finale(ck, rr)

    voce = {
        "timestamp_utc": _istante_utc(oggetto),
        "barra_utc": mon.iso(epoca),
        "asset": asset,
        "timeframe": timeframe,
        "sessione": sessione,
        "nome_formazione": nome,
        "direzione": direzione,
        "in_formazione": bool(in_formazione),
        "livelli": livelli,
        "entry": base["entry"],
        "sl": base["sl"],
        "tp": base["tp"],
        "rr": base["rr"],
        "rischio_euro_ipotetico": RISCHIO_EURO_IPOTETICO,
        "lotti_ipotetici": base["lotti_ipotetici"],
        "valore_unita_euro": valore_unita,
        "pip_size": pip,
        "checklist": ck,
        "stato": stato,
        "motivo": motivo_stato,
        "confidenza": confidenza,
        "provenienza": {
            "dati": "oggetto dell'analista ICT multi-timeframe (nessuna lettura di "
                    "mercato in questo passaggio)",
            "url": None,
            "utc_offset_seconds_applied": None,
            "digits": None,
            "candele_m1_ricevute": None,
            "candele_m1_scartate": None,
            "candele_m1_valide": None,
            "formazione_via": "ponte_analista_opportunita",
            "moduli": "analista ICT multi-timeframe (oggetto in ingresso)",
            "dettaglio": motivo,
        },
        "didascalia_grafico": "",
        "fonte_post": _primo_testo(oggetto, _FONTE) or NON_DISPONIBILE,
        "motivo_analista": motivo,
        "confidenza_analista": confidenza_analista,
    }
    voce["didascalia_grafico"] = mon.didascalia(voce)
    return voce, None


# ------------------------------------------------------------------- API pubblica


def _come_lista(oggetti_ict):
    if oggetti_ict is None:
        return []
    if isinstance(oggetti_ict, dict):
        return [oggetti_ict]
    if isinstance(oggetti_ict, (list, tuple)):
        return list(oggetti_ict)
    return []


def _elabora(oggetti_ict, asset_richiesto):
    voci: list[dict] = []
    scarti: list[dict] = []
    viste: set[tuple] = set()
    for indice, oggetto in enumerate(_come_lista(oggetti_ict)):
        voce, motivo = _voce_o_scarto(oggetto, asset_richiesto, indice)
        if voce is None:
            scarti.append({
                "indice": indice,
                "nome": _primo_testo(oggetto, _NOME) if isinstance(oggetto, dict) else None,
                "timeframe": (_primo_testo(oggetto, _TIMEFRAME) or "").upper()
                             if isinstance(oggetto, dict) else None,
                "motivo": motivo,
            })
            continue
        # Stessa chiave del monitor (asset/timeframe/barra/formazione): una voce sola.
        chiave = (voce["asset"], voce["timeframe"], voce["barra_utc"], voce["nome_formazione"])
        if chiave in viste:
            continue
        viste.add(chiave)
        voci.append(voce)
    return voci, scarti


def opportunita_da_analisi(oggetti_ict, asset=None) -> list[dict]:
    """Oggetti dell'analista ICT -> voci nel formato di OPPORTUNITA_LIVE.json.

    Funzione pura: nessuna rete, nessun file, nessun ordine. Sotto le soglie
    minime (stop o target a meno di MIN_PIP pip dall'entrata, RR nominale sotto
    MIN_RR) la voce non nasce; il motivo sta in ``scarti_con_motivo``.
    """
    return _elabora(oggetti_ict, asset)[0]


def scarti_con_motivo(oggetti_ict, asset=None) -> list[dict]:
    """Gli oggetti che non sono diventati voci, col motivo numerico dello scarto."""
    return _elabora(oggetti_ict, asset)[1]


def chiave_voce(voce: dict) -> tuple:
    """La chiave di deduplicazione del generatore (asset/timeframe/barra/formazione)."""
    return mon.chiave_di(voce)