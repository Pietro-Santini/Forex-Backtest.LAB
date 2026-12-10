# A14 — Hardening Esteso Guardrail/Rollback

Data: 2026-12-10

## Risultati

- **rollback_multi_parametri**: PASS
  - ok: True
  - parametri_prima: 3
  - dopo_rollback: 0
- **guardrail_rischio_over_05**: PASS
  - ok: True
  - bloccato_06: True
  - ok_04: True
  - bloccato_aumento: True
  - motivo_06: "rischio_oltre_limite"
- **guardrail_challenge_limiti**: PASS
  - ok: True
  - sotto_limite_ok: True
  - sopra_limite_block: True
- **arbitro_blocca_stop_invalido**: PASS
  - ok: True
  - decisione: NON_APRIRE
  - motivo: bloccato: stop sotto minimo dinamico
- **campione_minimo_variante_sessione**: PASS
  - ok: True
  - londra_bloccato: True
  - londra_motivo: "campione_insufficiente"
  - ny_applicato: True
  - ny_motivo: "modifica_parametro_applicata"
- **end_to_end_50_trade_misti**: PASS
  - ok: True
  - parametri_prima: 1
  - parametri_dopo_rollback: 0
  - arbitro_blocca: True

## Sintesi
**6/6 scenari PASS**

**TUTTO_OK=True**