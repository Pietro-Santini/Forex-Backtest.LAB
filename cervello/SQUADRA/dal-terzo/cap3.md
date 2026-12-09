## Parte 3 — Infrastruttura: Supabase, server, Tailscale

Questo capitolo del piano gestisce la transizione critica da Tailscale a nuovi sistemi di connessione e configurazione dell’infrastruttura. È fondamentale perché Tailscale è attualmente il canale principale per l’accesso al sistema mentre è in funzione, e la sua rimozione deve avvenire gradualmente per evitare interruzioni del servizio o perdita di copertura su posizioni reali.

### Che cosa resta da fare

- **Inventario dettagliato di cosa usa Tailscale**. Completa l’elenco punto per punto di tutti i punti di rottura identificati in `app.html`, `bridge.py`, `accesso_condiviso.py`, `server_oracle/` e altre componenti, verificando che ogni elemento sia mappato correttamente al suo uso specifico in Tailscale.

- **Progettare l’integrazione con Supabase**. Affiancare Supabase a Firebase con un selettore funzionante, completando lo schema in `supabase/migrations/001_schema_indici_rls.sql` e le query in `js/cloud/supabase/index.js`, in modo che funzioni davvero con chiavi mai nel repository.

- **Eseguire la migrazione dei dati con rollback**. OC esegue la migrazione; CC verifica che sia possibile tornare indietro senza perdere dati, testando il processo di rollback in modo completo.

- **Mostrare i parametri nell’applicazione**. OC e CC completano l’interfaccia utente per visualizzare tutti i parametri necessari, assicurandosi che l’elenco sia chiuso e completo.