#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A14 - Prova end-to-end dei 4 freni autoapprendimento (simulazione/demo).

NON tocca live/ponte/app: usa solo moduli in memoria e directory temporanee.
Freni dimostrati:
  1) VERSIONE  - schema/versione tracciati su decisioni e file parametri
  2) ROLLBACK  - prima/dopo tracciato + ripristino file parametri (rigenerazione)
  3) GUARDRAIL - rischio/limiti/arbitro bloccano casi fuori limite
  4) CAMPIONE MINIMO - sotto soglia nessun parametro applicato (regola 11)
"""
from __future__ import annotations

import json
import os
import sys
import tempfile

QUI = os.path.dirname(os.path.abspath(__file__))
if QUI not in sys.path:
    sys.path.insert(0, QUI)

import arbitro_apertura as arb
import cervello_decisioni as cd
import motore_apprendimento as ma

SEP = "=" * 72


def titolo(nome: str) -> None:
    print(f"\n{SEP}\n{nome}\n{SEP}")


def prova_versione() -> dict:
    titolo("1) FRENO VERSIONE (schema/versione tracciati)")
    # 1a: decisione cervello porta schema_versione
    d = cd.decidi_parametri({
        "ts": "2026-12-10T08:00:00Z", "asset": "XAUUSD", "strategia": "choch_mss",
        "parametro": "rr_min", "prima": 1.5, "dopo": 2.0,
        "campione": 40, "campione_minimo": 30, "motivo": "prova versione",
    })
    print(f"decisione.schema_versione = {d['schema_versione']}")
    print(f"decisione.id              = {d['id']}")
    print(f"decisione.ts              = {d['ts']}")
    print(f"decisione.modulo          = {d['modulo']}")
    print(f"decisione.applicata       = {d['applicata']}")

    # 1b: report motore porta schema e soglie versione/campione
    report = ma.costruisci_report({"posizioni": []}, registro={}, opportunita=[])
    print(f"report.schema             = {report['schema']}")
    print(f"report.soglia_campione    = {report['soglia_campione']}")
    assert d["schema_versione"] == cd.SCHEMA_VERSIONE == 1
    assert report["schema"] == ma.SCHEMA == "motore-apprendimento-1"
    assert isinstance(d["id"], str) and d["id"].startswith("dec_")
    return {
        "schema_versione_decisione": d["schema_versione"],
        "id_decisione": d["id"],
        "schema_report": report["schema"],
        "soglia_campione": report["soglia_campione"],
        "ok": True,
    }


def prova_rollback() -> dict:
    titolo("2) FRENO ROLLBACK (prima/dopo tracciato + ripristino file)")
    # 2a: la decisione conserva prima/dopo espliciti -> rollback informativo
    d = cd.decidi_parametri({
        "ts": "2026-12-10T08:00:00Z", "asset": "XAUUSD", "strategia": "choch_mss",
        "parametro": "rr_min", "prima": 1.5, "dopo": 2.0,
        "campione": 40, "campione_minimo": 30, "motivo": "alzare RR per R medio debole",
    })
    print(f"PRIMA={d['prima']}  DOPO={d['dopo']}  APPLICATA={d['applicata']}")
    print(f"PERCHE={d['perche']}")
    # rollback = tornare a PRIMA
    rollback_valore = d["prima"]
    print(f"ROLLBACK (valore da ripristinare) = {rollback_valore}")
    assert d["prima"] == 1.5 and d["dopo"] == 2.0 and d["applicata"] is True

    # 2b: rollback operativo sul file parametri (simulato in tmp, nessun file live)
    with tempfile.TemporaryDirectory() as td:
        p_param = os.path.join(td, "PARAMETRI_STRATEGIA.json")
        # stato v1: parametro attivo (cattivo per demo)
        v1 = {"schema": ma.SCHEMA, "parametri": {"choch_mss::XAUUSD": {"attiva": True, "rr_min": 2.0, "motivo": "v1"}}}
        with open(p_param, "w", encoding="utf-8") as f:
            json.dump(v1, f, ensure_ascii=False, indent=2)
        with open(p_param, "r", encoding="utf-8") as f:
            letto_v1 = json.load(f)
        print(f"FILE v1 parametri: {letto_v1['parametri']}")

        # "rollback" = ripristino versione precedente (v0 vuota/sicura)
        v0_rollback = {"schema": ma.SCHEMA, "parametri": {}}
        with open(p_param, "w", encoding="utf-8") as f:
            json.dump(v0_rollback, f, ensure_ascii=False, indent=2)
        with open(p_param, "r", encoding="utf-8") as f:
            letto_v0 = json.load(f)
        print(f"FILE dopo ROLLBACK: {letto_v0['parametri']}")

        # 2c: il motore rigenera per intero (rigenerazione = rollback naturale su dati)
        #     Se i dati non giustificano più il parametro, il file rigenerato torna vuoto.
        posizioni_buone = []
        for i in range(ma.SOGLIA_CAMPIONE):
            posizioni_buone.append({
                "stato": "CHIUSA", "asset": "XAUUSD", "ticket": f"RB{i}",
                "strategia": {"nome_formazione": "choch_mss"},
                "perche_aperta": {"sessione": "London (07-16 UTC)"},
                "esito_reale": {"esito_dichiarato": "WIN", "motivo_broker": "TP",
                                 "r_realizzato": 2.0, "pnl_netto_eur": 20.0, "durata_minuti": 30},
            })
        registro = {"tentativi": [{"ticket": f"RB{i}", "asset": "XAUUSD", "direzione_testo": "BUY",
                                   "barra_utc": "2026-12-03T10:00:00Z", "nome_formazione": "choch_mss"}
                                  for i in range(ma.SOGLIA_CAMPIONE)]}
        report_buono = ma.costruisci_report({"posizioni": posizioni_buone}, registro=registro)
        rigenerato = {"schema": ma.SCHEMA, "parametri": report_buono["parametri_generati"]}
        with open(p_param, "w", encoding="utf-8") as f:
            json.dump(rigenerato, f, ensure_ascii=False, indent=2)
        print(f"FILE dopo RIGENERAZIONE da dati buoni: {rigenerato['parametri']}")
        assert rigenerato["parametri"] == {}  # nessuna correzione giustificata -> rollback naturale
    assert letto_v0["parametri"] == {}
    return {
        "prima": d["prima"], "dopo": d["dopo"], "rollback_valore": rollback_valore,
        "file_v1_aveva_parametro": True,
        "file_dopo_rollback_vuoto": letto_v0["parametri"] == {},
        "rigenerazione_da_dati_buoni_vuota": rigenerato["parametri"] == {},
        "ok": True,
    }


def prova_guardrail() -> dict:
    titolo("3) FRENO GUARDRAIL (rischio/limiti/arbitro)")
    risultati = {}

    # 3a: guardrail cervello - campione insufficiente su decisione (doppia difesa)
    d = cd._decisione(
        modulo="parametri", contesto={"ts": "2026-12-10T08:00:00Z", "asset": "XAUUSD"},
        input_dati={"parametro": "rr_min"}, regola="test", azione="APPLICA_PARAMETRO",
        prima=1.5, dopo=2.0, perche="test", campione=5, applicata=True, motivo_blocco=None,
    )
    b = cd.applica_guardrail(d, {"campione_minimo": 30})
    print(f"3a campione insufficiente: applicata={b['applicata']} blocco={b['motivo_blocco']} regola={b['regola_guardrail']}")
    assert b["applicata"] is False and b["motivo_blocco"] == "campione_insufficiente"
    risultati["campione_insufficiente_bloccato"] = True

    # 3b: guardrail rischio oltre limite
    d2 = cd.decidi_parametri({
        "ts": "2026-12-10T08:00:00Z", "asset": "EURUSD", "parametro": "rr_min",
        "prima": 1.2, "dopo": 1.1, "campione": 80, "campione_minimo": 30, "motivo": "proposta",
    })
    b2 = cd.applica_guardrail(d2, {
        "rischio_attuale_perc": 1.0, "rischio_nuovo_perc": 2.5, "limite_rischio_perc": 1.0,
    })
    print(f"3b rischio oltre limite:   applicata={b2['applicata']} blocco={b2['motivo_blocco']} dopo={b2['dopo']} (prima={b2['prima']})")
    assert b2["applicata"] is False and b2["motivo_blocco"] == "rischio_oltre_limite"
    assert b2["dopo"] == b2["prima"]  # rollback al prima
    risultati["rischio_oltre_limite_bloccato"] = True
    risultati["rischio_rollback_al_prima"] = b2["dopo"] == b2["prima"]

    # 3c: guardrail valore fuori range (rr_min troppo alto) - deciso dal cervello stesso
    d3 = cd.decidi_parametri({
        "ts": "2026-12-10T08:00:00Z", "asset": "XAUUSD", "parametro": "rr_min",
        "prima": 1.5, "dopo": 9.0, "campione": 80, "campione_minimo": 30, "motivo": "esagerato",
    })
    print(f"3c rr_min fuori range:     applicata={d3['applicata']} blocco={d3['motivo_blocco']} perche={d3['perche']}")
    assert d3["applicata"] is False and d3["motivo_blocco"] == "guardrail_valore"
    risultati["valore_fuori_range_bloccato"] = True

    # 3d: guardrail parametro non ammesso
    d4 = cd.decidi_parametri({
        "ts": "2026-12-10T08:00:00Z", "asset": "XAUUSD", "parametro": "lotto_magico",
        "prima": 1, "dopo": 999, "campione": 80, "campione_minimo": 30, "motivo": "no",
    })
    print(f"3d parametro non ammesso:  applicata={d4['applicata']} blocco={d4['motivo_blocco']}")
    assert d4["applicata"] is False and d4["motivo_blocco"] == "parametro_non_ammesso"
    risultati["parametro_non_ammesso_bloccato"] = True

    # 3e: guardrail dati mancanti
    d5 = cd.decidi_apertura({"ts": "2026-12-10T08:00:00Z", "asset": "EURUSD", "direzione": "BUY", "rischio_perc": 0.5})
    print(f"3e apertura dati mancanti: applicata={d5['applicata']} blocco={d5['motivo_blocco']} perche={d5['perche']}")
    assert d5["applicata"] is False and d5["motivo_blocco"] == "dati_mancanti"
    risultati["dati_mancanti_bloccato"] = True

    # 3f: arbitro apertura - blocca stop non valido
    a1 = arb.arbitra_apertura(guardia_stop={"ok": False, "motivi": ["stop troppo vicino"]},
                               guardia_rr={"ok": True}, confidenza={"ok": True})
    print(f"3f arbitro stop invalido:  decisione={a1['decisione']} motivo={a1['motivo']}")
    assert a1["decisione"] == "NON_APRIRE"
    risultati["arbitro_stop_blocca"] = True

    # 3g: arbitro - news blocca
    a2 = arb.arbitra_apertura(guardia_stop={"ok": True}, guardia_rr={"ok": True},
                               confidenza={"ok": True}, news={"blocca": True, "motivo": "NFP high impact"})
    print(f"3g arbitro news:           decisione={a2['decisione']} motivo={a2['motivo']}")
    assert a2["decisione"] == "NON_APRIRE"
    risultati["arbitro_news_blocca"] = True

    # 3h: arbitro - dati insufficienti -> ATTENDI (non apre)
    a3 = arb.arbitra_apertura(guardia_stop={"ok": True}, guardia_rr={"ok": True},
                               confidenza={"ok": True}, contesto={"dati_ok": False, "motivo": "storico M1 incompleto"})
    print(f"3h arbitro dati incompleti:decisione={a3['decisione']} motivo={a3['motivo']}")
    assert a3["decisione"] == "ATTENDI"
    risultati["arbitro_dati_incompleti_attendi"] = True

    # 3i: arbitro - mancano guardie essenziali -> ATTENDI
    a4 = arb.arbitra_apertura(confidenza={"ok": True})
    print(f"3i arbitro guardie mancanti:decisione={a4['decisione']} motivo={a4['motivo']}")
    assert a4["decisione"] == "ATTENDI"
    risultati["arbitro_guardie_mancanti_attendi"] = True

    # 3j: arbitro - blocco vince su attesa
    a5 = arb.arbitra_apertura(guardia_stop={"ok": False, "motivo": "stop invalido"},
                               guardia_rr={"ok": True}, contesto={"dati_ok": False, "motivo": "dati incompleti"})
    print(f"3j blocco vince su attesa: decisione={a5['decisione']} motivo={a5['motivo']}")
    assert a5["decisione"] == "NON_APRIRE"
    risultati["blocco_vince_su_attesa"] = True

    # 3k: arbitro - tutto ok -> APRI
    a6 = arb.arbitra_apertura(guardia_stop={"ok": True}, guardia_rr={"ok": True}, confidenza={"ok": True},
                               news={"blocca": False}, contesto={"dati_ok": True, "sessione_ok": True, "spread_ok": True})
    print(f"3k tutto ok:               decisione={a6['decisione']} motivo={a6['motivo']}")
    assert a6["decisione"] == "APRI"
    risultati["arbitro_apri_quando_ok"] = True

    risultati["ok"] = all(v is True for v in risultati.values())
    return risultati


def _pos(n, asset="XAUUSD", strategia="choch_mss", esito="LOSS", motivo="SL", r=-1.0, pnl=-11.0, sessione="London (07-16 UTC)"):
    return {
        "stato": "CHIUSA", "asset": asset, "ticket": f"T{n}",
        "strategia": {"nome_formazione": "dato non disponibile"},
        "perche_aperta": {"sessione": sessione},
        "esito_reale": {"esito_dichiarato": esito, "motivo_broker": motivo,
                         "r_realizzato": r, "pnl_netto_eur": pnl, "durata_minuti": 30.0},
    }


def _registro(n, nome="choch_mss", asset="XAUUSD"):
    return {"tentativi": [{"ticket": f"T{i}", "asset": asset, "direzione_testo": "SELL",
                           "barra_utc": "2026-12-03T10:00:00Z", "nome_formazione": nome,
                           "strategia": f"{nome}|{asset}"} for i in range(n)]}


def prova_campione_minimo() -> dict:
    titolo("4) FRENO CAMPIONE MINIMO (regola 11: >=30)")
    print(f"SOGLIA_CAMPIONE dichiarata = {ma.SOGLIA_CAMPIONE}")
    print(f"SOGLIA_CAMPIONE_VARIANTE    = {ma.SOGLIA_CAMPIONE_VARIANTE}")
    print(f"MINIMO_OPERAZIONI_PRIMA_DI_MIGLIORARE = {ma.MINIMO_OPERAZIONI_PRIMA_DI_MIGLIORARE}")
    assert ma.SOGLIA_CAMPIONE >= 30
    assert ma.SOGLIA_CAMPIONE_VARIANTE >= 30

    # 4a: 29 trade (sotto soglia) -> NESSUN parametro, solo lezione
    sotto = ma.costruisci_report({"posizioni": [_pos(i) for i in range(29)]}, registro=_registro(29))
    g_sotto = sotto["gruppi"][0]
    print(f"\n4a) n=29 (sotto soglia): sopra_soglia={g_sotto['sopra_soglia_campione']} parametri={sotto['parametri_generati']}")
    print(f"    motivo_blocco={g_sotto['motivo_blocco_parametro']}")
    assert sotto["parametri_generati"] == {}
    assert g_sotto["sopra_soglia_campione"] is False
    assert "sotto soglia" in g_sotto["motivo_blocco_parametro"]

    # 4b: 30 trade (soglia raggiunta) -> parametro generato (con tracciamento cervello)
    sopra = ma.costruisci_report({"posizioni": [_pos(i) for i in range(30)]}, registro=_registro(30))
    g_sopra = sopra["gruppi"][0]
    print(f"\n4b) n=30 (soglia):       sopra_soglia={g_sopra['sopra_soglia_campione']} n_parametri={len(sopra['parametri_generati'])}")
    print(f"    chiavi generate: {list(sopra['parametri_generati'].keys())}")
    assert g_sopra["sopra_soglia_campione"] is True
    assert "choch_mss::XAUUSD" in sopra["parametri_generati"]
    param = sopra["parametri_generati"]["choch_mss::XAUUSD"]
    print(f"    parametro: {param}")
    assert param["attiva"] is False  # perdita sistematica -> spegnimento

    # 4c: decisioni cervello tracciate sul parametro applicato
    decisioni = sopra["decisioni_cervello"]
    print(f"\n4c) decisioni_cervello n={len(decisioni)}")
    d0 = decisioni[0]
    print(f"    prima={d0['prima']} dopo={d0['dopo']} applicata={d0['applicata']} campione={d0['campione']} regola={d0['regola']}")
    print(f"    perche={d0['perche']}")
    assert d0["applicata"] is True
    assert d0["campione"] == 30
    assert d0["prima"] is True and d0["dopo"] is False

    # 4d: variante per sessione richiede 30 anche lei
    pochi = ([_pos(i, sessione="Londra (08-13)") for i in range(18)]
             + [_pos(100+i, sessione="Tokyo (00-08)", esito="WIN", motivo="TP", r=2.0, pnl=20.0) for i in range(3)]
             + [_pos(200+i, sessione="Tokyo (00-08)") for i in range(12)])
    # ricalcolo con _trade style: uso direttamente motore._trade per coerenza con test esistenti
    _t = ma._trade
    pochi2 = ([_t("WIN", "TP", 2.0, sessione="Londra (08-13)") for _ in range(18)]
              + [_t("LOSS", "SL", -1.0, sessione="Tokyo (00-08)") for _ in range(12)]
              + [_t("WIN", "TP", 2.0, sessione="Tokyo (00-08)") for _ in range(3)])
    assert ma.variante_per_sessione(pochi2, ma.statistiche(pochi2)) is None
    abbastanza2 = ([_t("WIN", "TP", 2.0, sessione="Londra (08-13)") for _ in range(30)]
                   + [_t("LOSS", "SL", -1.0, sessione="Tokyo (00-08)") for _ in range(12)]
                   + [_t("WIN", "TP", 2.0, sessione="Tokyo (00-08)") for _ in range(3)])
    v = ma.variante_per_sessione(abbastanza2, ma.statistiche(abbastanza2))
    print(f"\n4d) variante sessione con 18 trade Londra: None (bloccata)")
    print(f"    variante sessione con 30 trade Londra: {v[0] if v else None}")
    assert v is not None and v[0] == "Londra (08-13)"

    # 4e: cervello blocca sotto campione minimo (livello decisione)
    d = cd.decidi_parametri({
        "ts": "2026-12-10T08:00:00Z", "asset": "XAUUSD", "parametro": "rr_min",
        "prima": 1.5, "dopo": 2.0, "campione": 12, "campione_minimo": 30, "motivo": "poco campione",
    })
    print(f"\n4e) cervello decidi_parametri campione=12: applicata={d['applicata']} blocco={d['motivo_blocco']}")
    assert d["applicata"] is False and d["motivo_blocco"] == "campione_insufficiente"

    return {
        "soglia_campione": ma.SOGLIA_CAMPIONE,
        "n29_parametri_generati": 0,
        "n29_sopra_soglia": False,
        "n30_parametri_generati": len(sopra["parametri_generati"]),
        "n30_sopra_soglia": True,
        "n30_parametro_attiva": param["attiva"],
        "n30_decisione_applicata": d0["applicata"],
        "n30_decisione_prima": d0["prima"],
        "n30_decisione_dopo": d0["dopo"],
        "variante_18_bloccata": True,
        "variante_30_creata": v[0],
        "cervello_12_bloccato": d["motivo_blocco"],
        "ok": True,
    }


def prova_end_to_end() -> dict:
    titolo("5) END-TO-END (simulazione): dato -> motore -> parametri -> consumo")
    # Simula: 35 trade perdenti sistematici, ticket collegati -> motore genera parametro
    n = 35
    posizioni = []
    for i in range(n):
        posizioni.append({
            "stato": "CHIUSA", "asset": "XAUUSD", "ticket": f"E2E{i}",
            "strategia": {"nome_formazione": "dato non disponibile"},
            "perche_aperta": {"sessione": "London (07-16 UTC)"},
            "esito_reale": {"esito_dichiarato": "LOSS", "motivo_broker": "SL",
                             "r_realizzato": -1.0, "pnl_netto_eur": -12.0, "durata_minuti": 20.0},
        })
    registro = {"tentativi": [{"ticket": f"E2E{i}", "asset": "XAUUSD", "direzione_testo": "SELL",
                               "barra_utc": "2026-12-03T10:00:00Z", "nome_formazione": "choch_mss",
                               "strategia": "choch_mss|XAUUSD"} for i in range(n)]}

    report = ma.costruisci_report({"posizioni": posizioni}, registro=registro)
    parametri = report["parametri_generati"]
    chiave = "choch_mss::XAUUSD"
    print(f"n_chiuse={report['n_posizioni_chiuse_totali']} collegate={report['n_posizioni_collegate_al_segnale']}")
    print(f"chiave generata: {chiave in parametri}")
    print(f"parametro: {parametri.get(chiave)}")
    assert chiave in parametri
    assert parametri[chiave]["attiva"] is False

    # Scrittura/lettura file parametri in tmp (simula ciclo motore -> esecutore)
    with tempfile.TemporaryDirectory() as td:
        pfile = os.path.join(td, "PARAMETRI_STRATEGIA.json")
        payload = {"schema": ma.SCHEMA, "parametri": parametri}
        with open(pfile, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        with open(pfile, "r", encoding="utf-8") as f:
            letto = json.load(f)
        print(f"file scritto schema={letto['schema']} chiavi={list(letto['parametri'].keys())}")

        # Consumo lato esecutore (fail-safe reader)
        import importlib
        es = importlib.import_module("esecutore_demo_live")
        voce = es.parametri_strategia("choch_mss", "XAUUSD", percorso=pfile)
        voce_mancante = es.parametri_strategia("altra", "XAUUSD", percorso=pfile)
        voce_file_assente = es.parametri_strategia("choch_mss", "XAUUSD", percorso=os.path.join(td, "NO.json"))
        print(f"esecutore.parametri_strategia(choch_mss,XAUUSD) = {voce}")
        print(f"esecutore.parametri_strategia(altra,XAUUSD)    = {voce_mancante}")
        print(f"esecutore.parametri_strategia(file assente)    = {voce_file_assente}")
        assert voce.get("attiva") is False
        assert voce_mancante == {}
        assert voce_file_assente == {}

        # Rollback end-to-end: ripristino file vuoto -> esecutore torna a default (nessun blocco)
        with open(pfile, "w", encoding="utf-8") as f:
            json.dump({"schema": ma.SCHEMA, "parametri": {}}, f)
        voce_dopo_rollback = es.parametri_strategia("choch_mss", "XAUUSD", percorso=pfile)
        print(f"dopo rollback file vuoto -> esecutore legge: {voce_dopo_rollback}")
        assert voce_dopo_rollback == {}

    # Arbitro blocca comunque quando guardie falliscono (guardrail indipendente)
    a = arb.arbitra_apertura(guardia_stop={"ok": False, "motivo": "stop invalido"}, guardia_rr={"ok": True}, confidenza={"ok": True})
    print(f"arbitro con stop invalido (indipendente): {a['decisione']}")
    assert a["decisione"] == "NON_APRIRE"

    return {
        "n_chiuse": report["n_posizioni_chiuse_totali"],
        "n_collegate": report["n_posizioni_collegate_al_segnale"],
        "parametro_generato": chiave in parametri,
        "parametro_attiva": parametri[chiave]["attiva"],
        "esecutore_legge_parametro": voce.get("attiva") is False,
        "esecutore_chiave_mancante_vuoto": voce_mancante == {},
        "esecutore_file_assente_fail_safe": voce_file_assente == {},
        "rollback_esecutore_vuoto": voce_dopo_rollback == {},
        "arbitro_blocca_indipendente": a["decisione"] == "NON_APRIRE",
        "ok": True,
    }


def main() -> int:
    risultati = {}
    risultati["versione"] = prova_versione()
    risultati["rollback"] = prova_rollback()
    risultati["guardrail"] = prova_guardrail()
    risultati["campione_minimo"] = prova_campione_minimo()
    risultati["end_to_end"] = prova_end_to_end()

    titolo("RIEPILOGO")
    tutto_ok = all(v.get("ok") for v in risultati.values())
    for k, v in risultati.items():
        print(f"{k:20s}: {'OK' if v.get('ok') else 'FAIL'}")
    print(f"TUTTO_OK={tutto_ok}")

    # salva evidenza json
    out = os.path.join(QUI, "risultati", "A14_GUARDRAIL_ROLLBACK_PROVA_OUTPUT.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(risultati, f, ensure_ascii=False, indent=2)
    print(f"JSON_SALVATO={out}")
    return 0 if tutto_ok else 1


if __name__ == "__main__":
    sys.exit(main())
