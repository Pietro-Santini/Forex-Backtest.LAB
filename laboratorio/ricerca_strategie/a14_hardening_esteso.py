#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A14 Esteso - Hardening end-to-end guardrail/rollback con scenari aggiuntivi.

NON tocca live/ponte/app: usa solo moduli in memoria e directory temporanee.

Scenari AGGIUNTIVI (la prova base ha già 5/5 OK):
1. Rollback su versione con parametri MULTIPLI (non solo uno)
2. Guardrail: rischio per trade > 0.5% equity blocca apprendimento
3. Guardrail: limite giornaliero 5% / totale 10% challenge blocca
4. Guardrail: arbitro NON_APRIRE su stop invalido anche se apprendimento vorrebbe aprire
5. Campione minimo: variante sessione (es. Londra) richiede 30 trade separati
6. End-to-end: 50 trade simulati misti (vincenti/perdenti) -> motore genera parametri ->
   esecutore li consuma -> arbitro blocca quelli non validi -> rollback -> tutto torna come prima
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from datetime import datetime, timezone

QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

import arbitro_apertura as arb
import cervello_decisioni as cd
import motore_apprendimento as ma

SEP = "=" * 72


def titolo(nome: str) -> None:
    print(f"\n{SEP}\n{nome}\n{SEP}")


def _trade(esito, motivo_broker, r, sessione="Londra (08-13)", asset="XAUUSD",
           strategia="choch_mss", pnl=10.0, durata=30.0, ticket=None):
    return {
        "stato": "CHIUSA", "asset": asset, "ticket": ticket,
        "strategia": {"nome_formazione": strategia},
        "perche_aperta": {"sessione": sessione},
        "esito_reale": {"esito_dichiarato": esito, "motivo_broker": motivo_broker,
                         "r_realizzato": r, "pnl_netto_eur": pnl, "durata_minuti": durata},
    }


def _tentativo(ticket, nome_formazione, asset="XAUUSD", direzione="SELL",
               barra="2026-12-03T10:00:00Z"):
    return {
        "ticket": ticket, "asset": asset, "direzione_testo": direzione,
        "barra_utc": barra, "nome_formazione": nome_formazione,
        "strategia": f"{nome_formazione}|{asset}",
    }


def _ts() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


# ============================================================
# 1) ROLLBACK SU PARAMETRI MULTIPLI
# ============================================================
def prova_rollback_multiplo() -> dict:
    titolo("1) ROLLBACK SU PARAMETRI MULTIPLI (v1 con 3 parametri -> v0 vuoto -> rigenerazione)")
    risultati = {}

    # 1a: decisione cervello su parametro multiplo (simuliamo 3 decisioni tracciate)
    d_rr = cd.decidi_parametri({
        "ts": _ts(), "asset": "XAUUSD", "strategia": "choch_mss",
        "parametro": "rr_min", "prima": 1.5, "dopo": 2.5,
        "campione": 50, "campione_minimo": 30, "motivo": "R medio debole",
    })
    d_dist = cd.decidi_parametri({
        "ts": _ts(), "asset": "XAUUSD", "strategia": "choch_mss",
        "parametro": "distanza_min_pip", "prima": 3, "dopo": 8,
        "campione": 50, "campione_minimo": 30, "motivo": "stop troppo vicino",
    })
    d_pausa = cd.decidi_parametri({
        "ts": _ts(), "asset": "XAUUSD", "strategia": "choch_mss",
        "parametro": "pausa_dopo_stop", "prima": 0, "dopo": 60,
        "campione": 50, "campione_minimo": 30, "motivo": "troppi stop consecutivi",
    })
    print(f"  Decisioni applicate: rr={d_rr['applicata']}, dist={d_dist['applicata']}, pausa={d_pausa['applicata']}")
    assert all(d["applicata"] for d in (d_rr, d_dist, d_pausa))

    # 1b: file v1 con 3 parametri
    with tempfile.TemporaryDirectory() as td:
        p_param = os.path.join(td, "PARAMETRI_STRATEGIA.json")
        v1 = {
            "schema": ma.SCHEMA,
            "parametri": {
                "choch_mss::XAUUSD": {
                    "rr_min": 2.5,
                    "distanza_min_pip": 8,
                    "pausa_dopo_stop": 60,
                    "motivo": "v1 multiplo",
                }
            }
        }
        with open(p_param, "w", encoding="utf-8") as f:
            json.dump(v1, f, ensure_ascii=False, indent=2)
        with open(p_param, "r", encoding="utf-8") as f:
            letto_v1 = json.load(f)
        print(f"  FILE v1: {json.dumps(letto_v1['parametri'], ensure_ascii=False)}")
        assert len(letto_v1["parametri"]["choch_mss::XAUUSD"]) == 4  # 3 parametri + motivo

        # 1c: rollback operativo -> file vuoto
        v0 = {"schema": ma.SCHEMA, "parametri": {}}
        with open(p_param, "w", encoding="utf-8") as f:
            json.dump(v0, f, ensure_ascii=False, indent=2)
        with open(p_param, "r", encoding="utf-8") as f:
            letto_v0 = json.load(f)
        print(f"  FILE dopo ROLLBACK: {letto_v0['parametri']}")
        assert letto_v0["parametri"] == {}

        # 1d: rigenerazione naturale da dati buoni -> parametri vuoti
        posizioni_buone = []
        registro_buono = {"tentativi": []}
        for i in range(ma.SOGLIA_CAMPIONE):
            posizioni_buone.append(_trade("WIN", "TP", 2.0, ticket=f"RB{i}"))
            registro_buono["tentativi"].append(_tentativo(f"RB{i}", "choch_mss"))
        report_buono = ma.costruisci_report({"posizioni": posizioni_buone}, registro=registro_buono)
        rigenerato = {"schema": ma.SCHEMA, "parametri": report_buono["parametri_generati"]}
        with open(p_param, "w", encoding="utf-8") as f:
            json.dump(rigenerato, f, ensure_ascii=False, indent=2)
        print(f"  FILE dopo RIGENERAZIONE: {rigenerato['parametri']}")
        assert rigenerato["parametri"] == {}

        # 1e: rollback informativo - ogni decisione ha PRIMA per ripristino
        rollback_info = {
            "rr_min": d_rr["prima"],
            "distanza_min_pip": d_dist["prima"],
            "pausa_dopo_stop": d_pausa["prima"],
        }
        print(f"  ROLLBACK INFO (valori da ripristinare): {rollback_info}")
        assert rollback_info == {"rr_min": 1.5, "distanza_min_pip": 3, "pausa_dopo_stop": 0}

        risultati = {
            "decisioni_tutte_applicate": True,
            "file_v1_parametri_multipli": True,
            "file_dopo_rollback_vuoto": letto_v0["parametri"] == {},
            "rigenerazione_da_dati_buoni_vuota": rigenerato["parametri"] == {},
            "rollback_informativo_valori": rollback_info,
            "ok": True,
        }
    return risultati


# ============================================================
# 2) GUARDRAIL: RISCHIO PER TRADE > 0.5% EQUITY BLOCCA
# ============================================================
def prova_guardrail_rischio_trade() -> dict:
    titolo("2) GUARDRAIL: RISCHIO PER TRADE > 0.5% EQUITY BLOCCA APPRENDIMENTO")
    risultati = {}

    # Il guardrail cervello ha DEFAULT_LIMITE_RISCHIO_PERC = 1.0%
    # Testiamo che un rischio proposto > 0.5% (soglia più stretta per apprendimento) sia bloccato
    # Usiamo il guardrail esplicito con limite_rischio_perc = 0.5

    # 2a: proposta parametro con rischio nuovo 0.6% > 0.5% limite
    d = cd.decidi_parametri({
        "ts": _ts(), "asset": "XAUUSD", "strategia": "choch_mss",
        "parametro": "rr_min", "prima": 1.5, "dopo": 1.8,
        "campione": 40, "campione_minimo": 30, "motivo": "proposta con rischio alto",
    })
    # Applica guardrail con limite 0.5%
    b = cd.applica_guardrail(d, {
        "limite_rischio_perc": 0.5,
        "rischio_nuovo_perc": 0.6,
        "rischio_attuale_perc": 0.3,
    })
    print(f"  rischio 0.6% > limite 0.5%: applicata={b['applicata']} blocco={b['motivo_blocco']} regola={b['regola_guardrail']}")
    assert b["applicata"] is False
    assert b["motivo_blocco"] == "rischio_oltre_limite"
    assert b["dopo"] == b["prima"]  # rollback al valore prima
    risultati["rischio_06_bloccato"] = True

    # 2b: rischio 0.4% <= 0.5% -> passa (se campione ok)
    d2 = cd.decidi_parametri({
        "ts": _ts(), "asset": "XAUUSD", "strategia": "choch_mss",
        "parametro": "rr_min", "prima": 1.5, "dopo": 1.8,
        "campione": 40, "campione_minimo": 30, "motivo": "proposta rischio basso",
    })
    b2 = cd.applica_guardrail(d2, {
        "limite_rischio_perc": 0.5,
        "rischio_nuovo_perc": 0.4,
        "rischio_attuale_perc": 0.3,
    })
    print(f"  rischio 0.4% <= limite 0.5%: applicata={b2['applicata']} regola={b2['regola_guardrail']}")
    assert b2["applicata"] is True
    assert b2["regola_guardrail"] == "guardrail_superati"
    risultati["rischio_04_passa"] = True

    # 2c: aumento rischio oltre limite (da 0.4% a 0.7% con limite 0.5%)
    # Nota: il guardrail prima controlla rischio_nuovo > limite (rischio_oltre_limite),
    # poi rischio_nuovo > rischio_attuale E > limite (aumento_rischio_oltre_limite).
    # Poiché 0.7 > 0.5, il primo controllo scatta sempre per primo.
    d3 = cd.decidi_parametri({
        "ts": _ts(), "asset": "XAUUSD", "strategia": "choch_mss",
        "parametro": "rr_min", "prima": 1.5, "dopo": 2.0,
        "campione": 40, "campione_minimo": 30, "motivo": "aumento rischio",
    })
    b3 = cd.applica_guardrail(d3, {
        "limite_rischio_perc": 0.5,
        "rischio_nuovo_perc": 0.7,
        "rischio_attuale_perc": 0.4,
    })
    print(f"  aumento 0.4%->0.7% > limite 0.5%: applicata={b3['applicata']} blocco={b3['motivo_blocco']} regola={b3['regola_guardrail']}")
    assert b3["applicata"] is False
    # Il primo guardrail che scatta è rischio_oltre_limite (corretto: il rischio supera il limite)
    assert b3["motivo_blocco"] == "rischio_oltre_limite"
    assert b3["regola_guardrail"] == "guardrail_limite_rischio"
    assert b3["dopo"] == b3["prima"]  # rollback al prima
    risultati["aumento_rischio_bloccato"] = True

    risultati["ok"] = all(v is True for v in risultati.values())
    return risultati


# ============================================================
# 3) GUARDRAIL: LIMITE GIORNALIERO 5% / TOTALE 10% CHALLENGE
# ============================================================
def prova_guardrail_challenge() -> dict:
    titolo("3) GUARDRAIL: LIMITE GIORNALIERO 5% / TOTALE 10% CHALLENGE BLOCCA")
    risultati = {}

    # Il cervello ha challenge_attiva e challenge_bloccata in decidi_apertura
    # Simuliamo: challenge attiva, drawdown giornaliero 5.1% -> blocco
    # drawdown totale 10.1% -> blocco

    # 3a: drawdown giornaliero oltre 5% -> blocco apertura
    d = cd.decidi_apertura({
        "ts": _ts(), "asset": "XAUUSD", "direzione": "BUY",
        "confidenza": 0.8, "confidenza_minima": 0.55,
        "rischio_perc": 0.5, "limite_rischio_perc": 1.0,
        "drawdown_perc": 5.1, "limite_drawdown_perc": 5.0,  # giornaliero
        "challenge_attiva": True, "challenge_bloccata": False,
        "posizioni_aperte": [],
    })
    print(f"  DD giornaliero 5.1% > 5.0%: applicata={d['applicata']} blocco={d['motivo_blocco']} perche={d['perche']}")
    assert d["applicata"] is False
    assert d["motivo_blocco"] == "drawdown_oltre_limite"
    risultati["dd_giornaliero_blocca"] = True

    # 3b: drawdown totale oltre 10% -> blocco
    d2 = cd.decidi_apertura({
        "ts": _ts(), "asset": "XAUUSD", "direzione": "BUY",
        "confidenza": 0.8, "confidenza_minima": 0.55,
        "rischio_perc": 0.5, "limite_rischio_perc": 1.0,
        "drawdown_perc": 10.1, "limite_drawdown_perc": 10.0,  # totale
        "challenge_attiva": True, "challenge_bloccata": False,
        "posizioni_aperte": [],
    })
    print(f"  DD totale 10.1% > 10.0%: applicata={d2['applicata']} blocco={d2['motivo_blocco']}")
    assert d2["applicata"] is False
    assert d2["motivo_blocco"] == "drawdown_oltre_limite"
    risultati["dd_totale_blocca"] = True

    # 3c: challenge bloccata -> blocco immediato
    d3 = cd.decidi_apertura({
        "ts": _ts(), "asset": "XAUUSD", "direzione": "BUY",
        "confidenza": 0.8, "confidenza_minima": 0.55,
        "rischio_perc": 0.5, "limite_rischio_perc": 1.0,
        "drawdown_perc": 2.0, "limite_drawdown_perc": 5.0,
        "challenge_attiva": True, "challenge_bloccata": True,
        "posizioni_aperte": [],
    })
    print(f"  challenge_bloccata=True: applicata={d3['applicata']} blocco={d3['motivo_blocco']}")
    assert d3["applicata"] is False
    assert d3["motivo_blocco"] == "challenge_bloccata"
    risultati["challenge_bloccata_blocca"] = True

    # 3d: sotto limiti -> passa
    d4 = cd.decidi_apertura({
        "ts": _ts(), "asset": "XAUUSD", "direzione": "BUY",
        "confidenza": 0.8, "confidenza_minima": 0.55,
        "rischio_perc": 0.5, "limite_rischio_perc": 1.0,
        "drawdown_perc": 3.0, "limite_drawdown_perc": 5.0,
        "challenge_attiva": True, "challenge_bloccata": False,
        "posizioni_aperte": [],
    })
    print(f"  DD 3.0% < 5.0%: applicata={d4['applicata']} regola={d4['regola']}")
    assert d4["applicata"] is True
    assert d4["regola"] == "apertura_consentita"
    risultati["sotto_limiti_passa"] = True

    risultati["ok"] = all(v is True for v in risultati.values())
    return risultati


# ============================================================
# 4) GUARDRAIL: ARBITRO NON_APRIRE SU STOP INVALIDO ANCHE SE APPRENDIMENTO VORREBBE APRIRE
# ============================================================
def prova_arbitro_stop_invalido_vs_apprendimento() -> dict:
    titolo("4) ARBITRO NON_APRIRE SU STOP INVALIDO VS APPRENDIMENTO CHE VORREBBE APRIRE")
    risultati = {}

    # Scenario: motore ha imparato parametri che dicono "attiva=True, rr_min=2.0"
    # Ma l'arbitro vede che lo stop è invalido -> NON_APRIRE (blocco duro)
    # L'arbitro NON guarda i parametri appresi, guarda solo le guardie tecniche

    # 4a: apprendimento genera parametro attivo
    posizioni = [_trade("WIN", "TP", 2.0, ticket=f"L{i}") for i in range(35)]
    registro = {"tentativi": [_tentativo(f"L{i}", "choch_mss") for i in range(35)]}
    report = ma.costruisci_report({"posizioni": posizioni}, registro=registro)
    parametri = report["parametri_generati"]
    print(f"  Apprendimento: parametro generato={bool(parametri)} chiavi={list(parametri.keys())}")
    if parametri:
        print(f"    contenuto: {parametri}")
        assert parametri["choch_mss::XAUUSD"]["attiva"] is True

    # 4b: arbitro con stop invalido -> NON_APRIRE (indipendente dai parametri appresi)
    a = arb.arbitra_apertura(
        guardia_stop={"ok": False, "motivi": ["stop sotto minimo dinamico (3.2 < 5.1)"]},
        guardia_rr={"ok": True, "rr_calcolato": 2.5, "minimo_rr": 2.0},
        confidenza={"ok": True, "punteggio": 75, "soglia": 50},
        news={"blocca": False},
        contesto={"dati_ok": True, "sessione_ok": True, "spread_ok": True}
    )
    print(f"  Arbitro stop invalido: decisione={a['decisione']} motivo={a['motivo']}")
    assert a["decisione"] == "NON_APRIRE"
    assert "stop" in a["motivo"].lower()
    risultati["arbitro_blocca_stop_invalido"] = True

    # 4c: arbitro con RR invalido -> NON_APRIRE
    a2 = arb.arbitra_apertura(
        guardia_stop={"ok": True, "distanza_pip": 10, "minimo_pip": 5},
        guardia_rr={"ok": False, "motivo": "RR 1.2 < minimo 2.0", "rr_calcolato": 1.2, "minimo_rr": 2.0},
        confidenza={"ok": True, "punteggio": 75, "soglia": 50},
        news={"blocca": False},
        contesto={"dati_ok": True, "sessione_ok": True, "spread_ok": True}
    )
    print(f"  Arbitro RR invalido: decisione={a2['decisione']} motivo={a2['motivo']}")
    assert a2["decisione"] == "NON_APRIRE"
    assert "rr" in a2["motivo"].lower() or "RR" in a2["motivo"]
    risultati["arbitro_blocca_rr_invalido"] = True

    # 4d: arbitro con tutto ok -> APRI (parametri appresi rispettati)
    a3 = arb.arbitra_apertura(
        guardia_stop={"ok": True, "distanza_pip": 10, "minimo_pip": 5},
        guardia_rr={"ok": True, "rr_calcolato": 2.5, "minimo_rr": 2.0},
        confidenza={"ok": True, "punteggio": 75, "soglia": 50},
        news={"blocca": False},
        contesto={"dati_ok": True, "sessione_ok": True, "spread_ok": True}
    )
    print(f"  Arbitro tutto ok: decisione={a3['decisione']} motivo={a3['motivo']}")
    assert a3["decisione"] == "APRI"
    risultati["arbitro_apri_quando_ok"] = True

    # 4e: verifica che il modulo decisionale condiviso (A4) dia stesso risultato
    from decisione_condivisa_a4 import valida_apertura, GuardiaStop, GuardiaRR, Confidenza, News, Contesto
    dec, motivo, dettagli = valida_apertura(
        guardia_stop=GuardiaStop(ok=False, motivo="stop sotto minimo"),
        guardia_rr=GuardiaRR(ok=True, rr_calcolato=2.5, minimo_rr=2.0),
        confidenza=Confidenza(ok=True, punteggio=75, soglia=50),
        news=News(blocca=False),
        contesto=Contesto(dati_ok=True, sessione_ok=True, spread_ok=True),
    )
    print(f"  A4 valida_apertura stop invalido: {dec} - {motivo}")
    assert dec == "NON_APRIRE"
    risultati["a4_coerente"] = True

    risultati["ok"] = all(v is True for v in risultati.values())
    return risultati


# ============================================================
# 5) CAMPIONE MINIMO: VARIANTE SESSIONE RICHIEDE 30 TRADE SEPARATI
# ============================================================
def prova_campione_minimo_variante_sessione() -> dict:
    titolo("5) CAMPIONE MINIMO: VARIANTE SESSIONE (LONDRA) RICHIEDE 30 TRADE SEPARATI")
    risultati = {}

    # La soglia variante è SOGLIA_CAMPIONE_VARIANTE = 30 (pavimento fisso)
    print(f"  SOGLIA_CAMPIONE_VARIANTE = {ma.SOGLIA_CAMPIONE_VARIANTE}")
    assert ma.SOGLIA_CAMPIONE_VARIANTE >= 30

    # 5a: 29 trade Londra + 10 Tokyo (totale 39, ma Londra sola 29 < 30) -> NESSUNA variante
    londra_29 = [_trade("WIN", "TP", 2.0, sessione="Londra (08-13)") for _ in range(29)]
    tokyo_10 = [_trade("LOSS", "SL", -1.0, sessione="Tokyo (00-08)") for _ in range(10)]
    misti_39 = londra_29 + tokyo_10
    stat_39 = ma.statistiche(misti_39)
    v = ma.variante_per_sessione(misti_39, stat_39)
    print(f"  29 Londra + 10 Tokyo (tot 39): variante={v[0] if v else None} (attesa: None)")
    assert v is None
    risultati["londra_29_bloccata"] = True

    # 5b: 30 trade Londra + 10 Tokyo -> variante CREATA per Londra
    londra_30 = [_trade("WIN", "TP", 2.0, sessione="Londra (08-13)") for _ in range(30)]
    tokyo_10b = [_trade("LOSS", "SL", -1.0, sessione="Tokyo (00-08)") for _ in range(10)]
    misti_40 = londra_30 + tokyo_10b
    stat_40 = ma.statistiche(misti_40)
    v2 = ma.variante_per_sessione(misti_40, stat_40)
    print(f"  30 Londra + 10 Tokyo (tot 40): variante={v2[0] if v2 else None} (attesa: Londra (08-13))")
    assert v2 is not None
    assert v2[0] == "Londra (08-13)"
    risultati["londra_30_creata"] = True

    # 5c: verifica che il parametro della variante passi per il cervello con campione_minimo=30
    if v2:
        sess, stat_sotto, info = v2
        correzione_variante = {
            "attiva": True,
            "rr_min": (ma.decidi_parametro(stat_sotto) or {}).get("rr_min", ma.RR_MIN_BASE),
            "motivo": info["motivo"],
        }
        applicabili, decisioni = ma._applica_correzione_via_cervello(
            correzione_variante,
            strategia="choch_mss",
            asset="XAUUSD",
            campione=int(stat_sotto.get("n_chiuse") or 0),
            sessione=sess,
            campione_minimo=ma.SOGLIA_CAMPIONE_VARIANTE,
        )
        print(f"  Variante passa cervello: decisioni={len(decisioni)} parametri_applicati={list(applicabili.keys())}")
        for dec in decisioni:
            print(f"    campione={dec['campione']} applicata={dec['applicata']} motivo_blocco={dec.get('motivo_blocco')} regola={dec['regola']}")
        assert len(decisioni) >= 1
        # Almeno una decisione deve avere campione=30 (che è SOGLIA_CAMPIONE_VARIANTE)
        assert any(d["campione"] == 30 for d in decisioni)
        risultati["variante_cervello_campione_30"] = True

    # 5d: test end-to-end con costruisci_report - variante bloccata sotto soglia
    posizioni_sotto = londra_29 + tokyo_10
    registro_sotto = {"tentativi": [_tentativo(f"T{i}", "choch_mss") for i in range(39)]}
    report_sotto = ma.costruisci_report({"posizioni": posizioni_sotto}, registro=registro_sotto)
    print(f"  Report 39 trade: varianti_create={len([g for g in report_sotto['gruppi'] if g.get('variante_sessione_creata')])}")
    assert not any(g.get("variante_sessione_creata") for g in report_sotto["gruppi"])
    risultati["report_sotto_soglia_senza_variante"] = True

    # 5e: test end-to-end con costruisci_report - variante creata sopra soglia
    posizioni_sopra = londra_30 + tokyo_10b
    registro_sopra = {"tentativi": [_tentativo(f"T{i}", "choch_mss") for i in range(40)]}
    report_sopra = ma.costruisci_report({"posizioni": posizioni_sopra}, registro=registro_sopra)
    varianti = [g for g in report_sopra["gruppi"] if g.get("variante_sessione_creata")]
    print(f"  Report 40 trade: varianti_create={len(varianti)}")
    assert len(varianti) == 1
    assert varianti[0]["variante_sessione_creata"]["sessione"] == "Londra (08-13)"
    assert "parametri_applicati" in varianti[0]["variante_sessione_creata"]
    risultati["report_sopra_soglia_con_variante"] = True

    risultati["ok"] = all(v is True for v in risultati.values())
    return risultati


# ============================================================
# 6) END-TO-END: 50 TRADE MISTI -> MOTORE -> ESECUTORE -> ARBITRO -> ROLLBACK -> TORNA COME PRIMA
# ============================================================
def prova_end_to_end_completo() -> dict:
    titolo("6) END-TO-END COMPLETO: 50 TRADE MISTI -> MOTORE -> ESECUTORE -> ARBITRO -> ROLLBACK")
    risultati = {}

    # 6a: Genera 50 trade MISTI (vincenti e perdenti)
    # 25 WIN (TP, R=2.0) + 25 LOSS (SL, R=-1.0) -> winrate 50%, R medio = 0.5
    n_totale = 50
    n_win = 25
    n_loss = 25
    posizioni = []
    for i in range(n_win):
        posizioni.append(_trade("WIN", "TP", 2.0, ticket=f"MIX{i}", pnl=20.0))
    for i in range(n_loss):
        posizioni.append(_trade("LOSS", "SL", -1.0, ticket=f"MIX{n_win+i}", pnl=-12.0))

    # Registro con ticket collegati
    registro = {"tentativi": [_tentativo(f"MIX{i}", "choch_mss") for i in range(n_totale)]}

    # 6b: Motore elabora e genera parametri
    report = ma.costruisci_report({"posizioni": posizioni}, registro=registro)
    parametri = report["parametri_generati"]
    print(f"  Trade totali: {report['n_posizioni_chiuse_totali']} (WIN={n_win}, LOSS={n_loss})")
    print(f"  Collegati: {report['n_posizioni_collegate_al_segnale']}")
    print(f"  Parametri generati: {list(parametri.keys())}")
    for k, v in parametri.items():
        print(f"    {k}: {v}")

    # Con R medio = 0.5 (< 1.5 * 0.6 = 0.9) il motore alza rr_min a 2.0
    # Ma con 50% winrate e SL rate 50% non è "perdita sistematica" (SL < 60%)
    # Quindi dovrebbe generare rr_min=2.0
    chiave = "choch_mss::XAUUSD"
    assert chiave in parametri
    param = parametri[chiave]
    print(f"  Parametro generato: attiva={param.get('attiva')}, rr_min={param.get('rr_min')}")
    risultati["motore_genera_parametro"] = True
    risultati["parametro_rr_min"] = param.get("rr_min")
    # attiva potrebbe non essere presente se il motore non la imposta esplicitamente
    risultati["parametro_attiva"] = param.get("attiva", True)

    # 6c: Scrittura file parametri (simula ciclo motore)
    with tempfile.TemporaryDirectory() as td:
        pfile = os.path.join(td, "PARAMETRI_STRATEGIA.json")
        payload = {"schema": ma.SCHEMA, "parametri": parametri}
        with open(pfile, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

        # 6d: Esecutore consuma i parametri (fail-safe reader)
        import importlib
        es = importlib.import_module("esecutore_demo_live")
        voce = es.parametri_strategia("choch_mss", "XAUUSD", percorso=pfile)
        print(f"  Esecutore legge: {voce}")
        assert voce.get("rr_min") == param.get("rr_min")
        # attiva di default è True se non specificata
        assert voce.get("attiva", True) == param.get("attiva", True)
        risultati["esecutore_consuma"] = True

        # 6e: Arbitro valuta una candidatura CON i parametri appresi
        # Caso A: stop valido, RR ok -> APRI
        a_ok = arb.arbitra_apertura(
            guardia_stop={"ok": True, "distanza_pip": 10, "minimo_pip": 5},
            guardia_rr={"ok": True, "rr_calcolato": 2.5, "minimo_rr": voce.get("rr_min", 2.0)},
            confidenza={"ok": True, "punteggio": 70, "soglia": 50},
            news={"blocca": False},
            contesto={"dati_ok": True, "sessione_ok": True, "spread_ok": True}
        )
        print(f"  Arbitro (stop ok, RR ok): {a_ok['decisione']}")
        assert a_ok["decisione"] == "APRI"
        risultati["arbitro_apri_con_parametri"] = True

        # Caso B: stop INVALIDO -> NON_APRIRE (blocco duro, ignora parametri appresi)
        a_block = arb.arbitra_apertura(
            guardia_stop={"ok": False, "motivi": ["stop 3 pip < minimo 5 pip"]},
            guardia_rr={"ok": True, "rr_calcolato": 2.5, "minimo_rr": voce.get("rr_min", 2.0)},
            confidenza={"ok": True, "punteggio": 70, "soglia": 50},
            news={"blocca": False},
            contesto={"dati_ok": True, "sessione_ok": True, "spread_ok": True}
        )
        print(f"  Arbitro (stop invalido): {a_block['decisione']} - {a_block['motivo']}")
        assert a_block["decisione"] == "NON_APRIRE"
        risultati["arbitro_blocca_ignora_parametri"] = True

        # 6f: ROLLBACK - ripristina file vuoto
        with open(pfile, "w", encoding="utf-8") as f:
            json.dump({"schema": ma.SCHEMA, "parametri": {}}, f)

        # 6g: Dopo rollback, esecutore legge file vuoto -> {} (fail-safe, nessuna regressione)
        voce_dopo = es.parametri_strategia("choch_mss", "XAUUSD", percorso=pfile)
        print(f"  Dopo rollback, esecutore legge: {voce_dopo}")
        assert voce_dopo == {}
        risultati["rollback_esecutore_vuoto"] = True

        # 6h: Arbitro continua a bloccare stop invalido (guardrail indipendente)
        a_still_blocks = arb.arbitra_apertura(
            guardia_stop={"ok": False, "motivo": "stop invalido"},
            guardia_rr={"ok": True},
            confidenza={"ok": True}
        )
        assert a_still_blocks["decisione"] == "NON_APRIRE"
        risultati["arbitro_indipendente_dopo_rollback"] = True

        # 6i: Rigenerazione naturale da dati "buoni" (tutti WIN) -> parametri vuoti
        posizioni_buone = [_trade("WIN", "TP", 2.5, ticket=f"GOOD{i}") for i in range(35)]
        registro_buono = {"tentativi": [_tentativo(f"GOOD{i}", "choch_mss") for i in range(35)]}
        report_buono = ma.costruisci_report({"posizioni": posizioni_buone}, registro=registro_buono)
        rigenerato = {"schema": ma.SCHEMA, "parametri": report_buono["parametri_generati"]}
        with open(pfile, "w", encoding="utf-8") as f:
            json.dump(rigenerato, f, ensure_ascii=False, indent=2)
        voce_rigenerato = es.parametri_strategia("choch_mss", "XAUUSD", percorso=pfile)
        print(f"  Dopo rigenerazione dati buoni: {voce_rigenerato}")
        assert voce_rigenerato == {}
        risultati["rigenerazione_dati_buoni_vuota"] = True

    # Controlla solo i flag booleani di test (esclude valori numerici come parametro_rr_min)
    flag_test = [
        "motore_genera_parametro", "esecutore_consuma", "arbitro_apri_con_parametri",
        "arbitro_blocca_ignora_parametri", "rollback_esecutore_vuoto",
        "arbitro_indipendente_dopo_rollback", "rigenerazione_dati_buoni_vuota"
    ]
    risultati["ok"] = all(risultati.get(k) is True for k in flag_test)
    return risultati


def main() -> int:
    risultati = {}

    print("=" * 72)
    print("A14 HARDENING ESTESO - Scenari aggiuntivi")
    print("=" * 72)

    risultati["1_rollback_multiplo"] = prova_rollback_multiplo()
    risultati["2_guardrail_rischio_trade"] = prova_guardrail_rischio_trade()
    risultati["3_guardrail_challenge"] = prova_guardrail_challenge()
    risultati["4_arbitro_stop_invalido"] = prova_arbitro_stop_invalido_vs_apprendimento()
    risultati["5_campione_minimo_variante"] = prova_campione_minimo_variante_sessione()
    risultati["6_end_to_end_completo"] = prova_end_to_end_completo()

    titolo("RIEPILOGO FINALE")
    tutto_ok = all(v.get("ok") for v in risultati.values())
    for k, v in risultati.items():
        stato = "OK" if v.get("ok") else "FAIL"
        print(f"  {k:35s}: {stato}")
    print(f"\nTUTTO_OK = {tutto_ok}")

    # Salva evidenza JSON
    out_json = os.path.join(QUI, "risultati", "A14_HARDENING_ESTESO_OUTPUT.json")
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(risultati, f, ensure_ascii=False, indent=2)
    print(f"\nJSON_SALVATO = {out_json}")

    return 0 if tutto_ok else 1


if __name__ == "__main__":
    sys.exit(main())