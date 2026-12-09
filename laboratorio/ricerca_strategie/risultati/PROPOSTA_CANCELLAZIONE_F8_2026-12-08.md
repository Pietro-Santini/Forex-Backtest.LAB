# Proposta cancellazione F8 (2026-12-08)

**Stato: PROPOSTA — NON ESEGUITA.** Nessun file cancellato. Approvazione richiesta voce per voce dal proprietario (OWNER).

Regole applicate: nessuna cancellazione senza ok OWNER; nessun archivio/cancellazione di file importati da test/script; dati/ non toccata; prima verifica con ricerca poi eventuale spostamento.

## File proposti per cancellazione (solo dopo ok OWNER)

| # | File | Dimensione | Tracciato git | Prova nessun import/riferimento | Motivo | Rischio se cancellato |
|---:|---|---:|---|---|---|---|
| 1 | app_diff.txt | 4481418 | sì | grep in *.py/*.mjs/*.sh/*.ps1/*.yml/*.html = nessun riferimento; non tracciato come dipendenza | diff/scratch in root | Basso: file scratch; recuperabile da git se tracciato / irrilevante se non tracciato |
| 2 | comparison.txt | 822 | sì | grep in *.py/*.mjs/*.sh/*.ps1/*.yml/*.html = nessun riferimento; non tracciato come dipendenza | confronto/scratch in root | Basso: file scratch; recuperabile da git se tracciato / irrilevante se non tracciato |

## File già archiviati (reversibile, NON cancellati)

| File | Archivio | Motivo | Verifica |
|---|---|---|---|
| _tmp_f1.py | laboratorio/ricerca_strategie/archivio/2026-12/_tmp_f1.py | temp misura F1 (non tracciato) | git ls-files --error-unmatch = non tracciato; grep nessun riferimento |

## Non toccati (esplicito)

- dati/ordini_ponte.json e tutta dati/: non toccata (contiene giornale ordini; ignorata da git).
- mobile/, server_oracle/, desktop/, strumenti/, installer_build/, laboratorio/ponte/, cervello/: KEEP.
- Tutti i 285 file ex "DA VALUTARE" hanno ora verdetto finale in INVENTARIO_PULIZIA_F8_2026-12-08.csv (nessun "DA VALUTARE" residuo).

## Nota
Inventario completo: laboratorio/ricerca_strategie/risultati/INVENTARIO_PULIZIA_F8_2026-12-08.csv (1356 righe: KEEP 1352, ARCHIVE 2, CANCELLA proposta 2).
