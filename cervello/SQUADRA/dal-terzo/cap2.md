### Parte 2 — La migrazione: da sito web ad applicazione vera

Questo capitolo definisce il piano per trasformare l'applicazione esistente in un sistema modulare, separando logica backend (Python), frontend (JavaScript) e struttura HTML. La migrazione deve preservare fedeltà assoluta funzionalità e grafica dell'app attuale, con un confronto preciso prima di ogni modifica. Il lavoro si svolge in un repository privato, separato da quello di produzione, per test completo prima di qualsiasi integrazione.

### Che cosa resta da fare

**Verificare la suddivisione proposta** — controllare che la struttura modulare indicata in `MIGRAZIONE.md` (con cartelle come `core`, `chart`, `indicators`, ecc.) sia ancora valida e allineata ai requisiti odierni, eventualmente aggiornando il piano con il perché di eventuali modifiche.

**Banco di non-regressione PRIMA di ogni migrazione** — preparare e validare un sistema di test completo che confronti comportamento, grafica, disposizione, prestazioni e funzionamento su tutti e tre i dispositivi (PC, tablet, telefono), garantendo differenza zero rispetto all'app corrente.

**Migrazione modulo per modulo con collaudo verde** — spostare ogni componente separatamente, verificandone la funzionalità con il banco di non-regressione, annotando difetti da correggere dopo e rifiutando qualsiasi correzione durante lo spostamento.