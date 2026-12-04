"""Genera il file unico degli esiti dei trade, condivisibile con altri agenti.

Solo lettura dei sorgenti. Scrive:
  risultati/ESITI_TRADE_CONDIVISI.md   (leggibile dal proprietario)
  risultati/ESITI_TRADE_CONDIVISI.json (leggibile dalle altre intelligenze artificiali)

Regola: ogni dato mancante è dichiarato "dato non disponibile". Nessun esito inventato.
"""
import json
import os
from datetime import datetime, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(BASE, "risultati")


def leggi(nome):
    percorso = os.path.join(R, nome)
    if not os.path.exists(percorso):
        return None
    with open(percorso, encoding="utf-8") as f:
        return json.load(f)


def nd(v):
    return "dato non disponibile" if v is None else v


def num(v, digits=2):
    return "dato non disponibile" if v is None else f"{v:.{digits}f}".replace(".", ",")


def main():
    u1 = leggi("uscita1_posizioni_chiuse.json") or {}
    u2 = leggi("uscita2_regole.json") or {}
    validazioni = {str(x.get("ticket")): x for x in (u2.get("trade") or [])}
    posizioni = u1.get("posizioni") or []

    righe = []
    for p in posizioni:
        v = validazioni.get(str(p.get("ticket")), {})
        righe.append({
            "ticket": p.get("ticket"),
            "asset": p.get("asset"),
            "direzione": p.get("direzione"),
            "lotti": p.get("lotti"),
            "apertura_utc": p.get("apertura_utc"),
            "chiusura_utc": p.get("chiusura_utc"),
            "durata_minuti": p.get("durata_minuti"),
            "ingresso": p.get("apertura_prezzo"),
            "uscita": p.get("chiusura_prezzo"),
            "pnl_lordo_eur": p.get("pnl_lordo_eur"),
            "pnl_netto_eur": p.get("pnl_netto_eur"),
            "commissioni_eur": p.get("commissioni_eur"),
            "swap_eur": p.get("swap_eur"),
            "esito": p.get("esito"),
            "motivo_broker": p.get("motivo_broker"),
            "motivo_analisi": p.get("motivo_analisi"),
            "sessione_apertura": p.get("sessione_apertura"),
            "sessione_chiusura": p.get("sessione_chiusura"),
            "rr_iniziale_stimato": p.get("rr_iniziale_stimato"),
            "rr_affidabilita": p.get("rr_affidabilita"),
            "r_realizzato": v.get("r_realizzato"),
            "concetti_strutture": {
                "zona_liquidita_toccata_prima": nd(v.get("zona_toccata_prima")),
                "inversione_confermata": nd(v.get("inversione_confermata")),
                "struttura_valida_fino_uscita": nd(v.get("struttura_valida_fino_uscita")),
                "livello_zona": v.get("livello_zona"),
                "prima_rottura": nd(v.get("prima_rottura")),
                "target_raggiunto": v.get("target_raggiunto"),
                "apertura_sessione_prima_chiusura": v.get("apertura_sessione_prima_chiusura"),
                "esito_se_be": v.get("esito_be"),
                "esito_se_stop_profit": v.get("esito_stop_profit"),
            },
            "classifica_validazione": v.get("classifica", "dato non disponibile"),
            "ragioni": v.get("ragioni") or [],
            "nota": v.get("nota", "dato non disponibile"),
            "fonte": "GET /account_history + /deal_reason + candele M1; proxy dichiarati in uscita1/uscita2",
        })

    gestione = leggi("prova_gestione_demo.json") or {}
    ml = leggi("ML_POST_TRADE.json") or {}
    metriche = u1.get("metriche") or {}
    json_out = {
        "gestione_reale_demo": gestione if gestione else "dato non disponibile",
        "apprendimento_ml": {
            "generato_utc": ml.get("generato_utc", "dato non disponibile"),
            "dichiarazione": ml.get("dichiarazione", "dato non disponibile"),
            "apprendimento": ml.get("apprendimento", "dato non disponibile"),
            "indicazioni_per_altri_agenti": ml.get("indicazioni_per_altri_agenti", []),
            "limiti": ml.get("limiti", []),
        },
        "schema": "esiti-trade-condivisi-1",
        "generato_utc": datetime.now(timezone.utc).isoformat(),
        "scopo": "File unico di esiti e motivazioni, letto dal proprietario e dagli altri agenti del progetto per perfezionare i trade futuri.",
        "regole": [
            "Solo conto demo. Nessun ordine inviato da questo script.",
            "Ogni dato mancante è 'dato non disponibile': nessun valore inventato.",
            "Le zone e le conferme ICT sono ricostruite post-hoc dalle candele M1: sono proxy dichiarati, non motivi del broker.",
            "RR iniziale noto solo per una parte dei trade: l'affidabilità è indicata per ogni riga.",
        ],
        "conteggio_trade": len(righe),
        "metriche_aggregate": metriche,
        "limiti": u1.get("limiti") or [],
        "trade": righe,
        "indicazioni_per_altri_agenti": [
            "Usare 'classifica_validazione' e 'ragioni' per capire perché un trade ha vinto o perso.",
            "Non usare 'rr_iniziale_stimato' senza controllare 'rr_affidabilita'.",
            "Confrontare 'esito_se_be' e 'esito_se_stop_profit' prima di proporre lo spostamento dello stop.",
            "Aggiornare questo file con esiti reali dopo ogni chiusura, non con deduzioni.",
        ],
    }

    with open(os.path.join(R, "ESITI_TRADE_CONDIVISI.json"), "w", encoding="utf-8") as f:
        json.dump(json_out, f, ensure_ascii=False, indent=2)

    linee = [
        "# ESITI TRADE CONDIVISI — file unico",
        "",
        f"Generato il {json_out['generato_utc']}. **{len(righe)} trade chiusi** su conto demo. "
        "Questo è il file da leggere per capire vincite, perdite e motivazioni; è anche leggibile "
        "dagli altri agenti del progetto tramite `ESITI_TRADE_CONDIVISI.json`.",
        "",
        "## Regole",
        "",
        "- Solo conto demo, nessun ordine inviato da questo file.",
        "- Ogni dato mancante è dichiarato «dato non disponibile»: nessun valore inventato.",
        "- Le zone di liquidità e le conferme ICT sono **ricostruite post-hoc** dalle candele M1: "
        "sono proxy dichiarati, non motivi ufficiali del broker.",
        "- L'RR iniziale è affidabile solo quando indicato; controllare il campo `rr_affidabilita`.",
        "",
        "## Riepilogo misurato",
        "",
    ]
    for k in ("win_rate", "pnl_netto_totale_eur", "expectancy_eur", "motivo_predominante", "trade_totali"):
        if k in metriche:
            linee.append(f"- **{k}**: {metriche[k]}")
    linee += ["", "## Dettaglio per trade", ""]
    for t in righe:
        c = t["concetti_strutture"]
        linee += [
            f"### Ticket {t['ticket']} — {t['asset']} {t['direzione']} — {t['esito']}",
            "",
            f"- Apertura {t['apertura_utc']} a {num(t['ingresso'])}; chiusura {t['chiusura_utc']} a {num(t['uscita'])}; durata {num(t['durata_minuti'],1)} minuti.",
            f"- Lotti {num(t['lotti'],4)}; P/L lordo {num(t['pnl_lordo_eur'])} €; P/L netto {num(t['pnl_netto_eur'])} €; commissioni {num(t['commissioni_eur'])} €; swap {num(t['swap_eur'])} €.",
            f"- Motivo broker: {t['motivo_broker']}; motivo analisi: {t['motivo_analisi']}.",
            f"- Sessione apertura: {t['sessione_apertura']}; sessione chiusura: {t['sessione_chiusura']}.",
            f"- RR iniziale stimato {num(t['rr_iniziale_stimato'])} — {t['rr_affidabilita']}; R realizzato {num(t['r_realizzato'])}.",
            f"- Concetti/strutture: zona di liquidità toccata prima = {c['zona_liquidita_toccata_prima']}; inversione confermata = {c['inversione_confermata']}; struttura valida fino all'uscita = {c['struttura_valida_fino_uscita']}; livello zona = {num(c['livello_zona'])}, prima rottura = {c['prima_rottura']}.",
            f"- Target raggiunto: {c['target_raggiunto']}; apertura di sessione prima della chiusura: {c['apertura_sessione_prima_chiusura']}.",
            f"- Se fosse stato applicato BE: {c['esito_se_be']}; se stop-profit: {c['esito_se_stop_profit']}.",
            f"- Classifica validazione: **{t['classifica_validazione']}**; ragioni: {', '.join(str(x) for x in t['ragioni']) or 'dato non disponibile'}.",
            f"- Nota: {t['nota']}",
            "",
        ]
    if ml:
        app = ml.get("apprendimento")
        linee += [
            "## Apprendimento continuo condiviso con le altre intelligenze",
            "",
            f"- Generato: {ml.get('generato_utc', 'dato non disponibile')}.",
            f"- Dichiarazione: {ml.get('dichiarazione', 'dato non disponibile')}.",
            f"- Apprendimento: {str(app)[:2000] if app is not None else 'dato non disponibile'}.",
            "",
        ]
        for x in (ml.get("indicazioni_per_altri_agenti") or []):
            linee.append(f"- Per gli agenti: {x}")
        for x in (ml.get("limiti") or []):
            linee.append(f"- Limite: {x}")
        linee.append("")
    if gestione:
        scelto = gestione.get("scelto") or {}
        linee += [
            "## Gestione automatica provata su demo (evento reale)",
            "",
            f"- Ticket {gestione.get('ticket') or scelto.get('ticket', 'dato non disponibile')}; "
            f"modalità {gestione.get('modalita', 'dato non disponibile')}; "
            f"esito {gestione.get('esito', 'dato non disponibile')}.",
            f"- Payload inviato: {gestione.get('payload_inviato', 'dato non disponibile')}; "
            f"risposta del ponte: {gestione.get('risposta_ponte', 'dato non disponibile')}.",
            f"- Stop dopo verifica: {gestione.get('stop_dopo_verifica', 'dato non disponibile')}; "
            f"nessuna chiusura: {gestione.get('nessuna_chiusura', 'dato non disponibile')}; "
            f"nessun ordine nuovo: {gestione.get('nessun_ordine_nuovo', 'dato non disponibile')}.",
            f"- Dichiarazione: {gestione.get('dichiarazione', 'dato non disponibile')}.",
            "",
        ]
    linee += [
        "## Indicazioni per gli altri agenti",
        "",
    ]
    for x in json_out["indicazioni_per_altri_agenti"]:
        linee.append(f"- {x}")
    linee += ["", "## Limiti dichiarati", ""]
    for x in (json_out["limiti"] or []):
        linee.append(f"- {x}")
    with open(os.path.join(R, "ESITI_TRADE_CONDIVISI.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(linee) + "\n")

    print(f"Esiti condivisi: {len(righe)} trade scritti in ESITI_TRADE_CONDIVISI.md/.json")


if __name__ == "__main__":
    main()
