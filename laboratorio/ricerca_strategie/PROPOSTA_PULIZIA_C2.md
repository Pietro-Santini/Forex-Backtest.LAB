# Proposta pulizia C-2 (inventario C-1)

Data: 2026-12-11. Base: `INVENTARIO_FILE_C1.json` (482 file in `laboratorio/ricerca_strategie/`).

## Regola
- **Nessuna cancellazione eseguita da OpenCode.** Cancellazione solo dopo approvazione esplicita OWNER, voce per voce.
- Default sicuro: **KEEP** se in dubbio. Preferire ARCHIVE rispetto a DELETE.
- File di misura/storia non si buttano senza conferma.

## Gruppi e proposta

| Gruppo | N. | Proposta | Motivazione | Rischio |
|---|---:|---|---|---|
| `codice python` (non test) | 106 | KEEP | Codice operativo/strumenti; alcuni possono essere legacy ma vanno verificati per import/collaudo prima di archiviare. | Medio se archiviato senza verifica import. |
| `test` (`*_test.py`) | 74 | KEEP | Protezione regressioni; usati/utile per collaudo mirato. | Alto se rimossi. |
| `esperimenti agente*` | 19 | ARCHIVE (proposta) | Esperimenti storici (agente10/11/17/18/21/22/24/2...). Non sembrano parte del flusso attuale; archiviarli in `archivio/2026-12/` con indice. | Basso-medio: verificare nessun import/collaudo li richiami. |
| `risultati (output/misure)` | 273 | KEEP+GITIGNORE selettivo | Mix di report storici e output rigenerabili. KEEP i report tracciati/decisione (baseline, decisioni finali, registri storici). Candidati a IGNORE/rigenerabili: log run, tmp, snapshot ripetuti grandi; DELETE solo dopo approvazione OWNER. | Medio: alcuni JSON/MD sono evidenza storica. |
| `doc md` | 4 | KEEP | Documentazione utile. | Basso. |
| `altro` | 9 | REVIEW | Verifica manuale puntuale (file eterogenei). | Variabile. |
| `probe_*` / `debug_*` / `sweep_*` | 0 trovati in questa cartella | N/A | Non presenti in `laboratorio/ricerca_strategie/` al momento. | N/A. |

## Candidati ARCHIVE (prima tranche, solo se confermato)
- `laboratorio/ricerca_strategie/agente10_ricerca.py`
- `laboratorio/ricerca_strategie/agente11_segnali.py`
- `laboratorio/ricerca_strategie/agente17_run.log`
- `laboratorio/ricerca_strategie/agente18_run.log`
- `laboratorio/ricerca_strategie/agente18_smoke.log`
- `laboratorio/ricerca_strategie/agente18_smoke2.log`
- `laboratorio/ricerca_strategie/agente21_run.log`
- `laboratorio/ricerca_strategie/agente22_motore.py`
- `laboratorio/ricerca_strategie/agente24_run.log`
- `laboratorio/ricerca_strategie/agente2_motore.py`
- altri file `agente*` individuati da inventario (totale 19).

## Candidati GITIGNORE (proposta, nessuna delete)
- output rigenerabili sotto `laboratorio/ricerca_strategie/risultati/` con pattern da concordare (log run, `*_run.log`, csv temporanei, snapshot intermedi).
- mantenere tracciati i report "fonte di decisione" (baseline, decisione finale, report approvati).

## Richiesto prima di C-3
1. Conferma OWNER su tranche ARCHIVE `agente*`.
2. Conferma elenco file risultati da ignorare/non tracciare (nessuna cancellazione file storici senza ok).
3. Verifica import/collaudo: nessun file archiviato deve essere referenziato.
