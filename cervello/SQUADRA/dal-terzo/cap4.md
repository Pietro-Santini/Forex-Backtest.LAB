## Parte 4 — Il bot: un solo esecutore, più motori, due conti

Questo capitolo definisce l'architettura fondamentale del sistema di esecuzione del bot. Stabilisce vincoli critici per la gestione del rischio, la coerenza tra i diversi conti e l'integrazione degli indicatori impostati dal proprietario. È essenziale per garantire che il bot rispetti i limiti contrattuali dei conti di sfida e mantenga coerenza tra strategia e implementazione.

### Che cosa resta da fare

**4.1** Mantenere il banco dell'apritore unico in attivo nella guardia del ponte. Verificare che l'apertura automatica non rompa l'applicazione e che il sistema continui a usare un unico punto di decisione per tutti gli ordini.

**4.2** Estendere la separazione dei due conti (libero e challenge) fino a quando i limiti non saranno misurabili e non applicabili in tempo reale. Non si dichiarano i limiti, ma si verificano che siano rispettati.

**4.3** Garantire che ogni strategia dichiari esplicitamente da quale settaggio del proprietario dipende. Gli indicatori devono leggere i valori impostati nell'app, non valori statici.

**4.4** Implementare meccanismi di autoapprendimento per il bot in modo che riconosca e non ripeti errori di entrata. Un errore ripetuto due volte deve essere classificato come difetto del motore con versionamento e guardrail.

**4.5** Misurare e verificare che le performance raggiungano almeno il 50% di win rate (obiettivo 60-70%) con un rapporto rischio/rendimento compreso tra 1:2 e 1:5, sempre su dati out-of-sample.

**4.6** Implementare controlli coerenti di gestione del capitale e del rischio per entrambi i conti, impedendo ogni ordine che violi i limiti stabiliti e misurando il rispetto di esse.