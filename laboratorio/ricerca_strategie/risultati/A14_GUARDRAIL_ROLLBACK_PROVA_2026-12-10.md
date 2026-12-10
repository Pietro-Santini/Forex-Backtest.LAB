# A14 — Prova end-to-end guardrail/rollback autoapprendimento (2026-12-10)

## Scopo
Dimostrare end-to-end, in simulazione/demo (nessun ordine reale, nessun tocco a live/ponte/app), i 4 freni dell'autoapprendimento:
1. **Versione**
2. **Rollback**
3. **Guardrail rischio/limiti/arbitro**
4. **Campione minimo**

## Vincoli rispettati
- Nessuna modifica a live/ponte/app in esecuzione.
- Nessun push.
- Nessun ordine reale.
- Prova eseguita con moduli reali in memoria e file temporanei (	empfile.TemporaryDirectory), senza scrivere PARAMETRI_STRATEGIA.json live.

## Script di prova riproducibile
- Script: laboratorio/ricerca_strategie/prova_guardrail_rollback_a14.py
- Output JSON: laboratorio/ricerca_strategie/risultati/A14_GUARDRAIL_ROLLBACK_PROVA_OUTPUT.json

Comando:
`powershell
python laboratorio/ricerca_strategie/prova_guardrail_rollback_a14.py
`

Esito: TUTTO_OK=True (5/5 blocchi OK).

## Evidenze (numeri)

### 1) VERSIONE (OK)
- Decisione cervello (decidi_parametri): schema_versione=1, id=dec_a259daed53a705ec, 	s=2026-12-10T08:00:00Z, modulo=parametri, pplicata=True.
- Report motore (costruisci_report): schema=motore-apprendimento-1, soglia_campione=30.
- Significato: ogni decisione/parametro è tracciato con versione schema e identificativo; il file parametri ha schema esplicito.

### 2) ROLLBACK (OK)
- Decisione tracciata con prima/dopo: PRIMA=1.5 DOPO=2.0 APPLICATA=True.
- Rollback informativo: valore da ripristinare = PRIMA=1.5 (il perché è registrato).
- Rollback operativo su file (tmp, simulato):
  - 1 parametri: {"choch_mss::XAUUSD": {"attiva": true, "rr_min": 2.0, "motivo": "v1"}}
  - dopo rollback: {}
- Rollback naturale per rigenerazione: con 30 trade vincenti (campione pieno) il motore rigenera parametri={} (nessuna correzione giustificata) -> il parametro cattivo non sopravvive a una rigenerazione su dati buoni.
- End-to-end consumo: esecutore.parametri_strategia legge il parametro, poi dopo rollback file vuoto legge {} (fail-safe).

### 3) GUARDRAIL rischio/limiti/arbitro (OK)
Guardrail cervello (cervello_decisioni):
- 3a campione insufficiente (guardrail esplicito): pplicata=False blocco=campione_insufficiente regola=guardrail_campione_minimo.
- 3b rischio oltre limite: pplicata=False blocco=rischio_oltre_limite dopo=1.2 prima=1.2 (rollback al prima).
- 3c valore fuori range (r_min=9.0): pplicata=False blocco=guardrail_valore.
- 3d parametro non ammesso (lotto_magico): pplicata=False blocco=parametro_non_ammesso.
- 3e apertura dati mancanti (confidenza assente): pplicata=False blocco=dati_mancanti.

Arbitro apertura (rbitro_apertura.arbitra_apertura):
- 3f stop invalido: NON_APRIRE ("stop troppo vicino").
- 3g news alto impatto: NON_APRIRE ("NFP high impact").
- 3h dati incompleti: ATTENDI ("storico M1 incompleto").
- 3i guardie essenziali mancanti: ATTENDI ("guardia_stop mancante; guardia_rr mancante").
- 3j blocco vince su attesa: NON_APRIRE.
- 3k tutti controlli ok: APRI ("controlli superati").

### 4) CAMPIONE MINIMO (OK, regola 11)
- Soglie codice: SOGLIA_CAMPIONE=30, SOGLIA_CAMPIONE_VARIANTE=30, MINIMO_OPERAZIONI_PRIMA_DI_MIGLIORARE=30.
- 4a n=29 (sotto soglia): sopra_soglia=False, parametri_generati={}, motivo = "campione sotto soglia: 29 posizioni chiuse su 30 richieste".
- 4b n=30 (soglia raggiunta): sopra_soglia=True, 1 parametro generato (choch_mss::XAUUSD), ttiva=False (perdita sistematica: 30 trade, R medio -1.00, 100% SL).
- 4c decisione cervello tracciata: prima=True dopo=False applicata=True campione=30 regola=modifica_parametro_applicata.
- 4d variante per sessione: con 18 trade Londra = bloccata (None); con 30 trade Londra = creata (Londra (08-13)).
- 4e cervello decidi_parametri campione=12: pplicata=False blocco=campione_insufficiente.

### 5) END-TO-END simulato (OK)
Catena: posizioni chiuse (35, tutte SL, ticket collegati) -> motore_apprendimento.costruisci_report -> PARAMETRI_STRATEGIA.json (tmp) -> esecutore_demo_live.parametri_strategia.
- 
_chiuse=35, 
_collegate=35.
- parametro generato choch_mss::XAUUSD con ttiva=False.
- esecutore legge il parametro (disattivazione disponibile).
- chiave mancante -> {} (fail-safe).
- file assente -> {} (fail-safe, nessuna regressione).
- dopo rollback file vuoto -> {} (comportamento torna identico a prima).
- arbitro blocca stop invalido in modo indipendente (NON_APRIRE).

## Evidenza su dati reali (sola lettura, già presenti)
laboratorio/ricerca_strategie/risultati/APPRENDIMENTO_STRATEGIE.json (letto, non modificato): 85 posizioni chiuse totali, 0 collegate al segnale; tutti i gruppi sotto soglia (sopra_soglia_campione=false, decisioni_cervello vuote) e isultati/PARAMETRI_STRATEGIA.json = {"schema":"motore-apprendimento-1","parametri":{}}. Questo conferma il freno campione minimo/attribuzione in stato reale: nessun parametro generato.

## Test esistenti eseguiti (evidenza)
Comando:
`powershell
python -m pytest laboratorio/ricerca_strategie/motore_apprendimento_test.py laboratorio/ricerca_strategie/arbitro_apertura_test.py laboratorio/ricerca_strategie/cervello_decisioni_test.py laboratorio/ricerca_strategie/ciclo_apprendimento_end_to_end_test.py laboratorio/ricerca_strategie/normalizza_record_apprendimento_test.py -q
`

Risultato: **51 passed, 1 failed**.
- Passati: tutti i test di motore_apprendimento, arbitro_apertura, cervello_decisioni, normalizza_record_apprendimento.
- Fallito (pre-esistente/ambiente, non causato da A14): ciclo_apprendimento_end_to_end_test.py::test_ciclo_apprendimento_end_to_end_record_normalizza_consumo -> FileNotFoundError per laboratorio/ricerca_strategie/apprendimento_ict.py assente nel checkout. Il test stesso prova a caricare quel file; la mancata presenza del modulo non è introdotta da questa prova.

## File prodotti/coinvolti
- laboratorio/ricerca_strategie/prova_guardrail_rollback_a14.py (script prova, nuovo, simulazione)
- laboratorio/ricerca_strategie/risultati/A14_GUARDRAIL_ROLLBACK_PROVA_OUTPUT.json (output JSON prova)
- laboratorio/ricerca_strategie/risultati/A14_GUARDRAIL_ROLLBACK_PROVA_2026-12-10.md (questo report)

## File esistenti usati come sorgente (sola lettura)
- laboratorio/ricerca_strategie/motore_apprendimento.py
- laboratorio/ricerca_strategie/cervello_decisioni.py
- laboratorio/ricerca_strategie/arbitro_apertura.py
- laboratorio/ricerca_strategie/esecutore_demo_live.py (solo lettura/consumo parametri via import)
- laboratorio/ricerca_strategie/normalizza_record_apprendimento.py

## Limite dichiarato
- "Versione" qui è dimostrata come versionamento schema/decisione (schema_versione, schema file, id/ts) e tracciabilità; non esiste un registro storico versionato delle PARAMETRI_STRATEGIA.json oltre la rigenerazione completa. Il rollback è dimostrato tramite prima/dopo tracciato + ripristino file/rigenerazione da dati puliti (meccanismo reale supportato dal design "rigenerato per intero").
